"""
Stage 78: seven mathematical designs from the mathematical-methods review (docs/73), training years only.

Perspective 1 (the month as a sequential decision under a loss budget)
  DA  M1 KELLY-LEDGER          monthly-reset test-supermartingale admission rule (conditional Busseti-Ryu-Boyd /
                               Ville) for fixed $1,000 stakes, with a floor-gap check, over a menu of stake counts / stops
  DB  M2 BUDGETED TWO-ENTRY    least-squares Monte-Carlo dynamic program (add stake 2 / hold / exit at the session-1 and
                               session-2 closes) under a two-regime sector-factor model, penalty on the -10% floor
Perspective 2 (geometry of the joint multi-asset path)
  DC  M3 SIGNATURE TYPICALITY  truncated path signature of 8 channels after entry; kNN nonconformity against earlier
                               winning entries (leave-one-out), threshold from a false-alarm budget; exit lever
  DD  M4 ENERGY-BLOCK GEOMETRY Forman-Ricci curvature contrast and Gaussian O-information of the RMT-cleaned energy block,
                               change from the pre-entry baseline, signs fixed in advance; exit lever
Hybrids
  DE  M5 FAIR-WIN-RATE         calibrated gradient-boosting win probability minus a no-skill regime-switching first-
                               passage probability (GPU Monte Carlo, Brownian-bridge barriers) decides 0 / 1 / 2 stakes
  DF  M6 CO-EXCEEDANCE HAWKES  marked Hawkes process of sector co-exceedances with an oil driver and a time-varying
                               baseline; slide-hazard veto / exit, or the hazard-decay delay of stake 2
  DG  M7 ROBUST SATISFICING    per signal, the menu action of least fragility (Long-Sim-Zhou) for a goal utility with a
                               shortfall-size penalty, fortified mean, Clopper-Pearson + Holm certificate on months < -10%

Shared rules: model Z's signals (frozen Stage 14 forecast rank >= 0.5, regime age >= 20, first day of the month); stakes
$1,000 with +3% target and 10% stops unless the design changes them; 60-session limit. Walk-forward: detection designs
refit every half year (2021-01, 2021-07, ...), decision designs every January, each on data and outcomes known before
the refit. Hardware: Apple M3 Pro; GPU (MPS, float32) for path simulation, filtering on simulated paths, LSM regressions
and signatures; CPU (float64) for calibration and eigen-decompositions. Run on the Mac GPU worker:
  S13_CUTOFF=2023-12-29 S13_OUT=data/raw/_work78  python src/stage78_math_designs.py select   (S78_ONLY=DA,DB,... to split)
"""
import json, os, sys, time
import numpy as np, pandas as pd, torch
import stage20_lib as TL
from stage24_accounting import monthly
from stage72_report_designs import frame
import stage75_dl_lib as DL, stage75_deep_designs as S75
import stage78_math_lib as ML
from stage75_dl_lib import K, PROD, ACTIONS
from stage78_math_lib import log, year_refit

torch.set_num_threads(int(os.environ.get('S78_THREADS', '4')))
LOOP_TRIALS = 568 + 20                     # loop through Stage 75 (512 + 56) + 20 Stage 78 smoke settings; Stages 76-77 added none
DEV = ML.device(); TIMER = ML.Timer()
SEED = 78
SMOKE = bool(os.environ.get('S78_SMOKE'))


def gen(dev, seed):
    g = torch.Generator(device=dev); g.manual_seed(seed); return g


# =================================================================== DA  M1 KELLY-LEDGER
MENUS = {'wide': [(10.0,), (10.0, 10.0), (5.0, 5.0), (6.0, 4.0)], 'tight': [(8.0,), (8.0, 8.0), (4.0, 4.0), (5.0, 3.0)]}
# beta 1/4 of the smoke run was replaced by 1/2 after the smoke run (training years) admitted no stake at beta <= 1/3 in
# 2022-2023 (the conditional BRB bound is conservative for one large bet); recorded in docs/74 and counted in the ledger
DA_FAMILY = [dict(beta=b, cond=c, menu=m) for b in ('1/2', '1/3') for c in ('signal_pool', 'knn') for m in ('wide', 'tight')]


