"""
Model AH (Stage 36): a two-sided campaign. Training years only (data copies cut at 2023-12-29).

Every model so far only bought CNQ. Goal 4 needs eight months a year of +5% with at most two losing months, and the
months that broke every long-only model were months when CNQ fell with its sector. AH adds a SHORT campaign driven by
the same forecast: in a month whose first signal day finds model R's 20-session forecast in its bottom ranks, CNQ is
sold short ($1,000 at that close and $1,000 at 10:00 the next session) and bought back at a target below the entry, at
a stop above it, or after 60 sessions. The long side is model Z's campaign, unchanged (or switched off).

Pre-registered family (24 settings, fixed before any result):
  short trigger   forecast trailing rank <= 0.20 / <= 0.30 (first such day of the month)
  short regime    regime filter on (price regime at least 20 sessions old) / off
  short exit      -3% target / 15% stop / 60 sessions  ;  -3% / 8% / 60  ;  -2% / 5% / 30
  long side       model Z's campaign / none (short only)
Short return = (entry - exit) / entry. Scored with stage30_lib (gates A-F; B: profit per trade above model Z's in every
training year; E: chance of a passing year above model Z's).
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL, stage25b as B

FAMILY = [dict(q=q, regime=rg, exit=ex, long=lg) for q in (0.20, 0.30) for rg in (True, False) for ex in ('3/15', '3/8', '2/5') for lg in ('Z', 'none')]
EXITS = {'3/15': (3.0, 15.0, 60), '3/8': (3.0, 8.0, 60), '2/5': (2.0, 5.0, 30)}
BUYS = {'close+next1000': [(0, 'close'), (1, '10:00')], 'next1000+next1300': [(1, '10:00'), (1, '13:00')]}


def walk_short(tape, day, k, T, st, hold):
    i = tape.pos[day]; e = float(tape.bars[day][4][k]); tp = e * (1 - T / 100); sl = e * (1 + st / 100); last = min(i + hold, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(k + 1 if j == i else 0, len(o)):
            if h[b] >= sl:                                   # a bar that touches both counts as the stop
                return d, max(o[b], sl), 'stop', e
            if l[b] <= tp:
                return d, min(o[b], tp), 'target', e
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time', e


def short_campaign(tape, days, T, st, hold, buys):
    rows = []
    for sd in days:
        i = tape.pos[sd]; seen = set()
        for off, when in BUYS[buys]:
            if i + off >= len(tape.days) - 1:
                continue
            d = tape.days[i + off]; k = tape.bar_index(d, when)
            if (d, k) in seen:
                continue
            seen.add((d, k)); xd, px, why, e = walk_short(tape, d, k, T, st, hold)
            rows.append(dict(signal_day=sd, entry_date=d, exit_date=xd, ret=(e / px - 1) * 0 + (e - px) / e * 100, reason=why, side='short'))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'side'])


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        days = {}
        for d, v in rk.items():
            if d > end or np.isnan(v) or v > cfg['q'] or not valid.get(d, False) or d not in tape.pos:
                continue
            if cfg['regime'] and not ages.get(d, 0) >= 20:
                continue
            days.setdefault((d.year, d.month), d)
        T, st, h = EXITS[cfg['exit']]
        ts = short_campaign(tape, list(days.values()), T, st, h, buys)
        first = bench.sig[s][1]
        if cfg['long'] == 'Z':
            tl = B.campaign(tape, bench.sig[s][0], SL.ZC, bench.atr[s], buys).assign(side='long')
            t = pd.concat([tl[['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'side']], ts]).sort_values('entry_date').reset_index(drop=True)
        else:
            t = ts
        return t, first
    return make


def select():
    bench = SL.Bench30()
    out = bench.evaluate('AH', FAMILY, make_factory(bench), len(FAMILY), kind='change')
    m = make_factory(bench)
    for k, r in out['settings'].items():                       # the short side on its own, for the record
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); sh = t[t.side == 'short']
        r['short_side'] = dict(n=int(len(sh)), G=round(float(sh.ret.mean()), 3) if len(sh) else None, WR=round(float((sh.ret > 0).mean() * 100), 1) if len(sh) else None,
                               months=int(sh.signal_day.nunique()))
    TL.save('stage36_two_sided.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
