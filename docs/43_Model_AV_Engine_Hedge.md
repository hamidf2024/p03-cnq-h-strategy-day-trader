# Model AV: learning which engine to run each month (2026-12-03)

Field: online learning and reinforcement learning (owner, 2026-12-03: "... design and develop infinite RL ...").

**Result: no setting passed.** The learner can only learn from months that are already finished, and the one crash
month of the training years arrived before it had learned anything.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 35.

- Code: `src/stage51_engine_hedge.py`.
- Results: `results/experiments/stage51_engine_hedge.json`.

## What is new about it

Stage 20's reinforcement-learning agents learned buy and sell actions from prices; they did not beat the tree model.
AV learns something smaller and better posed: **at the start of each month, which of four existing engines to run.**

| Engine ("expert") | What it is | Chance of a passing year on its own |
|---|---|---|
| Z | model Z alone | 0.56 |
| AQ | CNQ model Z + one buy a month in each refiner (15% stops) | 0.67 |
| AT | two slots with breakeven, one 10% budget | 0.32 |
| AS | one slot across CNQ and the refiners | 0.30 |

**How it chooses**

- Each expert's month result is the sum of the trades it opened that month.
- A month counts as "known" only when every trade opened in it, by every expert, has closed before the new month
  starts.
- Weights are exp(η × the expert's summed month scores). The month is run by the expert with the highest weight.
  Before any month is known, the default is model Z.
- **"Goal" score:** +1 if the month made ≥ +5%, −2 if it lost more than 10%, otherwise 0.
- **"Raw" score:** the month's total ÷ 10.

**Family (16 settings)**

| Choice | Options |
|---|---|
| Learning rate η | 0.5 / 2 |
| Month score | goal / raw |
| Memory | all known months / last 12 known months |
| Experts | all four / AQ and AT only |

Gates as in Stage 49. Gate C here means: the result must still beat Z with AT, not Z, as the starting expert.
Trials counted: the ledger, plus the loop (AH–AU, 264), plus AV's 16.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) | Months run by |
|---|---|---|---|---|---|---|---|
| AQ, AT; raw score | 140 | +2.22% | 94.3% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | AQ 31, AT 1 |
| All four; raw score | 132 | +2.17% | 93.9% | 7 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | AQ 27, Z 3, AS 2 |
| All four; goal score | 97–105 | +2.13% | 93.3% | 7 / 10 / 9 | −30 / −10 / +0.1 | 0.57 | AQ 14–17, AS 10, Z 5–8 |

- **The learner settles on AQ**, the engine with the best record, and so inherits its July 2021 month (−57%).
- **In the "goal" settings,** no month was known until August 2021: early-2021 trades stayed open for weeks. So
  model Z ran from March to July and took its own −30% in July 2021. After that, the −2 score for the crash moved
  the learner to the one-slot engine AS.
- **Gates:** E (chance of a passing year above Z) passed in all 16 settings, and B and C in some. A, D and F failed
  everywhere; the deflated Sharpe ratio peaked at about 0.5. PBO 0.21.

## What it means

Choosing among engines by their record is sound, and it never did worse than model Z here. But it cannot avoid the
first crash: an engine is penalised only after its bad month has finished. To hold the −10% floor, a switch must act
on information available *before* the crash month. That leads to the next model, which tests a market-wide fragility
measure.
