# Model BM: constrained reinforcement learning on the month (2026-12-03)

Field: constrained RL. The model follows Altman (1999), constrained Markov decision processes, and Tessler, Mankowitz
and Mannor (2019), "Reward Constrained Policy Optimization" (RCPO). A Lagrange multiplier mu turns the constraint into
a penalty, and mu rises whenever the constraint is broken. Here goal 4 is part of the objective:

- a bonus for a +5% month;
- a cost for a month below −10%, priced by the learned mu.

**Result: no setting passed, but this is the first design since model AW to beat model Z on the chance of a passing
training year.**

- 0.62 against Z's 0.56: 80 trades, +2.70% a trade, 97.5% winners.
- Months of +5% 5 / 9 / 10, steady months 8 / 9 / 10, one losing month in three years.
- Chance of a year passing G, WR and S 0.95; deflated Sharpe ratio 0.70.
- Gates B and E passed. A failed on 2021 (July −24%, and 5 months of +5% against the 8 needed); C, D and F also failed.
- **The floor constraint itself never changed a decision.** The only month that broke the floor was July 2021, so by the
  time mu rose, nothing remained to learn from. All eight settings made the same choices in 2022 and 2023: the dip
  ladder on top of Z (model BH). The −10% floor cannot be learned from one example.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage69_constrained_rl.py`.
- Results: `results/experiments/stage69_constrained_rl.json`.

## Design (fixed before any result)

- **Signals:** model Z's, on CNQ only (pooling was worse in BK).
- **Actions (stake sets):**
  - a0: stake 1 only;
  - a1: model Z;
  - a2: stake 1 plus limits 3% and 6% below;
  - a3: model Z plus the same limits (model BH);
  - a4 (set "plus"): model BJ.
- **Reward and cost:** R = the chosen stakes' total, + 3 if the total is +5% or more. C = 1 if the total is below −10%.
- **Policy:** argmax of mean R + e × sqrt(2 ln t / n) − mu × mean C, trying unseen actions first. After each outcome,
  mu ← max(0, mu + eta × (C − 0.02)).
- **Strictly online:** only outcomes known before the signal day are used.

| Choice | Options |
|---|---|
| eta | 0.5 / 2 |
| Action set | base (a0–a3) / plus (a0–a4) |
| Exploration e | 1.0 / 0.5 |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BL, 412), plus BM's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(G, WR, S) | P(all four) | Choices (2021 / 2022 / 2023) |
|---|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | — | 0.56 | a1 |
| **Base set (4 settings)** | 80 | **+2.70%** | **97.5%** | 5 / 9 / 10 | −24 / +6 / +6 | **0.95** | **0.62** | mixed / a3 ×9 / a3 ×10 |
| Plus set (4 settings) | 78 | +2.69% | 97.4% | 4 / 9 / 10 | −24 / +6 / +6 | 0.95 | 0.59 | mixed / a3 ×9 / a3 ×10 |

- eta and exploration made no difference: the four settings of each action set chose identically.
- **The learner chose model BH's ladder by itself** once it had a few months of outcomes, and kept it.
- **2021 is still the obstacle.** That year the learner was exploring (all four actions twice or three times). It
  reached 5 months of +5%, and July lost −24%.
- **Gates:** B and E passed. A failed (2021), C failed (7 of 18 peer stock-years), D failed (the shifted pattern
  reached level 1 in 2 of 3 years), and F failed (PBO 0.21, deflated Sharpe 0.70).

## What it means

Putting the goal into the objective moved the learner to the right actions, and it beat model Z. A constraint learned
from experience cannot protect against the first breach, because there is nothing to learn from before it.