class KellyLedger:
    """For a configuration c (tuple of stops for stake 1, stake 2), the month's wealth relative to the floor base is
    W = 1 + (sum of trade returns)/100 with floor alpha = 0.9. Admission requires
      (i)  floor gap: W - sum(stops)/100 >= alpha - 1e-9 (no admitted stake can take the month below -10% even if every
           open stake is stopped; this also keeps each bet within the ledger's current wealth, Wang et al. 2026);
      (ii) conditional BRB / Ville: E[(1 + R_c / W)^(-lambda)] <= 1, lambda = log(beta) / log(alpha), the expectation
           over the estimated outcome distribution of c: pre-refit signal-like pseudo-entries of the six producers
           (forecast rank >= 0.5, regime age >= 20), all of them ('signal_pool') or the 400 nearest in hand-feature space
           at the signal close ('knn'). Then (W_t)^(-lambda) is a supermartingale within the
           month and Ville's inequality gives P(month ever touches the floor) <= beta.
    Among admissible configurations the one with the largest estimated mean total is used; none admissible = no trade."""
    def __init__(self, W):
        self.W = W; self.pools = {}; self.diag = {}

    def outcomes(self, e, menu):
        return np.array([ML.total([ML.stake(e, i + 1, stop=s) for i, s in enumerate(c)]) for c in MENUS[menu]], np.float64)

    def pool(self, r, menu):
        k = (r, menu)
        if k not in self.pools:
            P = self.W.pool_signal(r); X = np.array([ML.feats0(e) for e in P]); Y = np.array([self.outcomes(e, menu) for e in P])
            mu, sd = X.mean(0), X.std(0) + 1e-6; self.pools[k] = ((X - mu) / sd, Y, mu, sd)
        return self.pools[k]

    def choose(self, cfg, e, r):
        Xs, Y, mu, sd = self.pool(r, cfg['menu']); lam = np.log(eval(cfg['beta'])) / np.log(0.9)
        if cfg['cond'] == 'knn':
            q = (ML.feats0(e) - mu) / sd; idx = np.argsort(((Xs - q) ** 2).sum(1))[:400]; Yc = Y[idx]
        else:
            Yc = Y
        best, info = None, []
        for j, c in enumerate(MENUS[cfg['menu']]):
            gap = 1 - sum(c) / 100 >= 0.9 - 1e-9; brb = float(np.mean((1 + Yc[:, j] / 100) ** (-lam))); m = float(Yc[:, j].mean())
            info.append(dict(config=list(c), floor_gap=bool(gap), brb=round(brb, 3), mean=round(m, 2)))
            if gap and brb <= 1 and (best is None or m > best[1]):
                best = (c, m)
        return (best[0] if best else None), info

    def make_fn(self):
        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = year_refit(e.sd)
                if r is None:
                    rows += e.trades('A0_Z10'); continue
                c, info = self.choose(cfg, e, r)
                if s == 'CNQ' and buys == 'close+next1000':
                    self.diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(chosen=None if c is None else list(c), menu=info)
                if c is not None:
                    rows += ML.stake_rows(e, [ML.stake(e, i + 1, stop=st) for i, st in enumerate(c)])
            return frame(rows), self.W.first[s]
        return make


# =================================================================== DB  M2 BUDGETED TWO-ENTRY STOPPING (LSM)
DB_FAMILY = [dict(kappa=k, factor=f, stake2=s2) for k in (1.0, 4.0) for f in ('sector', 'sector_oil') for s2 in ('dp', 'always')]
FACTORS = {'sector': ML.ENERGY, 'sector_oil': ML.ENERGY + ['USO', 'BNO']}
N_PATHS = int(os.environ.get('S78_PATHS', '5000' if os.environ.get('S78_SMOKE') else '60000'))


def basis(x1, x2, pi, o1, o2):
    one = torch.ones_like(x1)
    return torch.stack([one, x1, x2, pi, x1 * x1, x2 * x2, pi * pi, x1 * pi, x2 * pi, x1 * x2, o1, o2, o1 * x1, o2 * x2], 1)


