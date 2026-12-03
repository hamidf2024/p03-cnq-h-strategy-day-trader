# Model AQ: a CNQ-based basket with refiners and pipelines (2026-12-03)

**Owner's decision (2026-12-03):** "you can consider several stocks, but CNQ base". Stocks: the data already on the
Mac (pipelines ENB and TRP; refiners VLO, MPC and PSX). The four goals are scored the same way on the combined trade
list, as confirmed by the owner:

- every trade is $1,000, from any stock;
- G = profit per trade; WR = share of winners;
- S = months whose average trade is > 1%;
- GM = months whose total (the sum of every trade opened that month, in % of $1,000) is ≥ 5%, with at most two
  losing months a year, each ≥ −10%;
- trades in different stocks may be open at the same time; two buys of the same stock at the same moment count once.

Example: in one month, CNQ +3%, ENB +3% and VLO −1% give a month total of +5% and an average trade of +1.67%.

**Result: no setting passed, but the best basket is the closest any model has come on the training years.**

- **Best setting:** CNQ (model Z) plus one buy a month in each refiner.
- **Chance of a passing year:** 0.67, against model Z's 0.56.
- **PBO 0.03:** for the first time, the family's best setting is not explained by selection.
- **What fails:** the whole result breaks on one month. In July 2021, every energy buy hit its 15% stop on the same
  day, and that month lost 57%.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage45_basket.py` (modes `others` and `select`).
- Small library change: `src/s13_lib.py` can build the same panel for another group of symbols (environment variable
  `S13_STOCKS`), and `src/stage14_information_test.py` skips its CNQ-only summary when CNQ is not in the group. With
  the variable unset, both behave exactly as before.
- Results: `results/experiments/stage45_basket.json`.

## Design (fixed before any result)

**CNQ: model Z's campaign, unchanged.**

- It buys on the month's first strong day: model R's forecast at trailing rank ≥ 0.5, and price regime ≥ 20 sessions.
- Two buys: at the close, and at 10:00 the next session.
- Each buy: +3% target, stop S, 60 sessions.
- Check: with S = 15%, the CNQ part equals model Z exactly (56 trades, +2.13%).

**Added stocks: the same campaign, each with its own forecast.**

- The forecast uses the same features and walk-forward method as model R, trained on the five added symbols
  together.
- Each stock's peers are the other added symbols. The oil and sector inputs are the same as model R's.
- Each stock also has its own price regime.
- Forecast quality (rank correlation with the next 20 sessions, 2021–2023): ENB 0.23, TRP 0.16, VLO 0.19, MPC 0.16,
  PSX 0.12. Model R's on CNQ is about 0.3.

**Family (24 settings)**

| Choice | Options |
|---|---|
| Added group | pipelines (ENB, TRP) / refiners (VLO, MPC, PSX) / all five |
| Added-stock engine | two buys (as Z) / one buy at the close |
| Added-stock regime filter | on / off |
| Stop for every trade (CNQ included) | 15% / 10% |

**Gates**

- **A:** on the combined list, in each training year: S and GM ≥ need + 1, at most two losing months, none below
  −10%; G ≥ 1.25%; WR ≥ 55%.
- **B:** the added stocks' own trades make G ≥ 1% in every year.
- **C:** dropping any one added stock still leaves P(year passes all four) above Z's.
- **D:** the other buy pattern (10:00 and 13:00 the next session): level 1 on S and GM every year, with G ≥ 1.0%.
- **E:** P(year passes all four) above Z's.
- **F:** E against the better of Z and M, plus PBO ≤ 0.05, plus deflated Sharpe ≥ 0.95.
- Trials counted: the ledger, plus the loop (AH–AP, 168), plus AQ's 24.

## Result (2021–2023)

| Group (best setting) | Trades | Profit / trade | Win rate | Months of +5% a year | Worst months | P(all four) | Added stocks' profit / trade |
|---|---|---|---|---|---|---|---|
| Model Z alone (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 | — |
| **Refiners, one buy, no regime filter, 15% stop** | 143 | +2.24% | 94.4% | 8 / 11 / 9 | −57 / +3 / +0.1 | **0.67** | +2.31% (87 trades) |
| Refiners, two buys, no regime filter, 15% stop | 230 | +2.22% | 94.3% | 8 / 12 / 9 | −66 / +6 / −5.4 | 0.66 | +2.25% |
| Refiners, one buy, regime filter, 15% stop | 132 | +2.12% | 94.7% | 8 / 9 / 9 | −39 / −27 / −9 | 0.34 | +2.11% |
| Pipelines, one buy, 15% stop | 108–115 | +0.9% | 85% | 8 / 8 / 5 | down to −34 | 0.11 | −0.3% to −0.4% |
| All five, one buy, no regime filter, 15% stop | 202 | +1.51% | 89.1% | 8 / 9 / 5 | down to −60 | 0.17 | +1.27% |

**The best setting by stock:** CNQ 56 trades, +2.13% (94.6% winners); MPC 27, +3.04% (100%); VLO 31, +2.08% (90.3%);
PSX 29, +1.87% (93.1%).

**Gates for the best setting:**

| Gate | Result |
|---|---|
| A | Fails: July 2021 lost 57% |
| B | Passes: the refiners made +1.66%, +3.01% and +2.08% in the three years |
| C | Passes: without VLO, MPC or PSX, P(all four) stays at 0.65–0.66 |
| D | Fails: the other buy pattern reached level 1 in 2 of 3 years |
| E | Passes: 0.67 against 0.56 |
| F | Fails: deflated Sharpe 0.52 (model Z 0.24); PBO 0.03 passes |

- **10% stops** made every group worse (P(all four) 0.01–0.24), as models AM–AO found for CNQ.
- **Pipelines** lost money as added trades.
- **Floor:** no setting kept every month within −10%.

**The month that breaks it.** In July 2021, CNQ bought on July 2 and 6, PSX on July 6 and VLO on July 7. On July 19,
oil fell sharply, and all four buys hit their 15% stops on the same day (MPC's buy went on to its +3% target).
In the other 31 months, the worst total was −6.3%.

## What it means

1. **The refiners added good trades.** They made +2.3% a trade with 94% winners and a forecast of their own, which
   CNQ alone could not supply (models AH–AP). The family's best is not explained by selection (PBO 0.03), and its
   deflated Sharpe ratio (0.52) is the highest of any family so far.
2. **They do not diversify the bad month.** Refiners' monthly totals moved with CNQ's (correlation 0.76). When oil
   falls hard, every energy buy is stopped together. Each added trade risks up to 15% of one $1,000 stake, so four
   buys stopped together lose 60% of a stake against a 10% floor.
3. **Only one such month in the training years.** Any rule designed now to avoid July 2021 would be fitted to a
   single event. It would need to be justified on general grounds and fixed before testing.
