"""
Model AI (Stage 37): a sequential campaign with a monthly loss budget. Training years only.

One $1,000 trade at a time. On any day the forecast (model R, trailing rank) is at least q and CNQ's price regime is at
least 20 sessions old, buy at the close; sell at +T%, at the stop, or after 60 sessions; after an exit the next strong
day may buy again. The stop of each new trade is the month's remaining loss budget:
    stop = min(15%, budget + profit already closed in the month)      (the month cannot lose more than the budget)
and no trade is opened when that stop would be under 3%. With the +5% lock on, no new trade once the month's closed
trades add up to +5%. Trades are counted in the month they open (as in every stage).
Pre-registered family (24): target 2.5% / 3% / 4% x budget 10% / 8% x lock on / off x q 0.5 / 0.7.
Scored with stage30_lib (gates A-F; B: profit per trade above model Z's in every training year).
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL
from stage26_eia_engine import walk

FAMILY = [dict(T=T, budget=bg, lock=lk, q=q) for T in (2.5, 3.0, 4.0) for bg in (10.0, 8.0) for lk in (True, False) for q in (0.5, 0.7)]


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        rows, busy = [], None
        for d, v in rk.items():
            if d > end or np.isnan(v) or v < cfg['q'] or not valid.get(d, False) or d not in tape.pos or (cfg.get('regime', True) and not ages.get(d, 0) >= 20):
                continue
            if busy is not None and d <= busy:
                continue
            m = (d.year, d.month)
            closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)   # all earlier trades of the month are closed (one at a time)
            if cfg['lock'] and closed >= 5.0:
                continue
            st = min(15.0, cfg['budget'] + closed)
            if st < 3.0:
                continue
            i = tape.pos[d]
            if buys == 'close+next1000':
                ed, k = d, len(tape.bars[d][0]) - 1
            else:
                if i + 1 >= len(tape.days) - 1:
                    continue
                ed = tape.days[i + 1]; k = tape.bar_index(ed, '10:00')
            xd, px, why, e = walk(tape, ed, k, cfg['T'], st, cfg.get('hold', 60))
            rows.append(dict(signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why, stop=st)); busy = xd
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'stop'])
        return t, bench.sig[s][1]
    return make


def select():
    bench = SL.Bench30()
    out = bench.evaluate('AI', FAMILY, make_factory(bench), len(FAMILY), kind='change')
    m = make_factory(bench)
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000')
        r['per_month'] = round(len(t) / 32, 2); r['mean_stop'] = round(float(t['stop'].mean()), 2) if len(t) else None; r['exits'] = t.reason.value_counts().to_dict()
    TL.save('stage37_sequential.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
