# Model BN: distributional, goal-probability reinforcement learning (2026-12-03)

Field: distributional RL and non-parametric Thompson sampling. The model draws on Bellemare, Dabney and Munos (2017),
"A distributional perspective on reinforcement learning", and Riou and Honda (2020), Dirichlet Thompson sampling. It
learns each action's whole distribution of month totals and chooses the action that maximises:

P(total ≥ +5%) − w × P(total < −10%)

That is goal 4 itself, month by month.

**Result: no setting passed. The learner beat model Z slightly (chance of a passing year 0.57 against 0.56) and cut
July 2021 to −15%, but for a reason built into the design.**

- **It never explored the dip actions.** Each action started with pseudo-outcomes at +3%, and a single +3% winner never
  reaches +5%. So every action started with the same score of 0, and ties went to the first action (stake 1 only).
- The learner kept one stake until its first loss, then switched to model Z's two buys and kept them.
- So in 2021 it held one stake in 5 of 9 months, including July (−15% instead of −30%). It reached 4 months of +5% that
  year, and was model Z afterwards.
- All eight settings were identical, so the PBO of 1.0 means nothing.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage70_goal_probability_rl.py`.
- Results: `results/experiments/stage70_goal_probability_rl.json`.

## Design (fixed before any result)

- **Signals and actions:** as model BM, on CNQ's own signals.
- **Observations:** each action keeps its observed signal totals, plus `prior` pseudo-observations at +3%.
- **Decision:** for each action, draw Dirichlet(1, …, 1) weights over its observations and compute
  U = P_w(total ≥ 5) − w_loss × P_w(total < −10); choose the largest U. Seed 0.

| Choice | Options |
|---|---|
| w_loss | 1 / 3 |
| Action set | base / plus |
| prior | 1 / 3 |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BM, 420), plus BN's 8.

## Result (2021–2023, the same in all eight settings)

| | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(G, WR, S) | P(all four) | Choices (2021 / 2022 / 2023) |
|---|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | — | 0.56 | a1 |
| BN | 51 | **+2.75%** | **98.0%** | 4 / 9 / 10 | **−15** / +6 / +6 | **0.96** | 0.57 | a0 ×5, a1 ×4 / a1 ×9 / a1 ×10 |

- **One stake in the crash month halves the loss.** July 2021 was −15% with one 15% stop, against −30% with two. A
  floor of −10% would need one stake with a 10% stop, as in model BJ.
- **Gates:** E passed. A, B, C, D and F failed. The deflated Sharpe ratio was 0.73, among the highest in the project;
  peers reached level 1 in 7 of 18 stock-years.

## What it means

Optimising the goal probability directly needs an optimistic start, or the learner never tries the actions that could
reach +5%. The useful finding is the behaviour it stumbled into: hold one stake until the signal has proved itself,
then two.
