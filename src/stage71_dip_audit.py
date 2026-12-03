"""
Stage 71: dip audit of model Z's training signals (docs/64, step 1). Training years only. Not a model: a descriptive check.

Question: at the close of session 1 and session 2 after a signal, did July 2021 look different from the dips that
recovered? If not, no design that acts on early information can tell the slide apart (docs/64: ceiling about 0.62).

For each CNQ signal of model Z (2021-2023), at the closes of sessions 1, 2 and 3 after the signal day:
  cnq    : CNQ return from the signal-day close (%)
  xle    : XLE return over the same window (%)
  rel    : cnq - beta * xle, beta = 60-session OLS beta of CNQ on XLE before the signal
  breadth: number of the five peers (SU, CVE, IMO, XOM, CVX) below their signal-day close
  usO    : USO return over the same window (%)
  min_low: lowest CNQ 5-minute low so far vs the signal-day close (%)
Outcome: the signal's two Z stakes summed (month contribution), and whether any stake was stopped.
Output: results/experiments/stage71_dip_audit.json (no prices; returns in % only).
"""
import json
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
import stage25b as B

ZC = dict(target='fix3', stop='fix15', be=False, decay=False)
PEERS = ['SU', 'CVE', 'IMO', 'XOM', 'CVX']


def main():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; tape = b.tapes['CNQ']; days, first = bench.sig['CNQ']
    D = {s: b.D[s] for s in ['CNQ'] + PEERS}
    for s in ('XLE', 'USO'):
        D[s] = L.daily(L.load_5min(s))
    cl = pd.DataFrame({s: d.close for s, d in D.items()}).sort_index()
    lr = np.log(cl).diff()
    z = B.campaign(tape, days, ZC, bench.atr['CNQ'], 'close+next1000')
    rows = []
    for sd in days:
        if sd not in tape.pos:
            continue
        i = tape.pos[sd]; idx = cl.index.get_loc(sd)
        win = lr.iloc[max(0, idx - 60):idx]; beta = float(np.cov(win.CNQ, win.XLE)[0, 1] / win.XLE.var()) if len(win) > 30 else 1.0
        zt = z[z.signal_day == sd]; tot = float(zt.ret.sum()); stopped = bool((zt.reason == 'stop').any())
        r = dict(signal=str(pd.Timestamp(sd).date()), total=round(tot, 2), stopped=stopped, beta=round(beta, 2))
        base = cl.loc[sd]; lows = []
        for k in (1, 2, 3):
            if idx + k >= len(cl):
                continue
            d = cl.index[idx + k]; c = cl.loc[d]
            ret = (c / base - 1) * 100
            if d in tape.pos:
                lows.append(float(tape.bars[d][3].min()))
            r[f'd{k}'] = dict(cnq=round(float(ret.CNQ), 2), xle=round(float(ret.XLE), 2), rel=round(float(ret.CNQ - beta * ret.XLE), 2),
                              breadth=int(sum(ret[p] < 0 for p in PEERS)), uso=round(float(ret.USO), 2),
                              min_low=round((min(lows) / base.CNQ - 1) * 100, 2) if lows else None)
        rows.append(r)
    df = pd.DataFrame([{**{k: v for k, v in r.items() if not k.startswith('d')}, **{f'{k}_{f}': r[k][f] for k in ('d1', 'd2') for f in r[k]}} for r in rows])
    print(df.sort_values('total').to_string(index=False))
    out = dict(signals=rows)
    # where does July 2021 rank among all signals on each day-1 / day-2 feature?
    jul = df[df.signal.str.startswith('2021-06') | df.signal.str.startswith('2021-07')]
    out['july_2021_rows'] = jul.to_dict('records')
    ranks = {}
    for c in [c for c in df.columns if c.startswith('d1_') or c.startswith('d2_')]:
        for _, j in jul.iterrows():
            ranks[f"{j.signal}:{c}"] = int((df[c] <= j[c]).sum())
    out['july_rank_of_28'] = ranks
    print('July 2021 rank (1 = lowest of', len(df), '):', ranks)
    TL.save('stage71_dip_audit.json', out)


if __name__ == '__main__':
    main()
