"""
Model BI: the dip ladder (BH) with a crash exit triggered by a jump test.

Training years only (Stage 65).

Field: jump detection in financial econometrics. Lee & Mykland (2008), "Jumps in financial markets: a new
nonparametric test and jump dynamics", standardise each return by a local volatility estimated with bipower variation
(Barndorff-Nielsen & Shephard 2004), which is not inflated by earlier jumps. A return beyond a few local standard
deviations is a jump, not diffusion. The loop's remaining gap is one kind of month: a sudden sector crash right after a
signal (July 2021). The ordinary dips after a signal pay well (BF, BH), so the exit must ignore them and act only on a
true jump.

Design (fixed before any result):

Engine:
  - model Z alone; or
  - Z plus BH's best ladder (extra stakes 3% and 6% below the signal-day close, live 10 sessions).
  Exits: +3% target, 15% stop, 60 sessions.

Jump statistic, each day at the 15:50 decision price:
  J = r / sigma, where
  - r = log(p_dec / previous close) of the series;
  - sigma = sqrt(BV / 19), with BV = (pi/2) * sum of |r_t| * |r_t-1| over the previous 20 close-to-close returns.

Crash exit: on a day with J <= -c, every open trade is sold at that day's close (if not already exited earlier that
day), and no new buy is made for the next 5 sessions.

Series: XLE (the sector fund) or CNQ itself.

Family (8): engine Z / Z+ladder  x  series XLE / CNQ  x  c 3 / 4.

Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BH (386) + BI (8).

Run (default six-stock process only): stage14_information_test.py, then stage65_jump_exit.py select
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
import stage25b as B
from stage62_limit_entry import walk_from, stamp, limit_fill

FAMILY = [dict(engine=e, series=s, c=c) for e in ('Z', 'ladder') for s in ('XLE', 'CNQ') for c in (3.0, 4.0)]
LOOP_TRIALS = 386
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)


def jump_days(D, c):
    lr = np.log(D.close).diff(); absr = lr.abs()
    bv = (np.pi / 2) * (absr * absr.shift(1)).rolling(20, min_periods=18).sum()
    sig = np.sqrt(bv / 19).shift(1)                     # local volatility from the 20 returns before today
    r_now = np.log(D.p_dec / D.close.shift(1))          # today's move up to the 15:50 decision time
    J = r_now / sig
    return set(J.index[(J <= -c).fillna(False)]), J


def make_fn(bench, Dx):
    jcache = {}

    def jumps(series, c, s):
        key = (series, c, s)
        if key not in jcache:
            D = Dx if series == 'XLE' else bench.b.D[s]
            jcache[key] = jump_days(D, c)[0]
        return jcache[key]

    def make(cfg, s, buys):
        tape = bench.b.tapes[s]; days, first = bench.sig[s]; jd = jumps(cfg['series'], cfg['c'], s)
        z = B.campaign(tape, days, ZC, bench.atr[s], buys)
        rows = [dict(signal_day=r.signal_day, entry_date=r.entry_date, entry_time=r.entry_time, exit_date=r.exit_date, entry_price=r.entry_price,
                     ret=r.ret, reason=r.reason, leg='z') for r in z.itertuples()]
        if cfg['engine'] == 'ladder':
            for sd in days:
                if sd not in tape.pos or tape.pos[sd] + 1 >= len(tape.days) - 1:
                    continue
                k0 = len(tape.bars[sd][0]) - 1; ref = float(tape.bars[sd][4][k0])
                for dp in (3.0, 6.0):
                    f = limit_fill(tape, sd, k0, ref * (1 - dp / 100), 10)
                    if f:
                        d, b, p = f; xd, px, why = walk_from(tape, d, b, p)
                        rows.append(dict(signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, entry_price=p, ret=(px / p - 1) * 100, reason=why, leg=f'dip{dp:g}'))
        t = pd.DataFrame(rows); t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        jl = sorted(d for d in jd if d in tape.pos)
        keep = []
        for r in t.sort_values(['entry_date', 'entry_time']).itertuples():
            # cool-off: no new buy within 5 sessions after a jump day (the jump day itself included)
            if any(0 <= tape.pos[r.entry_date] - tape.pos[j] <= 5 for j in jl if j in tape.pos and r.entry_date in tape.pos):
                continue
            row = r._asdict(); row.pop('Index')
            hit = [j for j in jl if r.entry_date <= j < r.exit_date or (j == r.entry_date and r.entry_time == '16:00' and False)]
            hit = [j for j in hit if not (j == r.entry_date and r.entry_time >= '15:55')]
            if hit:
                j = hit[0]; cl = float(tape.bars[j][4][-1])
                row.update(exit_date=pd.Timestamp(j), ret=(cl / r.entry_price - 1) * 100, reason='jump')
            keep.append(row)
        out = pd.DataFrame(keep, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'ret', 'reason', 'leg'])
        out['entry_date'] = pd.to_datetime(out.entry_date); out['exit_date'] = pd.to_datetime(out.exit_date)
        return out, first
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS
    xi = L.load_5min('XLE'); Dx = L.daily(xi)
    for c in (3.0, 4.0):
        jx = jump_days(Dx, c)[0]; jc = jump_days(bench.b.D['CNQ'], c)[0]
        print('jump days', c, 'XLE', len(jx), sorted(str(d.date()) for d in jx)[:12], '| CNQ', len(jc), flush=True)
    make = make_fn(bench, Dx)
    out = bench.evaluate('BI', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        jx = t[t.reason == 'jump']
        out['settings'][key]['jump_exits'] = dict(n=int(len(jx)), G=round(float(jx.ret.mean()), 3) if len(jx) else None,
                                                  days=sorted({str(d.date()) for d in jx.exit_date}))
        mm = monthly(t, first, end).set_index('month').sum_gross_pct; out['settings'][key]['july_2021'] = round(float(mm.get('2021-07', np.nan)), 2)
        print('jumps', key, out['settings'][key]['jump_exits'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage65_jump_exit.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
