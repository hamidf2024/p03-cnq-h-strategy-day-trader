# Model AT: the middle design, two trades with one shared loss budget (2026-12-03)

**Owner's request (2026-12-03):** "go for middle design".

**Result: no setting passed.**

- **The floor held** in 12 of 16 settings: every month stayed within −10% in all three years, the best floor
  result of any multi-stock model.
- **What fails:** only about 1.9 trades a month, so the months of +5% stayed at 6 / 9 / 6. The chance of a passing
  year was at most 0.32, against model Z's 0.56.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 35.

- Code: `src/stage49_two_slot.py` (modes `export`, `select`).
- Results: `results/experiments/stage49_two_slot.json`.

## Design (fixed before any result)

A second trade is allowed only when the first can no longer lose.

**Slot 1.** When no trade is open, buy $1,000 at the close of the best candidate:

- CNQ on its first strong day of the month (model Z's day), if there is one;
- otherwise the refiner (VLO, MPC, PSX) with the highest forecast rank (≥ 0.5).
- Stop = min(15%, 10% + the month's closed profit).

**Breakeven.** At the close of a session where an open trade is up at least B%, its stop moves to the entry price.

**Slot 2.** While the only open trade is at breakeven, a second trade may be bought at the close, on another
stock, by the same candidate rule.

- Its stop = min(15%, 10% + the month's closed profit).
- So the month's open risk never exceeds its remaining budget: at most about −10% a month, gaps aside.

**Common rules.** Target T; 60 sessions; no buy with a stop under 3%. With the lock on, no new buy once the month is
up 5%.

**Family (16 settings)**

| Choice | Options |
|---|---|
| Breakeven trigger B | +1.5% / +2.0% |
| Refiner start rule | first strong day of the month / any strong day |
| Target | 3% / 3.5% |
| +5% lock | on / off |

The gates are as in Stages 45 and 48. Trials counted: the ledger, plus the loop (AH–AS, 240), plus AT's 16.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Losing months | Worst months | P(all four) |
|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | 2 / 0 / 0 | −30 / +6 / +6 | 0.56 |
| AQ, best (several trades, 15% stops) | 143 | +2.24% | 94.4% | 8 / 11 / 9 | 2 / 0 / 0 | −57 / +3 / +0.1 | 0.67 |
| AS, best (one trade at a time) | 55 | +1.49% | 89.1% | 7 / 9 / 5 | 2 / 2 / 2 | −10 / −10 / −10.7 | 0.30 |
| **AT: B 1.5% (or 2.0%), any day, +3%, lock** | 60 (1.9 a month) | +1.48% | 85.0% | 6 / 9 / 6 | 3 / 2 / 1 | −10 / −10 / −10 | **0.32** |
| AT: same, no lock | 76 (2.4 a month) | +1.56% | 85.5% | 5 / 7 / 5 | 2 / 3 / 1 | −10 / −10 / −9 | 0.18 |
| AT: refiners on their first strong day only | 38–40 | +1.4% to +1.6% | 75–84% | 4 / 4 / 0 | 2 / 1 / 1 | −10 | 0.00 |

- **Floor:** 12 of 16 settings kept every month within −10% in all three years. The rest missed by a gap, to −10.7%.
- **The second slot was used:** 24 of 32 months had two or more trades in the best setting.
- **By stock, best setting:** MPC 21 trades, +2.42% (95.2% winners); CNQ 13, +1.91%; VLO 12, +1.56%; PSX 14,
  −0.40%.
- **Gates:** none of A–F passed. The refiners' profit in 2021 (+0.68%) missed gate B, and the deflated Sharpe ratio
  was 0.09. PBO 0.30.

## What it means

The middle design worked as engineered: it held the floor while allowing a second trade. But it still made fewer
than two trades a month, because the second slot opens only after the first trade is up 1.5–2%, and the first trade
often reaches +3% soon after. Months of +5% need two +3% wins in one month, eight months a year. With the floor
protected this way, the basket does not produce that often enough.

Models AS and AT bracket what a floor-safe CNQ + refiners design can do on the training years: about 1.7–1.9
trades a month, and a chance of a passing year of about 0.3.
