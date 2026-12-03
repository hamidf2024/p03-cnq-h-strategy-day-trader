"""
Stage 78 shared mathematical layer for the seven mathematical designs (docs/73), training years only (data cut at
2023-12-29). Built on the Stage 75 panel and trade walker (stage75_dl_lib). Runs on the owner's Mac (Apple M3 Pro):
  - CPU float64 (NumPy / Accelerate): calibration (Baum-Welch HMM, Hawkes likelihood, regressions), 26x26
    eigen-decompositions, combinatorial choices;
  - GPU float32 (PyTorch MPS): Monte-Carlo path simulation with Brownian-bridge barrier correction, Hamilton filter on
    simulated paths, least-squares Monte Carlo regressions, path signatures.
MPS has no float64; every GPU quantity used in a decision is also checked once against a CPU float64 run (accuracy
records in the results JSON).

Contents
  device(), Timer                     hardware choice and timing / memory records
  World78                             panel, real events (both buy patterns, six producers), pseudo-entries, good dips
  stake_rows / custom stakes          trades for any stop split, delayed second stake, checkpoint exit
  RegimeModel                         two-regime Gaussian HMM of a sector factor (30-minute returns, separate variance for
                                      the overnight slot), per-stock factor loading and residual pools, causal filter
  simulate_paths                      regime-switching simulator on the GPU, barrier exits with Brownian-bridge correction
  signature                           truncated path signature (Chen's identity) in torch
  rmt_clean, forman_contrast, o_information   network geometry of the cleaned correlation matrix
  CoExHawkes                          marked discrete-time Hawkes process of sector co-exceedances with an oil driver
  clopper_pearson_upper               exact binomial bound
"""
import json, os, resource, time
import numpy as np, pandas as pd
import torch
import stage75_dl_lib as DL
from stage75_dl_lib import K, PROD, SYMS

ENERGY = PROD + ['XLE', 'XOP']                                  # the energy block (M4, M6)
MACRO = ['SPY', 'TLT', 'HYG', 'GLD', 'UUP', 'FXC', 'VIXY']
YEAR_REFITS = [pd.Timestamp(x) for x in ('2021-01-01', '2022-01-01', '2023-01-01')]
log = lambda *a: print(time.strftime('%H:%M:%S'), *a, flush=True)


def device():
    return torch.device('mps') if torch.backends.mps.is_available() else torch.device('cpu')


def year_refit(day):
    ok = [r for r in YEAR_REFITS if r <= pd.Timestamp(day)]
    return ok[-1] if ok else None


class Timer:
    """Wall time, CPU time and peak memory of a block (resident set size; MPS driver memory when used)."""
    def __init__(self):
        self.rec = {}

    def run(self, name, f, *a, **kw):
        t0, c0 = time.time(), time.process_time(); out = f(*a, **kw)
        r = dict(wall_s=round(time.time() - t0, 2), cpu_s=round(time.process_time() - c0, 2),
                 peak_rss_mb=round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if os.uname().sysname == 'Darwin' else 1024), 1))
        if torch.backends.mps.is_available():
            r['mps_driver_mb'] = round(torch.mps.driver_allocated_memory() / 2 ** 20, 1)
        self.rec[name] = r; return out


