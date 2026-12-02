# Stage 25: exits that adapt to volatility (2026-12-02)

Owner's request: "move to next stages" (plan in docs/20).

**Result: no setting passed. None of the 24 exits beat model Z's own exit (+3% target, 15% stop) on the chance of a
year passing all four goals.**

- **Volatility-sized target.** A target of 1.25 × the 20-day average range raised profit per trade from +2.13% to
  +2.62% and the chance of a year passing G, WR and S from 0.74 to 0.83. But it cost one or two months of +5% in
  2023, so the chance of passing all four slipped from 0.56 to 0.55.
- **Tight stops.** Stops small enough to protect the −10% floor (3–5%) destroyed the edge: profit per trade fell
  to between −0.7% and +0.2%. Gaps and back-to-back stops still produced months of −11% to −15%.
- **Breakeven stops and decaying targets.** Moving the stop to entry turned winners into flat trades: the win rate
  fell by 26 points. A target that falls after 20 sessions changed little.

Training years only. The data copies were cut at 2023-12-29 and deleted afterwards. No run on 2024–2026 was made;
the count stays at 28.

- Code: `src/stage25_adaptive_exits.py` (`select`)
- Results: `results/experiments/stage25_adaptive_exits.json`

## 1. Design (fixed before any result)

**Engine.** Model Z's campaign, unchanged:

- Each month, the first day model R's 20-session forecast ranks in its top half while CNQ's price regime is at
  least 20 sessions old.
- $1,000 at that close and $1,000 at 10:00 the next session.
- 60-session time limit.
- 28 signal months on 2021–2023, 56 trades.

Only the exit changes. **ATR20** is the average daily range (high minus low, as % of the close) over the 20 sessions
up to the signal day.

| Choice | Options |
|---|---|
| Target | fixed +3% (Z) / 1.25 × ATR20, clipped 1.5–6% (average 3.5%) / 1.75 × ATR20, clipped 2–8% (average 4.9%) |
| Stop | fixed 15% (Z) / 2.5 × ATR20, clipped 3–5% (average 5.0%; two stopped buys lose about 10%) |
| Breakeven | off / on (the stop moves to entry once price reaches entry + 0.6 × target) |
| Decay | off / on (after 20 sessions the target falls to half, at least +1%) |

**Gates.** A–E as in Stage 15, with the −10% floor; E means profit per trade above Z's exit. Gate F as well: the
reference is 0.56, the better of Z's setting and M's design on the same months.

## 2. Results (CNQ, 2021–2023)

| Setting | Profit / trade | Win rate | Steady months | Months of +5% | Losing months (worst) | P(year passes all four) | P(year passes G, WR, S) |
|---|---|---|---|---|---|---|---|
| Z's exit: +3% / 15% (reference) | +2.13% | 94.6% | 7 / 9 / 10 | 7 / 9 / 10 | 2 / 0 / 0 (−30%) | **0.56** | 0.74 |
| **1.25 × ATR target / 15%** | **+2.62%** | 94.6% | 7 / 9 / 10 | 7 / 9 / 8 | 2 / 0 / 0 (−30%) | 0.55 | **0.83** |
| 1.75 × ATR target / 15% | +2.24% | 85.7% | 7 / 8 / 8 | 7 / 8 / 8 | 2 / 1 / 2 (−30%) | 0.26 | 0.65 |
| +3% / 15%, breakeven on | +1.01% | 58.9% | 6 / 8 / 8 | 2 / 4 / 4 | 2 / 0 / 0 (−30%) | 0.00 | 0.53 |
| +3% / ATR stop (about 5%) | +0.23% | 66.1% | 4 / 5 / 6 | 4 / 5 / 6 | 5 / 4 / 4 (−15%) | 0.01 | 0.10 |
| 1.75 × ATR target / ATR stop | −0.70% | 46.4% | 2 / 3 / 5 | 2 / 3 / 5 | 7 / 6 / 5 (−15%) | 0.00 | 0.00 |

Months needed for level 1: 7 / 8 / 7 (the share of months in which a signal was possible).

**Gates.** No setting passed A (2021 had no spare month, and every setting had a month below −10%), B (2021 was
below "any day, same exit") or C (at most 9 of 18 stock-years on the six stocks). None passed D either: with the
10:00 and 13:00 buys, level 1 held in only one year. The ATR-target settings pass E.

**Overfitting.** The PBO across the 24 is 0.01, which is low because the settings differ by a lot. The reality check
gives the best setting p = 0.02 for a monthly mean above zero, but that is not a test against Z's exit. The deflated
Sharpe ratio is at most 0.33 (Gate F needs 0.95).

**Effect of each choice** (each setting compared with its twin):

| Choice | Profit / trade | Win rate | Losing months (3 years) | Months of +5% (3 years) | P(all four) |
|---|---|---|---|---|---|
| ATR target instead of +3% | −0.02 points | −6.9 points | +1.9 | −1.6 | −0.04 |
| ATR stop (about 5%) instead of 15% | −1.86 points | −25 points | +10.3 | −7.8 | −0.22 |
| Breakeven stop | −0.37 points | −26 points | −2.3 | −9.3 | −0.21 |
| Decaying target | −0.09 points | 0 | 0 | −0.6 | −0.01 |

## 3. What it means

- **The 15% stop is not the problem it looks like.** CNQ's daily range is about 2–2.5%. A 3–5% stop is hit by
  ordinary noise long before the +3% target, so a tight stop turns a 95% win rate into about 50–65%. On these data,
  the −30% months come from rare deep falls. No stop distance avoids them without killing the trades that make the
  profit.
- **Sizing the target to volatility helps the three-goal view** (G, WR, S chance 0.83, the best on the training years
  of any setting tested) **but not goal 4.** In calm months the target is smaller, so a month makes less than +5%.
- **The same failure as every stage since 13:** goal 4 needs no −30% month and eight +5% months, and the exit alone
  cannot do both. The rest of the plan therefore turns to more independent trades per month: the oil-event engine,
  then a second engine and the combination of both.

**Next.** Stage 26, the EIA-Wednesday oil-event engine, needs the owner to download EIA's weekly crude-inventory
history (a small public file). Until then, Stage 27 (a second engine and the combination) and Stage 28
(triple-barrier labels and a drift switch) can go ahead on the existing data.
