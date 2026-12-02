"""
Model AK (Stage 39): a budgeted price grid, an idea from market making. Training years only.

Instead of one or two buys and a far target, AK harvests CNQ's ~2% daily swings with many small round trips.
A grid session starts on a day the forecast (model R, trailing rank) is at least q (and, optionally, CNQ's price regime is
at least 20 sessions old), with no session running. Anchor A = that close. One $1,000 lot is bought at A and one at each
level A x (1 - i x step), i = 1..n, when price trades down to it (5-minute bars). Each lot is sold at +step from its own
entry and the level is re-armed, for 10 sessions; after that no new buys, and open lots get 10 more sessions.
A common stop S below the lowest level is set so that if every lot is open and S is hit, the loss is 10% of $1,000 in
total: the month's floor holds by construction (gaps aside). A second session may start in the same month only if the
month's closed trades are not negative; no session starts once the month's closed trades reach +5%.
Pre-registered family (16): q 0.3 / 0.5 x step 1.5% / 2.5% x n 1 / 2 levels below the anchor x regime on / off.
Scored with stage30_lib (gates A-F; B: profit per trade above model Z's in every year).
"""
import json, sys
import numpy as np, pandas as pd
import stage20_lib as TL
import stage30_lib as SL

FAMILY = [dict(q=q, step=st, n=n, regime=rg) for q in (0.3, 0.5) for st in (1.5, 2.5) for n in (1, 2) for rg in (True, False)]
WINDOW, EXTRA, BUDGET = 10, 10, 10.0


def stop_level(A, step, n):
    levels = [A * (1 - i * step / 100) for i in range(n + 1)]
    lo, hi = 0.0, levels[-1]
    for _ in range(60):                                       # loss at S summed over all lots = BUDGET %
        S = (lo + hi) / 2; loss = sum((L - S) / L * 100 for L in levels)
        lo, hi = (S, hi) if loss > BUDGET else (lo, S)
    return (lo + hi) / 2, levels


def session(tape, d0, k0, cfg):
    """Runs one grid session from bar k0 of day d0. Returns trades (dicts) and the last day used."""
    i0 = tape.pos[d0]; A = float(tape.bars[d0][4][k0]); S, levels = stop_level(A, cfg['step'], cfg['n'])
    open_ = {0: (d0, A)}; armed = {i: True for i in range(1, cfg['n'] + 1)}; trades = []; T = cfg['step'] / 100
    last_i = min(i0 + WINDOW + EXTRA, len(tape.days) - 1)
    for j in range(i0, last_i + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]; buying = j - i0 < WINDOW
        for b in range(k0 + 1 if j == i0 else 0, len(o)):
            if open_ and l[b] <= S:
                px = min(o[b], S)
                for lv, (ed, e) in open_.items():
                    trades.append(dict(signal_day=d0, entry_date=ed, exit_date=d, ret=(px / e - 1) * 100, reason='stop'))
                return trades, d
            sold = []
            for lv, (ed, e) in open_.items():
                if h[b] >= e * (1 + T):
                    trades.append(dict(signal_day=d0, entry_date=ed, exit_date=d, ret=(max(o[b], e * (1 + T)) / e - 1) * 100, reason='target')); sold.append(lv)
            for lv in sold:
                del open_[lv]; armed[lv] = buying
            if buying:
                for lv in range(0, cfg['n'] + 1):
                    if lv not in open_ and armed.get(lv, False) and l[b] <= levels[lv] and lv not in sold:
                        open_[lv] = (d, min(o[b], levels[lv])); armed[lv] = False
        if not open_ and not buying:
            return trades, d
    d = tape.days[last_i]; px = float(tape.bars[d][4][-1])
    for lv, (ed, e) in open_.items():
        trades.append(dict(signal_day=d0, entry_date=ed, exit_date=d, ret=(px / e - 1) * 100, reason='time'))
    return trades, d


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; rk = b.rank((s, 'REF'), b.ref[s]); valid = b.valid[s]; end = b.end[s]; ages = bench.ages[s]
        rows, busy = [], None
        for d, v in rk.items():
            if d > end or np.isnan(v) or v < cfg['q'] or not valid.get(d, False) or d not in tape.pos or (cfg['regime'] and not ages.get(d, 0) >= 20):
                continue
            if busy is not None and d <= busy:
                continue
            m = (d.year, d.month); closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)
            started = any((r['signal_day'].year, r['signal_day'].month) == m for r in rows)
            if closed >= 5.0 or (started and closed < 0):
                continue
            i = tape.pos[d]
            if buys == 'close+next1000':
                d0, k0 = d, len(tape.bars[d][0]) - 1
            else:
                if i + 1 >= len(tape.days) - 1:
                    continue
                d0 = tape.days[i + 1]; k0 = tape.bar_index(d0, '10:00')
            tr, busy = session(tape, d0, k0, cfg)
            for r in tr:
                r['signal_day'] = d
            rows += tr
        t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason'])
        if len(t):
            t['signal_day'] = pd.to_datetime(t.signal_day); t['entry_date'] = pd.to_datetime(t.entry_date)
        return t, bench.sig[s][1]
    return make


def select():
    bench = SL.Bench30()
    out = bench.evaluate('AK', FAMILY, make_factory(bench), len(FAMILY), kind='change')
    m = make_factory(bench)
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2); r['exits'] = t.reason.value_counts().to_dict()
    TL.save('stage39_budget_grid.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
