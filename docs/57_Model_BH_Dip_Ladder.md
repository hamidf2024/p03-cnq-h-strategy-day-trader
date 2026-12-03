# Model BH: model Z plus extra stakes on dips (a dip ladder) (2026-12-03)

Field: position scaling (scaling in, averaging down), informed by model BF. BF found that model Z's post-signal dips
are mostly noise: a stake bought 3% below the first buy made +2.41% a trade, with 1 stop in 21. Goal 4 needs more
winning stakes in the same month, since two +3% winners give +6%. BH keeps both of Z's buys and adds limit stakes lower
down. The risk is plain: in a real crash every stake is stopped.

**Result: no setting passed. The extra stakes were very good trades, but they did not change which months reached
+5%.**

- The deepest stakes made the most: 6% down, +3.29% a trade (8 buys, none stopped); 4% down, +3.26% (15 buys, none
  stopped).
- The ladder at 3% and 6% made +2.31% a trade over 85 trades, with 95.3% winners.
- Its chance of a passing year for profit, win rate and steady months together rose to 0.80. The chance of all four
  stayed exactly at model Z's 0.56: the extra stakes landed in months that already reached +5%.
- July 2021 got worse (−39% to −60%), because the ladder bought into the crash.
- The setting choice was stable: PBO 0.04, the first family in the loop under 0.05.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage64_dip_ladder.py`.
- Results: `results/experiments/stage64_dip_ladder.json`.

## Design (fixed before any result)

- **Model Z unchanged:** buys at the signal-day close and the next day at 10:00; +3% target, 15% stop, 60 sessions.
- **Extra stakes:** limit orders at fixed depths below the signal-day close, live for 10 sessions. Each fills at most
  once, at the first 5-minute bar whose low reaches it, at the lower of the bar open and the limit. Same exit as Z,
  from the bar after the fill.

| Setting | Depths |
|---|---|
| 1 | 3% |
| 2 | 3% and 6% |
| 3 | 2% |
| 4 | 2% and 4% |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BG, 382), plus BH's 4.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Extra stakes | Months of +5% | Worst months | P(G, WR, S) | P(all four) |
|---|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | — | 7 / 9 / 10 | −30 / +6 / +6 | — | 0.56 |
| **3% and 6%** | 85 | **+2.31%** | **95.3%** | 21 at +2.41%; 8 at +3.29% | 7 / 9 / 10 | −39 / +6 / +6 | **0.80** | 0.56 |
| 3% | 77 | +2.21% | 94.8% | 21 at +2.41% | 7 / 9 / 10 | −42 / +6 / +6 | 0.75 | 0.56 |
| 2% and 4% | 92 | +2.14% | 94.6% | 21 at +1.38%; 15 at +3.26% | 7 / 9 / 10 | −54 / +6 / +6 | 0.72 | 0.56 |
| 2% | 77 | +1.92% | 93.5% | 21 at +1.38% | 7 / 9 / 10 | −60 / +6 / +6 | 0.66 | 0.56 |

- **Every setting kept Z's months exactly:** months of +5% 7 / 9 / 10, losing months 2 / 0 / 0. Goal 4 still fails on
  2021, where July has no spare month and loses more than 10%.
- **The shifted pattern held up better than any recent model.** With buys moved later, profit was +1.7% to +2.1% a
  trade and level 1 held in 2 of 3 years.
- **Gates:**
  - B passed for the 3%-and-6% ladder.
  - A failed: July 2021, and no spare month in 2021.
  - C failed: 7–8 of 18 peer stock-years.
  - E failed: chance of a passing year equal to Z's, not above it.
  - F failed: PBO passed at 0.04, but the deflated Sharpe ratio was 0.13–0.39.

## What it means

Buying the noise dips after a signal improves every per-trade measure, so the dips are not where the strategy loses.
It loses in one kind of month: a sudden sector crash right after a signal, like July 2021. The ladder makes that month
worse. A design that keeps BH's dip stakes and also survives that month would be the strongest candidate so far.
