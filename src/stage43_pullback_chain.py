"""
Model AO (Stage 43): the winners-only chain of model AN, re-buying on a PULLBACK after a win. Training years only.

Model AN's first buys won 18 of 18, but buys made at once after a +3% win lost -1.13% a trade: CNQ tends to pull back
after a quick 3% rise. AO waits for that pullback. After a win at exit price X, a limit buy is placed at X x (1 - p):
it fills on the first 5-minute bar whose low reaches it (at that price, or at the bar's open if it opens below), within
W sessions; if it does not fill, the chain ends. Everything else is model AN's engine (see below).
Pre-registered family (16): pullback p 2% / 3% x waiting window W 5 / 10 sessions x target 3% / 3.5% x lock on / off
(start: any strong day).
Trials: ledger + loop families AH-AN (136) + AO (16).

Model AN's engine (Stage 42), reused:

Model AM showed that model Z's buys need room: 16 of its 53 winning buys fell more than 5% below entry before reaching
+3%, none more than 10%. Two buys held at once cannot each have 10% of room inside a -10% month. AN therefore never
holds two buys at once, and only buys again after a WIN:

  - The month starts on a strong day (model R forecast, trailing rank >= 0.5; price regime at least 20 sessions old):
    one $1,000 buy at the close, stop = min(15%, 10% + the month's closed profit) = 10% for the first buy.
  - When a buy reaches its target, the next buy is made at once ("now": at the close of the 5-minute bar where the
    target was hit) or at the close of that session if the forecast is still strong ("confirm"). Its stop is
    10% + the month's closed profit (13% after one +3% win), so the month still cannot lose more than 10%.
  - After a stop or a time exit the chain ends; with start rule "any" a new chain may start on a later strong day of
    the same month, with start rule "first" only on the month's first strong day (model Z's day).
  - No buy with a stop under 3%; with the lock on, no new buy once the month's closed trades reach +5%.
  - Every buy is counted in the month it is made; time limit 60 sessions.

Pre-registered family (16): re-buy now / confirm x target 3% / 3.5% x lock on / off x start first / any.
Trials: ledger + loop families AH-AM (120) + AN (16).
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL

FAMILY = [dict(rebuy='pullback', p=p, W=W, T=T, lock=lk, start='any') for p in (2.0, 3.0) for W in (5, 10) for T in (3.0, 3.5) for lk in (True, False)]
LOOP_TRIALS = 136
HOLD, BUDGET, CAP, MIN_STOP = 60, 10.0, 15.0, 3.0


def walk(tape, j0, k0, T, st, fill=None):
    """Buy at the close of bar k0 of session j0 (or at `fill`, a limit price reached inside that bar).
    Returns (exit session index, exit bar, price, reason, entry)."""
    e = float(tape.bars[tape.days[j0]][4][k0]) if fill is None else float(fill); tp = e * (1 + T / 100); sl = e * (1 - st / 100); last = min(j0 + HOLD, len(tape.days) - 1)
    for j in range(j0, last + 1):
        mins, o, h, l, c = tape.bars[tape.days[j]]
        for b in range(k0 + 1 if j == j0 else 0, len(o)):
            if l[b] <= sl:
                return j, b, min(o[b], sl), 'stop', e
            if h[b] >= tp:
                return j, b, max(o[b], tp), 'target', e
    return last, len(tape.bars[tape.days[last]][4]) - 1, float(tape.bars[tape.days[last]][4][-1]), 'time', e


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        strong = lambda d: (d <= end and valid.get(d, False) and d in tape.pos and rk.get(d, np.nan) >= 0.5 and ages.get(d, 0) >= 20)
        first_day = set(bench.sig[s][0])
        rows, busy_j = [], -1

        def closed_in(m):
            return sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)

        def try_buy(j, k, sd, link, fill=None):
            d = tape.days[j]; m = (d.year, d.month); cl = closed_in(m)
            if cfg['lock'] and cl >= 5.0:
                return None
            st = min(CAP, BUDGET + cl)
            if st < MIN_STOP or j >= len(tape.days) - 1:
                return None
            xj, xb, px, why, e = walk(tape, j, k, cfg['T'], st, fill)
            mins = tape.bars[d][0][k] + 5
            rows.append(dict(signal_day=sd, entry_date=d, entry_time=f'{mins // 60:02d}:{mins % 60:02d}', exit_date=tape.days[xj], entry_price=e, exit_price=px,
                             ret=(px / e - 1) * 100, reason=why, stop=st, link=link))
            return xj, xb, why

        for d in tape.days:
            if not strong(d) or tape.pos[d] <= busy_j or (cfg['start'] == 'first' and d not in first_day):
                continue
            j = tape.pos[d]
            if buys == 'close+next1000':
                k = len(tape.bars[d][0]) - 1
            else:                                            # the other buy pattern: start at 10:00 the next session
                if j + 1 >= len(tape.days) - 1:
                    continue
                j += 1; k = tape.bar_index(tape.days[j], '10:00')
            res = try_buy(j, k, d, 0); link = 0; fill = None
            while res is not None:
                xj, xb, why = res; busy_j = xj
                if why != 'target':
                    break
                link += 1
                if cfg['rebuy'] == 'now':
                    nj, nk = xj, xb
                elif cfg['rebuy'] == 'confirm':
                    if not strong(tape.days[xj]):
                        break
                    nj, nk = xj, len(tape.bars[tape.days[xj]][4]) - 1
                else:                                        # pullback: limit buy at X (1 - p) for W sessions
                    X = rows[-1]['exit_price']; lim = X * (1 - cfg['p'] / 100); hit = None
                    for jj in range(xj, min(xj + cfg['W'], len(tape.days) - 2) + 1):
                        mins, o, h, l, c = tape.bars[tape.days[jj]]
                        for bb in range(xb + 1 if jj == xj else 0, len(o)):
                            if l[bb] <= lim:
                                hit = (jj, bb, min(o[bb], lim)); break
                        if hit:
                            break
                    if hit is None:
                        break
                    nj, nk = hit[0], hit[1]; fill = hit[2]
                res = try_buy(nj, nk, d, link, fill if cfg['rebuy'] == 'pullback' else None)
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'exit_price', 'ret', 'reason', 'stop', 'link'])
        if len(t):
            t['signal_day'] = pd.to_datetime(t.signal_day); t['entry_date'] = pd.to_datetime(t.entry_date)
        return t, bench.sig[s][1]
    return make


def select():
    bench = SL.Bench30(); m = make_factory(bench)
    out = bench.evaluate('AO', FAMILY, m, LOOP_TRIALS + len(FAMILY), kind='change')
    out['n_trials_note'] = 'ledger total + loop families AH-AN (136) + AO (16)'
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2); r['exits'] = t.reason.value_counts().to_dict()
        r['by_link'] = {int(l): dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for l, g in t.groupby('link')} if len(t) else {}
    TL.save('stage43_pullback_chain.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
