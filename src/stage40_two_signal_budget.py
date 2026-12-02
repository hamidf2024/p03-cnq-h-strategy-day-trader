"""
Model AL (Stage 40): the monthly loss-budget engine of model AI fed by two different signals. Training years only.

Model AI held the -10% floor but found only about 1.4 good trades a month from model R's forecast. AL adds a second,
largely independent source of entries: CNQ's lag behind oil. A Kalman filter tracks CNQ's daily beta to USO; the sum of
the last 20 one-step prediction errors, scaled by their 60-day spread, measures how far CNQ has fallen behind (or run
ahead of) oil. Its negative was the strongest forecast signal of the project (rank correlation 0.40 with the next 20
sessions, Stage 15). Trailing rank of that score = the "oil-lag" signal. The Kalman variances are set from data before
each walk-forward year, as in Stage 15.
Engine (model AI): one $1,000 trade at a time, bought at the close of a signal day; target T, stop = min(15%, 10% + the
month's closed profit), no trade under a 3% stop, no new trade once the month is up 5%; time limit `hold` sessions.
Pre-registered family (24): signal oil-lag only / model R or oil-lag / model R and oil-lag (model R side with its settled-
regime filter) x threshold 0.5 / 0.7 (both signals) x target 2.5% / 3% x time limit 60 / 20.
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, stage20_lib as TL
import stage30_lib as SL
from stage26_eia_engine import walk
from stage15_others import kalman_beta

FAMILY = [dict(signal=sg, q=q, T=T, hold=h) for sg in ('K', 'R|K', 'R&K') for q in (0.5, 0.7) for T in (2.5, 3.0) for h in (60, 20)]


def oil_lag_rank(bench, s):
    b = bench.b; cal = b.cal
    y = np.log(b.D[s].close).reindex(cal).diff(); x = np.log(b.D['USO'].close).reindex(cal).diff(); parts = []
    for yr in sorted(set(cal.year)):
        start = cal[cal.year == yr][0]; m = (cal < start) & y.notna().values & x.notna().values
        if m.sum() < 60:
            continue
        ols = np.polyfit(x.values[m], y.values[m], 1)[0]; r = float(np.var(y.values[m] - ols * x.values[m]))
        be, e = kalman_beta(y.values, x.values, r * 1e-3, r); e.index = cal
        sc = -(e.rolling(20).sum() / (e.rolling(60).std() * np.sqrt(20)))
        parts.append(sc[sc.index.year == yr])
    return P.trailing_rank(pd.concat(parts).sort_index())


def make_factory(bench):
    b = bench.b; cache = {}

    def make(cfg, s, buys):
        if s not in cache:
            cache[s] = oil_lag_rank(bench, s)
        rk_k = cache[s]; rk_r = b.rank((s, 'REF'), b.ref[s]); tape = b.tapes[s]; valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        rows, busy = [], None
        for d in tape.days:
            if d > end or not valid.get(d, False):
                continue
            r_ok = (rk_r.get(d, np.nan) >= cfg['q']) and ages.get(d, 0) >= 20
            k_ok = rk_k.get(d, np.nan) >= cfg['q']
            ok = {'K': k_ok, 'R|K': r_ok or k_ok, 'R&K': r_ok and k_ok}[cfg['signal']]
            if not ok or (busy is not None and d <= busy):
                continue
            m = (d.year, d.month); closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)
            if closed >= 5.0:
                continue
            st = min(15.0, 10.0 + closed)
            if st < 3.0:
                continue
            i = tape.pos[d]
            if buys == 'close+next1000':
                ed, k = d, len(tape.bars[d][0]) - 1
            else:
                if i + 1 >= len(tape.days) - 1:
                    continue
                ed = tape.days[i + 1]; k = tape.bar_index(ed, '10:00')
            xd, px, why, e = walk(tape, ed, k, cfg['T'], st, cfg['hold'])
            rows.append(dict(signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why, src='R' if r_ok else 'K')); busy = xd
        return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'src']), bench.sig[s][1]
    return make


def select():
    bench = SL.Bench30(); m = make_factory(bench)
    rk = oil_lag_rank(bench, 'CNQ'); fwd = bench.b.p14[bench.b.p14.stock == 'CNQ'].set_index('date').fwd20
    w = rk.index >= '2021-01-01'; ic = float(rk[w].corr(fwd.reindex(rk.index)[w], method='spearman'))
    rr = bench.b.rank(('CNQ', 'REF'), bench.b.ref['CNQ']); corr_rk = float(rk.corr(rr.reindex(rk.index), method='spearman'))
    print(f'oil-lag rank: IC with next 20 sessions {ic:.3f}; rank correlation with model R signal {corr_rk:.3f}', flush=True)
    out = bench.evaluate('AL', FAMILY, m, len(FAMILY), kind='change')
    out['oil_lag_signal'] = dict(ic_20d_2021_2023=round(ic, 3), corr_with_modelR_rank=round(corr_rk, 3))
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2)
        r['by_source'] = {sname: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for sname, g in t.groupby('src')} if len(t) else {}
    TL.save('stage40_two_signal_budget.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
