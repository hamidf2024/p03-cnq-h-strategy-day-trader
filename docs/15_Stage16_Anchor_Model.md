# Stage 16: model V, a new design built from the lessons of the top five (2026-12-02)

Owner's request: "based on what you have learned, specifically based on top 5 models, can you innovate
completely unique and new model which not existed before but can help to reach our goals".

**Result: on the training years model V solved the half of goal 4 that every earlier model failed (it kept
losing months small in every year), but it traded too rarely for the months-of-+5% half, and the same engine
did not work on the five peer stocks. It did not pass the gate. At the owner's request it was then run once
on 2024-2026 anyway (run 25, Section 5): +0.50% per trade, 61.8% winners, worst month -8.8% (against -30% for
M, U, T), but 3-4 losing months a year and 2-3 months of +5%.**

## 1. What the top five taught, and the design that follows

| Lesson (from M, U, T, O, P and Stage 15) | Design choice in model V |
|---|---|
| Every near-miss broke goal 4 on the SIZE of a losing month: CNQ-only trades carry the oil sector's swings, and two 15% stops in one month cost about 30% | Trade CNQ **against its sector**: buy $1,000 of CNQ and sell short beta x $1,000 of XLE, so the sector swing cancels |
| Earlier hedges failed because they hedged away the very move the model bet on (a forecast of CNQ's own direction) | Bet only on the **gap** between CNQ and its sector, so the hedge removes nothing the model bets on |
| The strongest signal found was CNQ lagging oil with a beta that changes daily (Kalman, rank IC 0.40) | Same measurement against XLE: on the training years it predicts the HEDGED 5-session return with rank IC 0.34, 0.46, 0.29 (2021, 2022, 2023), and the hedged return swings about half as much as CNQ alone (5-session spread 2.2-2.8% vs 4.3-6.4%) |
| High win rates come from exits that are small next to the move traded (first passage) | Target and stop of 2-3% on the hedged result, checked on every 5-minute bar of both legs; 10-session limit |
| Losses cluster | At most 4 open, one new trade a day, and a month stops trading once its closed trades lose more than 2% |

As far as this project goes the combination is new: earlier models either traded CNQ alone or hedged a
forecast of CNQ's own direction. Its ingredients (relative-value trades, a Kalman hedge ratio, first-passage
exits) are known in finance, so it cannot honestly be called a method that has never existed anywhere.

## 2. Model V (and V2) on the training years

`src/stage16_anchor.py select` (V) and `select2` (V2), training years only (copies of the data cut at
2023-12-29, deleted afterwards). The Kalman noise levels are re-estimated from the rows before each
walk-forward year; the filter itself runs forward only.

- **V** (48 settings: anchor XLE alone or the best of XLE, XOP, SU, CVE, IMO; window 10 or 20 sessions;
  threshold 1.0 or 1.5; target/stop 2/2, 3/3, 3/2; long only or both sides). **8 settings keep the
  losing-month rule (at most two losing months, none worse than -3%) in all three training years**, the first
  design in the project to do so. Example (XLE, 20 sessions, threshold 1.0, 2% / 2%, both sides): 64 trades,
  **+1.09% per trade, 73.4% winners, losing months 0 / 0 / 2, worst months +4.2% / +2.0% / -2.8%.** But it
  traded in only 17 of 34 months (12, 19, 33 trades a year), so S was 3 / 5 / 3 and months of +5% 2 / 2 / 1
  (need 7 / 8 / 8). 0 of 48 pass gate A; best G +2.10% (20 trades).
- **The hedge earns its place:** the same entries without the hedge have more losing months and deeper
  worst months in nearly every setting (gate E passes in most settings).
- **V2: the same pair checked four times a day** (10:30, 12:30, 14:30, 15:50; 24 settings) to get more
  trades. The extra trades came on the same days as the old ones, so losing months got deeper (to -8% and
  -19%) and months of +5% did not rise above 3 in the worst year. 0 of 24 pass.
