"""
Model BH (Stage 64): model Z plus extra stakes bought on dips after the signal (a dip ladder). Training years only.

Field: position scaling (scaling in / averaging down) informed by model BF's finding that model Z's post-signal dips are
mostly noise: a stake bought 3% below the first buy made +2.41% a trade with 1 stop in 21. Goal 4 needs more winning
stakes in the same month (two +3% winners give +6%). BH keeps both of Z's buys and adds limit stakes lower down, so
months with a noise dip get three or four winners. The risk is plain: in a real crash every stake is stopped.

Design (fixed before any result):
  Z unchanged: buys at the signal-day close and the next day at 10:00, +3% / 15% / 60 sessions.
  Extra stakes: limit orders at fixed depths below the signal-day close, live for 10 sessions; each fills at most once
    (first 5-minute bar whose low reaches it, at min(open, limit)); same exit as Z from the bar after the fill.
Family (4): depths {3%} / {3%, 6%} / {2%} / {2%, 4%}.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BG (382) + BH (4).
Run (default six-stock process only): stage14_information_test.py, then stage64_dip_ladder.py select
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage25b as B
from stage62_limit_entry import walk_from, stamp, limit_fill

FAMILY = [dict(depths=[3.0]), dict(depths=[3.0, 6.0]), dict(depths=[2.0]), dict(depths=[2.0, 4.0])]
LOOP_TRIALS = 382
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)


def make_fn(bench):
    def make(cfg, s, buys):
        tape = bench.b.tapes[s]; days, first = bench.sig[s]
        z = B.campaign(tape, days, ZC, bench.atr[s], buys).assign(leg='z')[['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'leg']]
        rows = []
        for sd in days:
            if sd not in tape.pos:
                continue
            i = tape.pos[sd]
            if i + 1 >= len(tape.days) - 1:
                continue
            k0 = len(tape.bars[sd][0]) - 1; ref = float(tape.bars[sd][4][k0])
            for dp in cfg['depths']:
                f = limit_fill(tape, sd, k0, ref * (1 - dp / 100), 10)
                if f:
                    d, b, p = f; xd, px, why = walk_from(tape, d, b, p)
                    rows.append(dict(signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why, leg=f'dip{dp:g}'))
        t = pd.concat([z, pd.DataFrame(rows, columns=z.columns)], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, first
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; make = make_fn(bench)
    out = bench.evaluate('BH', FAMILY, make, len(FAMILY), kind='change', label=lambda c: json.dumps(c))
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg); t, _ = make(cfg, 'CNQ', 'close+next1000')
        out['settings'][key]['legs'] = {g: dict(n=int(len(x)), G=round(float(x.ret.mean()), 3), stops=int((x.reason == 'stop').sum())) for g, x in t.groupby('leg')}
        mm = monthly(t, first, end).set_index('month').sum_gross_pct; out['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
        print('legs', key, out['settings'][key]['legs'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage64_dip_ladder.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
