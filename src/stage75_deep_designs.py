"""
Stage 75: seven new deep-learning designs from the deep-learning research review (docs/70), training years only.

Perspective A (learn the market densely, decide with one threshold)
  CA  M1 PEH-NET           competing-risk first-passage network on pseudo-entries; 30-minute stream of 26 symbols (GRU)
  CB  M2 CONTAGION-MAE     group-masked autoencoder over the 26-symbol panel; residual fingerprint; Mahalanobis or Deep SAD
Perspective B (learn the decision, not the market)
  CC  M3 SOFT-SCORECARD    policy trained by gradient through a differentiable yearly four-goal scorecard (Gumbel-softmax)
  CD  M4 ANALOG-ATTENTION  episodic cross-attention over earlier entries with counterfactual action outcomes; entropy abstain
Hybrids
  CE  M5 NEURAL-GAIN SF    two-regime (normal / slide) sector-drift filter with learned gain and learned switching hazard
  CF  M6 TAIL-ATLAS        neural quantile + generalised-Pareto tail of the further fall, conformal risk control of breaches
  CG  M7 SLIDE-PRIOR PFN   prior-fitted transformer meta-trained only on simulated tasks with a separability parameter

Shared rules: model Z's signals; stakes $1,000 with 10% stops and +3% target unless the action says otherwise; levers W
(withhold stake 2), X (exit at a checkpoint), alternative structures for M3/M4. Strict walk-forward: dense models refit
every half year (2021-01, 2021-07, ...), decision models every year, each on data and outcomes known before the refit.
Detection thresholds come from a false-alarm budget over "good dips" (earlier real signals whose Z10 month made +5%).
Simplifications against docs/70 are listed in docs/71 (30-minute instead of 5-minute streams, GRU instead of LRU, daily
instead of 5-minute resolution for M5's second setting, semi-annual instead of quarterly refits, decision points at
30-minute closes, M3/M4 decide at the signal close).
Run (default six-stock process only): stage14_information_test.py, then stage75_deep_designs.py select
"""
import json, os, sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as Fn
import stage20_lib as TL
from stage24_accounting import monthly
from stage72_report_designs import frame
import stage75_dl_lib as DL
from stage75_dl_lib import K, PROD, ACTIONS

torch.set_num_threads(2)
SMOKE = bool(os.environ.get('S75_SMOKE'))
LOOP_TRIALS = 512                           # loop through Stage 73b (464 + 40 + 8); Stage 74 added no trials
SEEDS = 1 if SMOKE else 3
EPOCHS = 1 if SMOKE else 8
REFITS = DL.REFITS
YEAR_REFITS = [pd.Timestamp(x) for x in ('2021-01-01', '2022-01-01', '2023-01-01')]
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def year_refit(day):
    ok = [r for r in YEAR_REFITS if r <= pd.Timestamp(day)]
    return ok[-1] if ok else None


# =================================================================== shared world
class World:
    def __init__(self, bench):
        self.bench = bench; self.D = D = DL.Data(bench)
        log('panel ready', D.T, 'sessions')
        self.ev = {p: DL.real_events(D, bench, p) for p in ('close+next1000', 'next1000+next1300')}
        self.ps = DL.pseudo_entries(D, PROD, stride=2 if SMOKE else 1)
        self.rel = DL.pseudo_entries(D, DL.RELATED, stride=4 if SMOKE else 2)
        log('events', {p: len(v) for p, v in self.ev.items()}, 'pseudo', len(self.ps), 'related', len(self.rel))
        self.act = {}                                          # counterfactual totals per entry id
        for e in self.ev['close+next1000'] + self.ev['next1000+next1300'] + self.ps + self.rel:
            self.act[id(e)] = np.array([e.total(a) for a in ACTIONS], np.float32)
        log('counterfactual outcomes ready')
        self.first = {s: bench.sig[s][1] for s in PROD}

    def good_dips(self, cutoff, pattern='close+next1000'):
        g = [e for e in self.ev[pattern] if DL.resolved_before(self.D, e, cutoff, 62) and self.act[id(e)][0] >= 5]
        if len(g) < 30:
            g = g + [e for e in self.ps if DL.resolved_before(self.D, e, cutoff, 62) and self.act[id(e)][0] >= 5.9][-300:]
        return g