# =================================================================== world: panel + events + pseudo-entries
class World78:
    def __init__(self, bench, pseudo=True, stride=1):
        self.bench = bench; self.D = D = DL.Data(bench, related=False)
        self.ev = {p: DL.real_events(D, bench, p) for p in ('close+next1000', 'next1000+next1300')}
        self.ps = DL.pseudo_entries(D, PROD, stride=stride) if pseudo else []
        self.act = {id(e): np.array([e.total(a) for a in DL.ACTIONS], np.float32) for e in self.ev['close+next1000'] + self.ev['next1000+next1300'] + self.ps}
        self.first = {s: bench.sig[s][1] for s in PROD}
        r = np.vstack([np.zeros((1, D.P.shape[1])), np.diff(np.log(D.P), axis=0)])        # slot 0 holds the overnight move
        self.r30 = r                                          # 30-minute log returns, shape (T*K, 26)
        log('world', D.T, 'sessions;', {p: len(v) for p, v in self.ev.items()}, 'pseudo', len(self.ps))

    def good_dips(self, cutoff, pattern='close+next1000'):
        g = [e for e in self.ev[pattern] if DL.resolved_before(self.D, e, cutoff, 62) and self.act[id(e)][0] >= 5]
        if len(g) < 30:
            g = g + [e for e in self.ps if DL.resolved_before(self.D, e, cutoff, 62) and self.act[id(e)][0] >= 5.9][-300:]
        return g

    def pool(self, cutoff, stocks=PROD):
        """Pseudo-entries whose 60-session outcome is known before the cutoff."""
        return [e for e in self.ps if e.s in stocks and DL.resolved_before(self.D, e, cutoff, 62)]

    def rank(self, s, day):
        """Frozen Stage 14 forecast's trailing rank (the signal score) for stock s on a day (0.5 if unknown)."""
        if not hasattr(self, '_rk'):
            b = self.bench.b; self._rk = {x: b.rank((x, 'REF'), b.ref[x]) for x in PROD}
        v = self._rk[s].get(day, np.nan); return 0.5 if not np.isfinite(v) else float(v)

    def pool_signal(self, cutoff):
        """Signal-like pseudo-entries known before the cutoff: forecast rank >= 0.5 and regime age >= 20 on that day
        (model Z's signal condition without the first-day-of-the-month rule): the contextual scenario pool."""
        k = ('sig', cutoff)
        if not hasattr(self, '_ps_cache'):
            self._ps_cache = {}
        if k not in self._ps_cache:
            al = self.bench.allow
            self._ps_cache[k] = [e for e in self.pool(cutoff) if self.rank(e.s, e.sd) >= 0.5 and bool(al[e.s].get(e.sd, False))]
        return self._ps_cache[k]


# =================================================================== custom stakes and trade rows
def stake(e, which, stop=10.0, T=3.0, g=None):
    """(entry bar, exit bar, entry price, exit price, reason) for stake 1 / 2 with any stop, or a stake at bar g."""
    g = {1: e.g1, 2: e.g2}[which] if g is None else g
    key = f'b{g}s{stop}T{T}'
    gg, x, p, r = e.w(key, g, T=T, stop=stop)
    return (gg, x, e.F.c[gg], p, r)


