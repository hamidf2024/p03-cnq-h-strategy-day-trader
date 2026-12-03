# Model AW: a market-fragility switch from random-matrix physics (2026-12-03)

Field: physics and maths (research map item 24, the market-mode eigenvalue or absorption ratio).

**Result: no setting passed, but one came closer than any model so far.**

- **Best setting (window 60, level, threshold 0.7, AT when fragile):**
  - chance of a passing year 0.82 (model Z 0.56);
  - every month within −10% in all three years;
  - deflated Sharpe ratio 0.88, the highest of the project;
  - months of +5%: 7 / 10 / 9.
- **What fails:**
  - **Gate A:** it asks for one spare month above the need, and 2021 had exactly the 7 months of +5% needed.
  - **PBO 0.70:** settings that look nearly as reasonable failed badly, so choosing this one is very likely
    overfitting.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 35.

- Code: `src/stage52_absorption_switch.py`.
- Results: `results/experiments/stage52_absorption_switch.json`.

## Why this model

Model AV showed that learning from finished months cannot avoid the first crash. A floor needs a switch that acts on
information from *before* the crash. The absorption ratio (Kritzman, Li, Page and Rigobon, 2011) measures how much
of the co-movement of many assets a few common factors explain. Markets are fragile, with shocks spreading to
everything, when it is high or rising fast.

## Design (fixed before any result)

**Measure.** It is causal, computed at each close from the daily returns of the 26 local symbols:

- **Absorption ratio:** the share of the variance of the last W sessions' correlation matrix explained by its top 5
  eigenvectors.
- **"Level":** the absorption ratio itself.
- **"Shift":** (its 15-session mean − its 250-session mean) ÷ its 250-session standard deviation.
- **Fragility:** the trailing percentile of the measure among the previous 250 sessions.

**Switch.** It reads at the close of the session before each month:

- **Fragile** (percentile ≥ q): the month runs "safe", which is either model AT's best setting (two slots,
  breakeven, one 10% budget) or no new trades.
- **Otherwise:** the month runs "bold", which is model AQ's best setting (CNQ model Z plus one buy a month in each
  refiner, 15% stops).

**Family (16 settings)**

| Choice | Options |
|---|---|
| Window W | 60 / 120 sessions |
| Measure | level / shift |
| Threshold q | 0.5 / 0.7 |
| Safe engine | AT / no new trades |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AV, 280), plus AW's 16.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% (need 7 / 8 / 7) | Losing months | Worst months | P(all four) |
|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | 2 / 0 / 0 | −30 / +6 / +6 | 0.56 |
| Model AQ (reference) | 143 | +2.24% | 94.4% | 8 / 11 / 9 | 2 / 0 / 0 | −57 / +3 / +0.1 | 0.67 |
| **W 60, level, q 0.7, AT when fragile** | 124 | **+2.31%** | 93.5% | 7 / 10 / 9 | 2 / 2 / 0 | **−10 / −10 / +0.1** | **0.82** |
| W 60, level, q 0.5, AT when fragile | 118 | +2.27% | 93.2% | 7 / 9 / 9 | 2 / 2 / 0 | −10 / −10 / +0.1 | 0.79 |
| W 60, shift, q 0.7, AT when fragile | 137 | +2.04% | 92.7% | 7 / 11 / 9 | 2 / 1 / 0 | −57 / −10 / +0.1 | 0.66 |
| W 120 (any measure), AT when fragile | 115–136 | +1.7% to +2.0% | 90–93% | 6–8 / 9–10 / 9 | 2–3 / 1–2 / 0 | −57 / −10 / +0.1 | 0.61–0.66 |
| Any setting with no trades when fragile | 89–127 | +1.7% to +2.6% | 91–96% | 3–8 / 4–8 / 9 | — | — | 0.23–0.58 |

**The best setting in detail**

- **Safe months:** 10 of 32: July, September and October 2021, and May to November 2022. **July 2021 was flagged
  fragile in advance,** so it ran the two-slot engine instead of the AQ basket, and lost −10% instead of −57%.
- **Profit per trade by year:** +2.15%, +2.20%, +2.51%.
- **Other buy pattern** (10:00 and 13:00 the next session): level 1 in all three years at +2.12% a trade (gate D
  passed).
- **Without VLO, MPC or PSX,** the chance of a passing year stays at 0.70–0.81 (gate C passed).

**Gates**

| Gate | Result |
|---|---|
| A | Fails: 2021 had 7 months of +5%, and A needs 8 (one spare) |
| B | Passes |
| C | Passes |
| D | Passes |
| E | Passes: 0.82 against 0.56 |
| F | Fails: deflated Sharpe 0.88 (needs 0.95) and PBO 0.70 (needs ≤ 0.05) |

## Read with care

- **One event.** Every setting that flagged July 2021 as fragile (the 60-session level settings) did very well;
  every setting that did not (all the others) kept the −57% month. The training years hold one such crash, so the
  result rests on one call.
- **PBO 0.70.** The setting that is best on part of the months is usually not best on the rest. The family's
  winner is not stable, and choosing the 60-session level is close to choosing the answer.
- **Not run on 2024–2026.** The gates failed, so under the project's rules there is no test-year run unless the
  owner asks for one, as for runs 29–35. Run 35 already showed that this basket's crashes on the test years
  (April and October 2024) were refiner-only moves. Whether a market-wide fragility measure would have flagged
  those months is unknown.

## What it means

This is the first design to hold the −10% floor and keep model AQ's months of +5% together on the training years.
The gap to passing is small (one spare month in 2021, and the deflated Sharpe ratio 0.88 against 0.95). The evidence
behind it is thin: one flagged crash, and an unstable family.
