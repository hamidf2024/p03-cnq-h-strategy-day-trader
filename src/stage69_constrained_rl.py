"""
Model BM (Stage 69): constrained reinforcement learning on the month: the learner pays a learned price for every month
that breaks the -10% floor. Training years only.

Field: constrained RL. Altman (1999), constrained Markov decision processes; Tessler, Mankowitz & Mannor (2019),
"Reward Constrained Policy Optimization" (RCPO): a Lagrange multiplier mu turns a constraint into a penalty and is raised
by gradient ascent whenever the constraint is violated, so the policy learns how much reward to give up to stay safe.
Model BK learned the second stake from returns alone; BM makes goal 4 part of the objective: reward for a +5% month,
a cost for a month below -10%, with the price of that cost learned online.

Design (fixed before any result):
  Signals: model Z's on CNQ (pooling the six stocks was worse in BK). One signal is about one month.
  Actions (stake sets, all +3% targets, 60 sessions):
    a0 stake 1 only (signal close, 15% stop); a1 model Z (stake 1 + next-day 10:00, 15%);
    a2 stake 1 + limits 3% and 6% below (15%); a3 model Z + the same limits (model BH);
    a4 (set "plus") model BJ: stake 1 and a 5%-dip stake under one stop 10% below the signal close.
  Signal reward R = total of the chosen stakes + 3 if the total is >= +5%; cost C = 1 if the total is below -10%.
  Policy: choose argmax over actions of [mean R + e*sqrt(2 ln t / n)] - mu * mean C (UCB on reward; unseen actions
    first). After each outcome becomes known: mu <- max(0, mu + eta * (C - 0.02)).
  Strictly online: only outcomes fully known before the signal day are used.
Family (8): eta 0.5 / 2  x  action set base (a0-a3) / plus (a0-a4)  x  exploration e 1.0 / 0.5.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BL (412) + BM (8).
Run (default six-stock process only): stage14_information_test.py, then stage69_constrained_rl.py select
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
from stage62_limit_entry import walk_from, stamp, limit_fill
from stage66_common_stop_dip import walk_price

FAMILY = [dict(eta=e, actions=a, explore=x) for e in (0.5, 2.0) for a in ('base', 'plus') for x in (1.0, 0.5)]
LOOP_TRIALS = 412


def signal_actions(bench, s, buys):
    tape = bench.b.tapes[s]; days, first = bench.sig[s]; out = []
    for sd in days:
        if sd not in tape.pos:
            continue
        i = tape.pos[sd]
        if i + 2 >= len(tape.days):
            continue
        if buys == 'close+next1000':
            d1, k1 = sd, len(tape.bars[sd][0]) - 1; d2 = tape.days[i + 1]; k2 = tape.bar_index(d2, '10:00')
        else:
            d1 = tape.days[i + 1]; k1 = tape.bar_index(d1, '10:00'); d2, k2 = d1, tape.bar_index(d1, '13:00')
        ref = float(tape.bars[d1][4][k1]); expiry = tape.days[min(tape.pos[d1] + 10, len(tape.days) - 1)]

        def tr(d, b, p, stop_px=None):
            if stop_px is None:
                xd, px, why = walk_from(tape, d, b, p)
            else:
                xd, px, why = walk_price(tape, d, b, p, stop_px)
            return dict(stock=s, signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why)
        s1 = tr(d1, k1, ref); z2 = tr(d2, k2, float(tape.bars[d2][4][k2]))
        lad = [tr(*f) for f in (limit_fill(tape, d1, k1, ref * (1 - dp / 100), 10) for dp in (3.0, 6.0)) if f]
        stop_px = ref * 0.90; b1 = tr(d1, k1, ref, stop_px); f5 = limit_fill(tape, d1, k1, ref * 0.95, 10)
        bj = [b1] + ([tr(f5[0], f5[1], f5[2], stop_px)] if f5 else [])
        acts = {0: [s1], 1: [s1, z2], 2: [s1] + lad, 3: [s1, z2] + lad, 4: bj}
        known = {a: max([expiry] + [t['exit_date'] for t in v]) for a, v in acts.items()}
        out.append(dict(stock=s, signal_day=sd, acts=acts, known=known))
    return out, first


def total(trades):
    return sum(t['ret'] for t in trades)


def run_rcpo(events, cfg):
    A = 5 if cfg['actions'] == 'plus' else 4
    n = np.zeros(A); sr = np.zeros(A); sc = np.zeros(A); mu = 0.0; pending = []; chosen = {}; t = 0; mus = []
    for ev in events:
        day = ev['signal_day']; still = []
        for (kd, a, R, C) in sorted(pending, key=lambda p: p[0]):
            if kd < day:
                n[a] += 1; sr[a] += R; sc[a] += C; mu = max(0.0, mu + cfg['eta'] * (C - 0.02))
            else:
                still.append((kd, a, R, C))
        pending = still; t += 1
        score = []
        for a in range(A):
            if n[a] == 0:
                score.append(np.inf); continue
            score.append(sr[a] / n[a] + cfg['explore'] * np.sqrt(2 * np.log(max(t, 2)) / n[a]) - mu * sc[a] / n[a])
        a = int(np.argmax(score)); chosen[day] = a; mus.append(round(mu, 3))
        tot = total(ev['acts'][a]); R = tot + (3.0 if tot >= 5 else 0.0); C = 1.0 if tot < -10 else 0.0
        pending.append((ev['known'][a], a, R, C))
    return chosen, mus


def make_fn(bench, runner):
    outs, cache = {}, {}

    def make(cfg, s, buys):
        if (s, buys) not in outs:
            outs[(s, buys)] = signal_actions(bench, s, buys)
        evs, first = outs[(s, buys)]
        key = (json.dumps(cfg, sort_keys=True), s, buys)
        if key not in cache:
            cache[key] = runner(evs, cfg)
        chosen = cache[key][0]; rows = []
        for e in evs:
            a = chosen[e['signal_day']]
            for k, tr in enumerate(e['acts'][a]):
                rows.append(dict(tr, action=a, leg=k))
        t = pd.DataFrame(rows); t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, first
    return make, cache


def report(bench, out, make, cache, name, family):
    from stage24_accounting import monthly
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in family:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        f = t[t.leg == 0]; by_year = {int(y): {int(k): int(v) for k, v in g.action.value_counts().items()} for y, g in f.groupby(f.entry_date.dt.year)}
        mm = monthly(t, first, end).set_index('month').sum_gross_pct
        extra = cache[(key, 'CNQ', 'close+next1000')][1]
        out['settings'][key].update(actions_by_year=by_year, july_2021=round(float(mm.get('2021-07', np.nan)), 2),
                                    final_state=extra[-1] if isinstance(extra, list) and extra else None)
        print('acts', name, key, by_year, 'jul21', out['settings'][key]['july_2021'], 'end', out['settings'][key]['final_state'], flush=True)


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS
    make, cache = make_fn(bench, run_rcpo)
    out = bench.evaluate('BM', FAMILY, make, len(FAMILY), kind='change')
    report(bench, out, make, cache, 'BM', FAMILY)
    TL.save('stage69_constrained_rl.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
