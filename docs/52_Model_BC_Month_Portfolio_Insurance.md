# Model BC: month-level portfolio insurance (a kill switch at the floor) (2026-12-03)

Field: portfolio insurance and drawdown control: constant-proportion portfolio insurance (Black and Jones 1987;
Perold and Sharpe 1988) and drawdown-constrained investing (Grossman and Zhou 1993). These keep a portfolio above a
floor by cutting exposure as the cushion above the floor shrinks. With an all-or-nothing multiplier the rule becomes
"close everything when the cushion is gone". BC does not forecast anything: it watches each month's running total and
closes the month's open trades when the total reaches the floor.

**Result: no setting passed. The floor held in all three years for L 8% and 6%, but the switch fired in 9 to 19 of
34 months, not just in the crash month.** The trades it closed made −2.7% to −4.2% a trade. With the normal exits,
most of them would have recovered to the +3% target. The chance of a passing year fell to 0.08 at best (AQ 0.67).

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage59_month_insurance.py`.
- Results: `results/experiments/stage59_month_insurance.json`.

## Design (fixed before any result)

- **Candidate buys:** model AQ's best setting (CNQ model Z plus one buy a month in VLO, MPC and PSX; +3% target, 15%
  stop, 60 sessions).
- **Month groups:** each month's buys form a group, by entry month, the way goal 4 counts them.
- **Running total:** at the close of every 5-minute bar, the closed trades' results plus the open trades' marked
  results (bar close against entry price).
- **Switch:** if the running total is at or below −L, every open trade of that group is sold at that bar's close, and
  no further buy is made that month.
- **Closed profit counts:** "yes" lets closed winners widen the cushion; "no" counts only closed losses.
- Re-running with no switch reproduced every candidate exactly.

| Choice | Options |
|---|---|
| Floor L | 10% / 9% / 8% / 6% |
| Closed profit counts | yes / no |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–BB, 340), plus BC's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Losing months | Worst months | P(all four) | Switch fired |
|---|---|---|---|---|---|---|---|---|
| AQ, no switch (reference) | 143 | +2.24% | 94.4% | 8 / 11 / 9 | 2 / 0 / 0 | −57 / +3 / +0.1 | 0.67 | — |
| L 10%, profit counts | 135 | +1.35% | 77.0% | 7 / 8 / 6 | 3 / 3 / 4 | −14.9 / −11.8 / −10.6 | 0.01 | 9 months, 29 trades at −4.1% |
| L 8%, profit counts | 129 | +1.24% | 75.2% | 6 / 8 / 5 | 4 / 3 / 5 | −9.5 / −9.1 / −8.7 | 0.08 | 11 months, 30 trades at −4.0% |
| L 6%, profit counts | 128 | +1.08% | 70.3% | 6 / 7 / 4 | 4 / 4 / 6 | −6.3 / −9.1 / −8.5 | 0.02 | 13 months, 37 trades at −3.2% |
| "Closed losses only" settings | 127–133 | +0.76% to +1.01% | 61–70% | 4–6 / 5–6 / 3–4 | 3–4 / 5–6 / 4–6 | −6.2 to −14.9 / −9.1 to −11.7 / −8.5 to −10.6 | 0.00–0.02 | 15–19 months |

- **July 2021 was cut from −57% to −8.3% (L 8%) or −6.0% (L 6%).** With L 10% or 9% it still lost −14.9%: on
  2021-07-19 the basket opened below the floor, so the switch sold below it.
- **The floor costs more than the crash.** A crash month like July 2021 came once in 34 months. With L 8% the
  switch fired in ten other months; under the normal exits at least nine of them ended without a loss (AQ had only two
  losing months in 34). The switch cannot tell a crash from a recoverable dip while the month is still running.
- **Gates:** none passed. Deflated Sharpe ratio 0.01–0.13, PBO 0.33, the other buy pattern made about 0% to +0.4% a
  trade.

## What it means

This is the clearest evidence so far for the conflict in goal 4 with this strategy. Its profit comes from buys that dip
and then recover to +3%. A −10% month floor, enforced while the month is running, closes those buys at the bottom of
the dip. The floor can be held, as models AI, AS, AT, BA and now BC show. But every way of holding it either trades
less or sells the dips that pay for the months of +5%.
