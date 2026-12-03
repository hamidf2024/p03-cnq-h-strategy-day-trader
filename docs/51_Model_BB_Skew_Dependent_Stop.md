# Model BB: a smaller stop when crash risk is high (2026-12-03)

Field: crash-risk econometrics (as model BA: "Taming momentum crashes"; Daniel and Moskowitz 2016), applied to the
exit instead of the entry. Model BA skipped buys when negative skew was high; it protected the floor but removed good
trades. BB keeps every buy of model AQ and only tightens the stop on the buys made when skew is high.

**Result: no setting passed, and the smaller stop made things worse.** The buys made in high-skew periods were good
buys: with the normal 15% stop they made +1.8% to +3.0% a trade. With a 10% stop they made +1.0% to +1.8%, and with
a 5% stop −0.4% to +0.5%. July 2021 was not caught. The reading before its first buy (0.47–0.48) was below both
thresholds; in the two settings where later July buys got the smaller stop, the month still lost −25% and −51%.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage58_skew_exit.py`.
- Results: `results/experiments/stage58_skew_exit.json`.

## Design (fixed before any result)

- **Candidate buys:** model AQ's best setting (CNQ model Z plus one buy a month in VLO, MPC and PSX; +3% target, 15%
  stop, 60 sessions).
- **Reading at the previous close:** as model BA. "skew" is the trailing percentile of minus the 60-session skewness
  of the basket return. "skewdd" averages that with the percentile of the 20-session downside semi-deviation.
- **Rule:** if the reading is at least th, the buy is re-run on the 5-minute bars with a stop of S_hi%. The target and
  the 60-session limit are unchanged. Re-running with 15% reproduced every candidate exactly.

| Choice | Options |
|---|---|
| Measure | skew / skewdd |
| Threshold th | 0.50 / 0.67 |
| Stop when high (S_hi) | 10% / 5% |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–BA, 332), plus BB's 8.

## Result (2021–2023)

| Setting | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) | High-skew buys: 15% stop → new stop |
|---|---|---|---|---|---|---|
| AQ, 15% always (reference) | +2.24% | 94.4% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | — |
| Best: skewdd, 0.67, 10% | +2.06% | 93.0% | 8 / 10 / 9 | −57 / −11 / +0.1 | 0.41 | 13 buys: +3.0% → +1.0% |
| skew, 0.50, 10% | +1.97% | 91.6% | 8 / 10 / 7 | −51 / −11 / +0.1 | 0.40 | 64 buys: +1.8% → +1.2% |
| skew, 0.50, 5% | +1.56% | 83.2% | 8 / 9 / 7 | −25 / −30 / −26 | 0.24 | 64 buys: +1.8% → +0.3% |
| Other settings | +1.53% to +1.96% | 85–92% | 8 / 9–10 / 7–9 | −55 to −66 / −9 to −30 / +0.1 to −26 | 0.25–0.41 | 13–48 buys: +2.5% to +3.0% → −0.4% to +1.8% |

- Every setting has all 143 buys. Every setting lowered the chance of a passing year (AQ 0.67 → 0.24–0.41).
- **A tighter stop creates new losing months.** With 5%, months that had no loss lost −26% to −30% in 2022 and 2023.
- **Gates:** B passed in six settings. A, C, D, E and F failed: deflated Sharpe ratio 0.15–0.46, PBO 0.67.

## What it means

The strategy buys strength after a dip and needs room: model AM had already shown that 16 of model Z's 53 winners
first fell more than 5%. A stop tight enough to protect the month cuts those winners first. Negative skew does not
mark buys that go on to fail, so it cannot be used to decide which buys get the smaller stop.
