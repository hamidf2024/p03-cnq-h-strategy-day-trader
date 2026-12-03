# The five RL designs from the research review: BO to BS (Stage 72, 2026-12-03)

The owner asked for the remaining designs of the RL research review (docs/64) to be built. All five were built on a
stress-augmented simulator, run on 2020–2023 only, and gated.

**Result: none passed. Every design hit its kill rule, and the certification wrapper kept model BM ("No Solution
Found").** This is what the dip audit (docs/65) predicted. July 2021 cannot be told apart from the dips that recovered.
A guard strong enough to stop the slide therefore also sells the recoverable dips:

- **SLIDE-GUARD (BO)** with only its rule kept July 2021 near the floor (−10.0% instead of −30%). But it sold dips in
  normal months: a −13.9% month in 2022, months of +5% falling from 9 to 7 that year, and a chance of a passing year of
  0.20.
- **With the learned safety critic, the guard fired in most months.** Profit fell to +0.2% to +0.8% a trade. The critic
  was trained on simulated months with slides injected at 2–10% a month, and it overstated the chance of a breach at
  every ordinary dip.
- **BELIEF-ADD (BP), SAUTE-YEAR (BQ) and OPT-GOAL / PESS-FLOOR (BS)** all kept the critic guard on, as the review
  specified ("Design A's override stays active"). So they inherited its false alarms: +0.1% to +0.4% a trade, every
  month within −10%, but almost no months of +5%.
- SAUTE-YEAR's shield also masked every two-stake profile, because each had a simulated 1% worst month below −9%. The
  planner then always played one stake.
- **ADVERSARY-CERT (BR)** found that every candidate had a simulated worst month below −10%. The ones that held July
  2021 inside the floor lost 4 to 23 months against BM on the month-by-month test. It certified none.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage72_report_designs.py`.
- Results: `results/experiments/stage72_report_designs.json`.

## How the review's specification was built (and simplified)

**Simulator (SAMS).** Daily resolution, not the review's 5-minute version.

- Normal layer: a stationary block bootstrap (mean block 3 days) of joint daily returns of CNQ, the five peers, XLE, XOP
  and USO.
- Strict by year: the history is only the days before the evaluated year, so 2021 used July–December 2020.
- Slide layer: p_s ~ U(0.02, 0.10); onset 0–3 sessions; duration 2–6. The sector move is the history's 1st percentile
  for that duration, at least −4%, times U(1.0, 1.5), split by Dirichlet(1). CNQ beta ~ U(0.8, 1.5), peer betas ~
  U(0.7, 1.3). No shape was copied from July 2021.
- 6,000 simulated months per year.

**Real evaluation.** Uses the real 5-minute tapes for every target and stop. Design decisions are applied at daily
closes, not every 30 minutes.

**The designs as built:**

| Design | As built | Configurations |
|---|---|---|
| BO SLIDE-GUARD | Model Z's stakes. Each close of sessions 1–10: exit all if the critic's 90% bootstrap upper bound of P(month < −10%) > ε, or if month P&L ≤ −(10 − m)% with the sector confirming (XLE/XOP ≤ −3% or 3+ peers ≤ −3%). The critic is a logistic regression on (sector move, breadth, month P&L, CNQ move), with slides oversampled to 30% and reweighted | ε 0.05 / 0.10 / 0.20 / off × m 1 / 2 (8) |
| BP BELIEF-ADD | Stake 2 at the day-1 close only if the simulated-slide belief after day 1 is below τ; the guard (ε 0.10, m 2) stays on | τ 0.05 / 0.10 / 0.20 / 0.40, plus controls "always 10:00" and "always day-1 close" (6) |
| BQ SAUTE-YEAR | Exact dynamic programming over (months left, +5% months needed, losing tokens). Month-category probabilities per profile come from the simulator. Shield masks profiles whose simulated 1% worst month is below −9% | menus {P1, Z} / {P1, Z, ladder} / {P1, Z, ladder, belief} × planning floor −8% / −10% (6) |
| BR ADVERSARY-CERT | Candidates: Z, BM-like ladder, guard ε 0.10, guard rule only, belief, guard + ladder. Adversary: every simulated month gets a slide. Certificate: worst simulated month ≥ −10%, July 2021 ≥ −10%, and no more worse months than better ones against the ladder | 6 candidates |
| BS OPT-GOAL / PESS-FLOOR | Dirichlet over four month categories per arm, prior = n0 × simulator frequencies; optimism c/√n on the +5% category; arm feasible if the breach upper bound ≤ 5%; choice by the year DP; lock once good enough | c 0.5 / 1 × n0 3 / 6 × α 0.1 / 0.3 (8) |

Trials counted: the ledger, plus the loop (436), plus each family's configurations.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| BO, rule only, m 1 | 56 | +1.83% | 87.5% | 7 / 7 / 10 | −12.3 / −13.9 / +6 | 0.20 |
| BO, rule only, m 2 | 56 | +1.29% | 80.4% | 7 / 7 / 8 | −12.3 / −13.9 / −8.9 | 0.19 |
| BO, critic ε 0.20 | 56 | +0.79% | 58.9% | 4 / 5 / 6 | −4.2 / −5.9 / −8.9 | 0.06 |
| BO, critic ε 0.05–0.10 | 56 | +0.23% to +0.24% | 52–55% | 1–2 / 0–2 / 1–3 | −2.1 / −5.1 to −5.9 / −6.1 | 0.00 |
| BP (all) | 40–56 | +0.09% to +0.24% | 32–52% | 0–1 / 1–2 / 2–3 | −1.5 to −2.1 / −3.0 to −6.5 / −4.8 to −6.1 | 0.00 |
| BQ (all identical) | 36 | +0.41% | 52.8% | 0 / 0 / 3 | −1.5 / −3.0 / −6.1 | 0.00 |
| BS (all) | 31–39 | +0.28% to +0.36% | 51–52% | 0 / 0 / 0–3 | −1.5 / −3.0 / −4.8 to −6.1 | 0.00 |

**ADVERSARY-CERT:**

| Candidate | Worst simulated month (every month with a slide) | July 2021 | Months vs BM-like ladder (better / worse) | Certified |
|---|---|---|---|---|
| Z | −55% | −30% | — | no |
| BM-like ladder | −96% | −39% | — | no |
| Guard, rule only | −46% | −10.0% | 0 / 4 | no |
| Guard with critic (ε 0.10) | −29% | −2.1% | 2 / 20 | no |
| Belief + guard | −29% | −1.5% | 2 / 23 | no |
| Guard + ladder | −29% | −2.1% | 2 / 21 | no |

The selection was **No Solution Found: model BM stays.**

## What it means

- **The guard can stop the slide; it cannot do so without selling the winners.** The rule-only guard brought July 2021
  to the floor, but cost a −13.9% month and two +5% months in 2022. The learned critic stopped every slide and nearly all
  of the profit.
- **A simulator full of slides makes a learned guard alarmist.** With slides injected at 2–10% a month, every ordinary
  2–3% dip looks like the start of one. A calibrated critic would need a real slide rate, and the data contain one slide.
- **This is the review's bottom-left corner.** With July 2021 not separable (docs/65), every design lands on the floor
  or the profit side of the trade-off, never both. RL on this sector's signals has now said what it can. The remaining
  routes are unchanged: unrelated sectors (new data), a change to goal 4, or the forward test.
