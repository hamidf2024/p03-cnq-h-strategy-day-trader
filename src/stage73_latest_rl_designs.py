"""
Stage 73: five new RL designs from the latest-RL research review (docs/67). Training years only.

  BT  SCORECARD-ES    CMA-ES (Hansen; Salimans ES; Mania ARS) on the yearly goal-4 pass probability itself
  BU  PRIOR-ENSEMBLE  bootstrap ensemble with randomized priors (Osband 2016/2018; REDQ; SAC-N/EDAC), real events only
  BV  CONFORMAL-DIAL  start-safe aggressiveness dial with Conformal Decision Theory (Lekeufack 2023) and CRC init
  BW  ESPER-CLONE     outcome-conditioned stake-mode selection with cluster-average labels (Paster 2022; RvS)
  BX  DPT-YEAR        in-context policy meta-trained on simulated signal-years (Decision-Pretrained Transformer /
                      Algorithm Distillation), as a small MLP over the in-context history (documented simplification)

Shared infrastructure (docs/67 "fixes Stage 72's two mistakes"):
  * every stake carries a stop of 10% or less (a single stopped stake cannot breach the floor);
  * real-rate simulator: block bootstrap of joint daily returns of the six oil names + XLE/XOP/USO from data before the
    evaluated year; the slide layer's monthly rate is a draw from the Beta posterior of the EMPIRICAL count of sector
    slides (XLE down >= 6% over 2-6 sessions) in that history; never oversampled for training;
  * pooled event bank of model Z signals on the six names with full-information outcomes from the 5-minute bars;
  * strict validation: models used for a month are fitted only on data/outcomes before it; July 2021 is a strict test.
Simplifications versus docs/67 are listed in docs/68 (daily-resolution simulator, decisions at daily closes, MLP in
place of a transformer for BX, a reduced CMA-ES budget).
Run (default six-stock process only): stage14_information_test.py, then stage73_latest_rl_designs.py select
"""
import json, os, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
from stage62_limit_entry import stamp, limit_fill
from stage72_report_designs import Real, sim_months, COLS, STK, frame
from stage24_accounting import monthly

LOOP_TRIALS = 464           # loop through Stage 72 (436 + 28 configurations)
H, HOLD = 60, 60
P_SIG = 28 / 36             # share of months with a signal (training record)


