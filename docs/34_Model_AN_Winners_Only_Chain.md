# Model AN: a winners-only chain (2026-12-02)

Part of the owner's standing request to keep designing new models until the four goals are reached.

**Result: no setting passed.** First buys won every time; the buys made straight after a win lost money.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage42_chain.py`
- Results: `results/experiments/stage42_chain.json`

## Why this model

Model AM showed that model Z's buys need room: 16 of its 53 winning buys fell more than 5% below entry before
reaching +3%, and none fell more than 10%. Two buys held at once cannot each have 10% of room inside a −10% month.

AN never holds two buys at once, and only buys again after a win:

- **Start:** on a strong day (model R's forecast rank ≥ 0.5, price regime at least 20 sessions old), one $1,000 buy
  at the close with a 10% stop.
- **After a win:** the next buy is made at once (at the close of the 5-minute bar where the target was hit), or at
  that session's close if the forecast is still strong. Its stop is 10% + the month's closed profit (13% after one
  +3% win), so the month still cannot lose more than about 10%.
- **After a stop or a time exit,** the chain ends.
- No buy with a stop under 3%. With the lock on, no new buy once the month is up 5%. Time limit 60 sessions.

## Family (16 settings, fixed before any result)

| Choice | Options |
|---|---|
| Re-buy after a win | at once / at the close if the forecast is still strong |
| Target | 3% / 3.5% |
| +5% lock | on / off |
| Chain start | the month's first strong day only (model Z's day) / any strong day |

Trials counted for the deflated Sharpe ratio: the ledger, plus the loop's families (AH–AM, 120), plus AN's 16.

## Result (CNQ, 2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% a year | Worst months | P(year passes all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| +3%, at once, lock, any day (best chance) | 44 (1.4 a month) | +1.36% | 88.6% | 3 / 6 / 6 | −10 / −10 / −10 | 0.14 |
| +3%, at once, no lock, first day | 54 | +0.99% | 87.0% | 5 / 3 / 1 | −10.6 / −12.9 / −10 | 0.00 |
| +3%, forecast still strong, lock, first day | 34 | +2.22% | 94.1% | 2 / 4 / 2 | −10 / +3 / −10 | 0.00 |

- **Floor:** 6 of 16 settings kept every month within −10%; the others missed by gaps (worst −12.9%).
- **Best chance of a passing year:** 0.14, against model Z's 0.56. PBO 0.70.

**Where the profit came from (best setting):**

| Buy in the chain | Trades | Profit / trade | Win rate |
|---|---|---|---|
| First buy | 18 | +3.11% | 100% |
| Bought at once after a +3% win | 18 | −1.13% | 72.2% |
| Later buys | 8 | +3.0% to +3.1% | 100% |

With the re-buy at the close only if the forecast was still strong, the second buys made +1.41% (90% winners), but
there were only 10 of them in three years.

## What it means

The first buy on a strong day is the edge: in the best setting it won 18 of 18 times. A buy made the moment CNQ has
just risen 3% is a different trade. CNQ often pulls back after a quick 3% rise, and those pullbacks reached the wider
13% stop often enough to cost −1.13% a trade on average. Chaining wins keeps the month inside the floor, but it adds
weak trades rather than good months.

**Seeded next idea (model AO):** after a win, buy again only on a pullback from the exit price, instead of at once.
