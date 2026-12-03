"""
Model BK (Stage 67): a contextual bandit that learns, signal by signal, how to buy the second stake. Training years only.

Field: reinforcement learning, contextual bandits. Li, Chu, Langford & Schapire (2010), "A contextual-bandit approach to
personalized news article recommendation" (LinUCB): each action has a linear model of its reward given a context; the
action with the highest upper confidence bound is taken, and only the chosen action's reward is observed. UCB1 (Auer,
Cesa-Bianchi & Fischer 2002) is the context-free version. Risk-aware bandits (Sani, Lazaric & Munos 2012, "Risk-aversion
in multi-armed bandits") penalise losses in the reward.
Loop lesson: the four goals conflict at the second stake. A fixed-time second buy breaks the floor in a slide; a dip buy
holds it but fills too rarely (models BF, BH, BJ). No fixed rule is best in every month; a learner might choose per signal.

Design (fixed before any result):
  Signals: model Z's on each stock. Stake 1 always at the signal-day close (+3% / 15% / 60).
  Actions for the extra stakes:
    a0 none; a1 model Z's next-day 10:00 buy; a2 a limit 3% below the signal close (10 sessions);
    a3 a ladder of limits 3% and 6% below (10 sessions). All with +3% / 15% / 60 exits.
  Reward of the chosen action = sum of its stakes' returns + lam x sum of their losses (lam = 0: plain; 1: losses count
    double). a0 earns 0.
  Context x = [1, 20-session realised-volatility percentile of the stock (previous 250 sessions), its return over the
    previous 5 sessions in %/10].
  Learning is strictly online: a signal's decision uses only signals whose action outcome was fully known (last stake
    exited, or limits expired) before the signal day. Pool: CNQ's own history, or all six oil stocks' signals together.
  Algorithms: LinUCB (ridge 1.0, alpha 1.0) with context; UCB1-normal without context (exploration 1.0).
Family (8): algorithm LinUCB / UCB1  x  lam 0 / 1  x  pool CNQ / six.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BJ (400) + BK (8).
Run (default six-stock process only): stage14_information_test.py, then stage67_contextual_bandit_stake.py select
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
import stage25_adaptive_exits as S25
from stage62_limit_entry import walk_from, stamp, limit_fill

FAMILY = [dict(algo=a, lam=l, pool=p) for a in ('LinUCB', 'UCB1') for l in (0.0, 1.0) for p in ('CNQ', 'six')]
LOOP_TRIALS = 400
ACTIONS = 4


def context(D):
    lr = np.log(D.close).diff(); vol = lr.rolling(20).std()
    pct = vol.rolling(251, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)
    r5 = (D.close / D.close.shift(5) - 1) * 100 / 10
    return pct.to_dict(), r5.to_dict()


def signal_outcomes(bench, s, buys):
    """For each signal: stake-1 trade, and per action the extra stakes (trade dicts) and the date the outcome is known."""
    tape = bench.b.tapes[s]; days, first = bench.sig[s]; out = []
    for sd in days:
        if sd not in tape.pos:
            continue
        i = tape.pos[sd]
        if i + 2 >= len(tape.days):
            continue
        if buys == 'close+next1000':
            d1, k1 = sd, len(tape.bars[sd][0]) - 1; d2, k2 = tape.days[i + 1], tape.bar_index(tape.days[i + 1], '10:00')
        else:
            d1, k1 = tape.days[i + 1], tape.bar_index(tape.days[i + 1], '10:00'); d2, k2 = d1, tape.bar_index(d1, '13:00')
        ref = float(tape.bars[d1][4][k1])

        def trade(d, b, p):
            xd, px, why = walk_from(tape, d, b, p)
            return dict(stock=s, signal_day=sd, entry_date=d, entry_time=stamp(tape, d, b), exit_date=xd, ret=(px / p - 1) * 100, reason=why)
        first_t = trade(d1, k1, ref)
        expiry = tape.days[min(tape.pos[d1] + 10, len(tape.days) - 1)]
        acts = {0: ([], sd)}
        t1 = trade(d2, k2, float(tape.bars[d2][4][k2])); acts[1] = ([t1], t1['exit_date'])
        legs = []
        for dp in (3.0, 6.0):
            f = limit_fill(tape, d1, k1, ref * (1 - dp / 100), 10)
            legs.append(trade(*f) if f else None)
        a2 = [legs[0]] if legs[0] else []; a3 = [x for x in legs if x]
        acts[2] = (a2, max([expiry] + [x['exit_date'] for x in a2]))
        acts[3] = (a3, max([expiry] + [x['exit_date'] for x in a3]))
        out.append(dict(stock=s, signal_day=sd, first=first_t, acts=acts))
    return out, first


def reward(trades, lam):
    r = sum(t['ret'] for t in trades); return r + lam * sum(min(t['ret'], 0.0) for t in trades)


def run_bandit(events, cfg, ctx):
    """events sorted by signal_day; returns {(stock, signal_day): action}."""
    d = 3; A = [np.eye(d) for _ in range(ACTIONS)]; bvec = [np.zeros(d) for _ in range(ACTIONS)]
    n = np.zeros(ACTIONS); sm = np.zeros(ACTIONS); sq = np.zeros(ACTIONS)
    pending = []; chosen = {}; t = 0
    for ev in events:
        day = ev['signal_day']
        still = []
        for (kd, a, x, r) in pending:                      # learn from outcomes known before today
            if kd < day:
                A[a] += np.outer(x, x); bvec[a] += r * x; n[a] += 1; sm[a] += r; sq[a] += r * r
            else:
                still.append((kd, a, x, r))
        pending = still; t += 1
        pc, r5 = ctx[ev['stock']]
        x = np.array([1.0, np.nan_to_num(pc.get(day, 0.5), nan=0.5), np.nan_to_num(r5.get(day, 0.0))])
        if cfg['algo'] == 'LinUCB':
            sc = []
            for a in range(ACTIONS):
                Ai = np.linalg.inv(A[a]); th = Ai @ bvec[a]; sc.append(float(th @ x + 1.0 * np.sqrt(x @ Ai @ x)))
        else:
            sc = []
            for a in range(ACTIONS):
                if n[a] == 0:
                    sc.append(np.inf); continue
                mu = sm[a] / n[a]; var = max(sq[a] / n[a] - mu * mu, 1.0)
                sc.append(float(mu + 1.0 * np.sqrt(var * np.log(max(t, 2)) / n[a])))
        a = int(np.argmax(sc)); chosen[(ev['stock'], day)] = a
        trades, known = ev['acts'][a]
        pending.append((known, a, x, reward(trades, cfg['lam'])))
    return chosen


def make_fn(bench):
    cache = {}; ctx = {s: context(bench.b.D[s]) for s in L.STOCKS}
    outs = {}

    def outcomes(s, buys):
        if (s, buys) not in outs:
            outs[(s, buys)] = signal_outcomes(bench, s, buys)
        return outs[(s, buys)]

    def make(cfg, s, buys):
        key = (json.dumps(cfg, sort_keys=True), buys, s if cfg['pool'] == 'CNQ' else 'six')
        stocks = [s] if cfg['pool'] == 'CNQ' else list(L.STOCKS)
        if key not in cache:
            evs = sorted([e for st in stocks for e in outcomes(st, buys)[0]], key=lambda e: (e['signal_day'], e['stock']))
            cache[key] = (run_bandit(evs, cfg, ctx), evs)
        chosen, evs = cache[key]
        rows = []
        for e in evs:
            if e['stock'] != s:
                continue
            a = chosen[(s, e['signal_day'])]
            rows.append(dict(e['first'], leg='first', action=a))
            for tr in e['acts'][a][0]:
                rows.append(dict(tr, leg=f'a{a}', action=a))
        t = pd.DataFrame(rows); t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, outcomes(s, buys)[1]
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS; make = make_fn(bench)
    out = bench.evaluate('BK', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        acts = t[t.leg == 'first'].action.value_counts().to_dict()
        by_year = {int(y): g[g.leg == 'first'].action.value_counts().to_dict() for y, g in t.groupby(t.entry_date.dt.year)}
        mm = monthly(t, first, end).set_index('month').sum_gross_pct
        out['settings'][key].update(actions={int(k): int(v) for k, v in acts.items()}, actions_by_year={y: {int(k): int(v) for k, v in d.items()} for y, d in by_year.items()},
                                    july_2021=round(float(mm.get('2021-07', np.nan)), 2))
        print('acts', key, out['settings'][key]['actions'], out['settings'][key]['actions_by_year'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage67_contextual_bandit_stake.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
