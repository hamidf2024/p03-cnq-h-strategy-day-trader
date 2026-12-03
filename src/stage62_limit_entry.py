"""
Model BF (Stage 62): limit-order entries on model Z's signals. Training years only.

Field: market microstructure and optimal execution. A resting limit order buys below the market but fills mainly when
price falls (adverse selection: Glosten & Milgrom 1985; Handa & Schwartz 1996, "Limit order trading", found limit
orders pay only against uninformed price moves). Models AM and AN showed that model Z's winners often dip first (16 of
53 fell more than 5% before reaching +3%) and that the strategy buys strength after a settled dip. If the dips after a
signal are mostly noise, buying the second stake lower should raise profit per trade and lower the chance that both
stakes are stopped; if the dips carry information, the limit fills will be the bad trades.

Design (fixed before any result):
  Signals: model Z's (model R forecast rank >= 0.5 on the month's first strong day, CNQ regime age >= 20).
  First buy: as Z, at the signal day's close (or, in the shifted pattern, the next day at 10:00).
  Second buy: a limit order d% below the first buy's price, live for K sessions after the first buy. It fills at the
    first 5-minute bar whose low reaches it (at the bar's open if that is lower). If it does not fill:
    "skip" = no second buy; "fallback" = buy at the close of the K-th session.
  "both": the first buy is also a limit, d% below the signal-day close, and the second 2d% below; unfilled = no buy.
  Exits as Z: +3% target, 15% stop, 60 sessions, checked on 5-minute bars from the bar after the fill.
Family (10): skip / fallback  x  d 1.5% / 3%  x  K 3 / 10 sessions;  both  x  d 1.5% / 3%  (K 10).
Gates as Stage 30 (kind "change": B = profit per trade above Z's in every year; C = 14 of 18 peer stock-years at level 1;
  D = shifted pattern). Trials: ledger + loop AH-BE (364) + BF (10).
Run (default six-stock process only): stage14_information_test.py, then stage62_limit_entry.py select
"""
import json, os, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
import stage25_adaptive_exits as S25

FAMILY = ([dict(mode=m, d=d, K=k) for m in ('skip', 'fallback') for d in (1.5, 3.0) for k in (3, 10)] +
          [dict(mode='both', d=d, K=10) for d in (1.5, 3.0)])
LOOP_TRIALS = 364
HOLD, TGT, STOP = 60, 3.0, 15.0


def walk_from(tape, day, b0, e, include_bar=False):
    """Exit of a buy filled at price e in bar b0 of `day` (+3% / 15% / 60 sessions)."""
    i = tape.pos[day]; tp = e * (1 + TGT / 100); sl = e * (1 - STOP / 100); last = min(i + HOLD, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range((b0 if include_bar else b0 + 1) if j == i else 0, len(o)):
            if l[b] <= sl:
                return d, min(o[b], sl), 'stop'
            if h[b] >= tp:
                return d, max(o[b], tp), 'target'
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time'


def limit_fill(tape, day, b_after, limit, K):
    """First bar after (day, b_after) within K further sessions whose low reaches `limit`: (day, bar, price) or None."""
    i = tape.pos[day]; last = min(i + K, len(tape.days) - 2)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(b_after + 1 if j == i else 0, len(o)):
            if l[b] <= limit:
                return d, b, float(min(o[b], limit))
    return None


def stamp(tape, d, b):
    m = int(tape.bars[d][0][b]) + 5
    return f'{m // 60:02d}:{m % 60:02d}'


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
            ref = float(tape.bars[d1][4][k1])
            fills = []
            if cfg['mode'] == 'both':
                for mult in (1, 2):
                    f = limit_fill(tape, d1, k1, ref * (1 - mult * cfg['d'] / 100), cfg['K'])
                    if f:
                        fills.append(f)
            else:
                fills.append((d1, k1, ref))
                f = limit_fill(tape, d1, k1, ref * (1 - cfg['d'] / 100), cfg['K'])
                if f:
                    fills.append(f)
                elif cfg['mode'] == 'fallback':
                    j = min(tape.pos[d1] + cfg['K'], len(tape.days) - 2); dk = tape.days[j]; kk = len(tape.bars[dk][0]) - 1
                    fills.append((dk, kk, float(tape.bars[dk][4][kk])))
            for (d, b, p) in fills:
                xd, px, why = walk_from(tape, d, b, p, include_bar=False)
                rows.append(dict(signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why,
                                 leg='first' if (d, b) == (d1, k1) and cfg['mode'] != 'both' else 'limit'))
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'leg'])
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, first
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS
    make = make_fn(bench)
    # check: a "limit" at 0% that fills at the next bar is not Z; instead reproduce Z's first buys exactly
    t0, _ = make(dict(mode='skip', d=99.0, K=1), 'CNQ', 'close+next1000'); z = bench.tz['CNQ']
    z1 = z[z.entry_date == pd.to_datetime(z.signal_day)]
    assert len(t0) == len(z1) and np.allclose(sorted(t0.ret.values), sorted(z1.ret.values), atol=1e-9), 'first buys do not reproduce Z'
    print('first-buy check ok', len(t0), flush=True)
    out = bench.evaluate('BF', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        lim = t[t.leg == 'limit']; fst = t[t.leg == 'first']
        out['settings'][key]['legs'] = dict(first=dict(n=int(len(fst)), G=round(float(fst.ret.mean()), 3) if len(fst) else None),
                                            limit=dict(n=int(len(lim)), G=round(float(lim.ret.mean()), 3) if len(lim) else None,
                                                       stops=int((lim.reason == 'stop').sum())))
        mm = monthly(t, first, end).set_index('month').sum_gross_pct; out['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
        print('legs', key, out['settings'][key]['legs'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage62_limit_entry.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
