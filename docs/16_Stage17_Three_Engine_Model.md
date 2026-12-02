# Stage 17: model W, a three-engine ensemble with a hedge switch (2026-12-02)

Owner's request: "do your best to design and develop new and unique and innovative model to reach our goals".

**Result: model W did not pass the gate (0 of 48 settings), so it was not run on 2024-2026 (still 25 runs).**
The ensemble beat each of its three engines in 18 of 48 settings, and the hedge switch raised profit per trade
in 21 of 24 pairs of settings (+0.20% on average). But no setting reached level 1 on steady months, and every
setting had losing months far beyond -3% (to -40% and worse when four 15% stops fall in one month).

## 1. The design

CNQ's return over the next weeks has three separable parts, and the project had already found one signal for
each, from different information:

| Engine | Signal | Found in |
|---|---|---|
| Oil | CNQ lagging oil: Kalman beta on USO, residual summed over 20 sessions | Stage 15 (rank IC 0.40) |
| Sector | CNQ lagging its sector: Kalman beta on XLE, residual over 20 sessions | Stage 16 |
| Macro | Model R's month-ahead forecast (oil curve, credit, dollar, refiners, ...) | Stage 14 |

On the training years their trailing ranks correlate only 0.29 to 0.60. Model W averages the three ranks with
equal weights (nothing fitted) and buys CNQ at the close when the average is at least q. The hedge switch decides
how to hold: when the macro engine expects the sector to be weak (its rank below 0.5) the trade is CNQ against
XLE (the sector swing removed, as in model V); otherwise CNQ alone. Exits: target, stop, time limit; at most
4 open; a month stops trading after closed losses of 2%. Family: q 0.6 / 0.7; target/stop 2/2, 3/3, 3/5, 4/15;
5, 10 or 20 sessions; switch off / on (48 settings). Gate A-E as Stages 15-16, with E = the ensemble must beat
each engine alone.

`src/stage17_three_engine.py select`; training years only (data copies cut at 2023-12-29, deleted
afterwards); `results/experiments/stage17_three_engine_selection.json`.

## 2. Results (2021-2023; ranks need 120 days of history, so 2021 is scored from late August)

- 0 of 48 settings pass gate A; none reaches level 1 on G, WR and S together; none keeps the losing-month rule.
- Best profit per trade: +2.00% with 79-84% winners (q 0.6, +4% / 15% stop, 10 or 20 sessions, switch on),
  but S 3 / 6 / 7, months of +5% 2 / 5 / 5-6 and a worst month of -41% to -53% in 2022, when four stopped
  trades fell in the same month.
- Small stops (2-3%) keep months shallower (worst -6% to -14%) but profit per trade falls to 0.0-0.6%.
- The ensemble beats each engine alone in 18 settings; the hedge switch adds profit in 21 of 24 pairs but makes
  the worst month shallower in only 10.

## 3. Why the goals stay out of reach: the breadth arithmetic

Goal 4 needs, every year, eight months whose trades add up to +5% or more and no month below -3%. That implies
a monthly total averaging about +7.6% with a spread under about 5.1% (Stage 16): a monthly mean-to-spread
ratio of about 1.5, or an annual ratio of about 5.2.

A standard result of portfolio theory (Grinold's "fundamental law of active management") links that ratio to
the quality of the forecast and the number of independent bets: **annual ratio ~ IC x sqrt(independent bets
per year)**. The best forecasts in this project reach a rank IC of about 0.3-0.4 at 20 sessions. A single stock
held for weeks offers roughly 12-25 independent bets a year, which gives an annual ratio of about 1.0-2.0. To
reach 5.2 with IC 0.4 would take about 170 independent bets a year; with the daily-horizon ICs found here
(about 0.05-0.1) it would take thousands. Shorter holds add bets but cannot reach the +1% per trade of goal 1,
because CNQ moves only about 2% a day.

So the limit is not the choice of model: one stock, $1,000 per trade and a month-by-month floor of -3% ask for a
forecast far stronger than any found in five years of data. That is why every design since Stage 13 - campaigns,
filters, hedges, ensembles - has met goals 1 to 3 at best and broken goal 4.

## 4. What could change the outcome (owner's decision)

- **Goal 4 itself.** For example: GM counted on the average month instead of every year; losing months allowed
  down to -10%; or the month's result measured on a fixed account instead of summing $1,000 trades.
- **More independent bets.** A basket of stocks with a model that works on each (model E's pooled forecast was
  the only one that did reasonably on the peers).
- **Evidence.** The forward test of the frozen models (M, O, L, T, U, V) on trades after 2026-11-20.

## 5. Stage 18 probe: model X, one trade a month built for goal 4 at -10% (2026-12-02)

After goal 4's floor moved to -10%, a design aimed squarely at it: **one trade a month, a target of +5% or more
(so one win makes a qualifying month on its own), a stop under 10% (so one loss stays inside the floor), and
no further trade that month.** Each month then becomes a single yes/no bet. Probe on the training years
(`src/stage18_one_shot_probe.py`, `results/experiments/stage18_one_shot_probe.json`; 405 settings: entry on
the first trading day of the month, or the first day a signal - oil engine, sector/oil/macro ensemble, 5- or
20-session forecast - ranks in its top 50% or 30%; target 5, 5.5 or 6%; stop 6-9.5%; 20, 40 or 60 sessions;
settings chosen and scored on the same years, so an upper bound).

**No setting meets goal 4 (with goals 1-3) in more than one of the three training years.** The trade-off is
plain at +5.5% / -9% / 60 sessions:

| Entry | Months traded (of 34) | Win rate | Profit per trade |
|---|---|---|---|
| Every month (first trading day) | 32 | 62.5% | -0.09% |
| 5-session forecast, top 50% | 31 | 67.7% | +0.96% |
| 20-session forecast, top 50% | 21 | 76.2% | +2.02% |
| Ensemble, top 30% | 17 | 88.2% | +4.00% |

Eight months of +5% with at most two losing months needs a winning trade in about 10 of 12 months, every
year: a win rate near 85-90% AND a signal in almost every month. The signals that reach that win rate fire in
only about half the months (2022 had 5 qualifying months at best); trading every month brings the win rate
down to 60-70%. No model was run on the test years (still 25 runs).

