"""
Model AP (Stage 44): fresh-signal entries. Training years only.

In models AN and AO the first buy on a month's first strong day won every time (18/18, 22/22), but only about 0.7
times a month. Is the edge the calendar (first strong day of the month) or the freshness of the signal (the forecast
has just turned strong)? AP buys on every FRESH crossing: model R's forecast rank is at least L today and was below L
on each of the previous m sessions (price regime at least 20 sessions old, as in model Z). A crossing can happen more
than once a month, or not at all.

Engine (model AI's): one $1,000 buy at a time, at the close of the crossing day; target T; stop = min(15%, 10% + the
month's closed profit); no buy with a stop under 3%; with the lock on, no new buy once the month is up 5%; time limit
60 sessions. A crossing while a buy is open is skipped.
Pre-registered family (16): level L 0.5 / 0.6 x below for m 1 / 3 sessions x target 3% / 3.5% x lock on / off.
Trials: ledger + loop families AH-AO (152) + AP (16).
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL
from stage26_eia_engine import walk

FAMILY = [dict(L=L, m=m, T=T, lock=lk) for L in (0.5, 0.6) for m in (1, 3) for T in (3.0, 3.5) for lk in (True, False)]
LOOP_TRIALS = 152


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        vals = rk.values; idx = rk.index; rows, busy = [], None
        for n, d in enumerate(idx):
            v = vals[n]
            if n < cfg['m'] or d > end or np.isnan(v) or v < cfg['L'] or not valid.get(d, False) or d not in tape.pos or not ages.get(d, 0) >= 20:
                continue
            prev = vals[n - cfg['m']:n]
            if np.isnan(prev).any() or (prev >= cfg['L']).any():
                continue
            if busy is not None and d <= busy:
                continue
            m = (d.year, d.month); closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)
            if cfg['lock'] and closed >= 5.0:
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
            xd, px, why, e = walk(tape, ed, k, cfg['T'], st, 60)
            rows.append(dict(signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why, stop=st,
                             first_of_month=bool(d in set(bench.sig[s][0])))); busy = xd
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'stop', 'first_of_month'])
        return t, bench.sig[s][1]
    return make


def select():
    bench = SL.Bench30(); m = make_factory(bench)
    out = bench.evaluate('AP', FAMILY, m, LOOP_TRIALS + len(FAMILY), kind='change')
    out['n_trials_note'] = 'ledger total + loop families AH-AO (152) + AP (16)'
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2); r['exits'] = t.reason.value_counts().to_dict()
        r['by_first_of_month'] = {str(f): dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for f, g in t.groupby('first_of_month')} if len(t) else {}
    TL.save('stage44_fresh_signal.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
