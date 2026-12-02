"""
Stage 20, step 2: deep sequence models trained on our own data (training years only).

LSTM, TCN, N-BEATS, N-HiTS, PatchTST and a Temporal Fusion Transformer (compact versions sized for ~5,000 daily
samples). Input: each stock's last 60 trading days of 20 daily channels (its own returns and intraday shape,
volume, relative and residual moves, oil, sector, market, volatility, gas and credit; every channel known at the
15:50 decision time of its day), plus which stock it is. Target: the stock's forward return over H sessions
(5 or 20), scaled by its volatility, as for model R. Pooled over the six stocks, walk-forward folds 2021, 2022,
2023 (each fitted only on rows whose label ends before the fold), early stopping on the last 15% of the training
dates (with an H-session gap), three seeds averaged. Each out-of-fold forecast goes through the Stage 15 bench
and gate (goal 4 with the -10% floor).

Usage: S13_CUTOFF=2023-12-29 python3 src/stage20_deep.py [model ...]
"""
import sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
import stage15_lib as S15, stage20_lib as T

torch.set_num_threads(2)
L_ = 60


# ------------------------------------------------------------------ models (input x: B x L x C, s: B x 6)
class Head(nn.Module):
    def __init__(self, d):
        super().__init__(); self.f = nn.Sequential(nn.Linear(d + 6, 32), nn.ReLU(), nn.Dropout(0.2), nn.Linear(32, 1))

    def forward(self, h, s):
        return self.f(torch.cat([h, s], 1)).squeeze(1)


class LSTMNet(nn.Module):
    def __init__(self, c):
        super().__init__(); self.r = nn.LSTM(c, 32, 2, batch_first=True, dropout=0.2); self.h = Head(32)

    def forward(self, x, s):
        o, _ = self.r(x); return self.h(o[:, -1], s)


class TCNNet(nn.Module):
    def __init__(self, c, ch=32):
        super().__init__(); self.inp = nn.Conv1d(c, ch, 1)
        self.blocks = nn.ModuleList([nn.Conv1d(ch, ch, 3, dilation=d) for d in (1, 2, 4, 8, 16)]); self.h = Head(ch)

    def forward(self, x, s):
        z = self.inp(x.transpose(1, 2))
        for b in self.blocks:
            d = b.dilation[0]; z = z + F.dropout(F.relu(b(F.pad(z, (2 * d, 0)))), 0.2, self.training)   # causal, residual
        return self.h(z[:, :, -1], s)


class NBeatsBlock(nn.Module):
    def __init__(self, n_in, pool=1):
        super().__init__(); self.pool = pool; m = n_in // pool
        self.fc = nn.Sequential(nn.Linear(m, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU())
        self.back = nn.Linear(64, m); self.fore = nn.Linear(64, 1)

    def forward(self, r):                                   # r: B x n_in (flattened lookback)
        z = F.max_pool1d(r.unsqueeze(1), self.pool).squeeze(1) if self.pool > 1 else r
        h = self.fc(z); b = self.back(h)
        if self.pool > 1:                                   # N-HiTS: interpolate the coarse backcast back to full length
            b = F.interpolate(b.unsqueeze(1), size=r.shape[1], mode='linear', align_corners=False).squeeze(1)
        return r - b, self.fore(h).squeeze(1)


class NBeatsNet(nn.Module):
    """N-BEATS (generic, pools 1) or N-HiTS (multi-rate pooling 8/4/1) on the flattened channels, with exogenous inputs (N-BEATSx)."""
    def __init__(self, c, hits=False):
        super().__init__(); n = L_ * c // 8 * 8
        self.n = n; pools = (8, 4, 1) if hits else (1, 1, 1)
        self.blocks = nn.ModuleList([NBeatsBlock(n, p) for p in pools]); self.s = nn.Linear(6, 1)

    def forward(self, x, s):
        r = x.reshape(len(x), -1)[:, -self.n:]; out = self.s(s).squeeze(1)
        for b in self.blocks:
            r, f = b(r); out = out + f
        return out


class PatchTST(nn.Module):
    """Channel-independent patches (length 10, stride 5), shared transformer encoder, channels pooled."""
    def __init__(self, c, d=32, plen=10, stride=5):
        super().__init__(); self.plen, self.stride = plen, stride; n_p = (L_ - plen) // stride + 1
        self.emb = nn.Linear(plen, d); self.pos = nn.Parameter(torch.randn(1, n_p, d) * 0.02)
        self.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 64, 0.2, batch_first=True), 2)
        self.chan = nn.Linear(n_p * d, 16); self.h = Head(16 * c)

    def forward(self, x, s):
        B, Lx, C = x.shape
        pt = x.transpose(1, 2).unfold(2, self.plen, self.stride)          # B x C x n_p x plen
        z = self.enc(self.emb(pt.reshape(B * C, -1, self.plen)) + self.pos)
        z = F.relu(self.chan(z.reshape(B * C, -1))).reshape(B, -1)
        return self.h(z, s)


class GRN(nn.Module):
    def __init__(self, i, d, o=None, ctx=0):
        super().__init__(); o = o or d
        self.a = nn.Linear(i + ctx, d); self.b = nn.Linear(d, 2 * o); self.skip = nn.Linear(i, o) if i != o else nn.Identity(); self.ln = nn.LayerNorm(o)

    def forward(self, x, c=None):
        h = F.elu(self.a(torch.cat([x, c], -1) if c is not None else x)); h = F.glu(F.dropout(self.b(h), 0.2, self.training), -1)
        return self.ln(self.skip(x) + h)