class BudgetDP:
    """Least-squares Monte Carlo (Longstaff-Schwartz) on the GPU. Stake 1 bought at the signal close; decision at the
    next 10:00 (add stake 2 or not), at the session-1 close and the session-2 close (exit all open stakes or hold);
    afterwards the stakes run to +3% / -10% / 60 sessions. Per path utility U = month total - kappa * (-10 - total)^+.
    Regressions of the continuation utility on (x1, x2, P(slide), open flags) are fitted on simulated paths whose start
    P(slide) is drawn from the filtered values seen before the refit; decisions on real entries use the real state."""
    def __init__(self, W):
        self.W = W; self.rm = {}; self.pol = {}; self.diag = {}; self.acc = {}

    def regime(self, factor, r):
        k = (factor, r)
        if k not in self.rm:
            self.rm[k] = TIMER.run(f'DB_hmm_{factor}_{r.date()}', ML.RegimeModel, self.W, FACTORS[factor], r)
        return self.rm[k]

    def policy(self, cfg, s, r):
        k = (cfg['kappa'], cfg['factor'], s, r)
        if k in self.pol:
            return self.pol[k]
        rm = self.regime(cfg['factor'], r); pi_hist = rm.filtered()[K:rm.n][K - 1::K]
        g = gen(DEV, SEED + hash((s, str(r.date()), cfg['factor'])) % 10000)
        n = N_PATHS; pi0 = torch.tensor(np.random.default_rng(SEED).choice(pi_hist, n), dtype=torch.float32)
        steps = 60 * K
        C, SD, PI = ML.simulate_paths(rm, s, pi0, steps, K - 1, n, DEV, g, with_filter=True)
        # stake 1 from step 0 (signal close); stake 2 bought at step 1 (10:00 next session)
        f1, r1 = ML.barrier_exit(C, SD, 0.03, 0.10, g, DEV)
        C2 = C[:, 1:] - C[:, :1]; f2, r2 = ML.barrier_exit(C2, SD[:, 1:], 0.03, 0.10, g, DEV); f2 = f2 + 1
        t_c2, t_c3 = K, 2 * K                                 # steps of the session-1 and session-2 closes
        pct = lambda t: (torch.exp(C[:, t - 1]) - 1) * 100
        x1_c2, x1_c3 = pct(t_c2), pct(t_c3); x2_c2 = (torch.exp(C[:, t_c2 - 1] - C[:, 0]) - 1) * 100; x2_c3 = (torch.exp(C[:, t_c3 - 1] - C[:, 0]) - 1) * 100
        kap = cfg['kappa']; U = lambda tot: tot - kap * torch.clamp(-10 - tot, min=0)
        out = {}
        for with2 in (True, False):
            o1c3 = (f1 >= t_c3).float(); o2c3 = ((f2 >= t_c3).float() if with2 else torch.zeros_like(o1c3))
            hold_tot = r1 + (r2 if with2 else 0)
            # value at c3: exit open stakes at c3 prices or hold
            ex3 = torch.where(o1c3 > 0, x1_c3, r1) + (torch.where(o2c3 > 0, x2_c3, r2) if with2 else 0)
            B3 = basis(x1_c3, x2_c3 if with2 else torch.zeros_like(x1_c3), PI[:, t_c3 - 1], o1c3, o2c3)
            beta3 = torch.linalg.lstsq(B3.cpu(), U(hold_tot).cpu()[:, None]).solution.to(DEV)
            cont3 = (B3 @ beta3)[:, 0]; anyopen3 = (o1c3 + o2c3) > 0
            v3 = torch.where(anyopen3 & (U(ex3) > cont3), U(ex3), U(hold_tot))
            o1c2 = (f1 >= t_c2).float(); o2c2 = ((f2 >= t_c2).float() if with2 else torch.zeros_like(o1c2))
            ex2 = torch.where(o1c2 > 0, x1_c2, r1) + (torch.where(o2c2 > 0, x2_c2, r2) if with2 else 0)
            B2 = basis(x1_c2, x2_c2 if with2 else torch.zeros_like(x1_c2), PI[:, t_c2 - 1], o1c2, o2c2)
            beta2 = torch.linalg.lstsq(B2.cpu(), v3.cpu()[:, None]).solution.to(DEV)
            cont2 = (B2 @ beta2)[:, 0]; anyopen2 = (o1c2 + o2c2) > 0
            v2 = torch.where(anyopen2 & (U(ex2) > cont2), U(ex2), v3)
            # value at the stake-2 decision (step 1): regression of v2 on the state there
            x1_d = (torch.exp(C[:, 0]) - 1) * 100; o1d = (f1 >= 1).float()
            Bd = basis(x1_d, torch.zeros_like(x1_d), PI[:, 0], o1d, torch.zeros_like(o1d))
            betad = torch.linalg.lstsq(Bd.cpu(), v2.cpu()[:, None]).solution.to(DEV)
            out[with2] = dict(beta3=beta3.cpu(), beta2=beta2.cpu(), betad=betad.cpu(), mean_v=float(v2.mean()))
        self.pol[k] = out; return out

    def make_fn(self):
        D = self.W.D

        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = DL.refit_for(e.sd)
                if r is None or buys != 'close+next1000':
                    # the LSM is fitted for the close + next-10:00 pattern; the other pattern keeps Z10 unchanged
                    rows += e.trades('A0_Z10'); continue
                pol = self.policy(cfg, s, r); pi = self.regime(cfg['factor'], r).filtered()
                px = lambda t: D.px(s, t); x1 = lambda t: (px(t) / e.e1 - 1) * 100
                st1 = ML.stake(e, 1); g1, xb1, _, p1, rs1 = st1
                td = e.t2dec; open1_d = e.open_at(td)
                bd = lambda w: float((basis(*[torch.tensor([v], dtype=torch.float32) for v in (x1(td), 0.0, pi[td], float(open1_d), 0.0)]) @ pol[w]['betad'])[0, 0])
                add2 = True if cfg['stake2'] == 'always' else (bd(True) > bd(False))
                st = [st1] + ([ML.stake(e, 2)] if add2 else []); exit_t = None
                F_ = e.F
                for tc, bk in ((e.checkpoints('c2c3')[0], 'beta2'), (e.checkpoints('c2c3')[1], 'beta3')):
                    op = [(F_.di[x], F_.mins[x] + 5) > (tc // K, 600 + 30 * (tc % K)) for g, x, en, p, rr in st]
                    if not any(op):
                        break
                    xs = [(D.px(s, tc) / en - 1) * 100 for g, x, en, p, rr in st]
                    realized = [(p / en - 1) * 100 for g, x, en, p, rr in st]
                    ex_tot = sum(xv if o else rv for xv, rv, o in zip(xs, realized, op))
                    b = basis(*[torch.tensor([v], dtype=torch.float32) for v in (xs[0], xs[1] if add2 else 0.0, pi[tc], float(op[0]), float(op[1]) if add2 else 0.0)])
                    cont = float((b @ pol[add2][bk])[0, 0]); uex = ex_tot - cfg['kappa'] * max(0.0, -10 - ex_tot)
                    if uex > cont:
                        exit_t = tc; break
                if s == 'CNQ':
                    self.diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(add2=bool(add2), exit=None if exit_t is None else str(D.cal[exit_t // K].date()) + f' s{exit_t % K}',
                                                                                       p_slide_signal=round(float(pi[e.t0]), 3))
                rows += ML.stake_rows(e, st, exit_t)
            return frame(rows), self.W.first[s]
        return make

    def accuracy_check(self):
        """Same random numbers on CPU float64 and MPS float32 for one simulation: compare barrier outcomes."""
        rm = next(iter(self.rm.values())); n = 20000; pi0 = torch.full((n,), 0.1)
        res = {}
        for dv, dt in ((torch.device('cpu'), torch.float64), (DEV, torch.float32)):
            g = gen(torch.device('cpu'), 7)
            C, SD, _ = ML.simulate_paths(rm, 'CNQ', pi0, 60 * K, K - 1, n, torch.device('cpu'), g, dtype=torch.float64)
            Cd, SDd = C.to(dv, dt), SD.to(dv, dt); g2 = gen(dv, 9)
            _, rr = ML.barrier_exit(Cd, SDd, 0.03, 0.10, g2, dv); res[str(dv)] = rr.cpu().double()
        a, b = res['cpu'], res[str(DEV)]
        return dict(paths=n, mean_ret_cpu64=round(float(a.mean()), 5), mean_ret_gpu32=round(float(b.mean()), 5),
                    share_identical=round(float((a - b).abs().lt(1e-3).double().mean()), 5), note='bridge draws use separate generators per device; identical share reflects same paths')


# =================================================================== DC  M3 SIGNATURE TYPICALITY
CHANNELS = [['CNQ'], ['SU', 'CVE', 'IMO'], ['XOM', 'CVX'], ['USO', 'BNO'], ['XLE', 'XOP', 'OIH'], ['SPY'], ['FXC'], ['HYG']]
DC_FAMILY = [dict(depth=d, points=p, b=b) for d in (2, 3) for p in ('c2', 'c2c3') for b in (0.04, 0.10)]


class SigTypicality:
    """Path from the signal close to the checkpoint on the 30-minute grid: 8 channels (the stock itself, Canadian peers,
    US majors, oil, sector funds, SPY, CAD, HYG) as cumulative log returns scaled by each channel's pre-entry 20-session
    30-minute sd, plus time. Truncated signature (depth 2 or 3), each level scaled to unit variance on the library.
    Score = mean distance to the 5 nearest library paths (earlier winning entries; leave-one-out for library members)."""
    def __init__(self, W):
        self.W = W; self.lib = {}; self.cache = {}

    def path(self, e, t):
        D = self.W.D; r = self.W.r30; s = e.s
        chans = [[s]] + [c for c in CHANNELS[1:]] if s == 'CNQ' else [[s]] + [[p for p in c if p != s] or c for c in CHANNELS[1:]]
        cols = []
        for c in chans:
            J = [D.J[x] for x in c]; seg = r[e.t0 + 1:t + 1, J].mean(1); sd = r[max(0, e.t0 - 20 * K):e.t0 + 1, J].mean(1).std() + 1e-6
            cols.append(np.concatenate([[0.0], np.cumsum(seg)]) / sd)
        L = len(cols[0]); cols.append(np.linspace(0, (t - e.t0) / K, L))
        return np.stack(cols, 1)

    def sigs(self, pairs, depth):
        need = [(e, t) for e, t in pairs if (id(e), t, depth) not in self.cache]
        by_len = {}
        for e, t in need:
            by_len.setdefault(t - e.t0, []).append((e, t))
        for L_, grp in by_len.items():
            X = torch.tensor(np.stack([self.path(e, t) for e, t in grp]), dtype=torch.float32, device=DEV)
            S = ML.signature(X, depth).cpu().numpy()
            for (e, t), v in zip(grp, S):
                self.cache[(id(e), t, depth)] = v
        return np.stack([self.cache[(id(e), t, depth)] for e, t in pairs])

    def library(self, cfg, r):
        k = (cfg['depth'], cfg['points'], r)
        if k not in self.lib:
            g = self.W.good_dips(r); out = {}
            for kind in ('c2', 'c3'):
                pts = [(e, e.checkpoints('c2c3')[0 if kind == 'c2' else 1]) for e in g]; S = self.sigs(pts, cfg['depth'])
                d = 9; sizes = [d ** j for j in range(1, cfg['depth'] + 1)]; mu = S.mean(0); sc = np.ones(S.shape[1]); a = 0
                for n_ in sizes:
                    v = S[:, a:a + n_].var(0).sum() + 1e-9; sc[a:a + n_] = np.sqrt(v); a += n_
                out[kind] = ((S - mu) / sc, mu, sc, [id(e) for e in g])
            self.lib[k] = out
        return self.lib[k]

    def score(self, cfg, r, pairs):
        lib = self.library(cfg, r); out = []
        S = self.sigs(pairs, cfg['depth'])
        for (e, t), v in zip(pairs, S):
            kind = 'c2' if t == e.checkpoints('c2c3')[0] else 'c3'; Ls, mu, sc, ids = lib[kind]
            q = (v - mu) / sc; d = np.sqrt(((Ls - q) ** 2).sum(1))
            if id(e) in ids:
                d = np.delete(d, ids.index(id(e)))
            out.append(float(np.sort(d)[:5].mean()))
        return np.array(out)


# =================================================================== DD  M4 ENERGY-BLOCK GEOMETRY
DD_FAMILY = [dict(h=h, score=sc, b=0.04) for h in (13, 26) for sc in ('curvature', 'oinfo', 'both')] + [dict(h=h, score='both', b=0.10) for h in (13, 26)]


class BlockGeometry:
    """At a checkpoint t: exponentially weighted correlation of the 26 series' 30-minute returns (half-life h slots,
    last 10 sessions), RMT-cleaned; baseline = equal-weight correlation of the 20 sessions before the signal close,
    RMT-cleaned. Features: Forman curvature contrast (energy-internal minus energy-macro edges) and Gaussian
    O-information of the 8-name energy block. Hypothesis (signs fixed before any score): a sector slide shows the energy
    block tightening and decoupling (contrast up) and becoming more redundant (O-information up). Score = z-scored
    changes from baseline, z from pre-refit pseudo-entry checkpoints; 'both' = sum of the two z-scores."""
    def __init__(self, W):
        self.W = W; D = W.D; self.ie = [D.J[s] for s in ML.ENERGY]; self.im = [D.J[s] for s in ML.MACRO]; self.cache = {}; self.norm = {}; self.rmt = []

    def raw(self, e, t, h):
        k = (id(e), t, h)
        if k not in self.cache:
            r = self.W.r30; cur, Te = ML.ew_corr(r[max(0, t - 10 * K + 1):t + 1], h); cur, nk, edge = ML.rmt_clean(cur, Te)
            base = np.corrcoef(r[max(0, e.t0 - 20 * K + 1):e.t0 + 1].T); base, nb, _ = ML.rmt_clean(base, 20 * K)
            fc, _ = ML.forman_contrast(cur, self.ie, self.im); fb, _ = ML.forman_contrast(base, self.ie, self.im)
            oc = ML.o_information(cur[np.ix_(self.ie, self.ie)]); ob = ML.o_information(base[np.ix_(self.ie, self.ie)])
            if len(self.rmt) < 400:
                self.rmt.append((nk, nb, edge))
            self.cache[k] = (np.nan_to_num(fc - fb), oc - ob)
        return self.cache[k]

    def zpar(self, cfg, r):
        k = (cfg['h'], r)
        if k not in self.norm:
            P = self.W.pool(r); idx = np.linspace(0, len(P) - 1, min(500, len(P))).astype(int)
            V = np.array([self.raw(P[i], P[i].checkpoints('c2c3')[0], cfg['h']) for i in idx]); self.norm[k] = (V.mean(0), V.std(0) + 1e-9)
        return self.norm[k]

    def score(self, cfg, r, pairs):
        mu, sd = self.zpar(cfg, r); out = []
        for e, t in pairs:
            z = (np.array(self.raw(e, t, cfg['h'])) - mu) / sd
            out.append(float(z[0] if cfg['score'] == 'curvature' else z[1] if cfg['score'] == 'oinfo' else z.sum()))
        return np.array(out)


# =================================================================== DE  M5 FAIR-WIN-RATE CERTIFICATE
DE_FAMILY = [dict(m=m, drift=d, low=lo) for m in (0.0, 0.05) for d in ('nodrift', 'fitted') for lo in ('skip', 'one')]


class FairWinRate:
    """P_fair: probability that stake 1 (bought at the signal close, +3% / -10% / 60 sessions) ends with a gain under
    the two-regime sector-factor model (factor = energy block), started from the filtered P(slide) at the signal close;
    'nodrift' removes the normal regime's drift (a no-skill benchmark), 'fitted' keeps it. GPU Monte Carlo, 20,000 paths,
    Brownian-bridge barrier correction. P_ML: gradient boosting on the 32 hand features + forecast rank at the signal close
    (pre-refit pseudo-entries of the six producers, label = stake 1 under Z10 ends with a gain), isotonic calibration on
    the latest 20% of the pool. Certificate c = P_ML - P_fair: c >= m + 0.05 two stakes; m <= c < m + 0.05 one stake;
    c < m: no trade ('skip') or one stake ('one')."""
    def __init__(self, W):
        self.W = W; self.rm = {}; self.ml = {}; self.pf = {}; self.diag = {}; self.calib = {}

    def regime(self, r):
        if r not in self.rm:
            self.rm[r] = TIMER.run(f'DE_hmm_{r.date()}', ML.RegimeModel, self.W, ML.ENERGY, r)
        return self.rm[r]

    def rank(self, s, day):
        return self.W.rank(s, day)

    def x(self, e):
        return np.r_[ML.feats0(e), self.rank(e.s, e.sd)]

    def model(self, r):
        if r not in self.ml:
            from sklearn.ensemble import HistGradientBoostingClassifier
            from sklearn.isotonic import IsotonicRegression
            P = sorted(self.W.pool(r), key=lambda e: e.i); X = np.array([self.x(e) for e in P])
            y = np.array([ML.stake(e, 1)[3] > ML.stake(e, 1)[2] for e in P]).astype(int); n = int(0.8 * len(P))
            clf = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=200, l2_regularization=1.0, random_state=SEED).fit(X[:n], y[:n])
            iso = IsotonicRegression(out_of_bounds='clip', y_min=0.01, y_max=0.99).fit(clf.predict_proba(X[n:])[:, 1], y[n:])
            pc = iso.predict(clf.predict_proba(X[n:])[:, 1]); self.calib[str(r.date())] = dict(n_train=n, n_cal=len(P) - n, base_rate=round(float(y.mean()), 3),
                                                                                                brier_cal=round(float(((pc - y[n:]) ** 2).mean()), 4))
            self.ml[r] = (clf, iso)
        return self.ml[r]

    def p_ml(self, e, r):
        clf, iso = self.model(r); return float(iso.predict(clf.predict_proba(self.x(e)[None])[:, 1])[0])

    def p_fair(self, e, r, drift):
        k = (id(e), drift)
        if k not in self.pf:
            rm = self.regime(r); pi = float(rm.filtered()[e.t0]); n = 20000; g = gen(DEV, SEED + e.i)
            C, SD, _ = ML.simulate_paths(rm, e.s, torch.full((n,), pi), 60 * K, K - 1, n, DEV, g, nodrift=(drift == 'nodrift'))
            _, ret = ML.barrier_exit(C, SD, 0.03, 0.10, g, DEV); self.pf[k] = (float((ret > 0).float().mean()), pi)
        return self.pf[k]

    def make_fn(self):
        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = year_refit(e.sd)
                if r is None:
                    rows += e.trades('A0_Z10'); continue
                pm = self.p_ml(e, r); pf, pi = self.p_fair(e, r, cfg['drift']); c = pm - pf
                n_st = 2 if c >= cfg['m'] + 0.05 else 1 if c >= cfg['m'] else (0 if cfg['low'] == 'skip' else 1)
                if s == 'CNQ' and buys == 'close+next1000':
                    self.diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(p_ml=round(pm, 3), p_fair=round(pf, 3), p_slide=round(pi, 3), stakes=n_st)
                if n_st:
                    rows += e.trades('A0_Z10' if n_st == 2 else 'A1_stake1')
            return frame(rows), self.W.first[s]
        return make


# =================================================================== DF  M6 CO-EXCEEDANCE HAWKES
DF_FAMILY = [dict(q=q, k=k, rule=ru) for q in (1.5, 2.0) for k in (3, 5) for ru in ('veto_exit', 'delay')]


class HawkesGate:
    def __init__(self, W):
        self.W = W; self.h = {}; self.fits = {}; self.diag = {}; self.taus = {}

    def proc(self, cfg, r):
        k = (cfg['q'], cfg['k'], r)
        if k not in self.fits:
            key = (cfg['q'], cfg['k'])
            if key not in self.h:
                self.h[key] = ML.CoExHawkes(self.W, cfg['q'], cfg['k'])
            base = self.h[key]; ci = int(np.searchsorted(np.array(self.W.D.cal, dtype='datetime64[ns]'), np.datetime64(r))) * K
            hp = ML.CoExHawkes.__new__(ML.CoExHawkes); hp.__dict__.update({a: getattr(base, a) for a in ('ev', 'mark', 'x', 'b', 'q', 'k')})
            self.fits[k] = TIMER.run(f'DF_fit_{cfg["q"]}_{cfg["k"]}_{r.date()}', hp.fit, ci)
        return self.fits[k]

    def tau(self, cfg, r):
        k = (json.dumps(cfg, sort_keys=True), r)
        if k not in self.taus:
            hp = self.proc(cfg, r); g = self.W.good_dips(r)
            s_d = [hp.hazard_ratio(e.t2dec) for e in g]; s_x = [max(hp.hazard_ratio(t) for t in e.checkpoints('c2c3')) for e in g]
            self.taus[k] = (DL.good_dip_threshold(s_d, 0.04), DL.good_dip_threshold(s_x, 0.04), len(g))
        return self.taus[k]

    def make_fn(self):
        D = self.W.D

        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = DL.refit_for(e.sd)
                if r is None:
                    rows += e.trades('A0_Z10'); continue
                hp = self.proc(cfg, r); th_d, th_x, _ = self.tau(cfg, r); hz = hp.hazard_ratio(e.t2dec)
                st1 = ML.stake(e, 1); st = [st1]; exit_t = None; delayed = None
                if hz < th_d:
                    st.append(ML.stake(e, 2))
                elif cfg['rule'] == 'delay':
                    for t in range(e.t2dec + 1, e.t2dec + 5 * K):
                        if hp.decayed(t, 1.5):
                            day, slot = t // K, t % K; g = e.F.bar_at(day, 600 + 30 * slot)
                            if g is not None and g > e.g2:
                                st.append(ML.stake(e, 2, g=g)); delayed = str(D.cal[day].date()) + f' s{slot}'
                            break
                if cfg['rule'] == 'veto_exit':
                    for tc in e.checkpoints('c2c3'):
                        if hp.hazard_ratio(tc) >= th_x:
                            exit_t = tc; break
                if s == 'CNQ' and buys == 'close+next1000':
                    self.diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(hazard_ratio=round(hz, 3), tau=round(th_d, 3), stake2=len(st) > 1,
                                                                                       delayed=delayed, exit=None if exit_t is None else str(D.cal[exit_t // K].date()))
                rows += ML.stake_rows(e, st, exit_t)
            return frame(rows), self.W.first[s]
        return make


# =================================================================== DG  M7 ROBUST SATISFICING
DG_FAMILY = [dict(tau=t, eta=h, fallback=f) for t in (0.4, 0.6) for h in (1.0, 3.0) for f in ('skip', 'one')]


class RobustSatisficing:
    """Scenarios: the 300 pre-refit signal-like pseudo-entries (forecast rank >= 0.5, regime age >= 20) nearest in
    hand-feature + forecast-rank space at the signal close (contextual scenarios), each with the outcome of every menu action (A0 Z10, A1 one stake, A2 guarded, A3 ladder, A4 2.6% target).
    Goal utility u(y) = 1{y >= 5} + 0.5 * 1{0 < y < 5} - eta * max(0, -10 - y)/10 (a +5% month counts 1, a smaller gain
    1/2, and the size of a floor breach is penalised; the smoke run's u = min(y,5)/5 - ... made every action infeasible
    because a -20% month counted -4, and was replaced; recorded in docs/74).
    Fortified mean m_a = mean(u_a) - 1.0 * se(u_a); support bound L_a = min over scenarios of u_a. Fragility (Long-Sim-
    Zhou, linear utility on a bounded support): k_a = (tau - L_a)/(m_a - L_a) if m_a >= tau, else infinite. Certificate:
    Clopper-Pearson upper bound on P(y_a < -10) at 95% with Holm over the five actions, effective sample n/5 (overlapping
    daily pseudo-entries), must be <= 0.25. Choose the least fragile certified action; if none: skip or one stake."""
    def __init__(self, W):
        self.W = W; self.pools = {}; self.diag = {}

    def pool(self, r):
        if r not in self.pools:
            P = self.W.pool_signal(r); X = np.array([np.r_[ML.feats0(e), self.W.rank(e.s, e.sd)] for e in P]); Y = np.array([self.W.act[id(e)] for e in P], np.float64)
            mu, sd = X.mean(0), X.std(0) + 1e-6; self.pools[r] = ((X - mu) / sd, Y, mu, sd)
        return self.pools[r]

    def choose(self, cfg, e, r):
        Xs, Y, mu, sd = self.pool(r); q = (np.r_[ML.feats0(e), self.W.rank(e.s, e.sd)] - mu) / sd; idx = np.argsort(((Xs - q) ** 2).sum(1))[:300]; Yc = Y[idx]
        u = (Yc >= 5) + 0.5 * ((Yc > 0) & (Yc < 5)) - cfg['eta'] * np.maximum(0, -10 - Yc) / 10; n_eff = len(Yc) // 5
        # Holm step-down: H0_a 'P(month < -10%) > 0.25'; test actions from fewest breaches up at alpha/(m - rank); stop at
        # the first that cannot be certified (later ones are not certified either)
        order = np.argsort([(Yc[:, a] < -10).mean() for a in range(len(ACTIONS))]); cert = {a: False for a in range(len(ACTIONS))}
        for rank_, a in enumerate(order):
            x = int(round((Yc[:, a] < -10).mean() * n_eff)); ok = ML.clopper_pearson_upper(x, n_eff, 0.05 / (len(ACTIONS) - rank_)) <= 0.25
            if not ok:
                break
            cert[a] = True
        info, best = [], None
        for a in range(len(ACTIONS)):
            m = u[:, a].mean() - u[:, a].std() / np.sqrt(n_eff); L = u[:, a].min()
            k = (cfg['tau'] - L) / (m - L) if (m >= cfg['tau'] and m > L) else np.inf
            info.append(dict(action=ACTIONS[a], fortified_mean=round(float(m), 3), fragility=None if not np.isfinite(k) else round(float(k), 3), certified=bool(cert[a])))
            if cert[a] and np.isfinite(k) and (best is None or k < best[1]):
                best = (a, k)
        return (ACTIONS[best[0]] if best else None), info

    def make_fn(self):
        def make(cfg, s, buys):
            rows = []
            for e in self.W.ev[buys]:
                if e.s != s:
                    continue
                r = year_refit(e.sd)
                if r is None:
                    rows += e.trades('A0_Z10'); continue
                a, info = self.choose(cfg, e, r)
                if a is None and cfg['fallback'] == 'one':
                    a = 'A1_stake1'
                if s == 'CNQ' and buys == 'close+next1000':
                    self.diag[(json.dumps(cfg, sort_keys=True), str(e.sd.date()))] = dict(action=a, menu=info)
                if a is not None:
                    rows += e.trades(a)
            return frame(rows), self.W.first[s]
        return make


# =================================================================== run
def select():
    import stage30_lib as SL
    from gate_f import p_year_passes
    hw = {}
    try:
        hw = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'p03_gpu', 'results', 'hw_inventory.json')))
    except Exception:
        pass
    bench = TIMER.run('bench', SL.Bench30); bench.trials0 += LOOP_TRIALS
    W = TIMER.run('world', ML.World78, bench, stride=4 if SMOKE else 1)
    only = os.environ.get('S78_ONLY', 'DA,DB,DC,DD,DE,DF,DG').split(','); out = {}
    zt = frame(sum([e.trades('A0_Z10') for e in W.ev['close+next1000'] if e.s == 'CNQ'], []))
    out['Z10_reference'] = dict(n=len(zt), G=round(float(zt.ret.mean()), 3), p_all_four=p_year_passes(monthly(zt, W.first['CNQ'], bench.b.end['CNQ']))['p_all_four'])
    log('Z10 reference', out['Z10_reference'], 'device', DEV)
    env = dict(device=str(DEV), torch=torch.__version__, numpy=np.__version__, threads=torch.get_num_threads(), paths_lsm=N_PATHS,
               chip=hw.get('chip'), cores=hw.get('ncpu'), memory_gb=round(int(hw.get('mem_bytes', 0)) / 2 ** 30, 1) if hw else None)

    def run(name, family, make, diag=None, extra=None):
        t0 = time.time(); family = family[:2] if SMOKE else family
        res = TIMER.run(f'{name}_evaluate', bench.evaluate, name, family, make, len(family), kind='change')
        res.update(months=S75.months_report(W, make, family, name), seconds=round(time.time() - t0), environment=env, timing={k: v for k, v in TIMER.rec.items() if k.startswith(name) or k in ('bench', 'world')})
        if diag:
            res['diagnostic'] = {('|'.join(k) if isinstance(k, tuple) else k): v for k, v in diag.items()}
        if extra:
            res.update(extra() if callable(extra) else extra)
        out[name] = res; TL.save(f'stage78_math_designs_{name}.json', {name: res, 'Z10_reference': out['Z10_reference']})

    if 'DA' in only:
        m = KellyLedger(W); run('DA', DA_FAMILY, m.make_fn(), m.diag)
    if 'DB' in only:
        m = BudgetDP(W); run('DB', DB_FAMILY, m.make_fn(), m.diag, extra=lambda: dict(accuracy=m.accuracy_check(), regime_params={f'{k[0]}|{k[1].date()}': v.params() for k, v in m.rm.items()}))
    if 'DC' in only:
        m = SigTypicality(W); mk, dg, _ = S75.detection_make(W, 'DC', m.score, DC_FAMILY, lambda c: c['points'], lambda c: c['b'])
        def sig_acc():
            g = W.good_dips(DL.REFITS[0])[:64]; X = np.stack([m.path(e, e.checkpoints('c2c3')[1]) for e in g])
            a = ML.signature(torch.tensor(X, dtype=torch.float64), 3).numpy(); b = ML.signature(torch.tensor(X, dtype=torch.float32, device=DEV), 3).cpu().numpy()
            return dict(paths=len(g), max_rel_err_gpu32_vs_cpu64=float(np.abs(a - b).max() / (np.abs(a).max() + 1e-12)))
        run('DC', DC_FAMILY, mk, dg, extra=lambda: dict(accuracy=sig_acc()))
    if 'DD' in only:
        m = BlockGeometry(W); mk, dg, _ = S75.detection_make(W, 'DD', m.score, DD_FAMILY, lambda c: 'c2c3', lambda c: c['b'])
        run('DD', DD_FAMILY, mk, dg, extra=lambda: dict(rmt_sample=dict(kept_eigen_current=float(np.mean([x[0] for x in m.rmt])), kept_eigen_base=float(np.mean([x[1] for x in m.rmt])), mp_edge_current=float(np.mean([x[2] for x in m.rmt])))))
    if 'DE' in only:
        m = FairWinRate(W); run('DE', DE_FAMILY, m.make_fn(), m.diag, extra=lambda: dict(calibration=m.calib, regime_params={str(k.date()): v.params() for k, v in m.rm.items()}))
    if 'DF' in only:
        m = HawkesGate(W); run('DF', DF_FAMILY, m.make_fn(), m.diag, extra=lambda: dict(hawkes={f'{k[0]}|{k[1]}|{k[2].date()}': dict(m.fits[k].par, branching=round(m.fits[k].branching, 3), events=int(m.fits[k].ev.sum())) for k in m.fits}))
    if 'DG' in only:
        m = RobustSatisficing(W); run('DG', DG_FAMILY, m.make_fn(), m.diag)
    log('done', {k: v.get('summary') for k, v in out.items() if isinstance(v, dict) and 'summary' in v})


def combine():
    RES = os.environ.get('S13_OUT', 'results/experiments'); out = {}
    for n in ('DA', 'DB', 'DC', 'DD', 'DE', 'DF', 'DG'):
        f = f'{RES}/stage78_math_designs_{n}.json'
        if os.path.exists(f):
            j = json.load(open(f)); out[n] = j[n]; out['Z10_reference'] = j['Z10_reference']
    TL.save('stage78_math_designs.json', out); print({k: v.get('summary') for k, v in out.items() if isinstance(v, dict) and 'summary' in v})


if __name__ == '__main__':
    {'select': select, 'combine': combine}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