def stake_rows(e, st, exit_t=None):
    """Trade rows for a list of stakes, with an optional exit of open stakes at checkpoint exit_t (as Entry.trades)."""
    D, F = e.D, e.F; rows = []
    for g, x, en, p, r in st:
        if exit_t is not None:
            d_e, m_e = F.di[x], F.mins[x] + 5; d_c, m_c = exit_t // K, 600 + 30 * (exit_t % K)
            if (F.di[g], F.mins[g] + 5) > (d_c, m_c):
                continue
            if (d_e, m_e) > (d_c, m_c):
                p, r, x = D.px(e.s, exit_t), 'model_exit', None
        xd = D.cal[F.di[x]] if x is not None else D.cal[exit_t // K]
        rows.append(dict(stock=e.s, signal_day=e.sd, entry_date=D.cal[F.di[g]], entry_time=f'{(F.mins[g] + 5) // 60:02d}:{(F.mins[g] + 5) % 60:02d}',
                         exit_date=xd, entry_price=en, ret=(p / en - 1) * 100, reason=r))
    return rows


def total(st):
    return float(sum((p / en - 1) * 100 for g, x, en, p, r in st))


def feats0(e):
    """Hand features at the signal close (stage75 Data.feats at t0) plus the stock's forecast rank."""
    return e.D.feats(e.s, e.t0, e.t0, e.e1)


# =================================================================== M2 / M5: regime model of a sector factor
class RegimeModel:
    """Two-regime Gaussian HMM on a 30-minute sector factor f_t (mean log return of `members`), with a separate variance
    for slot 0 (overnight + first 30 minutes). Per stock s: r_s = a_k + b_s f + eps, eps bootstrapped from pre-refit
    residuals (slot 0 and other slots separately). Fitted by Baum-Welch in float64 on data before the refit."""
    def __init__(self, W, members, cutoff, iters=60):
        D = W.D; J = [D.J[m] for m in members]; self.members = members
        ci = int(np.searchsorted(np.array(D.cal, dtype='datetime64[ns]'), np.datetime64(cutoff)))
        f = W.r30[:, J].mean(1); self.f_all = f; n = ci * K; f = f[K:n]           # drop the first session (no previous close)
        self.slot0 = (np.arange(K, n) % K == 0)
        self._fit(f, iters); self.W = W; self.n = n
        # per-stock loading and residual pools
        self.stock = {}
        for s in PROD:
            y = W.r30[K:n, D.J[s]]; X = np.c_[np.ones_like(f), f]; b = np.linalg.lstsq(X, y, rcond=None)[0]; res = y - X @ b
            self.stock[s] = dict(a=float(b[0]), b=float(b[1]), res0=res[self.slot0].astype(np.float32), res1=res[~self.slot0].astype(np.float32))
        # regime-specific stock intercept: mean residual in each regime weighted by the smoothed probabilities
        for s in PROD:
            y = W.r30[K:n, D.J[s]]; e = y - self.stock[s]['b'] * f
            self.stock[s]['a_k'] = [float((self.gamma[:, k] * e).sum() / self.gamma[:, k].sum()) for k in range(2)]
        self.cutoff = cutoff

    def _dens(self, f, slot0):
        sd = np.where(slot0[:, None], self.sd0[None, :], self.sd1[None, :])
        return np.exp(-0.5 * ((f[:, None] - self.mu[None, :]) / sd) ** 2) / (sd * np.sqrt(2 * np.pi)) + 1e-300

    def _fit(self, f, iters):
        q = np.quantile(f, [0.1, 0.5]); self.mu = np.array([f.mean(), q[0] / 3]); s = f.std()
        self.sd1 = np.array([s * 0.8, s * 2.0]); self.sd0 = self.sd1 * 2.0; self.A = np.array([[0.995, 0.005], [0.03, 0.97]]); self.p0 = np.array([0.95, 0.05])
        n = len(f); s0 = self.slot0
        for it in range(iters):
            B = self._dens(f, s0); al = np.zeros((n, 2)); c = np.zeros(n); a = self.p0 * B[0]; c[0] = a.sum(); al[0] = a / c[0]
            for t in range(1, n):
                a = (al[t - 1] @ self.A) * B[t]; c[t] = a.sum(); al[t] = a / c[t]
            be = np.ones((n, 2))
            for t in range(n - 2, -1, -1):
                be[t] = (self.A @ (B[t + 1] * be[t + 1])) / c[t + 1]
            g = al * be; g /= g.sum(1, keepdims=True)
            xi = (al[:-1, :, None] * self.A[None] * (B[1:] * be[1:])[:, None, :]) / c[1:, None, None]
            self.A = xi.sum(0) / xi.sum(0).sum(1, keepdims=True); self.p0 = g[0]
            for k in range(2):
                w1 = g[~s0, k]; w0 = g[s0, k]
                self.mu[k] = (g[:, k] * f).sum() / g[:, k].sum()
                self.sd1[k] = np.sqrt((w1 * (f[~s0] - self.mu[k]) ** 2).sum() / w1.sum()) + 1e-6
                self.sd0[k] = np.sqrt((w0 * (f[s0] - self.mu[k]) ** 2).sum() / w0.sum()) + 1e-6
        if self.mu[1] > self.mu[0]:                      # regime 1 = slide (lower mean)
            self.mu, self.sd0, self.sd1 = self.mu[::-1].copy(), self.sd0[::-1].copy(), self.sd1[::-1].copy()
            self.A = self.A[::-1, ::-1].copy(); self.p0 = self.p0[::-1].copy(); g = g[:, ::-1]
        self.gamma = g; self.loglik = float(np.log(c).sum())

    def filtered(self):
        """Causal filtered P(slide) at every 30-minute slot of the whole panel, with this refit's parameters."""
        if hasattr(self, '_pi'):
            return self._pi
        f = self.f_all; s0 = (np.arange(len(f)) % K == 0); B = self._dens(f, s0); pi = np.zeros(len(f)); a = self.p0.copy()
        for t in range(len(f)):
            a = (a @ self.A) * B[t]; a /= a.sum(); pi[t] = a[1]
        self._pi = pi; return pi

    def params(self):
        return dict(mu=self.mu.round(6).tolist(), sd_slot0=self.sd0.round(6).tolist(), sd_other=self.sd1.round(6).tolist(),
                    A=self.A.round(5).tolist(), loglik=round(self.loglik, 1),
                    expected_slide_duration_slots=round(1 / max(1e-9, 1 - self.A[1, 1]), 1), stationary_slide=round(self.A[0, 1] / (self.A[0, 1] + self.A[1, 0]), 4))


def simulate_paths(rm, s, pi0, n_steps, start_slot, n_paths, dev, gen, nodrift=False, dtype=torch.float32, with_filter=False):
    """Simulate log-price paths of stock s under the regime model. pi0: (n_paths,) starting P(slide). Returns
    cumulative log returns (n_paths, n_steps), per-step sd (for the Brownian bridge) and, optionally, the Hamilton filter
    P(slide) on the simulated factor (n_paths, n_steps)."""
    st = rm.stock[s]; A = torch.tensor(rm.A, dtype=dtype, device=dev); mu = torch.tensor(rm.mu, dtype=dtype, device=dev)
    a_k = torch.tensor(st['a_k'], dtype=dtype, device=dev)
    if nodrift:                                           # no-skill benchmark: normal regime without drift
        mu = mu.clone(); mu[0] = 0.0; a_k = a_k.clone(); a_k[0] = 0.0
    sd0 = torch.tensor(rm.sd0, dtype=dtype, device=dev); sd1 = torch.tensor(rm.sd1, dtype=dtype, device=dev)
    r0 = torch.tensor(st['res0'], dtype=dtype, device=dev); r1 = torch.tensor(st['res1'], dtype=dtype, device=dev)
    pi0 = torch.as_tensor(pi0, dtype=dtype, device=dev)
    u = torch.rand((n_paths, n_steps + 1), generator=gen, device=dev, dtype=dtype)
    z = torch.randn((n_paths, n_steps), generator=gen, device=dev, dtype=dtype)
    i0 = torch.randint(0, len(r0), (n_paths, n_steps), generator=gen, device=dev); i1 = torch.randint(0, len(r1), (n_paths, n_steps), generator=gen, device=dev)
    reg = (u[:, 0] < pi0).long(); X = torch.empty((n_paths, n_steps), dtype=dtype, device=dev); SD = torch.empty_like(X)
    PI = torch.empty_like(X) if with_filter else None; a = torch.stack([1 - pi0, pi0], 1)
    b = st['b']; s_r0, s_r1 = float(r0.std()), float(r1.std())
    for k in range(n_steps):
        slot = (start_slot + 1 + k) % K; sdv = (sd0 if slot == 0 else sd1)
        stay = torch.where(reg == 1, A[1, 1], A[0, 0]); reg = torch.where(u[:, k + 1] < stay, reg, 1 - reg)
        f = mu[reg] + sdv[reg] * z[:, k]
        eps = r0[i0[:, k]] if slot == 0 else r1[i1[:, k]]
        X[:, k] = a_k[reg] + b * f + eps; SD[:, k] = torch.sqrt((b * sdv[reg]) ** 2 + (s_r0 if slot == 0 else s_r1) ** 2)
        if with_filter:
            dens = torch.exp(-0.5 * ((f[:, None] - mu[None]) / sdv[None]) ** 2) / sdv[None]
            a = (a @ A) * dens; a = a / a.sum(1, keepdim=True); PI[:, k] = a[:, 1]
    return X.cumsum(1), SD, PI


def barrier_exit(C, SD, up, dn, gen, dev, uniforms=None):
    """First exit of cumulative log return paths C (n, m) through log(1+up) or log(1-dn), with a Brownian-bridge
    correction for crossings between 30-minute closes. Returns (exit step or m, return in % at exit)."""
    n, m = C.shape; lu, ld = float(np.log(1 + up)), float(np.log(1 - dn)); dtype = C.dtype
    prev = torch.cat([torch.zeros((n, 1), dtype=dtype, device=dev), C[:, :-1]], 1); v = SD ** 2 + 1e-12
    pu = torch.where((prev < lu) & (C < lu), torch.exp(-2 * (lu - prev) * (lu - C) / v), torch.ones_like(C))
    pd_ = torch.where((prev > ld) & (C > ld), torch.exp(-2 * (prev - ld) * (C - ld) / v), torch.ones_like(C))
    if uniforms is None:
        uu = torch.rand((n, m), generator=gen, device=dev, dtype=dtype); ud = torch.rand((n, m), generator=gen, device=dev, dtype=dtype)
    else:                                                 # shared draws (accuracy checks across devices)
        uu, ud = uniforms
    hu = uu < pu; hd = ud < pd_
    big = torch.full((n,), m, device=dev, dtype=torch.long); idx = torch.arange(m, device=dev)
    fu = torch.where(hu.any(1), torch.where(hu, idx, m).min(1).values, big); fd = torch.where(hd.any(1), torch.where(hd, idx, m).min(1).values, big)
    ret = (torch.exp(C[:, -1]) - 1) * 100
    ret = torch.where((fu < m) & (fu < fd), torch.full_like(ret, up * 100), ret)
    ret = torch.where((fd < m) & (fd <= fu), torch.full_like(ret, -dn * 100), ret)
    return torch.minimum(fu, fd), ret


# =================================================================== M3: path signatures
def signature(X, depth):
    """Truncated signature of piecewise-linear paths X (B, L, d) by Chen's identity; returns (B, d + d^2 + ... + d^depth).
    Level k of the product S (x) exp(dX) is sum_{j=0..k} S_j (x) dX^{(x)(k-j)}/(k-j)!, with S_0 = 1."""
    B, L, d = X.shape; dX = X[:, 1:] - X[:, :-1]
    shp = lambda k: (B,) + (d,) * k
    levels = [torch.zeros(shp(k), dtype=X.dtype, device=X.device) for k in range(1, depth + 1)]
    for t in range(L - 1):
        z = dX[:, t]; ex = [z]
        for k in range(2, depth + 1):
            ex.append(ex[-1].unsqueeze(-1) * z.view((B,) + (1,) * (k - 1) + (d,)) / k)
        new = []
        for k in range(1, depth + 1):
            acc = levels[k - 1] + ex[k - 1]
            for j in range(1, k):
                acc = acc + levels[j - 1].reshape(shp(j) + (1,) * (k - j)) * ex[k - j - 1].reshape((B,) + (1,) * j + (d,) * (k - j))
            new.append(acc)
        levels = new
    return torch.cat([l.reshape(B, -1) for l in levels], 1)


# =================================================================== M4: network geometry
def rmt_clean(C, T_eff):
    """Laloux et al. eigenvalue clipping: eigenvalues below the Marchenko-Pastur edge replaced by their mean (trace kept)."""
    N = C.shape[0]; lam, V = np.linalg.eigh(C); edge = (1 + np.sqrt(N / T_eff)) ** 2
    lo = lam < edge
    if lo.any():
        lam = lam.copy(); lam[lo] = lam[lo].mean()
    Cc = (V * lam) @ V.T; d = np.sqrt(np.diag(Cc)); return Cc / np.outer(d, d), int((~lo).sum()), float(edge)


def forman_contrast(C, idx_e, idx_m, thr=0.3):
    """Weighted Forman-Ricci curvature (unit node weights) on the graph with edges |C_ij| >= thr:
    F(u,v) = 2 - sum_{k in N(u)\\v} sqrt(w_uv / w_uk) - sum_{k in N(v)\\u} sqrt(w_uv / w_vk).
    Returns mean curvature of energy-internal edges minus mean curvature of energy-macro edges (NaN if missing)."""
    W = np.abs(C).copy(); np.fill_diagonal(W, 0); W[W < thr] = 0; N = len(W)
    inv = np.where(W > 0, 1 / np.sqrt(np.where(W > 0, W, 1)), 0); S = inv.sum(1)
    F = np.full((N, N), np.nan)
    for u in range(N):
        for v in range(u + 1, N):
            if W[u, v] > 0:
                su = S[u] - inv[u, v]; sv = S[v] - inv[v, u]; F[u, v] = F[v, u] = 2 - np.sqrt(W[u, v]) * (su + sv)
    ee = [F[i, j] for a, i in enumerate(idx_e) for j in idx_e[a + 1:] if np.isfinite(F[i, j])]
    em = [F[i, j] for i in idx_e for j in idx_m if np.isfinite(F[i, j])]
    return (float(np.mean(ee)) if ee else np.nan) - (float(np.mean(em)) if em else 0.0), float(np.mean(ee)) if ee else np.nan


def o_information(R):
    """Gaussian O-information of a block with correlation matrix R: Omega = 1/2[(n-2) log det R - sum_i log det R_{-i}];
    Omega > 0 redundancy-dominated, < 0 synergy-dominated (Rosas et al. 2019)."""
    n = R.shape[0]; ld = np.linalg.slogdet(R)[1]
    return 0.5 * ((n - 2) * ld - sum(np.linalg.slogdet(np.delete(np.delete(R, i, 0), i, 1))[1] for i in range(n)))


def ew_corr(r, h):
    """Exponentially weighted correlation of rows r (T, N) with half-life h (most recent row last)."""
    T = len(r); w = 0.5 ** (np.arange(T)[::-1] / h); w /= w.sum(); m = (w[:, None] * r).sum(0); x = r - m
    S = (w[:, None] * x).T @ x; d = np.sqrt(np.diag(S)) + 1e-12; lam = 0.5 ** (1 / h)
    return S / np.outer(d, d), (1 + lam) / (1 - lam)


# =================================================================== M6: co-exceedance Hawkes
class CoExHawkes:
    """Discrete-time marked Hawkes process on the 30-minute grid. Event at slot t when at least k of the energy block's
    names have a 30-minute z-score <= -q; mark m_t = number of such names / k. Oil driver x_t = 1 if USO or BNO z <= -2.
    Intensity  lam_t = theta * b_t + alpha * sum_{s<t} m_s e^{-beta (t-s)} + gamma * sum_{s<t} x_s e^{-beta_o (t-s)},
    b_t = trailing 60-session event rate (time-varying baseline, Filimonov-Sornette caution). Bernoulli likelihood
    P(event) = 1 - exp(-lam_t); maximum likelihood in float64 (L-BFGS on softplus parameters), data before the cutoff."""
    L = 260                                                  # kernel truncation (20 sessions)

    def __init__(self, W, q, k):
        D = W.D; z = W.D.z30; Je = [D.J[s] for s in ENERGY]; Jo = [D.J['USO'], D.J['BNO']]
        cnt = (z[:, Je] <= -q).sum(1); self.ev = (cnt >= k).astype(np.float64); self.mark = np.where(self.ev > 0, cnt / k, 0.0)
        self.x = (z[:, Jo].min(1) <= -2).astype(np.float64)
        n = len(self.ev); win = 60 * K; cs = np.concatenate([[0], np.cumsum(self.ev)])
        self.b = np.array([(cs[t] - cs[max(0, t - win)]) / max(1, min(t, win)) for t in range(n)]) + 1e-4
        self.q, self.k = q, k

    def _kernels(self, beta, beta_o, m, x):
        j = torch.arange(1, self.L + 1, dtype=torch.float64)
        ker = torch.exp(-beta * j); ko = torch.exp(-beta_o * j)
        conv = lambda s, kk: torch.nn.functional.conv1d(torch.nn.functional.pad(s[None, None], (self.L, 0)), kk.flip(0)[None, None])[0, 0, :-1]
        return conv(m, ker), conv(x, ko)

    def fit(self, cutoff_slot):
        n = cutoff_slot; ev = torch.tensor(self.ev[:n]); m = torch.tensor(self.mark[:n]); x = torch.tensor(self.x[:n]); b = torch.tensor(self.b[:n])
        raw = torch.tensor([0.0, -3.0, -1.0, -3.0, -1.0], dtype=torch.float64, requires_grad=True); sp = torch.nn.functional.softplus
        opt = torch.optim.LBFGS([raw], max_iter=200, line_search_fn='strong_wolfe')

        def nll():
            opt.zero_grad(); th, al, be, ga, bo = sp(raw); g, h = self._kernels(be, bo, m, x)
            lam = th * b + al * g + ga * h; p = 1 - torch.exp(-lam)
            l = -(ev * torch.log(p + 1e-12) + (1 - ev) * (-lam)).sum(); l.backward(); return l
        opt.step(nll)
        th, al, be, ga, bo = [float(v) for v in sp(raw.detach())]
        self.par = dict(theta=th, alpha=al, beta=be, gamma=ga, beta_o=bo)
        g, h = self._kernels(torch.tensor(be), torch.tensor(bo), torch.tensor(self.mark), torch.tensor(self.x))
        self.lam = th * self.b + al * g.numpy() + ga * h.numpy(); self.base = th * self.b
        self.branching = al * float(np.mean(self.mark[self.ev > 0])) / (1 - np.exp(-be)) if self.ev[:n].sum() else 0.0
        return self

    def hazard_ratio(self, t, horizon=K):
        """Expected events in the next `horizon` slots (excitation decays, no offspring) over the baseline expectation."""
        p = self.par; j = np.arange(1, horizon + 1); exc = self.lam[t] - self.base[t]
        g_part = exc * np.exp(-p['beta'] * j).sum() if exc > 0 else 0.0
        return float((horizon * self.base[t] + g_part) / (horizon * self.base[t]))

    def decayed(self, t, c):
        return self.lam[t] <= c * self.base[t]


def clopper_pearson_upper(x, n, alpha):
    from scipy.stats import beta as B
    return 1.0 if x >= n else float(B.ppf(1 - alpha, x + 1, n - x))
