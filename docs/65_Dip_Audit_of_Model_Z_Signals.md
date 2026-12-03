# Dip audit of model Z's training signals (Stage 71, 2026-12-03)

The RL research review (docs/64) named one test that decides whether any RL design can do better than about 0.62.
Could information from the first one or two sessions after a signal tell the July 2021 slide apart from the dips that
recovered? This is a descriptive check, not a model.

**Answer: no.** At the session-1 and session-2 closes, July 2021 looked like several winning signals:

- The sector fund had fallen as much on other signals that went on to win. Measured against its own recent volatility,
  XLE's two-day move was −2.01 standard deviations in July 2021 and −1.89 in October 2023, which won +6%.
- After one session the order reverses: −1.89 in July 2021 against −2.00 in February 2023, which won +6.65%.
- All five peers were down on both days in July 2021, as in February 2023, July 2022, May 2023 and August 2022, which
  all won.

Only a threshold placed exactly at July 2021's own value (XLE −4.5% over two sessions) would single it out. That fits
one example, and it is not a rule.

- Code: `src/stage71_dip_audit.py`.
- Results: `results/experiments/stage71_dip_audit.json` (returns in % only, no prices).
- Training years only; the data copies were cut at 2023-12-29 and deleted afterwards.

## What was measured

For each of model Z's 28 CNQ signals (2021–2023), at the closes of sessions 1, 2 and 3 after the signal day:

- CNQ's return from the signal-day close;
- XLE's and USO's returns over the same window;
- the number of the five peers (SU, CVE, IMO, XOM, CVX) below their signal-day close;
- CNQ's lowest 5-minute low so far.

Each signal was matched with its outcome: the two Z stakes summed, and whether either was stopped.

## The losing signal against the closest winners

| Signal | Outcome (two stakes) | Session 1: CNQ / XLE / peers down | Session 2: CNQ / XLE / peers down / USO | XLE 2-session move in standard deviations |
|---|---|---|---|---|
| **2021-07-02** | **−30% (both stopped)** | −1.5% / −3.2% / 5 | −2.7% / −4.9% / 5 / −4.5% | **−2.01** |
| 2023-10-02 | +6% | +0.3% / −0.1% / 2 | −4.7% / −3.4% / 5 / −4.8% | −1.89 |
| 2023-02-16 | +6.65% | −4.8% / −3.6% / 5 | −5.6% / −4.0% / 5 / −2.6% | −1.58 |
| 2023-05-09 | +6% | −0.8% / −1.2% / 5 | −2.3% / −2.3% / 5 / −2.5% | −1.06 |
| 2022-07-08 | +6% | −0.8% / −0.9% / 5 | −2.9% / −2.9% / 5 / −7.3% | −0.65 |
| 2022-08-03 | +7.89% | −2.3% / −3.7% / 5 | −0.2% / −1.8% / 5 / −2.8% | −0.62 |

The other losing signal, 2021-06-29 (−12.3%: one stake stopped in the July slide), rose on both of its first two
sessions, so no early check could have flagged it.

## What it means

The research review set this as the condition for any design that acts on early information. That covers shields,
recovery layers, belief-based second stakes and gated exits. The condition is not met on these data. An exit rule
tight enough to catch July 2021 by session 2 would also have sold at least three of the winning signals above.

Within this sector and these signals, the review's estimate stands: no RL design can honestly beat about 0.62 for the
chance of a passing year. The ceiling of 0.77 needs a slide detector that does not exist in this data. The remaining
routes change what the strategy can see or trade:

- unrelated sectors, which need new data;
- information the market does not price within two sessions (none found so far: Stages 14, 26, 29–33);
- a change to goal 4 for a one-sector strategy.
