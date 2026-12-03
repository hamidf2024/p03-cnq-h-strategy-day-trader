"""
Model BN (Stage 70): distributional, goal-probability reinforcement learning: the learner chooses the stake set that
maximises the chance of a +5% month minus the chance of a month below -10%. Training years only.

Field: distributional RL and non-parametric Thompson sampling. Bellemare, Dabney & Munos (2017), "A distributional
perspective on reinforcement learning": learn the whole distribution of returns, not only its mean, so objectives
like probabilities and tails can be optimised. Riou & Honda (2020), "Bandit algorithms based on Thompson sampling for
bounded reward distributions" (non-parametric / Dirichlet Thompson sampling): sample a reweighting of each action's
observed outcomes from a Dirichlet distribution. Goal 4 is itself a probability statement (8 months of +5%, none below
-10%), so the objective here is exactly the per-month goal, not profit.

Design (fixed before any result):
  Signals and actions as model BM (Stage 69): a0 stake 1; a1 model Z; a2 stake 1 + 3%/6% dip limits; a3 model BH;
    a4 (set "plus") model BJ.
  For each action keep the observed signal totals (sum of its stakes' returns), plus `prior` pseudo-observations at
    +3% (one winning stake) to start.
  Decision: for each action draw Dirichlet(1,...,1) weights over its observations and compute
    U = P_w(total >= 5) - w_loss * P_w(total < -10); choose the largest U. Seeded (seed 0) for reproducibility.
  Strictly online, CNQ's own signals only.
Family (8): w_loss 1 / 3  x  action set base / plus  x  prior 1 / 3.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BM (420) + BN (8).
Run (default six-stock process only): stage14_information_test.py, then stage70_goal_probability_rl.py select
"""
import json, sys
import numpy as np
import stage20_lib as TL
from stage69_constrained_rl import make_fn, report, total

FAMILY = [dict(w_loss=w, actions=a, prior=p) for w in (1.0, 3.0) for a in ('base', 'plus') for p in (1, 3)]
LOOP_TRIALS = 420


def run_dist(events, cfg):
    A = 5 if cfg['actions'] == 'plus' else 4; rng = np.random.default_rng(0)
    obs = [[3.0] * cfg['prior'] for _ in range(A)]; pending = []; chosen = {}; probs = []
    for ev in events:
        day = ev['signal_day']; still = []
        for (kd, a, tot) in pending:
            if kd < day:
                obs[a].append(tot)
            else:
                still.append((kd, a, tot))
        pending = still; U = []
        for a in range(A):
            x = np.array(obs[a]); w = rng.dirichlet(np.ones(len(x)))
            U.append(float(w[x >= 5].sum() - cfg['w_loss'] * w[x < -10].sum()))
        a = int(np.argmax(U)); chosen[day] = a; probs.append([round(u, 2) for u in U])
        pending.append((ev['known'][a], a, total(ev['acts'][a])))
    return chosen, probs


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS
    make, cache = make_fn(bench, run_dist)
    out = bench.evaluate('BN', FAMILY, make, len(FAMILY), kind='change')
    report(bench, out, make, cache, 'BN', FAMILY)
    TL.save('stage70_goal_probability_rl.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
