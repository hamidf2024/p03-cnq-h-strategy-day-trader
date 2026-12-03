"""
Stage 73b: BT2 — SCORECARD-ES re-run on a corrected, signal-conditioned simulator (training years only).

Why: the Stage 73 run of BT (docs/68) used the real-rate simulator as specified in docs/67 — an unconditional block
bootstrap plus a slide layer at the empirical rate of XLE >= 6% falls over 2-6 sessions. Two faults made its fitness
flat (P(year passes) = 0 for every rule, including Z with 10% stops):
  1. the bootstrap starts on random days, not on model Z signal days, so the simulated stake wins ~75% of the time
     instead of the ~95% seen on real signals, and a month breaches -10% about 40% of the time;
  2. the slide definition fires about 0.75 times a month in 2020-2023 history and the bootstrap already contains those
     slides, so the layer double-counts them (the posterior rate hit the 0.5 cap, which is why the x2 prior changed nothing).
Fix (documented before running): event-anchored stationary bootstrap. Each simulated month starts the day after a real
pooled Z signal (six names) dated before the evaluated year, uses that stock's returns as the traded column and the same
dates' XLE, and continues day by day with probability 1 - 1/L (else jumps to a random pre-year day). No slide layer.
The prior axis of the family is replaced by the block length L in {10, 30}. The year 2021 has no earlier signals, so it
uses the cold-start rule (Z with 10% stops), which the report states openly.
Run: stage14_information_test.py, then stage73b_scorecard_es_event_sim.py select
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL, gate_f as GF
import stage73_latest_rl_designs as S73
from stage72_report_designs import COLS, STK, frame
from stage24_accounting import monthly

LOOP_TRIALS = 504            # through Stage 73 (464 + 40)
FAMILY = [dict(fit=f, fam=fm, L=l) for f in ('q20', 'mean2breach') for fm in ('structural', 'conditional') for l in (10, 30)]
COLD = dict(s1=10.0, s2=10.0, t2=1, d=0.0, T=3.0, stake2=True)


def sim_event(R, starts, n, L, seed, H=60):
    """starts: list of (stock, date) pooled signal days inside R's index. Returns cum [n, H+1, len(COLS)]."""
    rng = np.random.default_rng(seed); T = len(R); pos = {d: i for i, d in enumerate(R.index)}
    st = [(s, pos[d]) for s, d in starts if d in pos and pos[d] + 1 < T]
    pick = rng.integers(0, len(st), n); stock = np.array([st[k][0] for k in pick]); i0 = np.array([st[k][1] + 1 for k in pick])
    idx = np.empty((n, H), int); idx[:, 0] = i0
    for h in range(1, H):
        cont = (rng.random(n) >= 1 / L) & (idx[:, h - 1] + 1 < T)
        idx[:, h] = np.where(cont, idx[:, h - 1] + 1, rng.integers(0, T, n))
    X = R[COLS].fillna(0.0).values; r = X[idx].copy()
    for s in STK:
        m = stock == s
        if m.any():
            r[m, :, 0] = R[s].fillna(0.0).values[idx[m]]
    return np.concatenate([np.zeros((n, 1, len(COLS))), np.cumsum(r, axis=1)], axis=1)


def optimize(R, starts, cfg, seed):
    import cma
    sims = [sim_event(R, starts, 700, cfg['L'], seed * 100 + j) for j in range(4)]
    dim = 5 if cfg['fam'] == 'structural' else 7

    def fit_th(th):
        ps, br = zip(*[S73.p_pass_from_months(S73.sim_rule(c, th), 300, j) for j, c in enumerate(sims)])
        return float(np.quantile(ps, 0.2) if cfg['fit'] == 'q20' else np.mean(ps) - 2 * np.mean(br))
    es = cma.CMAEvolutionStrategy([0.0] * dim, 1.0, {'popsize': 8, 'maxiter': 25, 'seed': seed + 1, 'verbose': -9})
    es.optimize(lambda z: -fit_th(S73.bt_decode(z, cfg['fam'])))
    th = S73.bt_decode(es.result.xbest, cfg['fam'])
    refs = {'Z10': COLD, 'P1': dict(s1=10, s2=10, T=3, stake2=False), 'LAD10': dict(s1=10, s2=10, t2=1, d=0, T=3, lad=True)}
    c0 = sims[0]; z10 = S73.sim_rule(c0, COLD)
    return dict(theta={k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in th.items()}, fitness=round(-float(es.result.fbest), 4),
                ref_fitness={k: round(fit_th(v), 4) for k, v in refs.items()},
                sim_calibration=dict(Z10_month_ge5=round(float((z10 >= 5).mean()), 3), Z10_month_breach=round(float((z10 < -10).mean()), 3), events=len(starts)))


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; bank = S73.Bank(bench); out = {}
    pooled = sorted((s, pd.Timestamp(d)) for s in STK for d in bank.days(s))
    theta = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        for y in (2021, 2022, 2023):
            starts = [(s, d) for s, d in pooled if d < pd.Timestamp(f'{y}-01-01')]
            theta[(key, y)] = optimize(bank.real.history(y), starts, cfg, seed=y) if len(starts) >= 20 else dict(theta=COLD, cold_start=True, events=len(starts))
        print('BT2', key, {y: theta[(key, y)] for y in (2021, 2022, 2023)}, flush=True)

    def make(cfg, s, buys):
        key = json.dumps(cfg, sort_keys=True); rows = []
        for sd in bank.days(s):
            rows += S73.bt_real(bank, s, sd, buys, theta[(key, max(2021, pd.Timestamp(sd).year))]['theta'])
        return frame(rows), bench.sig[s][1]
    out['BT2'] = bench.evaluate('BT2', FAMILY, make, len(FAMILY), kind='change')
    out['BT2']['theta_by_year'] = {f'{k}|{y}': v for (k, y), v in theta.items()}
    first = bench.sig['CNQ'][1]; end = bench.b.end['CNQ']
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000'); mm = monthly(t, first, end).set_index('month').sum_gross_pct
        out['BT2']['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
    print('BT2 july', {k: v['july_2021'] for k, v in out['BT2']['settings'].items()}, flush=True)
    TL.save('stage73b_scorecard_es_event_sim.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
