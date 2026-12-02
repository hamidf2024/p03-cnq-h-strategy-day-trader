# Stage 26: an oil-event engine around the weekly EIA report (2026-12-02)

Owner's request: "now move to stage 26". The owner had been offered option 1 (no download: use the oil market's
reaction at the release time) as the default.

**Result: no setting passed, and the event carries no usable information for CNQ.**

- After a release, the oil market's move did not predict CNQ's return over the next 1, 3 or 5 sessions. The rank
  correlation was 0.02 / 0.02 / −0.01, no better than the same measurement on Tuesdays, when there is no report.
- Trading it made between −0.37% and +0.36% per trade, with at most 1.5 trades a month.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No run on 2024–2026 was made;
the count stays at 31.

- Code: `src/stage26_eia_engine.py` (`select`)
- Results: `results/experiments/stage26_eia_engine.json`

## 1. Design (fixed before any result)

eia.gov cannot be reached from the research machine, so no EIA data was downloaded.

| Part | How it is measured |
|---|---|
| Release time | Wednesday 10:30 ET. In weeks whose Monday is a market holiday, Thursday 11:00 ET (EIA's practice). **Check:** in the first 5 minutes after the release, USO's volume was a median 3.4 times the bars before it, and more than twice as high in 75% of the 179 weeks. The schedule is right. |
| Surprise | USO's return over the 30 minutes after the release, divided by the spread of the previous 26 reactions (z). |
| Lag | CNQ's return over the same 30 minutes, minus beta × USO's return. Beta comes from the previous 60 daily returns. |
| Trade | Buy $1,000 of CNQ at the end of the 30-minute window when z ≥ k. The regime filter uses the previous close. |

**Family (24 settings):**

- k: 0.5 / 1.0
- Lag: any / only when CNQ has not yet followed oil
- Exit: +2% target / 2% stop / 5 sessions, +3% / 3% / 10, or +3% / 5% / 10
- Regime filter: off / on

**Gates:** A–F as in Stage 25. Gate B is measured against "buy after every release, same exit". Gate D enters 30
minutes later.

## 2. Information test

Rank correlation with CNQ's return from the entry to the close 1, 3 and 5 sessions later:

| | 1 day | 3 days | 5 days |
|---|---|---|---|
| Oil surprise z, release days | 0.02 | 0.02 | −0.01 |
| Oil surprise z, Tuesdays (placebo) | 0.08 | 0.04 | −0.04 |
| CNQ lag, release days | 0.14 | 0.09 | 0.02 |
| CNQ lag, Tuesdays (placebo) | −0.03 | −0.01 | 0.03 |

CNQ does not catch up with oil after the report. The only trace is the opposite: when CNQ moved *more* than oil in
the first 30 minutes, it tended to keep going the next day. That effect is small (0.14) and fades by day 5.

## 3. Results (CNQ, 2021–2023)

| | Range over the 24 settings |
|---|---|
| Trades a month | 0.46 – 1.54 |
| Profit per trade | −0.37% to +0.36% (best: k 0.5, any lag, +3% / 5% stop / 10 sessions; 57 trades, 64.9% winners) |
| Steady months a year | at most 5 (need 7–8) |
| Months of +5% a year | at most 2 |
| Chance a year passes all four goals | 0.00 for every setting (reference 0.56) |
| Beats "buy after every release" | 2022 was negative in every setting |
| Six stocks | 0 of 18 stock-years at level 1 for any setting |
| PBO / reality check | 0.44 / best p = 0.42 |

The worst months were shallow: no worse than about −10%, often −2% to −5%. That is because there are only one or two
small trades a month, not because the engine is safe.

## 4. What it means

- **The weekly report is priced within minutes.** By the time the 30-minute reaction is known, CNQ has already moved
  with oil. Nothing systematic is left to trade over the following days.
- **It does not add independent trades.** At about one trade a month with no edge, the engine cannot supply the many
  independent winners that goal 4 needs. Combining it with model Z (Stage 27) would only dilute Z.
- **Option 2 (your EIA download) is unlikely to change this.** The actual inventory number would only sharpen the
  surprise measure, and the market reaction already captures it within 30 minutes.

**Next:** Stage 27, a second, different CNQ engine and the combination of both. Because the EIA engine has no edge,
the second engine will be a short-horizon reversal rule (RSI(2) style: buy after a sharp 1–3 day drop in a settled
regime). The plan names this as the other candidate for independent trades.
