"""
Model AY (Stage 55): a statistical jump model regime gate on the basket. Training years only.

Field: regime models (Shu, Yu and Mulvey 2024, "Downside risk reduction using regime-switching signals: a statistical
jump model approach", arXiv 2402.05272). Their jump model (JM) clusters daily features into bull / bear states with a
penalty on every state change, which makes the states persistent; on the S&P 500 1990-2023 a 0/1 in-or-out rule halved
the maximum drawdown (-27% against -55%) with a higher Sharpe ratio than buy-and-hold or an HMM.

Design (fixed before any result):
  Basket return: the equal-weight daily return of CNQ, VLO, MPC and PSX (closes).
  Features (each day, from returns up to that day): exponentially weighted downside deviation (half-life h1) and two
    Sortino ratios (half-lives h2 and h3), standardised with the training window's mean and spread.
  Fit: two-state jump model (k-means-like alternation of centroids and a dynamic-programming state path with a penalty
    lambda per change), refitted at the start of each month on the previous 500 sessions (up to the previous close).
    The bear state is the one whose days had the lower mean basket return in the fit window.
  Online state: from the month's fit, the state path is extended day by day with the same penalty (stay unless the
    other centroid is closer by more than lambda).
  Gate on model AQ's candidate buys (CNQ model Z + one buy a month in each refiner; +3% / 15% / 60): a buy is skipped
    when the state at the previous close is bear ("all"), or only refiner buys are skipped ("refiners").
Family (8): lambda 10 / 50  x  half-lives (10, 20, 60) / (20, 40, 120)  x  gate all / refiners.
Gates as Stage 49 (trials: ledger + loop AH-AX (308) + AY (8)).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
from stage54_joint_tail_gate import entry_price

FAMILY = [dict(lam=lam, hl=hl, gate=g) for lam in (10.0, 50.0) for hl in ((10, 20, 60), (20, 40, 120)) for g in ('all', 'refiners')]
LOOP_TRIALS = 308
REFINERS = ['VLO', 'MPC', 'PSX']; STOCKS4 = ['CNQ'] + REFINERS
WIN = 500


def features(r, hl):
    h1, h2, h3 = hl
    dd = np.sqrt((r.clip(upper=0) ** 2).ewm(halflife=h1).mean())
    out = {'dd': np.log(dd + 1e-8)}
    for h in (h2, h3):
        m = r.ewm(halflife=h).mean(); d = np.sqrt((r.clip(upper=0) ** 2).ewm(halflife=h).mean())
        out[f'sortino{h}'] = m / (d + 1e-8)
    return pd.DataFrame(out).dropna()


def fit_jm(X, lam, iters=10, seed=0):
    """Two-state jump model on rows of X (standardised). Returns centroids [2, k] and the state path."""
    rng = np.random.default_rng(seed); n = len(X)
    s = (X[:, 0] > np.median(X[:, 0])).astype(int)                     # start: high downside deviation = state 1
    for _ in range(iters):
        C = np.array([X[s == k].mean(0) if (s == k).any() else X[rng.integers(n)] for k in (0, 1)])
        D = ((X[:, None, :] - C[None, :, :]) ** 2).sum(-1)              # [n, 2]
        V = D[0].copy(); back = np.zeros((n, 2), int)
        for t in range(1, n):
            stay = V; switch = V[::-1] + lam
            back[t] = np.where(stay <= switch, [0, 1], [1, 0])
            V = D[t] + np.minimum(stay, switch)
        new = np.zeros(n, int); new[-1] = int(np.argmin(V))
        for t in range(n - 1, 0, -1):
            new[t - 1] = back[t][new[t]]
        if (new == s).all():
            break
        s = new
    return C, s


def states(ret, cfg, cal):
    """Bear flag for each day in cal (decided at that day's close, from data up to that day)."""
    F = features(ret, cfg['hl']); bear = {}
    months = sorted({(d.year, d.month) for d in cal})
    for (y, m) in months:
        mdays = [d for d in cal if d.year == y and d.month == m]
        hist = F[F.index < mdays[0]].iloc[-WIN:]
        if len(hist) < 200:
            continue
        mu, sd = hist.mean(), hist.std().replace(0, 1)
        X = ((hist - mu) / sd).values; C, s = fit_jm(X, cfg['lam'])
        r_hist = ret.reindex(hist.index).values
        bear_k = int(np.argmin([np.nanmean(r_hist[s == k]) if (s == k).any() else np.inf for k in (0, 1)]))
        cur = s[-1]
        for d in mdays:
            if d not in F.index:
                continue
            x = ((F.loc[d] - mu) / sd).values; dist = ((C - x) ** 2).sum(1)
            if dist[1 - cur] + cfg['lam'] < dist[cur]:
                cur = 1 - cur
            bear[d] = bool(cur == bear_k)
    return bear


def select():
    import stage30_lib as SL, stage25b as B
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    tapes = {'CNQ': b.tapes['CNQ'], **{s: add48[s]['tape'] for s in REFINERS}}
    closes = pd.DataFrame({s: pd.Series({d: float(tp.bars[d][4][-1]) for d in tp.days}) for s, tp in tapes.items()}).sort_index()[STOCKS4]
    ret = np.log(closes).diff().mean(axis=1, skipna=True).dropna()
    zc = dict(target='fix3', stop='fix15', be=False, decay=False); cols = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']

    def candidates(buys, drop=None):
        z = B.campaign(b.tapes['CNQ'], bench.sig['CNQ'][0], zc, bench.atr['CNQ'], buys).assign(stock='CNQ')[cols]
        t = pd.concat([z] + [add45[(s, False, 'one', 15, buys)][cols] for s in REFINERS if s != drop], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)
    cal = list(closes.index)

    def gated(t, bear, g):
        prev = {d: cal[i - 1] for i, d in enumerate(cal) if i > 0}
        keep = []
        for _, c in t.iterrows():
            is_bear = bear.get(prev.get(c.entry_date), False)
            keep.append(not (is_bear and (g == 'all' or c.stock != 'CNQ')))
        return t[np.array(keep, bool)]
    base = candidates('close+next1000'); shift = candidates('next1000+next1300')
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=[{**c, 'hl': list(c['hl'])} for c in FAMILY], references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    cache = {}
    for cfg in FAMILY:
        k2 = (cfg['lam'], cfg['hl'])
        if k2 not in cache:
            cache[k2] = states(ret, cfg, cal)
        bear = cache[k2]; key = json.dumps({**cfg, 'hl': list(cfg['hl'])}, sort_keys=True)
        t = gated(base, bear, cfg['gate'])
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        bd = [d for d, v in bear.items() if v and first <= d <= end]; row['bear_days'] = len(bd)
        row['bear_on_2021_07'] = [str(d.date()) for d in bd if d.year == 2021 and d.month in (6, 7)][:10]
        sk = base[~base.index.isin(t.index)]; row['skipped'] = dict(n=int(len(sk)), G=round(float(sk.ret.mean()), 3) if len(sk) else None)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        loo = {s: GF.p_year_passes(monthly(gated(candidates('close+next1000', s), bear, cfg['gate']), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = gated(shift, bear, cfg['gate']); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AY {key:58s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | bear days {row['bear_days']} skipped {row['skipped']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage55_jump_model_gate.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
