# Model AP: fresh-signal entries (2026-12-02)

Part of the owner's standing request to keep designing new models until the four goals are reached.

**Result: no setting passed.** A freshly strong forecast is not the edge. Fresh crossings that did not fall on the
month's first strong day lost money.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage44_fresh_signal.py`
- Results: `results/experiments/stage44_fresh_signal.json`

## Why this model

In models AN and AO, the buy on a month's first strong day won every time (18 of 18, 22 of 22), but it comes only
about 0.7 times a month. AP asks where that edge comes from:

- **the calendar:** it is the first strong day of the month; or
- **freshness:** the forecast has just turned strong.

If freshness is the edge, buying on every fresh crossing should give more trades of the same quality.

**Rule.** Buy at the close when model R's forecast rank is at least L today, was below L on each of the previous m
sessions, and CNQ's price regime is at least 20 sessions old (as in model Z).

**Engine (model AI's).**

- One $1,000 buy at a time. A crossing while a buy is open is skipped.
- Stop = min(15%, 10% + the month's closed profit). No buy with a stop under 3%.
- With the lock on, no new buy once the month is up 5%.
- Time limit 60 sessions.

## Family (16 settings, fixed before any result)

| Choice | Options |
|---|---|
| Level L | 0.5 / 0.6 |
| Below L for m sessions first | 1 / 3 |
| Target | 3% / 3.5% |
| +5% lock | on / off |

Trials counted for the deflated Sharpe ratio: the ledger, plus the loop's families (AH–AO, 152), plus AP's 16.

## Result (CNQ, 2021–2023)

- **Fresh crossings are rare.** There were 16–25 buys in 32 months (0.5–0.8 a month), fewer than model Z's 28 signal
  days.
- **The best profit per trade was +1.30%** (L 0.5, m 3, +3%): 17 buys, 88.2% winners, but no month of +5% in any
  year.
- **Months of +5%:** at most 1 a year in every setting. The chance of a passing year was 0.00 for all 16 settings
  (model Z: 0.56). PBO 0.76.
- **Floor:** 8 of 16 settings kept every month within −10%.

**The split that answers the question (each setting's buys, by whether the crossing was the month's first strong day):**

| Setting | First strong day of the month | Other fresh crossings |
|---|---|---|
| L 0.5, m 3, +3% | 10 buys, +3.01%, 100% winners | 7 buys, −1.14%, 71.4% |
| L 0.5, m 1, +3% | 12 buys, +1.92%, 91.7% | 12 buys, −0.50%, 75.0% |
| L 0.6, m 1, +3% | 3 buys, +3.34%, 100% | 20 buys, +0.91%, 85.0% |

## What it means

The high-quality trade is the month's first strong day, not a fresh signal as such. Fresh crossings later in a month
were weak or losing. Whatever makes that day good (the timing within the month, or the forecast already being
strong when the month begins), it gives at most one such trade a month on CNQ. Model Z already takes it, with two
buys.
