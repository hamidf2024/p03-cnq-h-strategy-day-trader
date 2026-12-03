# Model BA: a crash-risk-scaled number of open trades (2026-12-03)

Field: econometrics of crash risk. The model follows "Taming momentum crashes" (Bianchi, De Polis and Petrella),
which scales exposure by a time-varying negative-skew term on top of volatility, and Daniel and Moskowitz (2016).
The engine is model AZ's (docs/49); only the stress reading changes.

**Result: no setting passed, but one setting held the −10% floor in all three years** (the first in this loop).
Negative skew alone with two slots, at (0.50, 0.80), had worst months −6.3% / +3.0% / −3.6%. It reached only
5 / 8 / 1 months of +5%, with 54 trades: the floor was again held by trading less.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage57_crash_risk_slots.py`.
- Results: `results/experiments/stage57_crash_risk_slots.json`.

## Design (fixed before any result)

**Candidate buys** and **slot rule:** as model AZ.

**Stress reading** at the previous close, from the equal-weight CNQ + refiners daily return:

- "skewdd": the average of the trailing percentiles (previous 250 sessions) of minus the 60-session skewness and of
  the 20-session downside semi-deviation;
- "skew": the trailing percentile of minus the 60-session skewness alone.

| Choice | Options |
|---|---|
| Measure | skewdd / skew |
| Thresholds (p_lo, p_hi) | (0.50, 0.80) / (0.33, 0.67) |
| K_max | 3 / 2 |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AZ, 324), plus BA's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Months of +5% | Worst months | P(all four) | Skipped buys |
|---|---|---|---|---|---|---|
| AQ, no limit (reference) | 143 | +2.24% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | — |
| Best P4: skewdd, (0.33, 0.67), K_max 3 | 77 | +2.34% | 6 / 9 / 4 | −15 / +3 / +0.1 | 0.30 | 66 at +2.12% |
| Floor in all years: skew, (0.50, 0.80), K_max 2 | 54 | +2.34% | 5 / 8 / 1 | −6.3 / +3 / −3.6 | 0.12 | 89 at +2.18% |
| Other K_max 3 settings | 70–82 | +2.16% to +2.32% | 6 / 9 / 3 | −15 to −30 / +3 / +0.1 | 0.25 | 61–73 at +2.15% to +2.35% |
| Other K_max 2 settings | 48–60 | +2.12% to +2.31% | 4–6 / 6–8 / 1–2 | −15 / +3 / −3.6 | 0.01–0.15 | 83–95 at +2.2% to +2.3% |

- **The skew reading was mid-range before July 2021** (percentile 0.47–0.48), higher than volatility's 0.19–0.21.
  It cut the crash month to −15% with three slots in three of four settings, against −30% for AZ.
- **The buys it skipped were slightly worse than the ones it kept** (+2.1% to +2.2% skipped against +2.3% kept in the
  best settings). This is the first slot rule whose skipped buys were not better than the kept ones.
- **Gates:** B passed for three K_max 3 settings. A, C, D, E and F failed. The best deflated Sharpe ratio was 0.84
  (skew, K_max 2); PBO 0.00.

## What it means

Negative skew carries some warning that volatility does not: it rises after a few sharp down days even when the
overall level of volatility is low. That warning is still too weak to cut buys without also cutting the profit
needed for +5% months. The next step is to keep all buys in calm skew and to change the exit (a smaller stop) only
when skew is high, rather than to skip buys.
