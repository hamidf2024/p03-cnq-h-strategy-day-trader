# Model AS: one trade at a time across CNQ and the refiners (2026-12-03)

**Result: no setting passed.**

- **The floor:** the monthly loss budget held it in half the settings. No month lost more than about −10% (gaps
  aside).
- **What fails:** with a single slot, the basket makes only 1–2 trades a month, so the months of +5% fall back to
  CNQ-alone levels.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 35.

- Code: `src/stage48_single_slot_basket.py` (modes `export`, `select`).
- Results: `results/experiments/stage48_single_slot_basket.json`.

## Why this model

**Model AQ** (CNQ + refiners) broke the −10% floor because several energy buys were stopped in the same month:
July 2021 on the training years, and April and October 2024 on the test years (run 35). **Model AI** held the floor
on CNQ alone, using a loss budget and one trade at a time, but it found too few trades. AS feeds the signals of
several stocks into one trade slot.

## Design (fixed before any result)

**Candidates on a day**

- **CNQ:** model R's forecast at rank ≥ 0.5, with price regime ≥ 20 sessions (as in model Z).
- **Each added stock:** its Stage 45 forecast at rank ≥ 0.5, with no regime filter (as in AQ's best setting).
- **Start rule:** with "first", a stock is a candidate only on its first strong day of the month; with "any", on
  every strong day.

**Engine**

- If no trade is open, buy $1,000 of the candidate with the highest forecast rank at the close. CNQ goes first on a
  tie.
- Stop = min(15%, 10% + the month's closed profit). No buy with a stop under 3%.
- With the lock on, no new buy once the month is up 5%.
- Target T; time limit 60 sessions.

**Family (16 settings)**

| Choice | Options |
|---|---|
| Sources | CNQ + refiners (VLO, MPC, PSX) / CNQ + refiners + pipelines (ENB, TRP) |
| Start rule | first strong day of the month / any strong day |
| Target | 3% / 3.5% |
| +5% lock | on / off |

The gates are as in Stage 45. Trials counted: the ledger, plus the loop (AH–AR, 224), plus AS's 16.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Losing months | Worst months | P(all four) |
|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | 2 / 0 / 0 | −30 / +6 / +6 | 0.56 |
| Model AQ, best (reference) | 143 | +2.24% | 94.4% | 8 / 11 / 9 | 2 / 0 / 0 | −57 / +3 / +0.1 | 0.67 |
| **AS: refiners, any day, +3%, lock** (best chance) | 55 (1.7 a month) | +1.49% | 89.1% | 7 / 9 / 5 | 2 / 2 / 2 | −10 / −10 / −10.7 | 0.30 |
| AS: refiners, any day, +3%, no lock | 64 (2.0 a month) | +1.61% | 90.6% | 6 / 7 / 4 | 1 / 3 / 2 | −10 / −10 / −10 | 0.17 |
| AS: refiners, first day only, +3%, lock | 36 (1.1 a month) | +1.42% | 86.1% | 4 / 3 / 1 | 2 / 1 / 1 | −10 / −10 / −10 | 0.00 |
| AS: with pipelines (best) | 38–48 | +0.4% to +1.3% | 78–84% | at most 7 a year | 1–4 | −10 | ≤ 0.04 |

- **Floor:** 8 of 16 settings kept every month within −10%. In the others, a gap went a little past −10%, to
  −10.7% at worst.
- **Best chance of a passing year:** 0.30. PBO 0.24.
- **Gates for the best setting:** B passed (the refiners' trades made +2.07%, +1.63% and +1.59% in the three
  years). A, C, D, E and F failed. The deflated Sharpe ratio was 0.09.

**Inside the best setting (by stock):** MPC 21 trades, +2.39% (95.2% winners); PSX 12, +1.95%; CNQ 11, +0.42%;
VLO 11, +0.36%.

CNQ's trades were weak because the highest-rank rule chose CNQ on days that were usually not its first strong day of
the month, and models AN–AP showed that only that day is reliable on CNQ.

**Pipelines** lost money again: ENB's trades made −1.6% to −5.7% a trade.

## What it means

One trade slot holds the floor but cannot give eight months of +5%. Goal 4 needs about two +3% wins a month in eight
months a year. With one slot, each trade must finish before the next starts, and the best basket managed 1.7 trades
a month.

Goal 4 asks for two things that pull against each other:

- **AQ:** several slots give enough wins, but the trades can be stopped together.
- **AS:** one slot holds the floor, but gives too few wins.
