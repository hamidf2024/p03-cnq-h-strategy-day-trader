# Model BJ: two stakes under one price stop, the second bought on a dip (2026-12-03)

Field: risk budgeting and stop placement. Risk is fixed per idea ("R"), and Kaminski and Lo (2014), "When do stop-loss
rules stop losses?", found that stops help when returns trend. The July 2021 loss was a four-day staircase (model BI).
Model AM had put model Z's two fixed-time buys under one stop and lost winners. BF and BH showed that a stake bought on
a dip is a good trade, and no model Z winner fell more than 10% below its entry.

BJ sets one stop price per signal, S% below the signal-day close. The first stake is bought at that close; the second
only on a dip of d%, so its distance to the same stop is only S − d. The total risk if both are stopped is S + (S − d).

**Result: no setting passed. The floor held in all three years for two settings, and the per-trade results were the
best yet, but months of +5% collapsed.**

- With S 10% and d 5%, the first stakes made +2.66% a trade, with 27 of 28 winners. That is better than with Z's 15%
  stop (+2.48%).
- Overall that setting made +2.59% a trade with 94.9% winners; worst months −7 / −1.5 / +3.
- Its chance of a year passing G, WR and S was 0.94, and its deflated Sharpe ratio 0.85; both are the highest in the
  project.
- But the dip stake filled in only 11 of 28 months, so months of +5% were 2 / 2 / 5. The chance of a passing year for
  all four goals was only 0.01.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage66_common_stop_dip.py`.
- Results: `results/experiments/stage66_common_stop_dip.json`.

## Design (fixed before any result)

- **Signals:** model Z's.
- **Stake 1:** at the signal-day close.
- **Stake 2:** a limit d% below the signal-day close, live 10 sessions.
- **Exits:** both stakes share one stop price, signal-day close × (1 − S/100). Each has its own +3% target from its own
  fill; 60 sessions.

| (S, d) | Risk if both are stopped |
|---|---|
| (6, 3) | 9% |
| (7, 4) | 10% |
| (7, 3) | 11% |
| (8, 5) | 11% |
| (8, 4) | 12% |
| (10, 5) | 15% |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BI, 394), plus BJ's 6.

## Result (2021–2023)

| (S, d) | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(G, WR, S) | P(all four) |
|---|---|---|---|---|---|---|---|
| Z (reference, 15% stops) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | — | 0.56 |
| **(10, 5)** | 39 | **+2.59%** | **94.9%** | 2 / 2 / 5 | **−7 / −1.5 / +3** | **0.94** | 0.01 |
| (8, 5) | 39 | +2.12% | 87.2% | 2 / 1 / 4 | **−5 / −8.4 / −0.2** | 0.82 | 0.00 |
| (8, 4) | 43 | +2.15% | 88.4% | 2 / 3 / 5 | −2 / −12.2 / −1.2 | 0.82 | 0.01 |
| (7, 4) / (7, 3) | 43–49 | +1.23% to +1.26% | 77–78% | 2–3 / 3–5 / 3–4 | −1 to −8.1 / −11.4 to −12.2 / −10.1 to −11.1 | 0.51–0.52 | 0.00–0.05 |
| (6, 3) | 49 | +0.75% | 69.4% | 2 / 5 / 3 | −10.0 / −12.2 / −9.1 | 0.30 | 0.03 |

- **Stops of 6–8% cut real winners** (the win rate fell to 69–88%). A 10% stop cut almost none.
- **A dip of 5% within 10 sessions comes in about 4 months of 10**, so most months had only one stake. One +3% winner
  is below the +5% bar.
- **Gates:** none passed. Peers reached level 1 in 0 of 18 stock-years (too few trades), the shifted pattern reached it
  in no year, and PBO was 0.33.

## What it means

This is the clearest picture yet of the trade-off. Model Z's signals with a 10% price stop are excellent trades, about
19 in 20 winners at +2.6%, and they hold the floor. But they come about once a month, and goal 4 needs two winners in
most months.
