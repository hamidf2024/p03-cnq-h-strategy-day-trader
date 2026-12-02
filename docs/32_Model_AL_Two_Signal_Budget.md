# Model AL: the loss-budget engine fed by two signals (2026-12-02)

Part of the owner's standing request to keep designing new models until the four goals are reached.

**Result: no setting passed.** The second signal (CNQ's lag behind oil) added trades, but weak ones.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage40_two_signal_budget.py`
- Results: `results/experiments/stage40_two_signal_budget.json`

## Design (fixed before any result)

**Engine.** Model AI's: one $1,000 trade at a time; stop = min(15%, 10% + the month's closed profit); no trade under
a 3% stop; no new trade once the month is up 5%.

**Second signal: CNQ's lag behind oil.**

- A Kalman filter tracks CNQ's daily beta to USO.
- The signal is minus the sum of the last 20 one-step errors, scaled by their 60-day spread.
- The filter's variances are set from data before each year.

On 2021–2023 its rank correlation with the next 20 sessions was 0.33, and with model R's signal 0.32. So it is
partly independent.

**Family (24 settings)**

| Choice | Options |
|---|---|
| Signal | oil-lag only / model R (settled regime) or oil-lag / model R and oil-lag |
| Threshold | rank ≥ 0.5 / ≥ 0.7 |
| Target | 2.5% / 3% |
| Time limit | 60 / 20 sessions |

## Result (CNQ, 2021–2023)

| Signal | Trades | Profit / trade | Win rate | Months of +5% a year | Worst months | P(year passes all four) |
|---|---|---|---|---|---|---|
| Oil-lag only | 23–38 | +0.2% to +0.8% | 78–85% | 1–4 | about −10% to −14% | 0.00 |
| R or oil-lag (best: q 0.5, +2.5%, 60 sessions) | 52 (1.6 a month) | +1.69% | 92.3% | 4 / 6 / 3 | about −10% | 0.02 |
| R and oil-lag | 16–27 | +0.7% to +2.2% | 82–94% | 0–3 | −10% | 0.00 |

- **The floor:** 8 of 24 settings kept every month within −10%. Most others missed it by only a few tenths of a
  percent (gaps).
- **Best chance of a passing year:** 0.04, against model Z's 0.56. PBO 0.10.
- **Inside the best R-or-oil-lag setting**, the 39 trades from model R made +2.31% at 97.4% winners. The 13 trades
  added by the oil-lag signal made −0.18% at 76.9%.

## What it means

The oil-lag signal forecasts the next 20 days about as well as model R. But as an entry for a +2.5–3% target it
made only +0.2% to +0.8% a trade: its edge is spread over weeks, not concentrated in the quick rises the target
needs. Adding it gave more trades but not more good months. This confirms the limit found in AH–AK.
