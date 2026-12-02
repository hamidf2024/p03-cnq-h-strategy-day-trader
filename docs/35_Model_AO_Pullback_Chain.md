# Model AO: the winners-only chain, re-buying on a pullback (2026-12-02)

Part of the owner's standing request to keep designing new models until the four goals are reached.

**Result: no setting passed.** Waiting for a pullback turned the second buys from losing to slightly profitable, but
not enough to fill the months.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage43_pullback_chain.py`
- Results: `results/experiments/stage43_pullback_chain.json`

## Why this model

In model AN (docs/34), first buys on a strong day won 18 of 18 times, while buys made the moment a +3% target was hit
lost 1.13% a trade: CNQ tends to pull back after a quick 3% rise. AO keeps AN's engine but waits for that pullback.

- After a win at exit price X, a limit buy is placed at X × (1 − p).
- It fills on the first 5-minute bar whose low reaches it, at that price (or at the bar's open if the bar opens
  below it), within W sessions. If it does not fill, the chain ends.
- Everything else is model AN's engine. One $1,000 buy at a time. The first buy's stop is 10%; each later stop is
  10% plus the month's closed profit. The lock stops new buys once the month is up 5%. Time limit 60 sessions.
  A chain may start on any strong day.

## Family (16 settings, fixed before any result)

| Choice | Options |
|---|---|
| Pullback p | 2% / 3% below the exit price |
| Waiting window W | 5 / 10 sessions |
| Target | 3% / 3.5% |
| +5% lock | on / off |

Trials counted for the deflated Sharpe ratio: the ledger, plus the loop's families (AH–AN, 136), plus AO's 16.

## Result (CNQ, 2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% a year | Worst months | P(year passes all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| Pullback 2%, 10 sessions, +3%, lock (best chance) | 42 (1.3 a month) | +1.78% | 90.5% | 5 / 7 / 2 | −10 / −10 / −12.8 | 0.12 |
| Pullback 2%, 10 sessions, +3.5%, lock | 43 | +2.14% | 88.4% | 3 / 7 / 4 | −10.6 / +3.5 / −12 | 0.06 |

- **Floor:** no setting kept every month within −10% in all three years (gaps took the worst months to −10.5% to
  −12.8%).
- **Best chance of a passing year:** 0.12, against model Z's 0.56. PBO 0.57.

**Where the profit came from (best setting):**

| Buy in the chain | Trades | Profit / trade | Win rate |
|---|---|---|---|
| First buy | 22 | +3.09% | 100% |
| Second buy, on a 2% pullback after a win | 17 | +0.57% | 82.4% |
| Third buy | 3 | −1.07% | 66.7% |

Model AN's second buys, bought at once after a win, made −1.13% (72.2% winners).

## What it means

The pullback finding was right: waiting for a 2% dip lifted the second buys by about 1.7 points a trade. But they
still made only +0.57%, far from the first buys' +3.09%, and 2023 had just 2 months of +5%. The first strong day of a
CNQ up-move remains the one high-quality trade, at about 0.7 a month. A second trade of the same quality in the same
month has not been found in AH–AO.
