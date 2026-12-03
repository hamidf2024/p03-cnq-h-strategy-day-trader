# Model BD: a time-series momentum sleeve in non-oil funds (2026-12-03)

Field: cross-asset trend following. The model follows Moskowitz, Ooi and Pedersen (2012), "Time series momentum": an
asset's own past return predicts its next month, across equity indexes, bonds, currencies and commodities. Hurst, Ooi
and Pedersen (2017) found the same over a century. Model AR had traded the same funds with forecasts built from oil
data and found no skill. The loop's lesson was that a second source of trades must not depend on oil, and a fund's
trend in its own price is the best-documented signal that does not.

**Result: no setting passed.** The fund trades were independent of CNQ: the monthly correlation with the CNQ engine
was −0.07 to −0.33, and they softened July 2021 (−21% instead of −30% with model Z). But they made too little:

- SPY: +0.4% to +1.3% a trade;
- GLD: −0.4% to +1.2% a trade;
- TLT: −1.2% to −3.6% a trade.

Every setting fell below model Z's chance of a passing year: 0.27 at best, against Z's 0.56.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage60_tsmom_sleeve.py`.
- Results: `results/experiments/stage60_tsmom_sleeve.json`.

## Design (fixed before any result)

- **CNQ engine:** model Z (CNQ only; +3% target, 15% stop, 60 sessions), or model AT (the owner's floor-safe middle
  design).
- **Fund sleeve:** SPY, GLD and TLT. On the first trading day of each month, a fund is bought at that day's close if
  its own return over the last L sessions is positive. The return is measured from the 15:50 price against the close L
  sessions earlier.
- **Fund exit:** +3% target, stop S%, 60 sessions, checked on 5-minute bars.

| Choice | Options |
|---|---|
| CNQ engine | Z / AT |
| Fund stop S | 5% / 10% |
| Lookback L | 63 / 126 sessions |

**Gates** as in Stage 49, adapted to the funds:

- B: the fund trades make at least 1% a trade in every year.
- C: dropping any one fund leaves P(all four) above Z's.
- D: the other buy pattern, with funds bought the next day at 10:00.

Trials counted: the ledger, plus the loop (AH–BC, 348), plus BD's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Months of +5% | Losing months | Worst months | P(all four) | Fund trades by year |
|---|---|---|---|---|---|---|---|
| Model Z alone (reference) | 56 | +2.13% | — | — | −30 in 2021 | 0.56 | — |
| Best: Z, L 63, stop 10% | 100 | +1.32% | 6 / 6 / 8 | 3 / 2 / 2 | −21 / −2.1 / −2.8 | 0.27 | +1.1 / −1.5 / +0.3% |
| Z, L 126, stop 10% | 103 | +1.23% | 7 / 5 / 7 | 3 / 3 / 2 | −27 / −6.1 / −2.8 | 0.21 | +1.5 / −3.5 / +0.3% |
| Z, stop 5% | 100–103 | +1.07% to +1.16% | 5–6 / 5 / 6 | 3 / 0–1 / 1–3 | −21 to −27 / +1.8 to −5 / −4.4 to −8.4 | 0.12 | +0.7 to +1.2 / −0.6 to −1.9 / −0.6 to −0.7% |
| AT engine (four settings) | 104–107 | +0.75% to +0.98% | 4–5 / 4–6 / 3–6 | 3–4 / 2–5 / 3–4 | −7 to −17 / −10 / −3.7 to −9 | 0.00–0.10 | as above |

- **The sleeve was independent, but had no edge.** With a 10% stop, GLD and SPY won 73–85% of trades. But a +3% target
  takes a low-volatility fund many weeks to reach, and TLT fell through 2022 in spite of its positive trend readings
  in some months.
- **Fund trades lost money in 2022 in every setting.** Stocks, bonds and gold all fell that year. Trend signals of 3 and
  6 months turned too late.
- **Gates:** none passed. Deflated Sharpe ratio 0.03–0.27, PBO 0.67, and the other buy pattern reached level 1 in no
  year.

## What it means

Independence without an edge does not help. To reach +1% a trade and +5% months, a second source of trades needs a
price that moves about as much as CNQ, plus a signal that works on it. The broad funds on hand move about a third as
much, and in 2022 their trends failed together.
