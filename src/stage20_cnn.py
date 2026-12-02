"""
Stage 20, step 4: image models (CNNs) on chart pictures (training years only).

Closest to the project's starting idea (trading from screenshots). Following Jiang, Kelly and Xiu, "(Re-)Imag(in)ing
Price Trends" (2023), each day becomes a black-and-white chart picture drawn from the bars known at 15:50, and a
CNN learns which pictures were followed by a rise:
  DAILY20  the last 20 sessions as OHLC bars (3 pixels a day), the 20-day moving average and volume bars:
           64 x 60 pixels (today's bar ends at 15:50).
  INTRA2   the last two sessions of 5-minute bars as OHLC sticks (1 pixel a bar, today up to 15:50) and volume:
           64 x 156 pixels, the picture a 5-minute screenshot shows.
Prices are scaled to the picture's own high and low (only shape matters, as in a screenshot).
Target: did the stock rise over the next H sessions (H = 5 or 20)? The CNN's probability of a rise is the score.
Pooled over the six stocks; walk-forward folds 2021, 2022, 2023 with purged labels; early stopping on the last 15%
of the training dates; two seeds averaged (CPU time); bench and gate as Stage 15 (goal 4 with the -10% floor).
"""
import sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
import s13_lib as L, stage15_lib as S15, stage20_lib as T

torch.set_num_threads(2)


def draw_daily(o, h, l, c, v, ma):
    H, W = 64, 60; img = np.zeros((H, W), np.uint8); ph = 51                      # 51 rows price, 12 volume, 1 gap
    lo, hi = np.nanmin(np.r_[l, ma]), np.nanmax(np.r_[h, ma])
    if not np.isfinite(lo) or hi <= lo:
        return img
    y = lambda p: np.clip((ph - 1 - (p - lo) / (hi - lo) * (ph - 1)).round().astype(int), 0, ph - 1)
    vm = np.nanmax(v) if np.nanmax(v) > 0 else 1
    for i in range(len(c)):
        x = 3 * i
        if np.isnan(c[i]):
            continue
        img[y(h[i]):y(l[i]) + 1, x + 1] = 255; img[y(o[i]), x] = 255; img[y(c[i]), x + 2] = 255
        if not np.isnan(ma[i]):
            img[y(ma[i]), x:x + 3] = 255
        vh = int(round(v[i] / vm * 12)); img[H - vh:H, x + 1] = 255 if vh else 0
    return img


def draw_intra(o, h, l, c, v):
    H, W = 64, len(c); img = np.zeros((H, W), np.uint8); ph = 51
    lo, hi = np.nanmin(l), np.nanmax(h)
    if not np.isfinite(lo) or hi <= lo:
        return img
    y = lambda p: int(np.clip(round(ph - 1 - (p - lo) / (hi - lo) * (ph - 1)), 0, ph - 1))
    vm = np.nanmax(v) if np.nanmax(v) > 0 else 1
    for i in range(W):
        if np.isnan(c[i]):
            continue
        img[y(h[i]):y(l[i]) + 1, i] = 255
        vh = int(round(v[i] / vm * 12)); img[H - vh:H, i] = 255 if vh else 0
    return img


def build_images(bench, kind):
    p = bench.p14; imgs = np.zeros((len(p), 64, 60 if kind == 'DAILY20' else 156), np.uint8)
    for s in L.STOCKS:
        idx = np.where(p.stock.values == s)[0]; dates = pd.DatetimeIndex(p.date.values[idx])
        if kind == 'DAILY20':
            d = bench.D[s]; ma = d.close.rolling(20, min_periods=5).mean().values
            # today's bar ends at 15:50: close -> p_dec; earlier days full
            o, h, l, c, v = (d[k].values for k in ('open', 'high', 'low', 'close', 'vol'))
            pos = d.index.get_indexer(dates)
            x = bench.intr[s]; tm = x.Datetime.dt.hour * 60 + x.Datetime.dt.minute
            dec = x[tm <= 945].groupby('date').agg(h=('High', 'max'), l=('Low', 'min'), v=('Volume', 'sum')).reindex(d.index)
            for r, j in zip(idx, pos):
                if j < 19:
                    continue
                sl = slice(j - 19, j + 1); cc = c[sl].copy(); cc[-1] = d.p_dec.values[j]
                hh, ll, vv = h[sl].copy(), l[sl].copy(), v[sl].copy()           # today's bar: only what is known at 15:50
                hh[-1], ll[-1], vv[-1] = dec.h.values[j], dec.l.values[j], dec.v.values[j]
                mm = ma[sl].copy(); mm[-1] = (ma[j] * 20 - c[j] + cc[-1]) / 20 if np.isfinite(ma[j]) else np.nan
                imgs[r] = draw_daily(o[sl], hh, ll, cc, vv, mm)
        else:
            x = bench.intr[s]; tm = x.Datetime.dt.hour * 60 + x.Datetime.dt.minute
            x = x[(tm >= 570) & (tm <= 945)].copy()                                    # 09:30 ... 15:45 bars (last ends 15:50)
            g = {d: grp for d, grp in x.groupby('date')}; days = sorted(g)
            dpos = {d: i for i, d in enumerate(days)}
            for r, dt in zip(idx, dates):
                i = dpos.get(dt)
                if i is None or i < 1:
                    continue
                a = pd.concat([g[days[i - 1]], g[dt]]).tail(156)
                arr = [a[k].values.astype(float) for k in ('Open', 'High', 'Low', 'Close', 'Volume')]
                if len(a) < 156:
                    arr = [np.r_[np.full(156 - len(a), np.nan), z] for z in arr]
                imgs[r] = draw_intra(*arr)
    return imgs