# ---------------------------------------------------------------- real 5-minute walks ------------------------------
def walk_tp(tape, day, b0, e, T, stop_px):
    i = tape.pos[day]; tp = e * (1 + T / 100); last = min(i + HOLD, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(b0 + 1 if j == i else 0, len(o)):
            if l[b] <= stop_px:
                return d, min(o[b], stop_px), 'stop'
            if h[b] >= tp:
                return d, max(o[b], tp), 'target'
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time'


class Bank:
    """Real trades per stock and signal for every stake mode (10% stops unless stated), cached."""
    def __init__(self, bench):
        self.bench = bench; self.real = Real(bench); self.cl = self.real.cl; self.cache = {}

    def days(self, s):
        tape = self.bench.b.tapes[s]
        return [d for d in self.bench.sig[s][0] if d in tape.pos and tape.pos[d] + 2 < len(tape.days)]

    def trade(self, s, sd, d, b, p, T=3.0, stop=10.0, stop_px=None):
        tape = self.bench.b.tapes[s]; sp = stop_px if stop_px is not None else p * (1 - stop / 100)
        xd, px, why = walk_tp(tape, d, b, p, T, sp)
        return dict(stock=s, signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, entry_price=p, ret=(px / p - 1) * 100, reason=why)

    def modes(self, s, sd, buys):
        key = (s, sd, buys)
        if key in self.cache:
            return self.cache[key]
        tape = self.bench.b.tapes[s]; i = tape.pos[sd]
        if buys == 'close+next1000':
            d1, k1 = sd, len(tape.bars[sd][0]) - 1; d2 = tape.days[i + 1]; k2 = tape.bar_index(d2, '10:00')
        else:
            d1 = tape.days[i + 1]; k1 = tape.bar_index(d1, '10:00'); d2, k2 = d1, tape.bar_index(d1, '13:00')
        ref = float(tape.bars[d1][4][k1]); dc = tape.days[i + 1]; kc = len(tape.bars[dc][0]) - 1; pc = float(tape.bars[dc][4][kc])
        m = dict(s1=self.trade(s, sd, d1, k1, ref), n10=self.trade(s, sd, d2, k2, float(tape.bars[d2][4][k2])), s1c=self.trade(s, sd, dc, kc, pc))
        dd1 = max(0.0, (1 - pc / ref) * 100); m['s1c_budget'] = self.trade(s, sd, dc, kc, pc, stop=max(2.0, 10.0 - dd1))
        for dp in (3.0, 6.0):
            f = limit_fill(tape, d1, k1, ref * (1 - dp / 100), 10)
            m[f'dip{dp:g}'] = self.trade(s, sd, *f) if f else None
            m[f'dip{dp:g}_budget'] = self.trade(s, sd, *f, stop=10.0 - dp) if f else None
        m['ref'] = ref; m['d1'] = d1
        self.cache[key] = m
        return m

    def profile(self, s, sd, buys, prof):
        m = self.modes(s, sd, buys)
        if prof == 'skip':
            return []
        out = [m['s1']]
        if prof in ('Z10', 'LAD10', 'Z10x', 'LAD10x'):
            out.append(m['n10'])
        if prof in ('LAD10', 'LAD10x', 'ladder'):
            out += [x for x in (m['dip3'], m['dip6']) if x]
        if prof == 'S1C':
            out.append(m['s1c'])
        if prof == 'a1':
            out += [m['dip3_budget']] if m['dip3_budget'] else []
        if prof == 'a2':
            out.append(m['s1c_budget'])
        if prof.endswith('x'):
            out = self.exit_at_session1(s, sd, out)
        return out

    def exit_at_session1(self, s, sd, trades):
        """Exit all open stakes at the session-1 close if the month is marked below zero there."""
        idx = self.cl.index.get_loc(sd); d = self.cl.index[idx + 1]; px = float(self.cl.loc[d, s]); M = 0.0
        for t in trades:
            if t['entry_date'] <= d:
                M += t['ret'] if t['exit_date'] <= d else (px / t['entry_price'] - 1) * 100
        if M >= 0:
            return trades
        out = []
        for t in trades:
            if t['entry_date'] > d:
                continue
            t = dict(t)
            if t['exit_date'] > d:
                t.update(exit_date=d, ret=(px / t['entry_price'] - 1) * 100, reason='s1exit')
            out.append(t)
        return out

    def features(self, s, sd, k):
        """Pre-decision features at the close of session k after the signal (k = 0: signal close)."""
        cl = self.cl; idx = cl.index.get_loc(sd); base = cl.iloc[idx]; now = cl.iloc[idx + k]; prev5 = cl.iloc[max(0, idx - 5)]
        lr = np.log(cl['XLE']).diff(); vol = lr.iloc[max(0, idx - 20):idx].std() * 100
        f = [float((base['XLE'] / prev5['XLE'] - 1) * 100), float((base['USO'] / prev5['USO'] - 1) * 100), float(vol)]
        if k > 0:
            others = [p for p in STK if p != s][:5]
            f += [float((now[s] / base[s] - 1) * 100), float((now['XLE'] / base['XLE'] - 1) * 100), float((now['XOP'] / base['XOP'] - 1) * 100),
                  float((now['USO'] / base['USO'] - 1) * 100), float(sum((now[p] / base[p] - 1) <= -0.03 for p in others))]
        return np.nan_to_num(np.array(f))


def month_cat(tot, floor=-10.0):
    return 0 if tot >= 5 else (3 if tot < floor else (2 if tot < 0 else 1))


# ---------------------------------------------------------------- real-rate simulator ------------------------------
def slide_posterior(R):
    x = R['XLE'].fillna(0).values; T = len(x); cnt = 0; i = 0
    while i < T - 6:
        hit = any(x[i:i + du].sum() <= np.log(0.94) for du in range(2, 7))
        if hit:
            cnt += 1; i += 10
        else:
            i += 1
    months = max(T / 21, 1)
    return 1 + cnt, 1 + months - cnt, cnt


def rrs(R, n, seed, mult=1.0):
    a, b, cnt = slide_posterior(R); rng = np.random.default_rng(seed); p = min(rng.beta(a, b) * mult, 0.5)
    cum, slide = sim_months(R, n=n, ps_rng=(p, p), seed=seed)
    return cum, slide, p


def exits_vec(C, e, stop, T):
    """C [n, H+1] price paths (C[:,0] = 1); e entry index (-1 = none). Close-level exits. Returns ret %, exit idx."""
    n = len(C); ret = np.zeros(n); ex = np.full(n, -1); ok = e >= 0
    if not ok.any():
        return ret, ex
    ee = np.where(ok, e, 0); P = C[np.arange(n), ee][:, None]; rel = C / P - 1
    t = np.arange(C.shape[1])[None, :]; valid = (t > ee[:, None])
    hit = valid & ((rel >= T / 100) | (rel <= -stop / 100))
    first = np.where(hit.any(1), hit.argmax(1), C.shape[1] - 1)
    r = rel[np.arange(n), first]; r = np.where(r >= T / 100, T / 100, r)
    ret[ok] = r[ok] * 100; ex[ok] = first[ok]
    return ret, ex


def sim_rule(cum, th):
    """Month totals under a parametric rule th (dict) on simulated paths."""
    C = np.exp(cum[:, :, 0]); X = np.exp(cum[:, :, COLS.index('XLE')]) - 1; n = len(C)
    r1, x1 = exits_vec(C, np.zeros(n, int), th['s1'], th['T'])
    stakes = [(np.zeros(n, int), r1, x1)]
    t2 = int(th.get('t2', 1))
    if th.get('stake2', True):
        if th.get('d', 0) <= 0.05:
            e2 = np.full(n, max(1, t2))
        else:
            win = C[:, max(1, t2):max(1, t2) + 11] <= 1 - th['d'] / 100
            e2 = np.where(win.any(1), win.argmax(1) + max(1, t2), -1)
        r2, x2 = exits_vec(C, e2, th['s2'], th['T']); stakes.append((e2, r2, x2))
    if th.get('lad', False):
        for dp in (3.0, 6.0):
            win = C[:, 1:11] <= 1 - dp / 100; e = np.where(win.any(1), win.argmax(1) + 1, -1)
            r, x = exits_vec(C, e, th['s2'], th['T']); stakes.append((e, r, x))
    if th.get('B') is not None:
        B, xc = th['B'], th['x']
        for k in range(1, int(th.get('kmax', 10)) + 1):
            M = np.zeros(n)
            for e, r, x in stakes:
                on = (e >= 0) & (e <= k); done = on & (x <= k); live = on & (x > k)
                M[done] += r[done]; M[live] += (C[live, k] / C[live, e[live]] - 1) * 100
            fire = ((M < -B) if B == 0 else (M <= -B)) & (X[:, k] <= xc / 100)
            for j in range(0 if th.get('all') else 1, len(stakes)):
                e, r, x = stakes[j]; live = fire & (e >= 0) & (e <= k) & (x > k)
                r[live] = (C[live, k] / C[live, e[live]] - 1) * 100; x[live] = k
                late = fire & (e > k); r[late] = 0.0; e[late] = -1
    return sum(r for _, r, _ in stakes)


def p_pass_from_months(tot, n_years=500, seed=0):
    rng = np.random.default_rng(seed); m = rng.choice(tot, (n_years, 12)); has = rng.random((n_years, 12)) < P_SIG
    m = np.where(has, m, 0.0)
    ok = ((m >= 5).sum(1) >= 8) & ((m < -10).sum(1) == 0) & ((m < 0).sum(1) <= 2)
    return float(ok.mean()), float(((m < -10).sum(1) > 0).mean())


# ---------------------------------------------------------------- BT SCORECARD-ES ----------------------------------
BT_FAMILY = [dict(fit=f, fam=fm, prior=p) for f in ('q20', 'mean2breach') for fm in ('structural', 'conditional') for p in (1.0, 2.0)]


def bt_decode(z, fam):
    s = 1 / (1 + np.exp(-np.asarray(z)))
    th = dict(s1=6 + 4 * s[0], s2=3 + 7 * s[1], t2=1 if s[2] < 0.5 else 2, d=3 * s[3], T=2.5 + 1.5 * s[4], stake2=True)
    if fam == 'conditional':
        th.update(B=6 + 4 * s[5], x=-6 + 4 * s[6])
    return th


def bt_optimize(R, cfg, seed):
    import cma
    sims = [rrs(R, 700, seed * 100 + j, cfg['prior']) for j in range(4)]
    dim = 5 if cfg['fam'] == 'structural' else 7

    def fitness(z):
        th = bt_decode(z, cfg['fam']); ps, br = zip(*[p_pass_from_months(sim_rule(c, th), 300, j) for j, (c, _, _) in enumerate(sims)])
        return -(np.quantile(ps, 0.2) if cfg['fit'] == 'q20' else np.mean(ps) - 2 * np.mean(br))
    es = cma.CMAEvolutionStrategy([0.0] * dim, 1.0, {'popsize': 8, 'maxiter': 2 if SMOKE else 25, 'seed': seed + 1, 'verbose': -9})
    es.optimize(fitness)
    zb = es.result.xbest; th = bt_decode(zb, cfg['fam'])
    zs = bt_decode(np.zeros(dim), cfg['fam'])
    ref = {'Z10': dict(s1=10, s2=10, t2=1, d=0, T=3, stake2=True), 'P1': dict(s1=10, s2=10, T=3, stake2=False)}
    return dict(theta={k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in th.items()}, fitness=round(-float(es.result.fbest), 4),
                ref_fitness={k: round(-fitness_th(v, sims, cfg), 4) for k, v in ref.items()})


def fitness_th(th, sims, cfg):
    ps, br = zip(*[p_pass_from_months(sim_rule(c, th), 300, j) for j, (c, _, _) in enumerate(sims)])
    return -(np.quantile(ps, 0.2) if cfg['fit'] == 'q20' else np.mean(ps) - 2 * np.mean(br))


def bt_real(bank, s, sd, buys, th):
    """Apply a frozen rule on the real 5-minute tapes."""
    tape = bank.bench.b.tapes[s]; m = bank.modes(s, sd, buys); i = tape.pos[sd]; ref = m['ref']; d1 = m['d1']
    k1 = len(tape.bars[d1][0]) - 1 if buys == 'close+next1000' else tape.bar_index(d1, '10:00')
    tr = [bank.trade(s, sd, d1, k1, ref, T=th['T'], stop=th['s1'])]
    t2 = int(th['t2']); dt = tape.days[min(i + t2, len(tape.days) - 2)]; kt = len(tape.bars[dt][0]) - 1
    if th['d'] <= 0.05:
        tr.append(bank.trade(s, sd, dt, kt, float(tape.bars[dt][4][kt]), T=th['T'], stop=th['s2']))
    else:
        f = limit_fill(tape, dt, kt, ref * (1 - th['d'] / 100), 10)
        if f:
            tr.append(bank.trade(s, sd, *f, T=th['T'], stop=th['s2']))
    if th.get('B') is not None:
        cl = bank.cl; idx = cl.index.get_loc(sd)
        for k in range(1, 11):
            if idx + k >= len(cl):
                break
            d = cl.index[idx + k]; px = float(cl.loc[d, s]); M = 0.0
            for t in tr:
                if t['entry_date'] <= d:
                    M += t['ret'] if t['exit_date'] <= d else (px / t['entry_price'] - 1) * 100
            xle = float(cl.loc[d, 'XLE'] / cl.iloc[idx]['XLE'] - 1) * 100
            if M <= -th['B'] and xle <= th['x']:
                out = [tr[0]]
                for t in tr[1:]:
                    if t['entry_date'] > d:
                        continue
                    t = dict(t)
                    if t['exit_date'] > d:
                        t.update(exit_date=d, ret=(px / t['entry_price'] - 1) * 100, reason='budget')
                    out.append(t)
                tr = out; break
    return tr


# ---------------------------------------------------------------- BU PRIOR-ENSEMBLE --------------------------------
BU_FAMILY = [dict(chk=c, pess=p, beta=b) for c in ('s1', 's1s2') for p in ('redq', 'p10') for b in (0.0, 1.0)]


class Ensemble:
    def __init__(self, X, y, groups, beta, n=30, seed=0):
        from sklearn.ensemble import GradientBoostingRegressor
        rng = np.random.default_rng(seed); self.models = []; ug = np.unique(groups)
        self.mu, self.sd = X.mean(0), X.std(0) + 1e-9
        Z = (X - self.mu) / self.sd
        for m in range(n):
            pick = rng.choice(ug, len(ug)); idx = np.concatenate([np.where(groups == g)[0] for g in pick])
            W1 = rng.normal(0, 1, (Z.shape[1], 16)); W2 = rng.normal(0, 1, 16)
            prior = (lambda W1, W2: (lambda z: np.tanh(z @ W1) @ W2 * 2.0))(W1, W2)
            mdl = GradientBoostingRegressor(n_estimators=50, max_depth=2, learning_rate=0.1, random_state=m)
            mdl.fit(Z[idx], y[idx] - beta * prior(Z[idx])); self.models.append((mdl, prior))
        self.beta = beta; self.train_sd = np.quantile(self.preds(X).std(0), 0.9)

    def preds(self, X):
        Z = (X - self.mu) / self.sd
        return np.array([m.predict(Z) + self.beta * p(Z) for m, p in self.models])


# ---------------------------------------------------------------- BW ESPER-CLONE / BV CONFORMAL / BX DPT ----------
BV_FAMILY = [dict(eps=e, eta=h, init=i) for e in (0.10, 0.20) for h in (0.05, 0.15) for i in ('safe', 'crc')]
BV_LADDER = ['P1', 'a1', 'a2', 'Z10', 'LAD10']
BW_FAMILY = [dict(k=k, feats=f, lam=l) for k in (4, 8) for f in ('signal', 'signal+s1') for l in (2.0, 10.0)]
BW_MODES = ['P1', 'Z10', 'S1C', 'LAD10']
BX_FAMILY = [dict(ctx=c, width=w, acts=a) for c in (6, 24) for w in (1.0, 1.5) for a in ('profiles', 'profiles+exit')]
SMOKE = bool(os.environ.get('S73_SMOKE'))
if SMOKE:
    BT_FAMILY, BU_FAMILY, BV_FAMILY, BW_FAMILY, BX_FAMILY = BT_FAMILY[-1:], BU_FAMILY[-1:], BV_FAMILY[-1:], BW_FAMILY[-1:], BX_FAMILY[-1:]


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; bank = Bank(bench); out = {}
    yrs_hist = {y: bank.real.history(y) for y in (2021, 2022, 2023)}
    first = bench.sig['CNQ'][1]; end = bench.b.end['CNQ']

    # ---- BT
    bt_theta = {}
    for cfg in BT_FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        for y in (2021, 2022, 2023):
            bt_theta[(key, y)] = bt_optimize(yrs_hist[y], cfg, seed=y)
        print('BT', key, {y: bt_theta[(key, y)] for y in (2021, 2022, 2023)}, flush=True)

    def make_BT(cfg, s, buys):
        key = json.dumps(cfg, sort_keys=True); rows = []
        for sd in bank.days(s):
            rows += bt_real(bank, s, sd, buys, bt_theta[(key, max(2021, pd.Timestamp(sd).year))]['theta'])
        return frame(rows), bench.sig[s][1]
    out['BT'] = bench.evaluate('BT', BT_FAMILY, make_BT, len(BT_FAMILY), kind='change')
    out['BT']['theta_by_year'] = {f'{k}|{y}': v for (k, y), v in bt_theta.items()}

    # ---- pooled event bank (BU, BW, BV-CRC)
    events = {}
    for buys in ('close+next1000', 'next1000+next1300'):
        ev = []
        for s in STK:
            for sd in bank.days(s):
                m = bank.modes(s, sd, buys); t1 = m['s1']; t2 = m['s1c']
                tot = {p: sum(t['ret'] for t in bank.profile(s, sd, buys, p)) for p in set(BW_MODES + BV_LADDER)}
                known = max(t['exit_date'] for p in set(BW_MODES + BV_LADDER) for t in bank.profile(s, sd, buys, p))
                ev.append(dict(s=s, sd=pd.Timestamp(sd), f0=bank.features(s, sd, 0), f1=bank.features(s, sd, 1), f2=bank.features(s, sd, 2),
                               s2ret=t2['ret'], tot=tot, known=pd.Timestamp(known), month=str(pd.Timestamp(sd))[:7]))
        events[buys] = ev
    print('event bank', {b: len(v) for b, v in events.items()}, flush=True)

    # ---- BU PRIOR-ENSEMBLE
    ens_cache = {}

    def ens_for(beta, buys, sd, target):
        mkey = (beta, buys, str(sd)[:7], target)
        if mkey not in ens_cache:
            tr = [e for e in events[buys] if e['known'] < pd.Timestamp(str(sd)[:7] + '-01')]
            if len(tr) < 25:
                ens_cache[mkey] = None
            else:
                X = np.array([np.concatenate([e['f1'], [0.0]]) if target == 's2' else np.concatenate([e['f2'], [1.0]]) for e in tr])
                y = np.array([e['s2ret'] if target == 's2' else e['tot']['S1C'] for e in tr]); g = np.array([e['month'] for e in tr])
                ens_cache[mkey] = Ensemble(X, y, g, beta, n=30, seed=len(tr))
        return ens_cache[mkey]

    bu_diag = {}

    def make_BU(cfg, s, buys):
        rows = []
        for sd in bank.days(s):
            m = bank.modes(s, sd, buys); tr = [m['s1']]
            E = ens_for(cfg['beta'], buys, sd, 's2')
            if E is not None:
                P = E.preds(np.concatenate([bank.features(s, sd, 1), [0.0]])[None, :])[:, 0]
                pess = np.min(np.random.default_rng(sd.toordinal()).choice(P, 2, replace=False)) if cfg['pess'] == 'redq' else np.quantile(P, 0.1)
                if pess > 0 and P.std() < E.train_sd:
                    tr.append(m['s1c'])
                if s == 'CNQ' and buys == 'close+next1000':
                    bu_diag[(json.dumps(cfg, sort_keys=True), str(sd.date()))] = dict(pess=round(float(pess), 2), sd=round(float(P.std()), 2), sd90=round(float(E.train_sd), 2), added=len(tr) > 1)
            if cfg['chk'] == 's1s2':
                E2 = ens_for(cfg['beta'], buys, sd, 'tot')
                if E2 is not None:
                    P2 = E2.preds(np.concatenate([bank.features(s, sd, 2), [1.0]])[None, :])[:, 0]
                    if np.quantile(P2, 0.1) < -10:
                        idx = bank.cl.index.get_loc(sd); d = bank.cl.index[idx + 2]; px = float(bank.cl.loc[d, s]); kept = []
                        for t in tr:
                            if t['entry_date'] > d:
                                continue
                            t = dict(t)
                            if t['exit_date'] > d:
                                t.update(exit_date=d, ret=(px / t['entry_price'] - 1) * 100, reason='ens_exit')
                            kept.append(t)
                        tr = kept
            rows += tr
        return frame(rows), bench.sig[s][1]
    out['BU'] = bench.evaluate('BU', BU_FAMILY, make_BU, len(BU_FAMILY), kind='change')
    sd_july = [k for k in bu_diag if k[1].startswith('2021-07') or k[1].startswith('2021-06')]
    out['BU']['diagnostic'] = {f'{k[0]}|{k[1]}': v for k, v in bu_diag.items()}
    print('BU July 2021 diag', {k: bu_diag[k] for k in sd_july}, flush=True)

    # ---- BV CONFORMAL-DIAL
    def crc_init(buys, year):
        tr = [e for e in events[buys] if e['known'] < pd.Timestamp(f'{year}-01-01')]
        months = sorted({e['month'] for e in tr}); n = len(months); best = 0
        for a, p in enumerate(BV_LADDER):
            loss = [max(min(max(-e['tot'][p] / 10.0, 0.0), 1.0) for e in tr if e['month'] == mo) for mo in months]
            R = np.mean([l >= 1.0 for l in loss]) if n else 1.0
            if n and (n / (n + 1)) * R + 1 / (n + 1) <= 1 / 12:
                best = a
        return best

    def make_BV(cfg, s, buys):
        rows = []; a = 0.0; yr = None
        for sd in bank.days(s):
            if pd.Timestamp(sd).year != yr:
                yr = pd.Timestamp(sd).year; a = float(crc_init(buys, yr)) if cfg['init'] == 'crc' else 0.0
            p = BV_LADDER[int(np.clip(round(a), 0, 4))]; tr = bank.profile(s, sd, buys, p); rows += tr
            tot = sum(t['ret'] for t in tr); loss = float(np.clip(-tot / 10.0, 0, 1))
            a = float(np.clip(a + cfg['eta'] * (cfg['eps'] - loss) * 4, 0, 4))
        return frame(rows), bench.sig[s][1]
    out['BV'] = bench.evaluate('BV', BV_FAMILY, make_BV, len(BV_FAMILY), kind='change')

    # ---- BW ESPER-CLONE
    from sklearn.cluster import KMeans
    from sklearn.linear_model import LogisticRegression
    bw_cache = {}

    def bw_policy(cfg, buys, month):
        key = (json.dumps(cfg, sort_keys=True), buys, month)
        if key in bw_cache:
            return bw_cache[key]
        tr = [e for e in events[buys] if e['known'] < pd.Timestamp(month + '-01')]
        if len(tr) < 30:
            bw_cache[key] = None; return None
        X = np.array([e['f0'] if cfg['feats'] == 'signal' else np.concatenate([e['f0'], e['f1']]) for e in tr])
        mu, sdv = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sdv
        km = KMeans(n_clusters=min(cfg['k'], len(tr) // 5), n_init=5, random_state=0).fit(Z); lab = km.labels_
        choice = {}
        for c in np.unique(lab):
            idx = np.where(lab == c)[0]; best, bscore = 'P1', -1e9
            for mo in BW_MODES:
                tots = np.array([tr[i]['tot'][mo] for i in idx]); n = len(tots)
                p5 = (tots >= 5).mean(); pb = (tots < -10).mean()
                lb5 = p5 - 1.645 * np.sqrt(p5 * (1 - p5) / n); ubb = pb + 1.645 * np.sqrt(max(pb * (1 - pb), 1 / n) / n)
                sc = lb5 - cfg['lam'] * ubb
                if sc > bscore:
                    best, bscore = mo, sc
            choice[c] = best
        y = np.array([BW_MODES.index(choice[c]) for c in lab])
        if len(np.unique(y)) == 1:
            pol = (lambda m: (lambda z: np.full(len(z), m)))(int(y[0]))
        else:
            clf = LogisticRegression(max_iter=1000).fit(Z, y); pol = clf.predict
        bw_cache[key] = (mu, sdv, pol); return bw_cache[key]

    def make_BW(cfg, s, buys):
        rows = []
        for sd in bank.days(s):
            P = bw_policy(cfg, buys, str(sd)[:7])
            if P is None:
                mode = 'Z10'
            else:
                x = bank.features(s, sd, 0) if cfg['feats'] == 'signal' else np.concatenate([bank.features(s, sd, 0), bank.features(s, sd, 1)])
                mode = BW_MODES[int(P[2](((x - P[0]) / P[1])[None, :])[0])]
            rows += bank.profile(s, sd, buys, mode)
        return frame(rows), bench.sig[s][1]
    out['BW'] = bench.evaluate('BW', BW_FAMILY, make_BW, len(BW_FAMILY), kind='change')

    # ---- BX DPT-YEAR (meta-trained in-context policy; MLP over the in-context summary)
    from sklearn.neural_network import MLPClassifier
    bx_models = {}
    ACTS = {'profiles': ['skip', 'P1', 'Z10', 'LAD10'], 'profiles+exit': ['skip', 'P1', 'Z10', 'LAD10', 'Z10x', 'LAD10x']}
    TH = {'skip': None, 'P1': dict(s1=10, s2=10, T=3, stake2=False), 'Z10': dict(s1=10, s2=10, t2=1, d=0, T=3),
          'LAD10': dict(s1=10, s2=10, t2=1, d=0, T=3, lad=True), 'Z10x': dict(s1=10, s2=10, t2=1, d=0, T=3, B=0.0, x=100, kmax=1, all=True),
          'LAD10x': dict(s1=10, s2=10, t2=1, d=0, T=3, lad=True, B=0.0, x=100, kmax=1, all=True)}

    def ctx_vec(hist, ctx, acts, r, h, k):
        v = []
        for a in acts:
            cats = [c for (aa, c) in hist[-ctx:] if aa == a]; n = len(cats)
            v += [n] + [cats.count(j) / max(n, 1) for j in range(4)]
        return np.array(v + [r, h, k], float)

    def bx_train(cfg, year):
        key = (json.dumps(cfg, sort_keys=True), year)
        if key in bx_models:
            return bx_models[key]
        acts = ACTS[cfg['acts']]; R = yrs_hist[year]; rng = np.random.default_rng(year)
        Xs, ys = [], []
        for task in range(6 if SMOKE else 250):
            cum, _, _ = rrs(R, 300, 10_000 * year + task, mult=float(rng.uniform(1 / cfg['width'], cfg['width'])))
            per = {a: (np.zeros(300) if a == 'skip' else sim_rule(cum, TH[a])) for a in acts}
            q = {a: np.bincount([month_cat(t) for t in per[a]], minlength=4) / 300 for a in acts}
            hist = []; h, k = 8, 2
            for mth in range(12):
                r = 12 - mth
                # optimal action by the year DP with the task's true category probabilities
                from functools import lru_cache
                @lru_cache(None)
                def V(r, h, k):
                    if h <= 0:
                        return 1.0
                    if r == 0 or h > r:
                        return 0.0
                    return max(q[a][0] * V(r - 1, h - 1, k) + q[a][1] * V(r - 1, h, k) + (q[a][2] * V(r - 1, h, k - 1) if k > 0 else 0) for a in acts)
                sc = [q[a][0] * V(r - 1, h - 1, k) + q[a][1] * V(r - 1, h, k) + (q[a][2] * V(r - 1, h, k - 1) if k > 0 else 0) for a in acts]
                ai = int(np.argmax(sc)); Xs.append(ctx_vec(hist, cfg['ctx'], acts, r, h, k)); ys.append(ai)
                c = month_cat(per[acts[ai]][rng.integers(300)]); hist.append((acts[ai], c))
                h -= int(c == 0); k -= int(c == 2)
        mdl = MLPClassifier(hidden_layer_sizes=(64, 64), max_iter=300, random_state=0).fit(np.array(Xs), np.array(ys)) if len(set(ys)) > 1 else int(ys[0])
        bx_models[key] = (mdl, acts); return bx_models[key]

    def make_BX(cfg, s, buys):
        rows = []; hist = []
        for y in sorted({pd.Timestamp(d).year for d in bank.days(s)}):
            mdl, acts = bx_train(cfg, max(2021, y)); h, k = 8, 2
            for sd in [d for d in bank.days(s) if pd.Timestamp(d).year == y]:
                r = 12 - pd.Timestamp(sd).month + 1
                a = acts[mdl if isinstance(mdl, int) else int(mdl.predict(ctx_vec(hist, cfg['ctx'], acts, r, h, k)[None, :])[0])]
                tr = bank.profile(s, sd, buys, a); rows += tr; c = month_cat(sum(t['ret'] for t in tr))
                hist.append((a, c)); h -= int(c == 0); k -= int(c == 2)
        return frame(rows), bench.sig[s][1]
    out['BX'] = bench.evaluate('BX', BX_FAMILY, make_BX, len(BX_FAMILY), kind='change')

    # ---- per-design July 2021 and paired months against BM-like ladder (LAD with 15% stops = BH) and Z10
    def months_of(make, cfg):
        t, _ = make(cfg, 'CNQ', 'close+next1000'); return monthly(t, first, end).set_index('month').sum_gross_pct
    zt = frame(sum([bank.profile('CNQ', d, 'close+next1000', 'Z10') for d in bank.days('CNQ')], [])); z10 = monthly(zt, first, end).set_index('month').sum_gross_pct
    out['Z10_reference'] = dict(p_all_four=GF.p_year_passes(monthly(zt, first, end))['p_all_four'], july_2021=round(float(z10.get('2021-07', np.nan)), 2), months_5=int((z10 >= 5).sum()))
    print('Z10 reference', out['Z10_reference'], flush=True)
    for name, fam, mk in (('BT', BT_FAMILY, make_BT), ('BU', BU_FAMILY, make_BU), ('BV', BV_FAMILY, make_BV), ('BW', BW_FAMILY, make_BW), ('BX', BX_FAMILY, make_BX)):
        for cfg in fam:
            key = json.dumps(cfg, sort_keys=True); mm = months_of(mk, cfg)
            better = int(sum((mm.get(m, 0) >= 5 > z10.get(m, 0)) or (z10.get(m, 0) < -10 <= mm.get(m, 0)) for m in mm.index))
            worse = int(sum((z10.get(m, 0) >= 5 > mm.get(m, 0)) or (mm.get(m, 0) < -10 <= z10.get(m, 0)) for m in mm.index))
            out[name]['settings'][key].update(july_2021=round(float(mm.get('2021-07', np.nan)), 2), vs_Z10=dict(better=better, worse=worse))
        print(name, 'july/vsZ10', {k: (v['july_2021'], v['vs_Z10']) for k, v in out[name]['settings'].items()}, flush=True)
    TL.save('stage73_latest_rl_designs.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
