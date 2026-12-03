# Model AY: a statistical jump-model regime gate on the basket (2026-12-03)

Field: regime models. The model follows Shu, Yu and Mulvey (2024), "Downside risk reduction using regime-switching
signals: a statistical jump model approach" (arXiv 2402.05272). On the S&P 500 from 1990 to 2023, their in-or-out
rule halved the maximum drawdown (−27% against −55%) with a higher Sharpe ratio than buy-and-hold or a hidden Markov
model.

**Result: no setting passed.** The "bear" state did not flag July 2021 in any setting. The buys it skipped were
*better* than the ones it kept: +2.4% to +3.0% a trade, against +1.7% to +2.2%.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage55_jump_model_gate.py`.
- Results: `results/experiments/stage55_jump_model_gate.json`.

## Design (fixed before any result)

**Basket return.** The equal-weight daily return of CNQ, VLO, MPC and PSX.

**Features.** Each day, from returns up to that day:

- the exponentially weighted downside deviation (half-life h1);
- two Sortino ratios (half-lives h2 and h3);
- all standardised with the fit window's mean and spread.

**Fit.** A two-state jump model: centroids alternate with a dynamic-programming state path that pays a penalty λ for
every change of state.

- It is refitted at the start of each month on the previous 500 sessions, up to the previous close. Because the data
  begin in July 2020, at least 200 sessions are required, so the first fits start in spring 2021.
- The bear state is the one whose days had the lower mean return in the fit window.
- Within the month, the state is extended day by day with the same penalty.

**Gate.** Applied to model AQ's candidate buys. A buy is skipped when the state at the previous close is bear: all
buys ("all"), or only the refiners' buys ("refiners").

**Family (8 settings)**

| Choice | Options |
|---|---|
| Penalty λ | 10 / 50 |
| Half-lives (h1, h2, h3) | (10, 20, 60) / (20, 40, 120) |
| Gate | all buys / refiner buys only |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AX, 308), plus AY's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Months of +5% | Worst months | P(all four) | Skipped buys |
|---|---|---|---|---|---|---|
| AQ, no gate (reference) | 143 | +2.24% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | — |
| Refiners only, λ 50 (both half-life sets) | 112 | +2.18% to +2.19% | 7–8 / 10 / 10 | −57 / +6 / +6 | 0.66–0.67 | 31 at +2.4% |
| Refiners only, λ 10 | 109–112 | +2.02% to +2.04% | 7 / 10 / 9 | −57 / +3–6 / +0.1 | 0.65 | 31–34 at +2.9% |
| All buys | 85–91 | +1.70% to +1.95% | 6–8 / 6–8 / 2–5 | −57 / +3–9 / +0.1–8 | 0.20–0.27 | 52–58 at +2.7% to +3.0% |

- **July 2021 was not flagged as bear in any setting,** so that month stayed at −57%.
- **The bear state flagged the wrong buys.** Basket pullbacks, which raise downside deviation, are when this strategy
  buys best: model Z buys strength after a dip has settled.
- **Gates:** B, C and E passed for the refiner-only settings. A, D and F failed: the deflated Sharpe ratio was
  0.36, and the other buy pattern reached level 1 in 1 of 3 years. PBO 0.33.

## What it means

A drawdown regime model built for buy-and-hold index exposure does the opposite of what this strategy needs. It
signals "bear" in pullbacks, which are this strategy's best entries, and it reacts too slowly to a sudden one-day
crash like July 19, 2021. That lag is exactly the limitation the paper itself reports.
