# Stage 27: a second CNQ engine, and the combination with model Z (2026-12-02)

Owner's request: "MOVE FORWARD" (next stage of the plan in docs/20).

**Result: no setting passed.**

- **The second engine alone is too rare and too weak.** It is a short-term reversal rule (RSI(2) family): it made
  0.5–1 trades a month at −0.8% to +0.9% per trade, and its months moved with model Z's (correlation 0.16–0.43).
- **Added to model Z, the best combination raised the chance of a passing training year from 0.56 to 0.61.** It did
  so by adding about one winning trade every two months. But it deepened the worst month from −30% to −38% and still
  failed gates A, C, D and F.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No run on 2024–2026 was made;
the count stays at 31.

- Code: `src/stage27_second_engine.py` (`select`)
- Results: `results/experiments/stage27_second_engine.json`

## 1. Design (fixed before any result)

**The second engine.** Buy CNQ at the close after a sharp 1–3 day drop while the longer trend is up, then sell on the
bounce. Only one reversal trade is open at a time.

| Choice | Options |
|---|---|
| Trigger | RSI(2) ≤ 10 / 3-day return ≤ −1.5 × ATR20 (about −3.5%) |
| Trend | close above its 100-day average / CNQ price regime at least 20 sessions old |
| Exit | **bounce:** first close above the 5-day average, 8% stop, 10 sessions / **+3% target**, 5% stop, 10 sessions / **+2% target**, 3% stop, 5 sessions |
| Mode | the reversal engine alone / added to model Z's campaign (one account; a reversal buy at the same time as a Z buy counts once, by the same-time rule) |

**Gates:** A–F with the −10% floor.

- **B:** the engine alone must beat the same exit entered at every close.
- **E:** alone, profit per trade above model M's design; added to Z, a higher chance of a passing year than Z alone
  (0.56).

## 2. Results (CNQ, 2021–2023)

**The reversal engine alone** (12 settings)

| | Range |
|---|---|
| Trades | 17–32 in three years (0.5–1.0 a month) |
| Profit per trade | −0.78% to +0.89% (best: RSI(2), above the 100-day average, bounce exit: 17 trades, 76.5% winners) |
| Months of +5% | at most 3 a year |
| Beats "any close, same exit" in all three years | 1 setting of 12 (RSI(2), regime filter, +2% / 3%: +0.06 / +0.61 / +0.73) |
| Correlation of its monthly results with Z's | 0.16 – 0.43 |

**Added to model Z** (12 settings; Z alone: 56 trades, +2.13%, 94.6% winners, chance of a passing year 0.56)

| Setting | Trades | Profit per trade | Win rate | Months of +5% | Losing months (worst) | P(year passes all four) |
|---|---|---|---|---|---|---|
| Z alone (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | 2 / 0 / 0 (−30%) | 0.56 |
| **Z + RSI(2), above 100-day average, bounce** | 71 | +1.85% | 90.1% | 7 / 8 / 10 | 2 / 1 / 0 (−38%) | **0.61** |
| Z + 3-day drop, above 100-day average, bounce | 72 | +1.71% | 87.5% | 7 / 7 / 10 | 2 / 1 / 0 (−38%) | 0.58 |
| The other 10 combinations | 73–82 | +1.30% to +1.68% | 80–88% | | | 0.30 – 0.51 |

**Gates for the best combination**

| Gate | Result |
|---|---|
| A | No: 2021 has no spare month, and its worst month is −38% |
| C | No: 6 of 18 stock-years |
| D | No: with 10:00 next-day entries, level 1 held in only 2 of 3 years |
| E | Yes: 0.61 > 0.56 |
| F | No: deflated Sharpe 0.21 |

**Across the 24 settings**

- **PBO: 0.00.** The 12 combinations always beat the 12 lone engines, because they contain Z. That says nothing about
  the reversal rule.
- **Reality check:** best p = 0.001, against zero (not against Z).

## 3. What it means

- **The reversal rule is not a second engine.** It fires about once every two months. Its trades come in the same
  oil-driven months as Z's, so it does not add independent bets: its monthly correlation with Z is up to 0.43.
- **The small gain from combining is fragile.** It comes from about 17 extra trades in three years. The other
  version of the same idea (Z + 3-day drop) gained less, and the rest lost. The extra trades also land in Z's bad
  months: the worst month went from −30% to −38%.
- **The same limit as every stage since 13.** CNQ offers too few independent opportunities for one stock to meet
  goal 4. Adding engines on the same stock adds correlated trades, not independent ones.

**Next:** Stage 28, labels matched to the exit (triple barrier) and a drift switch. It changes how the forecast is
trained rather than adding trades.