class TFT(nn.Module):
    """Compact Temporal Fusion Transformer: static covariate encoder (stock), variable selection per time step,
    LSTM encoder, gated skip, interpretable multi-head self-attention (causal), position-wise GRN, output."""
    def __init__(self, c, d=24):
        super().__init__(); self.c = c
        self.var_emb = nn.ModuleList([nn.Linear(1, d) for _ in range(c)])
        self.static = GRN(6, d); self.sel = GRN(c * d, d, c, ctx=d); self.vgrn = nn.ModuleList([GRN(d, d) for _ in range(c)])
        self.lstm = nn.LSTM(d, d, batch_first=True); self.gate = GRN(d, d)
        self.att = nn.MultiheadAttention(d, 4, dropout=0.2, batch_first=True); self.post = GRN(d, d, ctx=d); self.out = nn.Linear(d, 1)

    def forward(self, x, s):
        B, Lx, C = x.shape; cs = self.static(s)                                  # B x d
        e = torch.stack([self.var_emb[j](x[:, :, j:j + 1]) for j in range(C)], 2)   # B x L x C x d
        w = torch.softmax(self.sel(e.reshape(B, Lx, -1), cs.unsqueeze(1).expand(B, Lx, -1)), -1)   # B x L x C
        v = torch.stack([self.vgrn[j](e[:, :, j]) for j in range(C)], 2)
        z = (w.unsqueeze(-1) * v).sum(2)                                         # B x L x d
        h, _ = self.lstm(z, (cs.unsqueeze(0).contiguous(), torch.zeros_like(cs).unsqueeze(0)))
        h = self.gate(h + z)
        mask = torch.triu(torch.ones(Lx, Lx, dtype=torch.bool), 1)
        a, _ = self.att(h, h, h, attn_mask=mask)
        o = self.post(a[:, -1] + h[:, -1], cs)
        return self.out(o).squeeze(1)


MODELS = {'LSTM': LSTMNet, 'TCN': TCNNet, 'NBEATS': lambda c: NBeatsNet(c, False), 'NHITS': lambda c: NBeatsNet(c, True),
          'PatchTST': PatchTST, 'TFT': TFT}


# ------------------------------------------------------------------ training
def train_one(make, X, S, y, dates, H, seed, epochs=40, patience=6, bs=128):
    torch.manual_seed(seed); np.random.seed(seed)
    ud = np.sort(np.unique(dates)); cut = ud[int(len(ud) * 0.85)]; gap = ud[min(len(ud) - 1, int(len(ud) * 0.85) + H)]
    tr = dates < cut; va = dates > gap
    if va.sum() < 30:
        tr = np.ones(len(dates), bool); va = None
    m = make(X.shape[-1]); opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-3)
    Xt, St, yt = map(torch.tensor, (X, S, y.astype(np.float32)))
    best, best_state, bad = np.inf, None, 0
    idx = np.where(tr)[0]
    for ep in range(epochs):
        m.train(); np.random.shuffle(idx)
        for i in range(0, len(idx), bs):
            b = idx[i:i + bs]; opt.zero_grad(); loss = F.mse_loss(m(Xt[b], St[b]), yt[b]); loss.backward()
            nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step()
        if va is None:
            continue
        m.eval()
        with torch.no_grad():
            vl = F.mse_loss(m(Xt[va], St[va]), yt[va]).item()
        if vl < best - 1e-4:
            best, bad = vl, 0; best_state = {k: v.clone() for k, v in m.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
    if best_state is not None:
        m.load_state_dict(best_state)
    m.eval(); return m


def run_model(bench, Xraw, name, H, seeds=(0, 1, 2)):
    p = bench.p14; S = T.stock_onehot(p); frames = []; t0 = time.time()
    for y, tr, te in T.folds(bench, H):
        trm, tem = tr.values, te.values
        X = T.scale(Xraw, trm); yl = T.labels(p, tr, H).values
        preds = []
        for sd in seeds:
            m = train_one(MODELS[name], X[trm], S[trm], yl[trm], p.date.values[trm], H, sd)
            with torch.no_grad():
                preds.append(m(torch.tensor(X[tem]), torch.tensor(S[tem])).numpy())
        frames.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=np.mean(preds, 0)))
    print(f'  {name} H{H} trained in {time.time() - t0:.0f}s', flush=True)
    return T.to_scores(p, frames)


def main():
    names = sys.argv[1:] or list(MODELS)
    bench = S15.Bench(); Xraw = T.sequences(bench, L_=L_)
    out = {}
    try:
        import json; out = json.load(open(f'{T.RES}/stage20_deep.json'))
    except Exception:
        pass
    for name in names:
        for H in (20, 5):
            scores, q = run_model(bench, Xraw, name, H)
            out[f'{name} H{H}'] = T.report(bench, f'{name}_H{H}', scores, q, H)
            T.save('stage20_deep.json', out)
            q.to_pickle(f'{T.RES}/stage20_oof_{name}_H{H}_LOCAL_ONLY.pkl')


if __name__ == '__main__':
    main()