# =================================================================== generic detection evaluation (levers W and X)
def detection_make(W, name, scorer, family, cfg_points, cfg_budget, cfg_w=lambda c: False, refit_of=DL.refit_for, tau_adjust=None):
    """scorer(cfg, refit, [(entry, t)]) -> scores. Thresholds per refit from good dips (max score over the points)."""
    cache, taus, diag = {}, {}, {}

    def scores(cfg, r, pairs):
        k = json.dumps(cfg, sort_keys=True); need = [(e, t) for e, t in pairs if (k, id(e), t) not in cache]
        if need:
            v = scorer(cfg, r, need)
            for (e, t), x in zip(need, v):
                cache[(k, id(e), t)] = float(x)
        return [cache[(k, id(e), t)] for e, t in pairs]

    def tau(cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k not in taus:
            g = W.good_dips(r); pts = [(e, t) for e in g for t in e.checkpoints(cfg_points(cfg))]
            sc = np.array(scores(cfg, r, pts)).reshape(len(g), -1).max(1) if g else np.array([])
            t2 = np.array(scores(cfg, r, [(e, e.t2dec) for e in g])) if cfg_w(cfg) and g else np.array([])
            th = DL.good_dip_threshold(sc, cfg_budget(cfg))
            if tau_adjust is not None:
                th = tau_adjust(cfg, r, th)
            taus[k] = (th, DL.good_dip_threshold(t2, cfg_budget(cfg)) if len(t2) else np.inf, len(g))
        return taus[k]

    def make(cfg, s, buys):
        rows, fired = [], 0
        for e in W.ev[buys]:
            if e.s != s:
                continue
            r = refit_of(e.sd); wh, ex = False, None
            if r is not None:
                th, th2, n = tau(cfg, r)
                if cfg_w(cfg):
                    wh = scores(cfg, r, [(e, e.t2dec)])[0] >= th2
                pts = e.checkpoints(cfg_points(cfg)); sc = scores(cfg, r, [(e, t) for t in pts])
                hit = [t for t, x in zip(pts, sc) if x >= th]
                ex = hit[0] if hit else None
                fired += int(ex is not None or wh)
                if s == 'CNQ' and buys == 'close+next1000':
                    diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(max_score=round(float(max(sc)), 4), tau=round(th, 4), withhold=bool(wh),
                                                                                 exit=None if ex is None else str(W.D.cal[ex // K].date()) + f' s{ex % K}')
            rows += e.trades('A0_Z10', withhold=wh, exit_t=ex)
        return frame(rows), W.first[s]
    return make, diag, taus


# =================================================================== M1 PEH-NET
class PEH(nn.Module):
    def __init__(self, J=len(DL.SYMS), npos=14):
        super().__init__()
        self.p1 = nn.Linear(J, 32); self.g1 = nn.GRU(32, 48, batch_first=True); self.g2 = nn.GRU(J, 16, batch_first=True)
        self.trunk = nn.Sequential(nn.Linear(48 + 16 + npos, 64), nn.GELU(), nn.Dropout(0.1), nn.Linear(64, 64), nn.GELU())
        self.haz = nn.Linear(64, 6 * 3); self.slide = nn.Linear(64, 1)

    def embed(self, xs, xd, xp):
        _, h1 = self.g1(Fn.gelu(self.p1(xs))); _, h2 = self.g2(xd)
        return self.trunk(torch.cat([h1[-1], h2[-1], xp], 1))

    def forward(self, xs, xd, xp):
        h = self.embed(xs, xd, xp); return self.haz(h).view(-1, 6, 3), self.slide(h).squeeze(1), h


def pos_vec(D, e, t):
    f = D.feats(e.s, t, e.t0, e.e1); oh = np.zeros(6, np.float32)
    if e.s in PROD:
        oh[PROD.index(e.s)] = 1
    return np.concatenate([f[[0, 1, 2, 6, 9, 22, 27, 31]] / np.array([5, 5, 5, 5, 5, 3, 3, 3], np.float32), oh]).astype(np.float32)


def peh_inputs(D, pairs):
    xs = np.stack([D.stream(t) for e, t in pairs]); xd = np.stack([D.daily_ctx(t) for e, t in pairs]); xp = np.stack([pos_vec(D, e, t) for e, t in pairs])
    return torch.tensor(xs), torch.tensor(xd), torch.tensor(xp)


class M1:
    def __init__(self, W):
        self.W = W; D = W.D; rng = np.random.default_rng(0); pairs, lab = [], []
        for e in W.ps:
            pts = [e.t2dec, D.t(e.i + 1, K - 1), D.t(e.i + 2, K - 1)] + [D.t(e.i + 2, int(k)) for k in rng.integers(0, K, 2)] + [D.t(e.i + 3, int(k)) for k in rng.integers(0, 6, 2)]
            for t in pts:
                if e.open_at(t):
                    ty, k = e.hazard_label(t); sl = D.slide_label(e.s, t)
                    if np.isfinite(sl):
                        pairs.append((e, t)); lab.append((ty, k, sl))
        self.pairs = pairs; self.lab = np.array(lab); self.tday = np.array([e.i for e, t in pairs])
        log('M1 samples', len(pairs), 'slide share', round(float(self.lab[:, 2].mean()), 3))
        self.X = peh_inputs(D, pairs); self.models = {}

    def fit(self, r):
        if r in self.models:
            return self.models[r]
        D = self.W.D; ci = int(np.searchsorted(np.array(D.cal, dtype='datetime64[ns]'), np.datetime64(r)))
        idx = np.where(self.tday + 10 < ci)[0]; lab = torch.tensor(self.lab[idx], dtype=torch.float32)
        xs, xd, xp = (x[idx] for x in self.X); pos = float(lab[:, 2].mean()); wpos = min(10.0, np.sqrt((1 - pos) / max(pos, 1e-3)))
        nets = []
        for seed in range(SEEDS):
            torch.manual_seed(seed); net = PEH(); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4)
            n = len(idx); net.train()
            for ep in range(EPOCHS):
                perm = torch.randperm(n)
                for b in range(0, n, 256):
                    j = perm[b:b + 256]; haz, sl, _ = net(xs[j], xd[j], xp[j]); y = lab[j]
                    lp = Fn.log_softmax(haz, -1); ty, kk = y[:, 0].long(), y[:, 1].long()
                    surv = torch.cumsum(lp[:, :, 2], 1); before = torch.cat([torch.zeros(len(j), 1), surv[:, :-1]], 1)
                    ar = torch.arange(len(j)); ll_event = before[ar, kk] + lp[ar, kk, ty.clamp(max=1)]
                    ll = torch.where(ty < 2, ll_event, surv[ar, kk])
                    lsl = Fn.binary_cross_entropy_with_logits(sl, y[:, 2], pos_weight=torch.tensor(wpos))
                    loss = -ll.mean() + 0.5 * lsl; opt.zero_grad(); loss.backward(); opt.step()
            net.eval(); nets.append(net)
        log('M1 fit', r.date(), 'samples', len(idx)); self.models[r] = nets
        return nets

    def score(self, cfg, r, pairs):
        nets = self.fit(r); xs, xd, xp = peh_inputs(self.W.D, pairs); out = []
        with torch.no_grad():
            for net in nets:
                haz, sl, _ = net(xs, xd, xp); p = Fn.softmax(haz, -1)
                if cfg['score'] == 'stop_first':
                    surv = torch.cumprod(torch.cat([torch.ones(len(pairs), 1), p[:, :-1, 2]], 1), 1); out.append((surv * p[:, :, 1]).sum(1).numpy())
                else:
                    out.append(torch.sigmoid(sl).numpy())
        return np.mean(out, 0)

    def embed(self, r, pairs):
        net = self.fit(r)[0]; xs, xd, xp = peh_inputs(self.W.D, pairs)
        with torch.no_grad():
            return net.embed(xs, xd, xp).numpy()


M1_FAMILY = [dict(score=s, points=p, b=b) for s in ('stop_first', 'slide') for p in ('c2c3', 'bar') for b in (0.04, 0.08)]


# =================================================================== M2 CONTAGION-MAE
class MAE(nn.Module):
    def __init__(self, J=len(DL.SYMS), win=K):
        super().__init__(); self.win, self.J = win, J
        self.enc = nn.Sequential(nn.Linear(2 * win * J, 256), nn.GELU(), nn.Linear(256, 64), nn.GELU())
        self.dec = nn.Sequential(nn.Linear(64, 256), nn.GELU(), nn.Linear(256, win * J))

    def forward(self, x, m):
        z = self.enc(torch.cat([(x * (1 - m)).flatten(1), m.flatten(1)], 1)); return self.dec(z).view(-1, self.win, self.J)


class M2:
    GN = list(DL.GROUPS)

    def __init__(self, W):
        self.W = W; D = W.D; self.gidx = {g: [D.J[s] for s in v] for g, v in DL.GROUPS.items()}
        ts = np.arange(K * 22, D.T * K - K * 8); self.ts = ts
        self.win = np.stack([D.z30[t - K + 1:t + 1] for t in ts]).astype(np.float32); self.models = {}; self.heads = {}

    def fit(self, r, mask):
        k = (r, mask)
        if k in self.models:
            return self.models[k]
        D = self.W.D; ci = int(np.searchsorted(np.array(D.cal, dtype='datetime64[ns]'), np.datetime64(r)))
        idx = np.where(self.ts // K < ci - 1)[0]; X = torch.tensor(self.win[idx]); torch.manual_seed(0)
        net = MAE(); opt = torch.optim.AdamW(net.parameters(), 1e-3, weight_decay=1e-4); n = len(idx); G = list(self.gidx.values())
        for ep in range(2 if SMOKE else 12):
            perm = torch.randperm(n)
            for b in range(0, n, 256):
                x = X[perm[b:b + 256]]; m = torch.zeros_like(x)
                if mask == 'group':
                    for i_, gi in enumerate(np.random.randint(0, len(G), len(x))):
                        m[i_, :, G[gi]] = 1
                else:
                    m = (torch.rand_like(x) < 0.25).float()
                rec = net(x, m); loss = (((rec - x) ** 2) * m).sum() / m.sum().clamp(min=1); opt.zero_grad(); loss.backward(); opt.step()
        net.eval(); self.models[k] = net; log('M2 fit', r.date(), mask, n)
        return net

    def fingerprint(self, net, ts):
        D = self.W.D; X = torch.tensor(np.stack([D.z30[t - K + 1:t + 1] for t in ts])); out = []
        with torch.no_grad():
            for g, gi in self.gidx.items():
                m = torch.zeros_like(X); m[:, :, gi] = 1; rec = net(X, m)
                out.append(((X - rec)[:, -6:, gi]).mean((1, 2)).numpy())
        return np.stack(out, 1)

    def head(self, cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k in self.heads:
            return self.heads[k]
        from sklearn.covariance import LedoitWolf
        net = self.fit(r, cfg['mask']); D = self.W.D
        ref = [(e, t) for e in self.W.ps if DL.resolved_before(D, e, r, 10) for t in e.checkpoints('c2c3')][::3]
        F = self.fingerprint(net, [t for e, t in ref]); y = np.array([D.slide_label(e.s, t) for e, t in ref])
        if cfg['head'] == 'mahalanobis':
            lw = LedoitWolf().fit(F); h = ('m', F.mean(0), np.linalg.inv(lw.covariance_))
        else:
            torch.manual_seed(0); phi = nn.Sequential(nn.Linear(F.shape[1], 16), nn.GELU(), nn.Linear(16, 8, bias=False))
            Xf = torch.tensor(F, dtype=torch.float32); yl = torch.tensor(np.nan_to_num(y), dtype=torch.float32)
            with torch.no_grad():
                c = phi(Xf).mean(0)
            opt = torch.optim.Adam(phi.parameters(), 1e-3, weight_decay=1e-5)
            for it in range(300 if not SMOKE else 30):
                d2 = ((phi(Xf) - c) ** 2).sum(1); loss = torch.where(yl > 0, 1.0 / (d2 + 1e-3), d2).mean(); opt.zero_grad(); loss.backward(); opt.step()
            h = ('s', phi, c)
        self.heads[k] = (net, h); return self.heads[k]

    def score(self, cfg, r, pairs):
        net, h = self.head(cfg, r); F = self.fingerprint(net, [t for e, t in pairs])
        if h[0] == 'm':
            d = F - h[1]; s = np.sqrt(np.einsum('ij,jk,ik->i', d, h[2], d)); return np.where((F[:, 0] < 0) & (F[:, 1] < 0), s, 0.0)
        with torch.no_grad():
            return ((h[1](torch.tensor(F, dtype=torch.float32)) - h[2]) ** 2).sum(1).numpy()


M2_FAMILY = [dict(mask=m, points=p, head=h) for m in ('group', 'random') for p in ('c2', 'c2c3') for h in ('mahalanobis', 'deep_sad')]


# =================================================================== M3 SOFT-SCORECARD
def c0_feats(D, e):
    return D.feats(e.s, e.t0, e.t0, e.e1)


class Policy(nn.Module):
    def __init__(self, nin, nact):
        super().__init__(); self.f = nn.Sequential(nn.Linear(nin, 32), nn.GELU(), nn.Linear(32, nact))

    def forward(self, x):
        return self.f(x)


def soft_scorecard(M, ntrades, full):
    """M [B, 12] soft month totals (0 for no trade), ntrades [B, 12] expected trades. Returns a smooth P(year passes)."""
    tr = (ntrades > 0.05).float()
    s5 = torch.sigmoid((M - 5) / 0.5).sum(1); los = (torch.sigmoid(-M / 0.5) * tr).sum(1); br = torch.sigmoid((-10 - M) / 0.5).sum(1)
    gm = torch.sigmoid((s5 - 7.5) / 0.5) * torch.sigmoid((2.5 - los) / 0.4) * torch.sigmoid((0.5 - br) / 0.15)
    if not full:
        return gm
    avg = M.sum(1) / ntrades.sum(1).clamp(min=1); s = torch.sigmoid((M / ntrades.clamp(min=1e-3) - 1) / 0.3).sum(1)
    return gm * torch.sigmoid((avg - 1.25) / 0.2) * torch.sigmoid((s - 7.5) / 0.5)


NTR = torch.tensor([2.0, 1.0, 1.0, 2.6, 2.0])


class M3:
    def __init__(self, W):
        self.W = W; D = W.D; self.F = {}
        for e in W.ev['close+next1000'] + W.ev['next1000+next1300'] + W.ps:
            self.F[id(e)] = c0_feats(D, e)
        self.fb = self.fallbacks(); self.pol = {}

    def fallbacks(self):
        """Months with no Z signal on a stock: the first valid day with model R's rank >= 0.5 (regime filter ignored)."""
        b = self.W.bench.b; D = self.W.D; out = {p: [] for p in ('close+next1000', 'next1000+next1300')}
        for s in PROD:
            rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; have = {(d.year, d.month) for d in self.W.bench.sig[s][0]}; seen = set()
            for d, v in rk.items():
                ym = (d.year, d.month)
                if ym in have or ym in seen or np.isnan(v) or v < 0.5 or not valid.get(d, False) or d not in D.pos or D.pos[d] + 64 >= D.T or d > b.end[s]:
                    continue
                seen.add(ym)
                for p in out:
                    e = DL.Entry(D, s, D.pos[d], p, d)
                    if e.ok:
                        out[p].append(e); self.W.act[id(e)] = np.array([e.total(a) for a in ACTIONS], np.float32); self.F[id(e)] = c0_feats(D, e)
        return out

    def fit(self, cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k in self.pol:
            return self.pol[k]
        W, D = self.W, self.W.D; rng = np.random.default_rng(int(r.year))
        real = [e for e in W.ev['close+next1000'] if DL.resolved_before(D, e, r, 62)]
        ps = [e for e in W.ps if DL.resolved_before(D, e, r, 62)]
        if cfg['train'] == 'real+pseudo':
            pool = real + (list(rng.choice(ps, max(0, 60 - len(real)), replace=False)) if len(real) < 60 else [])
        else:
            pool = list(rng.choice(ps, min(400, len(ps)), replace=False))
        fbpool = list(rng.choice(ps, min(400, len(ps)), replace=False))
        A = len(ACTIONS) + (1 if cfg['menu'] == 'fallback' else 0)
        X = torch.tensor(np.stack([self.F[id(e)] for e in pool])); Y = torch.tensor(np.stack([W.act[id(e)] for e in pool]))
        Xf = torch.tensor(np.stack([self.F[id(e)] for e in fbpool])); Yf = torch.tensor(np.stack([W.act[id(e)] for e in fbpool]))
        mu, sd = X.mean(0), X.std(0) + 1e-6; torch.manual_seed(0); net = Policy(X.shape[1], A); opt = torch.optim.Adam(net.parameters(), 1e-2, weight_decay=1e-4)
        for it in range(40 if SMOKE else 400):
            B = 64; sig = torch.rand(B, 12) < 28 / 36
            ii = torch.randint(0, len(pool), (B, 12)); jj = torch.randint(0, len(fbpool), (B, 12))
            lg = net((X[ii] - mu) / sd); pi = Fn.gumbel_softmax(lg, tau=0.5, hard=False)
            y = Y[ii]; ntr = NTR
            if A == len(ACTIONS) + 1:
                y = torch.cat([y, torch.zeros(B, 12, 1)], -1); ntr = torch.cat([NTR, torch.zeros(1)])
                lf = net((Xf[jj] - mu) / sd); pf = Fn.gumbel_softmax(lf, tau=0.5, hard=False); yf = torch.cat([Yf[jj], torch.zeros(B, 12, 1)], -1)
                Ms = torch.where(sig, (pi * y).sum(-1), (pf * yf).sum(-1)); Nt = torch.where(sig, (pi * ntr).sum(-1), (pf * ntr).sum(-1))
            else:
                pi = pi[..., :len(ACTIONS)]; Ms = torch.where(sig, (pi * y).sum(-1), torch.zeros(B, 12)); Nt = torch.where(sig, (pi * ntr).sum(-1), torch.zeros(B, 12))
            loss = -soft_scorecard(Ms, Nt, cfg['objective'] == 'full').mean(); opt.zero_grad(); loss.backward(); opt.step()
        net.eval(); self.pol[k] = (net, mu, sd, A); return self.pol[k]

    def choose(self, cfg, r, e, fallback=False):
        net, mu, sd, A = self.fit(cfg, r)
        with torch.no_grad():
            lg = net((torch.tensor(self.F[id(e)])[None] - mu) / sd)[0]
        if not fallback:
            lg = lg[:len(ACTIONS)]
        a = int(lg.argmax()); return 'skip' if a == len(ACTIONS) else ACTIONS[a]

    def make_fn(self):
        diag = {}

        def make(cfg, s, buys):
            rows = []; W = self.W
            for e in W.ev[buys]:
                if e.s != s:
                    continue
                r = year_refit(e.sd); a = 'A0_Z10' if r is None else self.choose(cfg, r, e)
                rows += e.trades(a); diag.setdefault(json.dumps(cfg, sort_keys=True), {}).setdefault(s + buys[:5], []).append(a)
            if cfg['menu'] == 'fallback':
                for e in self.fb[buys]:
                    if e.s != s:
                        continue
                    r = year_refit(e.sd)
                    if r is None:
                        continue
                    a = self.choose(cfg, r, e, fallback=True)
                    if a != 'skip':
                        rows += e.trades(a)
            return frame(rows), W.first[s]
        return make, diag


M3_FAMILY = [dict(menu=m, objective=o, train=t) for m in ('base', 'fallback') for o in ('full', 'gm_floor') for t in ('real+pseudo', 'pseudo')]


# =================================================================== M4 ANALOG-ATTENTION
class Analog(nn.Module):
    def __init__(self, nin, nact=len(ACTIONS), d=32):
        super().__init__(); self.q = nn.Linear(nin, d); self.k = nn.Linear(nin, d)
        self.v = nn.Sequential(nn.Linear(nin + nact, d), nn.GELU(), nn.Linear(d, d)); self.out = nn.Sequential(nn.Linear(2 * d, d), nn.GELU(), nn.Linear(d, nact))

    def forward(self, xq, xc, yc):
        q = self.q(xq)[:, None]; kk = self.k(xc); att = torch.softmax((q * kk).sum(-1) / np.sqrt(kk.shape[-1]), -1)
        v = (att[..., None] * self.v(torch.cat([xc, yc], -1))).sum(1); ent = -(att * torch.log(att + 1e-9)).sum(-1)
        return self.out(torch.cat([q[:, 0], v], -1)), ent


class M4:
    def __init__(self, W, m3):
        self.W = W; self.F = m3.F; D = W.D
        for e in W.rel:
            self.F[id(e)] = c0_feats(D, e)
        self.models = {}

    def pool(self, cfg, cutoff):
        D = self.W.D; base = self.W.ps + (self.W.rel if cfg['pool'] == 'plus_related' else [])
        return [e for e in base if DL.resolved_before(D, e, cutoff, 62)]

    def fit(self, cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k in self.models:
            return self.models[k]
        W = self.W; pool = self.pool(cfg, r); X = torch.tensor(np.stack([self.F[id(e)] for e in pool])); Y = torch.tensor(np.stack([W.act[id(e)] for e in pool]))
        day = np.array([e.i for e in pool]); order = np.argsort(day); X, Y, day = X[order], Y[order], day[order]
        mu, sd = X.mean(0), X.std(0) + 1e-6; Xn = (X - mu) / sd; Ys = Y / 10.0
        torch.manual_seed(0); net = Analog(X.shape[1]); opt = torch.optim.Adam(net.parameters(), 3e-3, weight_decay=1e-4); Kc = cfg['K']
        n = len(pool); ents = []          # every pool item is resolved before the refit, so any of them may serve as context
        for it in range(40 if SMOKE else 500):
            qi = torch.randint(0, n, (64,)); ci = torch.randint(0, n, (64, Kc)); ci = torch.where(ci == qi[:, None], (ci + 1) % n, ci)
            pred, ent = net(Xn[qi], Xn[ci], Ys[ci]); y = Ys[qi]; loss = ((pred - y) ** 2).mean()
            if cfg['lam'] > 0:
                loss = loss - cfg['lam'] * (torch.softmax(pred / 0.1, -1) * y).sum(-1).mean()
            opt.zero_grad(); loss.backward(); opt.step(); ents.append(ent.detach().numpy())
        net.eval(); thr = float(np.quantile(np.concatenate(ents[-100:]), 0.9))
        self.models[k] = (net, mu, sd, Xn, Ys, day, thr); return self.models[k]

    def choose(self, cfg, r, e):
        net, mu, sd, Xn, Ys, day, thr = self.fit(cfg, r); lim = len(day)
        rng = np.random.default_rng(e.i * 7 + PROD.index(e.s)); ci = torch.tensor(rng.integers(0, lim, cfg['K']))
        with torch.no_grad():
            pred, ent = net(((torch.tensor(self.F[id(e)]) - mu) / sd)[None], Xn[ci][None], Ys[ci][None])
        return 'A1_stake1' if float(ent[0]) > thr else ACTIONS[int(pred[0].argmax())]

    def make_fn(self):
        diag = {}

        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = year_refit(e.sd); a = 'A0_Z10' if r is None else self.choose(cfg, r, e)
                rows += e.trades(a); diag.setdefault(json.dumps(cfg, sort_keys=True), {}).setdefault(s + buys[:5], []).append(a)
            return frame(rows), self.W.first[s]
        return make, diag


M4_FAMILY = [dict(pool=p, K=k, lam=l) for p in ('producers', 'plus_related') for k in (64, 256) for l in (0.0, 1.0)]


# =================================================================== M5 NEURAL-GAIN SWITCHING FILTER
class NGSF(nn.Module):
    def __init__(self, ncov, hazard):
        super().__init__(); self.hazard = hazard
        self.a = nn.Parameter(torch.tensor([0.0, 0.9])); self.b = nn.Parameter(torch.tensor([0.0, -0.3]))
        self.ls = nn.Parameter(torch.tensor([0.0, 0.3])); self.k0 = nn.Parameter(torch.tensor([0.0, -1.0]))
        self.gain = nn.Sequential(nn.Linear(ncov + 1, 16), nn.Tanh(), nn.Linear(16, 2))
        self.h0 = nn.Parameter(torch.tensor([-4.0, -2.0]))
        if hazard == 'gru':
            self.cell = nn.GRUCell(ncov, 16); self.hz = nn.Linear(16, 2)

    def run(self, y, cov, pi0=None):
        """y [B, T], cov [B, T, C]. Returns slide probabilities [B, T] and per-regime drifts [B, T, 2]."""
        B, T = y.shape; pi = torch.full((B, 2), 0.5) if pi0 is None else pi0; mu = torch.zeros(B, 2); h = torch.zeros(B, 16)
        a = torch.tanh(self.a); sd = torch.exp(self.ls); P, M = [], []
        for t in range(T):
            if self.hazard == 'gru':
                h = self.cell(cov[:, t], h); hz = torch.sigmoid(self.hz(h) + self.h0)
            else:
                hz = torch.sigmoid(self.h0).expand(B, 2)
            stay0, stay1 = 1 - hz[:, 0], 1 - hz[:, 1]
            prior = torch.stack([pi[:, 0] * stay0 + pi[:, 1] * hz[:, 1], pi[:, 0] * hz[:, 0] + pi[:, 1] * stay1], 1)
            pm = a * mu + self.b; lik = torch.exp(-0.5 * ((y[:, t:t + 1] - pm) / sd) ** 2) / sd
            post = prior * lik + 1e-12; pi = post / post.sum(1, keepdim=True)
            g = torch.sigmoid(self.k0 + self.gain(torch.cat([cov[:, t], y[:, t:t + 1]], 1)))
            mu = pm + g * (y[:, t:t + 1] - pm); P.append(pi[:, 1]); M.append(mu)
        return torch.stack(P, 1), torch.stack(M, 1)


class M5:
    def __init__(self, W):
        self.W = W; D = W.D; jp = [D.J[s] for s in PROD]
        r30 = np.median(D.z30[:, jp], axis=1); cov30 = D.z30[:, [D.J[s] for s in ('XLE', 'USO', 'SPY', 'VIXY', 'HYG')]]
        self.series = {'30min': (r30.astype(np.float32), cov30.astype(np.float32), 1)}
        rd = np.median(D.dz[:, jp], axis=1); covd = D.dz[:, [D.J[s] for s in ('XLE', 'USO', 'SPY', 'VIXY', 'HYG')]]
        self.series['daily'] = (rd.astype(np.float32), covd.astype(np.float32), K)
        self.lab = {}
        n30 = len(self.series['30min'][0]); lab30 = np.full(n30, np.nan); labd = np.full(D.T, np.nan)
        for d in range(22, D.T - 7):
            v = D.slide_label('CNQ', d * K + K - 1); lab30[d * K + K - 1] = v; labd[d] = v
        self.lab = {'30min': lab30, 'daily': labd}
        self.models = {}; self.paths = {}

    def fit(self, cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k in self.models:
            return self.models[k]
        D = self.W.D; y, c, step = self.series[cfg['res']]; ci = int(np.searchsorted(np.array(D.cal, dtype='datetime64[ns]'), np.datetime64(r)))
        n = min((ci - 8) * K if step == 1 else ci - 8, len(y))
        H = [K, 3 * K] if step == 1 else [1, 3]; L = 260 if step == 1 else 60
        starts = np.arange(K * 22 if step == 1 else 22, n - L - max(H), L // 2)
        Y = torch.tensor(np.stack([y[s:s + L] for s in starts])); C = torch.tensor(np.stack([c[s:s + L] for s in starts]))
        cs = np.concatenate([[0], np.cumsum(y)]); fut = {h: torch.tensor(np.stack([cs[s + 1 + h:s + 1 + L + h] - cs[s + 1:s + 1 + L] for s in starts]), dtype=torch.float32) for h in H}
        lab = torch.tensor(np.nan_to_num(np.stack([self.lab[cfg['res']][s:s + L] for s in starts]), nan=-1), dtype=torch.float32)
        torch.manual_seed(0); net = NGSF(C.shape[-1], cfg['hazard']); opt = torch.optim.Adam(net.parameters(), 5e-3)
        for ep in range(3 if SMOKE else 25):
            perm = torch.randperm(len(starts))
            for b in range(0, len(starts), 32):
                j = perm[b:b + 32]; P, Mu = net.run(Y[j], C[j]); loss = 0
                for h in H:
                    sd = torch.exp(net.ls) * np.sqrt(h); m0 = Mu[..., 0] * h; m1 = Mu[..., 1] * h
                    l0 = torch.exp(-0.5 * ((fut[h][j] - m0) / sd[0]) ** 2) / sd[0]; l1 = torch.exp(-0.5 * ((fut[h][j] - m1) / sd[1]) ** 2) / sd[1]
                    loss = loss - torch.log((1 - P) * l0 + P * l1 + 1e-12)[:, 10:].mean()
                if cfg['sup'] == 'weak':
                    m = lab[j] >= 0
                    if m.any():
                        loss = loss + Fn.binary_cross_entropy(P[m].clamp(1e-5, 1 - 1e-5), lab[j][m])
                opt.zero_grad(); loss.backward(); opt.step()
        with torch.no_grad():
            P, _ = net.run(torch.tensor(y)[None], torch.tensor(c)[None])
        self.models[k] = P[0].numpy(); log('M5 fit', cfg, r.date()); return self.models[k]

    def score(self, cfg, r, pairs):
        P = self.fit(cfg, r); step = self.series[cfg['res']][2]
        return np.array([P[t] if step == 1 else P[t // K - (0 if t % K == K - 1 else 1)] for e, t in pairs])


M5_FAMILY = [dict(res=r, hazard=h, sup=s, points='c2c3', b=0.04) for r in ('30min', 'daily') for h in ('gru', 'constant') for s in ('likelihood', 'weak')]


# =================================================================== M6 TAIL-ATLAS
class Tail(nn.Module):
    def __init__(self, nin):
        super().__init__(); self.f = nn.Sequential(nn.Linear(nin, 32), nn.GELU(), nn.Linear(32, 3))

    def forward(self, x):
        o = self.f(x); return o[:, 0], Fn.softplus(o[:, 1]) + 0.05, torch.tanh(o[:, 2]) * 0.5     # u (q90), sigma, xi


class M6:
    def __init__(self, W, m1):
        self.W = W; self.m1 = m1; self.models = {}; self.crc = {}

    def rep(self, cfg, r, pairs):
        if cfg['rep'] == 'peh':
            return self.m1.embed(r, pairs)
        D = self.W.D; return np.stack([D.feats(e.s, t, e.t0, e.e1) for e, t in pairs])

    def fit(self, cfg, r):
        k = (cfg['loss'], cfg['rep'], r)
        if k in self.models:
            return self.models[k]
        D = self.W.D; pairs = [(e, t) for e in self.W.ps[::2] if DL.resolved_before(D, e, r, 10) for t in e.checkpoints('c2c3')]
        X = torch.tensor(self.rep(cfg, r, pairs), dtype=torch.float32); Lv = torch.tensor([D.further_fall(e.s, t, cfg['loss'] == 'peer_median') for e, t in pairs], dtype=torch.float32)
        ok = torch.isfinite(Lv); X, Lv = X[ok], Lv[ok]; mu, sd = X.mean(0), X.std(0) + 1e-6; Xn = (X - mu) / sd
        torch.manual_seed(0); net = Tail(X.shape[1]); opt = torch.optim.Adam(net.parameters(), 3e-3, weight_decay=1e-4)
        for it in range(60 if SMOKE else 800):
            j = torch.randint(0, len(Xn), (512,)); u, sg, xi = net(Xn[j]); y = Lv[j]
            pin = torch.maximum(0.9 * (y - u), -0.1 * (y - u)).mean(); ex = (y - u).clamp(min=0); m = y > u
            nll = (torch.log(sg) + (1 + 1 / xi.clamp(min=1e-3)) * torch.log1p(xi.clamp(min=1e-3) * ex / sg))[m].mean() if m.any() else 0
            loss = pin + 0.3 * nll; opt.zero_grad(); loss.backward(); opt.step()
        net.eval(); self.models[k] = (net, mu, sd); log('M6 fit', k); return self.models[k]

    def prob(self, cfg, r, pairs):
        net, mu, sd = self.fit(cfg, r); X = (torch.tensor(self.rep(cfg, r, pairs), dtype=torch.float32) - mu) / sd
        D = self.W.D; lstar = torch.tensor([max(2.0, 10.0 + min(0.0, float(D.P[t, D.J[e.s]] / e.e1 - 1) * 100)) for e, t in pairs])
        with torch.no_grad():
            u, sg, xi = net(X); xi = xi.clamp(min=1e-3)
            tail = 0.1 * (1 + xi * (lstar - u).clamp(min=0) / sg) ** (-1 / xi)
            return torch.where(lstar > u, tail, torch.full_like(u, 0.1)).numpy()

    def score(self, cfg, r, pairs):
        return self.prob(cfg, r, pairs)

    def calibrate(self, cfg, r, base_tau):
        """Conformal risk control on earlier real events: the least aggressive threshold whose adjusted breach risk <= alpha."""
        k = (json.dumps(cfg, sort_keys=True), r)
        if k in self.crc:
            return self.crc[k]
        W = self.W; ev = [e for e in W.ev['close+next1000'] if DL.resolved_before(W.D, e, r, 62)]; n = len(ev)
        if n < 12:
            self.crc[k] = base_tau; return base_tau
        P = np.array(self.prob(cfg, r, [(e, t) for e in ev for t in e.checkpoints('c2c3')])).reshape(n, -1).max(1)
        breach = np.array([W.act[id(e)][0] < -10 for e in ev]); best = None
        for th in sorted(set(P.tolist()) | {np.inf}, reverse=True):
            risk = (breach & (P < th)).mean()
            if n / (n + 1) * risk + 1 / (n + 1) <= cfg['alpha']:
                best = th; break
        self.crc[k] = base_tau if best is None else min(best, base_tau) if np.isfinite(best) else base_tau
        return self.crc[k]


M6_FAMILY = [dict(loss=l, rep=p, alpha=a) for l in ('asset', 'peer_median') for p in ('peh', 'hand') for a in (0.08, 0.15)]


# =================================================================== M7 SLIDE-PRIOR PFN
F7 = [23, 7, 22, 1, 27, 11]                                  # XLE 2-day z, peer median 2-day, breadth, since entry, last hour, XLE 5-day


class PFN(nn.Module):
    def __init__(self, d_in=len(F7), d=64):
        super().__init__(); self.ex = nn.Linear(d_in, d); self.ey = nn.Embedding(3, d)
        layer = nn.TransformerEncoderLayer(d, 4, 128, 0.0, batch_first=True); self.tr = nn.TransformerEncoder(layer, 2)
        self.out = nn.Linear(d, 1); self.rho = nn.Linear(d, 1)

    def forward(self, xc, yc, xq):
        nc = xc.shape[1]; nq = xq.shape[1]
        tok = torch.cat([self.ex(xc) + self.ey(yc), self.ex(xq) + self.ey(torch.full(xq.shape[:2], 2, dtype=torch.long))], 1)
        n = nc + nq; mask = torch.full((n, n), float('-inf')); mask[:, :nc] = 0
        h = self.tr(tok, mask=mask); return self.out(h[:, nc:]).squeeze(-1), self.rho(h[:, :nc].mean(1)).squeeze(-1)


def simulate(B, rho_prior, share, rng):
    """Simulated tasks: heavy-tailed correlated features; positives shifted by 3 rho along a random direction."""
    nc = int(rng.integers(40, 257)); nq = 32; d = len(F7); X = np.zeros((B, nc + nq, d), np.float32); Y = np.zeros((B, nc + nq), np.int64); R = np.zeros(B, np.float32)
    for b in range(B):
        rho = rng.uniform() if rho_prior == 'uniform' else rng.beta(1, 3); pi = rng.beta(2, 30) * (2 if share == 'x2' else 1)
        A = rng.normal(size=(d, d)) / np.sqrt(d); x = rng.standard_t(4, size=(nc + nq, d)) @ A
        y = (rng.uniform(size=nc + nq) < pi).astype(int); u = rng.normal(size=d); u /= np.linalg.norm(u)
        x = x + 3 * rho * np.outer(y, u); x = (x - x[:nc].mean(0)) / (x[:nc].std(0) + 1e-6)
        X[b], Y[b], R[b] = x, y, rho
    return torch.tensor(X[:, :nc]), torch.tensor(Y[:, :nc]), torch.tensor(X[:, nc:]), torch.tensor(Y[:, nc:]).float(), torch.tensor((R > 0.3).astype(np.float32))


class M7:
    def __init__(self, W):
        self.W = W; self.nets = {}; self.ctx = {}; self.rho_log = {}

    def net(self, cfg):
        k = (cfg['rho'], cfg['share'])
        if k in self.nets:
            return self.nets[k]
        rng = np.random.default_rng(7); torch.manual_seed(7); net = PFN(); opt = torch.optim.Adam(net.parameters(), 1e-3)
        for it in range(30 if SMOKE else 1500):
            xc, yc, xq, yq, rr = simulate(16, cfg['rho'], cfg['share'], rng); lg, lr = net(xc, yc, xq)
            loss = Fn.binary_cross_entropy_with_logits(lg, yq) + 0.3 * Fn.binary_cross_entropy_with_logits(lr, rr); opt.zero_grad(); loss.backward(); opt.step()
        net.eval(); self.nets[k] = net; log('M7 PFN trained', k); return net

    def context(self, cfg, r, kind):
        k = (cfg['context'], r, kind)
        if k in self.ctx:
            return self.ctx[k]
        W, D = self.W, self.W.D; pts = lambda e: e.checkpoints('c2c3')[0 if kind == 'c2' else 1]
        items = [(e, pts(e)) for e in W.ev['close+next1000'] if DL.resolved_before(D, e, r, 10)]
        items = items[-256:]                     # the PFN was trained on contexts of 40-256 items (only exceeded after 2023)
        if (cfg['context'] == 'plus_pseudo' or len(items) < 20) and len(items) < 256:
            ps = [(e, pts(e)) for e in W.ps if DL.resolved_before(D, e, r, 10)]; rng = np.random.default_rng(r.year * 10 + r.month)
            ps = [ps[i] for i in rng.choice(len(ps), min(len(ps), 256 - len(items)), replace=False)]; items = items + ps
        X = np.stack([D.feats(e.s, t, e.t0, e.e1)[F7] for e, t in items]); Y = np.array([D.slide_label(e.s, t) for e, t in items]); ok = np.isfinite(Y)
        X, Y = X[ok], Y[ok].astype(int); mu, sd = X.mean(0), X.std(0) + 1e-6
        self.ctx[k] = (torch.tensor((X - mu) / sd, dtype=torch.float32)[None], torch.tensor(Y)[None], mu, sd); return self.ctx[k]

    def score(self, cfg, r, pairs):
        D = self.W.D; net = self.net(cfg); out = []
        for e, t in pairs:
            kind = 'c2' if t == e.checkpoints('c2c3')[0] else 'c3'; xc, yc, mu, sd = self.context(cfg, r, kind)
            xq = torch.tensor((D.feats(e.s, t, e.t0, e.e1)[F7] - mu) / sd, dtype=torch.float32)[None, None]
            with torch.no_grad():
                lg, lr = net(xc, yc, xq)
            out.append(float(torch.sigmoid(lg[0, 0]))); self.rho_log[(json.dumps(cfg, sort_keys=True), str(r.date()), kind)] = round(float(torch.sigmoid(lr[0])), 3)
        return np.array(out)


M7_FAMILY = [dict(rho=r, share=s, context=c, points='c2c3', b=0.04) for r in ('uniform', 'sceptical') for s in ('empirical', 'x2') for c in ('events', 'plus_pseudo')]


# =================================================================== run
def months_report(W, make, family, name):
    first = W.first['CNQ']; end = W.bench.b.end['CNQ']; zt = frame(sum([e.trades('A0_Z10') for e in W.ev['close+next1000'] if e.s == 'CNQ'], []))
    z10 = monthly(zt, first, end).set_index('month').sum_gross_pct; out = {}
    for cfg in family:
        t, _ = make(cfg, 'CNQ', 'close+next1000'); mm = monthly(t, first, end).set_index('month').sum_gross_pct
        better = int(sum((mm.get(m, 0) >= 5 > z10.get(m, 0)) or (z10.get(m, 0) < -10 <= mm.get(m, 0)) for m in mm.index))
        worse = int(sum((z10.get(m, 0) >= 5 > mm.get(m, 0)) or (mm.get(m, 0) < -10 <= z10.get(m, 0)) for m in mm.index))
        out[json.dumps(cfg, sort_keys=True)] = dict(july_2021=round(float(mm.get('2021-07', np.nan)), 2), vs_Z10=dict(better=better, worse=worse),
                                                     reasons=t.reason.value_counts().to_dict())
    log(name, 'july/vsZ10', {k[:60]: (v['july_2021'], v['vs_Z10']) for k, v in out.items()})
    return out


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; W = World(bench); out = {}
    only = os.environ.get('S75_ONLY', 'CA,CB,CC,CD,CE,CF,CG').split(',')
    zt = frame(sum([e.trades('A0_Z10') for e in W.ev['close+next1000'] if e.s == 'CNQ'], []))
    from gate_f import p_year_passes
    out['Z10_reference'] = dict(n=len(zt), G=round(float(zt.ret.mean()), 3), p_all_four=p_year_passes(monthly(zt, W.first['CNQ'], bench.b.end['CNQ']))['p_all_four'])
    log('Z10 reference', out['Z10_reference'])
    m1 = M1(W) if ('CA' in only or 'CF' in only) else None

    def run(name, family, make, diag=None, extra=None):
        t0 = time.time(); res = bench.evaluate(name, family, make, len(family), kind='change')
        res.update(months=months_report(W, make, family, name), seconds=round(time.time() - t0))
        if diag:
            res['diagnostic'] = {('|'.join(k) if isinstance(k, tuple) else k): v for k, v in diag.items()}
        if extra:
            res.update(extra() if callable(extra) else extra)
        out[name] = res; TL.save(f'stage75_deep_designs_{name}.json', {name: res, 'Z10_reference': out['Z10_reference']})

    if 'CA' in only:
        mk, dg, _ = detection_make(W, 'CA', m1.score, M1_FAMILY, lambda c: c['points'], lambda c: c['b'])
        run('CA', M1_FAMILY, mk, dg)
    if 'CB' in only:
        m2 = M2(W); mk, dg, _ = detection_make(W, 'CB', m2.score, M2_FAMILY, lambda c: c['points'], lambda c: 0.04)
        run('CB', M2_FAMILY, mk, dg)
    m3 = M3(W) if ('CC' in only or 'CD' in only) else None
    if 'CC' in only:
        mk, dg = m3.make_fn(); run('CC', M3_FAMILY, mk, extra=lambda: dict(action_counts={k: {kk: pd.Series(v).value_counts().to_dict() for kk, v in d.items()} for k, d in dg.items()}))
    if 'CD' in only:
        m4 = M4(W, m3); mk, dg = m4.make_fn(); run('CD', M4_FAMILY, mk, extra=lambda: dict(action_counts={k: {kk: pd.Series(v).value_counts().to_dict() for kk, v in d.items()} for k, d in dg.items()}))
    if 'CE' in only:
        m5 = M5(W); mk, dg, _ = detection_make(W, 'CE', m5.score, M5_FAMILY, lambda c: c['points'], lambda c: c['b'])
        run('CE', M5_FAMILY, mk, dg)
    if 'CF' in only:
        m6 = M6(W, m1)
        mk, dg, taus = detection_make(W, 'CF', m6.score, M6_FAMILY, lambda c: 'c2c3', lambda c: 0.04, tau_adjust=m6.calibrate)
        run('CF', M6_FAMILY, mk, dg, extra=dict(note='threshold = min(4% false-alarm budget, conformal risk control at alpha)',
                                                thresholds={f'{k[0]}|{k[1].date()}': v[0] for k, v in taus.items()}))
    if 'CG' in only:
        m7 = M7(W); mk, dg, _ = detection_make(W, 'CG', m7.score, M7_FAMILY, lambda c: c['points'], lambda c: c['b'])
        run('CG', M7_FAMILY, mk, dg, extra=lambda: dict(p_rho_above_0_3={'|'.join(k): v for k, v in m7.rho_log.items()}))
    log('done')


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
