"""
Model BG (Stage 63): model Z's second stake bought on a dip OR on confirmation, whichever comes first. Training years only.

Field: market microstructure and execution (as model BF), combined with momentum confirmation ("buy-stop" entries;
trend-following practice of adding to a position only once it moves in the trade's favour). Model BF found that a limit
3% below the first buy fills on noise dips and earns +2.41% a trade, but misses the months that run straight up
(21 of 28 filled). BG adds a buy-stop above the first buy to catch those months.

Design (fixed before any result):
  Signals and first buy: model Z's (reproduced exactly in Stage 62).
  Second buy, live for 10 sessions after the first: a limit d% below the first buy's price AND a buy-stop u% above it.
    The first one touched fills (limit at min(bar open, limit); buy-stop at max(bar open, trigger)); if one 5-minute
    bar touches both, the limit is assumed to fill. If neither fills: "skip" = no second buy, "fallback" = buy at the
    close of the 10th session.
  Exits as Z: +3% target, 15% stop, 60 sessions, from the bar after the fill.
Family (8): d 3% / 1.5%  x  u 1.5% / 2.5%  x  skip / fallback.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BF (374) + BG (8).
Run (default six-stock process only): stage14_information_test.py, then stage63_dip_or_breakout.py select
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
from stage62_limit_entry import walk_from, stamp

FAMILY = [dict(d=d, u=u, mode=m, K=10) for d in (3.0, 1.5) for u in (1.5, 2.5) for m in ('skip', 'fallback')]
LOOP_TRIALS = 374


def two_sided(tape, day, b_after, lo, hi, K):
    i = tape.pos[day]; last = min(i + K, len(tape.days) - 2)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(b_after + 1 if j == i else 0, len(o)):
            if l[b] <= lo:
                return d, b, float(min(o[b], lo)), 'dip'
            if h[b] >= hi:
                return d, b, float(max(o[b], hi)), 'confirm'
    return None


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
            ref = float(tape.bars[d1][4][k1]); fills = [(d1, k1, ref, 'first')]
            f = two_sided(tape, d1, k1, ref * (1 - cfg['d'] / 100), ref * (1 + cfg['u'] / 100), cfg['K'])
            if f:
                fills.append(f)
            elif cfg['mode'] == 'fallback':
                j = min(tape.pos[d1] + cfg['K'], len(tape.days) - 2); dk = tape.days[j]; kk = len(tape.bars[dk][0]) - 1
                fills.append((dk, kk, float(tape.bars[dk][4][kk]), 'fallback'))
            for (d, b, p, leg) in fills:
                xd, px, why = walk_from(tape, d, b, p)
                rows.append(dict(signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why, leg=leg))
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'leg'])
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, first
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; make = make_fn(bench)
    out = bench.evaluate('BG', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        out['settings'][key]['legs'] = {g: dict(n=int(len(x)), G=round(float(x.ret.mean()), 3), stops=int((x.reason == 'stop').sum())) for g, x in t.groupby('leg')}
        mm = monthly(t, first, end).set_index('month').sum_gross_pct; out['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
        print('legs', key, out['settings'][key]['legs'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage63_dip_or_breakout.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