- **Peers (gate C, checked on the setting above):** the same engine on SU, CVE, IMO, XOM and CVX against XLE
  makes +0.04%, -0.43%, +0.46%, +0.08% and -0.25% per trade, with 2 to 7 losing months a year. A six-stock
  account would make +0.16% per trade. So the CNQ result rests on 64 trades and is not a general mechanism.

## 3. What goal 4 demands of any model

Goal 4 needs, in each year, 8 months whose trades add up to 5% or more and no month below -3%. If monthly
totals were roughly normal, a year would pass about 70-80% of the time only if the monthly total averaged
about **+7.6% with a spread of at most about 5.1%** - a monthly mean-to-spread ratio of about **1.5** (an
annual Sharpe ratio of about 5). Measured on 2024-2026, the best tested models reach 0.26-0.31 (M 0.30,
U 0.26, T 0.27, E 0.31); model V reached 0.58 on the training years. Spreading the same engine over several
stocks would raise the ratio only if the extra stocks had an edge, and they do not (six-stock account 0.21).

## 4. Next steps (owner's decision)

- Run model V once on 2024-2026 anyway (it would be run 25), to see whether its loss control holds on unseen
  years. Not recommended as evidence for the goals: it fails the peer check and trades too rarely.
- Forward test of the frozen models M, O, L (and now T, U) on trades after 2026-11-20.
- Goal 4 as written asks for a monthly ratio about five times what any tested model reaches.

## 5. The run on 2024-2026 (owner's request, 2026-12-02)

Setting chosen by the rule stated before the run (among the 8 settings that kept the losing-month rule in all
training years: most months of +5% in the worst year, then S, then G): XLE anchor, 20-session window,
threshold 1.0, +2% / -2%, both sides. `src/stage16_anchor.py freeze` (training data only) reproduced the
training result exactly and stored the setting and the Kalman noise level for 2024 onward
(`stage16_frozen_V16.json`, sha256 bbe20639975118b9...); `dry` rehearsed on Jan-Sep 2023; `blind` ran once;
`verify` reproduced it; a second run is refused. Logged as test run 25, `gate_passed: false`.

| | 2024 | 2025 | 2026 (11 months) | All |
|---|---|---|---|---|
| Trades | 50 | 50 | 31 | 131 |
| G, % per trade (CNQ leg) | +0.44% | +0.64% | +0.35% | **+0.50%** (95% range +0.15 to +0.83) |
| Win rate | 58.0% | 68.0% | 58.1% | **61.8%** |
| S months | 3 | 4 | 4 | |
| Months of +5% | 3 | 3 | 2 | |
| Losing months (worst) | 3 (-8.8%) | 3 (-8.2%) | 4 (-7.2%) | |

Exits: 76 targets, 45 stops, 10 time limits; 69 long-CNQ and 62 short-CNQ trades; worst trade -3.5%. The
same entries without the hedge: +0.08% per trade, 18 losing months, worst -11.7%. Levels: WR1 only; inside
the strict 5% loss limit. Scoreboard rank 11 of 31 (top five unchanged: M, U, T, O, P).

Reading: the hedge kept losses far smaller than any CNQ-only campaign and the average trade stayed positive
in every year, but the training-year control of losing months did not hold (3-4 a year, to -9%), and the
per-trade edge halved (+1.09% to +0.50%). Each hedged trade has two legs, so trading costs are about double
the 1-cent-per-share allowance used on the scoreboard.

## Code and results

`src/stage16_anchor.py` (select, select2, freeze, dry, blind, verify); `results/experiments/stage16_anchor_selection.json` (V),
`stage16_anchor_v2_selection.json` (V2), `stage16_anchor_checks.json` (peers, six-stock account, monthly
ratios, goal-4 requirement), `stage16_frozen_V16.json`, `stage16_blind_trades.csv` (no prices). Statistics only, no prices. A short sale needs a margin account at the
owner's broker; the goals do not price the short leg.