class CNN(nn.Module):
    def __init__(self, W):
        super().__init__()
        self.c = nn.Sequential(nn.Conv2d(1, 16, (5, 3), padding=(2, 1)), nn.BatchNorm2d(16), nn.LeakyReLU(0.01), nn.MaxPool2d((2, 1)),
                               nn.Conv2d(16, 32, (5, 3), padding=(2, 1)), nn.BatchNorm2d(32), nn.LeakyReLU(0.01), nn.MaxPool2d((2, 1)),
                               nn.Conv2d(32, 32, (5, 3), padding=(2, 1)), nn.BatchNorm2d(32), nn.LeakyReLU(0.01), nn.MaxPool2d((2, 2)))
        self.f = nn.Sequential(nn.Flatten(), nn.Dropout(0.5), nn.LazyLinear(1))

    def forward(self, x):
        return self.f(self.c(x)).squeeze(1)


def train(X, y, dates, H, seed, epochs=15, patience=3, bs=128):
    torch.manual_seed(seed); np.random.seed(seed)
    ud = np.sort(np.unique(dates)); k = int(len(ud) * 0.85); tr = dates < ud[k]; va = dates > ud[min(len(ud) - 1, k + H)]
    if va.sum() < 30:
        tr, va = np.ones(len(dates), bool), None
    m = CNN(X.shape[-1]); m(torch.zeros(2, 1, *X.shape[1:]))
    opt = torch.optim.Adam(m.parameters(), lr=1e-4 * 5, weight_decay=1e-4)
    Xt = torch.tensor(X[:, None].astype(np.float32) / 255); yt = torch.tensor(y.astype(np.float32))
    best, state, bad = np.inf, None, 0; idx = np.where(tr)[0]
    for ep in range(epochs):
        m.train(); np.random.shuffle(idx)
        for i in range(0, len(idx), bs):
            b = idx[i:i + bs]; opt.zero_grad(); F.binary_cross_entropy_with_logits(m(Xt[b]), yt[b]).backward(); opt.step()
        if va is None:
            continue
        m.eval()
        with torch.no_grad():
            vl = F.binary_cross_entropy_with_logits(m(Xt[va]), yt[va]).item()
        if vl < best - 1e-4:
            best, bad, state = vl, 0, {k_: v.clone() for k_, v in m.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
    if state:
        m.load_state_dict(state)
    m.eval(); return m


def main():
    kinds = sys.argv[1:] or ['DAILY20', 'INTRA2']
    bench = S15.Bench(); p = bench.p14; out = {}
    try:
        import json; out = json.load(open(f'{T.RES}/stage20_cnn.json'))
    except Exception:
        pass
    for kind in kinds:
        t0 = time.time(); imgs = build_images(bench, kind); print(f'{kind}: images built ({time.time() - t0:.0f}s)', flush=True)
        np.save(f'{T.RES}/stage20_sample_images_{kind}_LOCAL_ONLY.npy', imgs[np.where(p.stock.values == 'CNQ')[0][-30:]])
        for H in (20, 5):
            frames = []
            for y, tr, te in T.folds(bench, H):
                trm = tr.values & (imgs.reshape(len(p), -1).max(1) > 0); tem = te.values
                lab = (p[f'fwd{H}'].values > p.loc[tr, f'fwd{H}'].median()).astype(float)
                preds = []
                for sd in (0, 1):
                    m = train(imgs[trm], lab[trm], p.date.values[trm], H, sd)
                    with torch.no_grad():
                        preds.append(torch.sigmoid(m(torch.tensor(imgs[tem][:, None].astype(np.float32) / 255))).numpy())
                frames.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=np.mean(preds, 0)))
                print(f'    {kind} H{H} fold {y} ({time.time() - t0:.0f}s)', flush=True)
            scores, q = T.to_scores(p, frames)
            print(f'  {kind} H{H} trained ({time.time() - t0:.0f}s)', flush=True)
            out[f'{kind} H{H}'] = T.report(bench, f'CNN_{kind}_H{H}', scores, q, H)
            T.save('stage20_cnn.json', out)


if __name__ == '__main__':
    main()
