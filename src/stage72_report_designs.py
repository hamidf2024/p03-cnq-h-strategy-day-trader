"""
Stage 72: the five RL designs of the research review (docs/64), built on a stress-augmented simulator. Training
years only.

  BO  SLIDE-GUARD    (Recovery RL / conservative safety critic / MOReL halt / Li & Han decision-time filter)
  BP  BELIEF-ADD     (Bayes-adaptive / PEARL-style belief gating of the second stake)
  BQ  SAUTE-YEAR     (Saute RL budget + goal-augmented year planner, solved exactly, with a shield)
  BR  ADVERSARY-CERT (RAMBO / RARL / EPOpt adversarial selection with a Seldonian "No Solution Found" fallback)
  BS  OPT-GOAL / PESS-FLOOR (satisficing bandit: optimistic on +5% months, pessimistic on the floor; fixes model BN)

Stress-augmented signal-month simulator (SAMS), daily resolution (a documented simplification of docs/64's 5-minute
version):
  normal layer: stationary block bootstrap (mean block 3 sessions) of whole days of joint daily log returns of CNQ, the
    five peers, XLE, XOP and USO, drawn only from days BEFORE the evaluated calendar year ("strict by year"; 2021 uses
    July-December 2020 only);
  slide layer: with probability p_s ~ U(0.02, 0.10) a sector slide is spliced in: onset 0-3 sessions after the signal,
    duration 2-6, cumulative sector move = min(1st percentile of the history's duration-session XLE returns, -4%) x
    U(1.0, 1.5), daily split Dirichlet(1); CNQ beta ~ U(0.8, 1.5), each peer beta ~ U(0.7, 1.3). No shape copied from
    July 2021.
  stakes at daily closes: stake 1 at the signal close; Z's second stake at the next close (stands in for next-day
    10:00); dip stakes at the first close at or below -3% / -6% within 10 sessions; exits at the first close >= +3% or
    <= -stop, else session 60.
Real evaluation uses the real 5-minute tapes for every target and stop, and applies design decisions at daily closes.

Design specifications, configurations (pre-registered here) and simplifications are in docs/66.
Run (default six-stock process only): stage14_information_test.py, then stage72_report_designs.py select
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
from stage62_limit_entry import walk_from, stamp, limit_fill
from stage66_common_stop_dip import walk_price
from stage24_accounting import monthly

LOOP_TRIALS = 436                       # ledger loop AH-BN (428) + stage 71 audit counted as 0 + this stage's families
STK = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX']; SEC = ['XLE', 'XOP']; COLS = STK + SEC + ['USO']
N_SIM, H = 6000, 60
RNG = np.random.default_rng(0)


# ---------------------------------------------------------------- simulator ------------------------------------------
def sim_months(R, n=N_SIM, ps_rng=(0.02, 0.10), force_slide=None, seed=0):
    """R: DataFrame of daily log returns (columns COLS). Returns array [n, H+1, len(COLS)] of cumulative log moves
    from the signal close (index 0 = 0), and a slide flag per month."""
    rng = np.random.default_rng(seed); X = R[COLS].fillna(0.0).values; T = len(X)
    idx = np.empty((n, H), int); idx[:, 0] = rng.integers(0, T, n)
    for h in range(1, H):
        new = rng.random(n) < 1 / 3; idx[:, h] = np.where(new, rng.integers(0, T, n), (idx[:, h - 1] + 1) % T)
    r = X[idx].copy()                                                       # [n, H, k]
    xle = R['XLE'].fillna(0.0).values
    p_s = rng.uniform(*ps_rng, n); slide = rng.random(n) < p_s if force_slide is None else np.full(n, force_slide)
    for m in np.where(slide)[0]:
        on = rng.integers(0, 4); du = rng.integers(2, 7)
        hist = np.array([xle[i:i + du].sum() for i in range(0, T - du)])
        tail = min(np.quantile(hist, 0.01) if len(hist) > 50 else -0.06, -0.04)
        S = tail * rng.uniform(1.0, 1.5); w = rng.dirichlet(np.ones(du)); dS = S * w
        b_c = rng.uniform(0.8, 1.5); b_p = rng.uniform(0.7, 1.3, 5)
        for j in range(du):
            t = min(on + j, H - 1)
            r[m, t, COLS.index('XLE')] += dS[j]; r[m, t, COLS.index('XOP')] += dS[j] * 1.2
            r[m, t, 0] += b_c * dS[j]
            for q in range(5):
                r[m, t, 1 + q] += b_p[q] * dS[j]
    cum = np.concatenate([np.zeros((n, 1, len(COLS))), np.cumsum(r, axis=1)], axis=1)
    return cum, slide


def sim_stake(c, e, stop, active=None):
    """c: [n, H+1] CNQ cumulative log path; e: entry index per path (int array, -1 = no entry). Returns (ret %, exit idx)."""
    n = len(c); ret = np.zeros(n); ex = np.full(n, -1)
    for m in range(n):
        if e[m] < 0:
            continue
        p = np.exp(c[m, e[m] + 1:] - c[m, e[m]]) - 1
        hit = np.where((p >= 0.03) | (p <= -stop / 100))[0]
        k = hit[0] if len(hit) else len(p) - 1
        ret[m] = (0.03 if p[k] >= 0.03 else p[k]) * 100; ex[m] = e[m] + 1 + k
    return ret, ex


def sim_profile(cum, profile, guard=None):
    """Simulated month totals for a profile ('P1', 'Z', 'ladder', 'belief:<tau>'); guard = (critic, eps, m) or None."""
    c = cum[:, :, 0]; n = len(c); stakes = []
    if profile == 'P1':
        stakes.append((np.zeros(n, int), 10.0))
    else:
        stakes.append((np.zeros(n, int), 15.0))
        if profile in ('Z', 'ladder'):
            stakes.append((np.ones(n, int), 15.0))
        if profile == 'ladder':
            for dp in (3.0, 6.0):
                lv = np.log(1 - dp / 100); hit = (c[:, 1:11] <= lv)
                stakes.append((np.where(hit.any(1), hit.argmax(1) + 1, -1), 15.0))
        if profile.startswith('belief'):
            tau = float(profile.split(':')[1]); pr = BELIEF[0](cum, 1) if BELIEF[0] else np.zeros(n)
            stakes.append((np.where(pr < tau, 1, -1), 15.0))
    rets, exs = [], []
    for e, st in stakes:
        r_, x_ = sim_stake(c, e, st); rets.append(r_); exs.append(x_)
    rets = np.array(rets); exs = np.array(exs); ents = np.array([e for e, _ in stakes])
    if guard is not None:
        critic, eps, mm = guard
        for k in range(1, 11):
            feat = features_sim(cum, k, rets, exs, ents)
            fire = guard_fire(critic, feat, eps, mm)
            for j in range(len(stakes)):
                openj = fire & (ents[j] >= 0) & (ents[j] <= k) & (exs[j] > k)
                rets[j, openj] = (np.exp(c[openj, k] - c[openj, ents[j][openj]]) - 1) * 100; exs[j, openj] = k
                late = fire & (ents[j] > k)
                rets[j, late] = 0.0; ents[j, late] = -1; exs[j, late] = -1
    return rets.sum(0)


def features_sim(cum, k, rets, exs, ents):
    c = cum[:, :, 0]; X = (np.exp(cum[:, k, COLS.index('XLE')]) - 1 + np.exp(cum[:, k, COLS.index('XOP')]) - 1) / 2 * 100
    B = (np.exp(cum[:, k, 1:6]) - 1 <= -0.03).sum(1)
    M = np.zeros(len(c))
    for j in range(len(ents)):
        on = (ents[j] >= 0) & (ents[j] <= k)
        done = on & (exs[j] <= k); live = on & (exs[j] > k)
        M[done] += rets[j][done]; M[live] += (np.exp(c[live, k] - c[live, ents[j][live]]) - 1) * 100
    dd = (np.exp(c[:, k]) - 1) * 100
    return np.column_stack([X, B, M, dd, np.full(len(c), k)])


def guard_fire(critic, feat, eps, mm):
    X, B, M = feat[:, 0], feat[:, 1], feat[:, 2]
    rule = (M <= -(10 - mm)) & ((X <= -3) | (B >= 3))
    if eps is None or critic is None:
        return rule
    return rule | (critic(feat) > eps)


def fit_critic(cum, slide):
    """Conservative safety critic: P(month total < -10% | features, hold), 90% bootstrap upper bound, trained on
    simulated months with slides oversampled to 30% and importance-weighted back."""
    from sklearn.linear_model import LogisticRegression
    c = cum[:, :, 0]; n = len(c)
    tot = sim_profile(cum, 'Z'); y = tot < -10
    feats, ys, ws = [], [], []
    w_month = np.where(slide, slide.mean() / 0.3, (1 - slide.mean()) / 0.7)
    rets_z = [sim_stake(c, np.zeros(n, int), 15.0), sim_stake(c, np.ones(n, int), 15.0)]
    rets = np.array([r for r, _ in rets_z]); exs = np.array([x for _, x in rets_z]); ents = np.array([np.zeros(n, int), np.ones(n, int)])
    pick = np.concatenate([np.where(slide)[0], RNG.choice(np.where(~slide)[0], min((~slide).sum(), int(slide.sum() * 7 / 3) + 1), replace=False)])
    for k in range(1, 11):
        f = features_sim(cum[pick], k, rets[:, pick], exs[:, pick], ents[:, pick]); feats.append(f); ys.append(y[pick]); ws.append(w_month[pick])
    F = np.vstack(feats); Y = np.concatenate(ys); W = np.concatenate(ws)
    models = []
    for b in range(10):
        ii = RNG.integers(0, len(F), len(F))
        if Y[ii].sum() < 3:
            continue
        mdl = LogisticRegression(C=1.0, max_iter=500); mdl.fit(F[ii][:, :4], Y[ii], sample_weight=W[ii]); models.append(mdl)
    if not models:
        return None
    return lambda f: np.quantile(np.array([m.predict_proba(f[:, :4])[:, 1] for m in models]), 0.9, axis=0)


BELIEF = [None]


def fit_belief(cum, slide):
    """P(slide | day-1 evidence): logistic on (sector move at day 1, peer breadth at day 1, CNQ move at day 1)."""
    from sklearn.linear_model import LogisticRegression
    X = np.column_stack([(np.exp(cum[:, 1, COLS.index('XLE')]) - 1) * 100, (np.exp(cum[:, 1, 1:6]) - 1 <= -0.01).sum(1), (np.exp(cum[:, 1, 0]) - 1) * 100])
    if slide.sum() < 5:
        return None
    m = LogisticRegression(max_iter=500).fit(X, slide)
    return lambda cumx, k=1: m.predict_proba(np.column_stack([(np.exp(cumx[:, k, COLS.index('XLE')]) - 1) * 100,
                                                               (np.exp(cumx[:, k, 1:6]) - 1 <= -0.01).sum(1), (np.exp(cumx[:, k, 0]) - 1) * 100]))[:, 1]


# ---------------------------------------------------------------- real evaluation -----------------------------------
class Real:
    def __init__(self, bench):
        self.b = bench.b; self.sig = bench.sig
        D = {s: self.b.D[s] for s in STK}
        for s in SEC + ['USO']:
            D[s] = L.daily(L.load_5min(s))
        self.cl = pd.DataFrame({s: d.close for s, d in D.items()}).sort_index().ffill()
        self.R = np.log(self.cl).diff()
        self.cache = {}

    def history(self, year):
        R = self.R.dropna(how='all'); return R[R.index < pd.Timestamp(f'{year}-01-01')]

    def stakes(self, s, sd, buys):
        """All candidate stakes for one signal on stock s (real 5-minute tapes)."""
        key = (s, sd, buys)
        if key in self.cache:
            return self.cache[key]
        tape = self.b.tapes[s]; i = tape.pos[sd]
        if buys == 'close+next1000':
            d1, k1 = sd, len(tape.bars[sd][0]) - 1; d2 = tape.days[i + 1]; k2 = tape.bar_index(d2, '10:00')
        else:
            d1 = tape.days[i + 1]; k1 = tape.bar_index(d1, '10:00'); d2, k2 = d1, tape.bar_index(d1, '13:00')
        ref = float(tape.bars[d1][4][k1])

        def tr(d, b, p, stop_px=None):
            xd, px, why = walk_from(tape, d, b, p) if stop_px is None else walk_price(tape, d, b, p, stop_px)
            return dict(stock=s, signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, entry_price=p, ret=(px / p - 1) * 100, reason=why)
        out = dict(s1=tr(d1, k1, ref), z2=tr(d2, k2, float(tape.bars[d2][4][k2])), b10=tr(d1, k1, ref, ref * 0.90))
        d1c = tape.days[i + 1]; out['d1c'] = tr(d1c, len(tape.bars[d1c][0]) - 1, float(tape.bars[d1c][4][-1]))
        for dp in (3.0, 6.0):
            f = limit_fill(tape, d1, k1, ref * (1 - dp / 100), 10)
            out[f'dip{dp:g}'] = tr(*f) if f else None
        self.cache[key] = out
        return out

    def features(self, s, sd, k, trades):
        idx = self.cl.index.get_loc(sd)
        if idx + k >= len(self.cl):
            return None, None
        d = self.cl.index[idx + k]; base = self.cl.iloc[idx]; now = self.cl.iloc[idx + k]
        X = float(((now[SEC] / base[SEC] - 1) * 100).mean())
        others = [p for p in STK if p != s][:5]; B = int(sum((now[p] / base[p] - 1) <= -0.03 for p in others))
        M = 0.0
        for t in trades:
            if t['entry_date'] > d:
                continue
            M += t['ret'] if t['exit_date'] <= d else (float(self.cl.loc[d, s]) / t['entry_price'] - 1) * 100
        dd = float((now[s] / base[s] - 1) * 100)
        return np.nan_to_num(np.array([[X, B, M, dd, k]])), d

    def apply_guard(self, s, sd, trades, guard):
        if guard is None:
            return trades
        critic, eps, mm = guard; trades = [dict(t) for t in trades]
        for k in range(1, 11):
            f, d = self.features(s, sd, k, trades)
            if f is None:
                break
            if guard_fire(critic, f, eps, mm)[0]:
                cl = float(self.cl.loc[d, s]); kept = []
                for t in trades:
                    if t['entry_date'] > d:
                        continue                                   # unfilled / later orders cancelled
                    if t['exit_date'] > d:
                        t.update(exit_date=d, ret=(cl / t['entry_price'] - 1) * 100, reason='guard')
                    kept.append(t)
                return kept
        return trades


def frame(rows):
    t = pd.DataFrame(rows, columns=['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'ret', 'reason'])
    t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date); return t


# ---------------------------------------------------------------- designs ------------------------------------------
class Designs:
    def __init__(self, bench):
        self.bench = bench; self.real = Real(bench); self.yr = {}

    def year_models(self, year):
        if year not in self.yr:
            R = self.real.history(year); cum, slide = sim_months(R, seed=year)
            critic = fit_critic(cum, slide); BELIEF[0] = fit_belief(cum, slide)
            self.yr[year] = dict(cum=cum, slide=slide, critic=critic, belief=BELIEF[0])
            print('SAMS', year, 'history days', len(R), 'slide months', int(slide.sum()), 'critic', critic is not None, flush=True)
        BELIEF[0] = self.yr[year]['belief']
        return self.yr[year]

    def sim_tot(self, year, profile, guard_cfg):
        key = ('tot', year, profile, guard_cfg)
        if key not in self.yr:
            ym = self.year_models(year)
            g = (ym['critic'], guard_cfg[0], guard_cfg[1]) if guard_cfg else None
            self.yr[key] = sim_profile(ym['cum'], profile, g)
        return self.yr[key]

    def profile_trades(self, s, sd, buys, profile, guard_cfg):
        st = self.real.stakes(s, sd, buys); y = pd.Timestamp(sd).year; ym = self.year_models(y)
        if profile == 'P0':
            return []
        if profile == 'P1':
            tr = [st['b10']]
        elif profile == 'Z':
            tr = [st['s1'], st['z2']]
        elif profile == 'ladder':
            tr = [st['s1'], st['z2']] + [x for x in (st['dip3'], st['dip6']) if x]
        elif profile.startswith('belief'):
            tau, chk = profile.split(':')[1:]; tau = float(tau)
            pi1 = self.belief_real(s, sd)
            if chk == 'always10':
                tr = [st['s1'], st['z2']]
            elif chk == 'alwaysd1':
                tr = [st['s1'], st['d1c']]
            else:
                tr = [st['s1']] + ([st['d1c']] if pi1 is not None and pi1 < tau else [])
        guard = None
        if guard_cfg is not None:
            eps, mm = guard_cfg; guard = (ym['critic'], eps, mm)
        return self.real.apply_guard(s, sd, tr, guard)

    def belief_real(self, s, sd):
        bel = BELIEF[0]
        if bel is None:
            return None
        idx = self.real.cl.index.get_loc(sd); base = self.real.cl.iloc[idx]; now = self.real.cl.iloc[idx + 1]
        cumx = np.zeros((1, 2, len(COLS))); cumx[0, 1, :] = np.log((now / base)[COLS].values.astype(float))
        others = [p for p in STK if p != s][:5]; cumx[0, 1, 1:6] = np.log((now / base)[others].values.astype(float)); cumx[0, 1, 0] = np.log(float(now[s] / base[s]))
        return float(bel(cumx, 1)[0])


def evaluate_family(bench, name, family, make):
    return bench.evaluate(name, family, make, len(family), kind='change')


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; Dz = Designs(bench); out = {}
    # ---- BO SLIDE-GUARD
    FA = [dict(eps=e, m=m) for e in (0.05, 0.10, 0.20, None) for m in (1.0, 2.0)]

    def make_A(cfg, s, buys):
        rows = []
        for sd in bench.sig[s][0]:
            if sd in bench.b.tapes[s].pos and bench.b.tapes[s].pos[sd] + 2 < len(bench.b.tapes[s].days):
                rows += Dz.profile_trades(s, sd, buys, 'Z', (cfg['eps'], cfg['m']))
        return frame(rows), bench.sig[s][1]
    out['BO'] = evaluate_family(bench, 'BO', FA, make_A)
    # ---- BP BELIEF-ADD (guard eps 0.10, m 2 stays active after entry)
    FB = [dict(tau=t, chk='d1') for t in (0.05, 0.10, 0.20, 0.40)] + [dict(tau=0.0, chk='always10'), dict(tau=0.0, chk='alwaysd1')]

    def make_B(cfg, s, buys):
        rows = []
        for sd in bench.sig[s][0]:
            if sd in bench.b.tapes[s].pos and bench.b.tapes[s].pos[sd] + 2 < len(bench.b.tapes[s].days):
                rows += Dz.profile_trades(s, sd, buys, f"belief:{cfg['tau']}:{cfg['chk']}", (0.10, 2.0))
        return frame(rows), bench.sig[s][1]
    out['BP'] = evaluate_family(bench, 'BP', FB, make_B)
    # ---- BQ SAUTE-YEAR
    FC = [dict(menu=mn, floor=fl) for mn in ('P1P2', 'P1P2P3', 'P1P4') for fl in (-8.0, -10.0)]
    MENUS = {'P1P2': ['P1', 'Z'], 'P1P2P3': ['P1', 'Z', 'ladder'], 'P1P4': ['P1', 'Z', 'ladder', 'belief:0.2:d1']}

    def cat(tot, floor):
        return 0 if tot >= 5 else (3 if tot < floor else (2 if tot < 0 else 1))      # 0 +5%, 1 flat, 2 losing, 3 breach

    def dp(P, r, h, k):
        """P[profile] = category probabilities; V(r months left, h +5% months still needed, k losing tokens)."""
        from functools import lru_cache
        @lru_cache(None)
        def V(r, h, k):
            if h <= 0:
                return 1.0                                     # remaining months only need to avoid breach: approximated as safe with P1
            if r == 0 or h > r:
                return 0.0
            best = 0.0
            for p, q in P.items():
                v = q[0] * V(r - 1, h - 1, k) + q[1] * V(r - 1, h, k) + (q[2] * V(r - 1, h, k - 1) if k > 0 else 0.0)
                best = max(best, v)
            return best

        def choose(r, h, k):
            if h <= 0:
                return 'P1'
            sc = {p: q[0] * V(r - 1, h - 1, k) + q[1] * V(r - 1, h, k) + (q[2] * V(r - 1, h, k - 1) if k > 0 else 0.0) for p, q in P.items()}
            return max(sc, key=sc.get)
        return V(r, h, k), choose

    def make_C(cfg, s, buys):
        rows = []; tape = bench.b.tapes[s]; days = [d for d in bench.sig[s][0] if d in tape.pos and tape.pos[d] + 2 < len(tape.days)]
        for y in sorted({pd.Timestamp(d).year for d in days}):
            ym = Dz.year_models(y); guard = (ym['critic'], 0.10, 2.0)
            P = {}
            for p in MENUS[cfg['menu']]:
                tot = Dz.sim_tot(y, p, (0.10, 2.0))
                q = np.bincount([cat(t, cfg['floor']) for t in tot], minlength=4) + 0.5
                # shield: mask profiles whose simulated 1% worst month is below -9%
                if np.quantile(tot, 0.01) < -9 and p != 'P1':
                    continue
                P[p] = q / q.sum()
            _, choose = dp(P, 12, 8, 2)
            h, k = 8, 2
            yd = sorted(d for d in days if pd.Timestamp(d).year == y)
            for sd in yd:
                r = 12 - pd.Timestamp(sd).month + 1; p = choose(r, h, k)
                tr = Dz.profile_trades(s, sd, buys, p, (0.10, 2.0)); rows += tr
                tot = sum(t['ret'] for t in tr)
                if tot >= 5:
                    h -= 1
                elif tot < 0:
                    k -= 1
        return frame(rows), bench.sig[s][1]
    out['BQ'] = evaluate_family(bench, 'BQ', FC, make_C)
    # ---- BS OPT-GOAL / PESS-FLOOR
    FE = [dict(c=c, n0=n0, alpha=a) for c in (0.5, 1.0) for n0 in (3, 6) for a in (0.1, 0.3)]
    ARMS = ['P1', 'Z', 'ladder', 'belief:0.2:d1']

    def make_E(cfg, s, buys):
        rows = []; tape = bench.b.tapes[s]; days = [d for d in bench.sig[s][0] if d in tape.pos and tape.pos[d] + 2 < len(tape.days)]
        counts = {a: np.zeros(4) for a in ARMS}; pending = []; locked = None
        for y in sorted({pd.Timestamp(d).year for d in days}):
            ym = Dz.year_models(y); guard = (ym['critic'], 0.10, 2.0)
            prior = {}
            for a in ARMS:
                q = np.bincount([cat(t, -10) for t in Dz.sim_tot(y, a, (0.10, 2.0))], minlength=4) + 0.5; prior[a] = cfg['n0'] * q / q.sum()
            h, k = 8, 2; ytd = {a: 0.0 for a in ARMS}; base_ytd = 0.0
            for sd in sorted(d for d in days if pd.Timestamp(d).year == y):
                for (kd, a, c_) in list(pending):
                    if kd < sd:
                        counts[a][c_] += 1; pending.remove((kd, a, c_))
                feas = {}
                for a in ARMS:
                    al = counts[a] + prior[a]; n = al.sum(); p = al / n
                    ub_breach = p[3] + 1.645 * np.sqrt(p[3] * (1 - p[3]) / n)
                    shift = min(cfg['c'] / np.sqrt(n), p[1] + p[2]); po = p.copy(); po[0] += shift
                    take = min(shift, po[1]); po[1] -= take; po[2] -= shift - take
                    if ub_breach <= 0.05 or a == 'P1':
                        feas[a] = po
                r = 12 - pd.Timestamp(sd).month + 1
                _, choose = dp(feas, r, h, k)
                a = locked or choose(r, h, k)
                tr = Dz.profile_trades(s, sd, buys, a, (0.10, 2.0)); rows += tr
                tot = sum(t['ret'] for t in tr); c_ = cat(tot, -10)
                kd = max([t['exit_date'] for t in tr], default=sd); pending.append((kd, a, c_))
                h -= int(tot >= 5); k -= int(-10 <= tot < 0)
                al = counts[a] + prior[a]; p = al / al.sum(); n = al.sum()
                if p[0] - 1.645 * np.sqrt(p[0] * (1 - p[0]) / n) >= 0.70 and p[3] + 1.645 * np.sqrt(p[3] * (1 - p[3]) / n) <= 0.05:
                    locked = a
            locked = None
        return frame(rows), bench.sig[s][1]
    out['BS'] = evaluate_family(bench, 'BS', FE, make_E)
    # ---- BR ADVERSARY-CERT: adversarial worst month in simulation, then certification against the BM-like ladder
    cands = {'Z': ('Z', None), 'ladder(BM-like)': ('ladder', None), 'A eps0.10 m2': ('Z', (0.10, 2.0)), 'A off m2': ('Z', (None, 2.0)),
             'B tau0.2': ('belief:0.2:d1', (0.10, 2.0)), 'A+ladder': ('ladder', (0.10, 2.0))}
    first = bench.sig['CNQ'][1]; end = bench.b.end['CNQ']; tape = bench.b.tapes['CNQ']
    days = [d for d in bench.sig['CNQ'][0] if d in tape.pos and tape.pos[d] + 2 < len(tape.days)]
    res = {}
    for name, (prof, g) in cands.items():
        worst = []; pp = []
        for y in (2021, 2022, 2023):
            ym = Dz.year_models(y); R = Dz.real.history(y)
            cum_s, _ = sim_months(R, n=1500, force_slide=True, seed=100 + y)     # adversary: every month gets a slide
            guard = (ym['critic'], g[0], g[1]) if g else None
            tot = sim_profile(cum_s, prof, guard); worst.append(float(np.min(tot)))
            pp.append(float(np.quantile(tot, 0.10)))
        rows = []
        for sd in days:
            rows += Dz.profile_trades('CNQ', sd, 'close+next1000', prof, g)
        t = frame(rows); mm = monthly(t, first, end)
        res[name] = dict(worst_sim_month=round(min(worst), 2), cvar10_month_under_slides=round(float(np.mean(pp)), 2),
                         p_all_four=GF.p_year_passes(mm)['p_all_four'], july_2021=round(float(mm.set_index('month').sum_gross_pct.get('2021-07', np.nan)), 2),
                         months=mm.set_index('month').sum_gross_pct.round(2).to_dict())
        print('BR', name, {k: v for k, v in res[name].items() if k != 'months'}, flush=True)
    base = res['ladder(BM-like)']['months']
    for name, r in res.items():
        worse = sum(1 for m, v in r['months'].items() if (base.get(m, 0) >= 5 and v < 5) or (v < -10 <= base.get(m, 0)))
        better = sum(1 for m, v in r['months'].items() if (v >= 5 > base.get(m, 0)) or (base.get(m, 0) < -10 <= v))
        r['vs_ladder'] = dict(better=better, worse=worse)
        r['certified'] = bool(r['worst_sim_month'] >= -10 and r['july_2021'] >= -10 and worse <= better)
    out['BR'] = dict(candidates=res, selected=next((n for n, r in sorted(res.items(), key=lambda kv: -kv[1]['p_all_four']) if r['certified']), 'No Solution Found (keep BM)'))
    print('BR selected:', out['BR']['selected'], flush=True)
    TL.save('stage72_report_designs.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
