# Model AZ: a volatility-scaled number of open trades (2026-12-03)

Field: control and volatility-managed exposure. The model follows the uncertainty-penalised controller of CAST
(arXiv 2609.14205), which shrinks positions as forecast uncertainty rises, and volatility-managed portfolios
(Barroso & Santa-Clara 2015; Moreira & Muir 2017). Every trade here is a fixed $1,000, so "exposure" means the number
of trades open at the same time.

**Result: no setting passed.** Calm readings came right before the July 2021 crash (stress percentile 0.19–0.21), so
the limit did not tighten in time. With three slots July 2021 still lost −30%; with two slots it lost −15%. Fewer open
trades also meant fewer good months: the skipped buys made +2.3% to +2.4% a trade.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage56_vol_scaled_slots.py`.
- Results: `results/experiments/stage56_vol_scaled_slots.json`.

## Design (fixed before any result)

**Candidate buys.** Model AQ's best setting (CNQ model Z plus one buy a month in VLO, MPC and PSX; +3% target, 15%
stop, 60 sessions), taken in time order.

**Stress reading** at the previous close: the trailing percentile (previous 250 sessions) of

- "basket": the 20-session realised volatility of the equal-weight CNQ + refiners daily return, or
- "cnq": CNQ's own 20-session realised volatility.

**Allowed open trades K.** K_max when the percentile is below p_lo; 2 between p_lo and p_hi (1 if K_max is 2); 1 at or
above p_hi. A candidate is bought only if fewer than K trades are open.

| Choice | Options |
|---|---|
| Measure | basket / CNQ |
| Thresholds (p_lo, p_hi) | (0.50, 0.80) / (0.33, 0.67) |
| K_max | 3 / 2 |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AY, 316), plus AZ's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Months of +5% | Worst months | P(all four) | Skipped buys |
|---|---|---|---|---|---|---|
| AQ, no limit (reference) | 143 | +2.24% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | — |
| Best: CNQ volatility, (0.50, 0.80), K_max 3 | 82 | +2.17% | 8 / 8 / 3 | −30 / +3 / +0.1 | 0.29 | 61 at +2.33% |
| Basket volatility, K_max 3 | 75–82 | +2.08% to +2.16% | 6–7 / 8 / 2 | −30 / +3 / −3.6 | 0.16–0.22 | 61–68 at +2.3% to +2.4% |
| Any measure, K_max 2 | 53–60 | +2.03% to +2.12% | 4–6 / 6–8 / 2 | −15 / +3 / −3.6 to −6.6 | 0.02–0.16 | 83–90 at +2.3% |

- **No setting held the −10% floor in all three years.** K_max 2 cut July 2021 from −57% to −15% (one stop instead of
  several), but a single 15% stop still breaks the floor.
- **Win rate rose to about 93–94%,** yet months of +5% fell, mainly in 2023 (2–3 months), because a month needs about
  two winning trades to reach +5%.
- **Gates:** B passed for the K_max 3 settings. A, C, D, E and F failed: deflated Sharpe ratio 0.34–0.50, the other buy
  pattern reached level 1 in at most 1 of 3 years. PBO 0.00 (the ranking was stable, but every setting was below Z).

## What it means

Volatility-managed exposure works when volatility clusters, so a calm period predicts a calm next month. The July
2021 crash came out of a calm period. The cap on open trades therefore mostly removed good trades in calm months.
It did not remove the crash trades.
