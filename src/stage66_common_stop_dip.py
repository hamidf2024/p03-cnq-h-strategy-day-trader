"""
Model BJ (Stage 66): two stakes under one price stop, the second bought on a dip, so the month's total risk stays near
the floor. Training years only.

Field: risk budgeting / stop placement (fixed-fractional risk per idea, Van Tharp's "R"; Kaminski & Lo 2014, "When do
stop-loss rules stop losses?": stops help when returns are serially correlated). The July 2021 loss was a four-day
staircase (CNQ 17.70 to 15.37, -13%), not a jump (model BI's jump test did not flag it). Model AM put Z's two fixed-time
buys under one stop and lost winners. Models BF and BH showed that a stake bought on a dip is a good trade and that no
model Z winner fell more than 10% below its entry. BJ sets ONE stop price for the signal, S% below the signal-day close;
the first stake is bought at that close and the second only on a dip of d%, so its distance to the same stop is only
S - d. Total risk if both are stopped: S + (S - d).

Design (fixed before any result):
  Signals: model Z's. Stake 1 at the signal-day close. Stake 2: limit d% below the signal-day close, live 10 sessions.
  Both stakes share one stop price = signal-day close x (1 - S/100); each has its own +3% target from its own fill;
  60 sessions.
Family (6): (S, d) = (7, 4) [risk 10%], (8, 4) [12%], (8, 5) [11%], (10, 5) [15%], (6, 3) [9%], (7, 3) [11%].
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BI (394) + BJ (6).
Run (default six-stock process only): stage14_information_test.py, then stage66_common_stop_dip.py select
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
from stage62_limit_entry import stamp, limit_fill

FAMILY = [dict(S=s, d=d) for (s, d) in ((7.0, 4.0), (8.0, 4.0), (8.0, 5.0), (10.0, 5.0), (6.0, 3.0), (7.0, 3.0))]
LOOP_TRIALS = 394
HOLD, TGT = 60, 3.0


def walk_price(tape, day, b0, e, stop_px):
    i = tape.pos[day]; tp = e * (1 + TGT / 100); last = min(i + HOLD, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(b0 + 1 if j == i else 0, len(o)):
            if l[b] <= stop_px:
                return d, min(o[b], stop_px), 'stop'
            if h[b] >= tp:
                return d, max(o[b], tp), 'target'
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time'


def make_fn(bench):
    def make(cfg, s, buys):
        tape = bench.b.tapes[s]; days, first = bench.sig[s]; rows = []
        for sd in days:
            if sd not in tape.pos:
                continue
            i = tape.pos[sd]
            if i + 1 >= len(tape.days) - 1:
                continue
            if buys == 'close+next1000':
                d1, k1 = sd, len(tape.bars[sd][0]) - 1
            else:
                d1 = tape.days[i + 1]; k1 = tape.bar_index(d1, '10:00')
            ref = float(tape.bars[d1][4][k1]); stop_px = ref * (1 - cfg['S'] / 100)
            fills = [(d1, k1, ref, 'first')]
            f = limit_fill(tape, d1, k1, ref * (1 - cfg['d'] / 100), 10)
            if f:
                fills.append((f[0], f[1], f[2], 'dip'))
            for (d, b, p, leg) in fills:
                if p <= stop_px:
                    continue
                xd, px, why = walk_price(tape, d, b, p, stop_px)
                rows.append(dict(signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why, leg=leg))
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'leg'])
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, first
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; make = make_fn(bench)
    out = bench.evaluate('BJ', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        out['settings'][key]['legs'] = {g: dict(n=int(len(x)), G=round(float(x.ret.mean()), 3), stops=int((x.reason == 'stop').sum())) for g, x in t.groupby('leg')}
        mm = monthly(t, first, end).set_index('month').sum_gross_pct; out['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
        print('legs', key, out['settings'][key]['legs'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage66_common_stop_dip.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
