# Model BG: second stake on a dip or on confirmation, whichever comes first (2026-12-03)

Field: execution (as model BF), combined with momentum confirmation. A "buy-stop" adds to a position only once the
price moves in the trade's favour, as trend followers do. Model BF bought model Z's second stake by a limit 3% below the
first buy. Those buys earned +2.41% a trade, but filled in only 21 of 28 months. BG adds a buy-stop 1.5% or 2.5% above
the first buy to catch the months that run straight up.

**Result: no setting passed, and confirmation buys were the weak ones.** Every second stake was now bought, but buys
on confirmation made only +0.7% to +1.2% a trade. When they came first, they also took the place of better dip buys:
dip buys fell to 8–13 a setting at +1.0% to +1.6%. The best chance of a passing year was 0.39, against model Z's 0.56.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage63_dip_or_breakout.py`.
- Results: `results/experiments/stage63_dip_or_breakout.json`.

## Design (fixed before any result)

- **Signals and first buy:** model Z's.
- **Second buy:** live for 10 sessions after the first, with two orders:
  - a limit d% below the first buy's price;
  - a buy-stop u% above it.
- **Fills:** the first order touched fills. The limit fills at the lower of the bar open and the limit; the buy-stop at
  the higher of the bar open and the trigger. If one 5-minute bar touches both, the limit is assumed to fill.
- **Neither fills:** "skip" makes no second buy; "fallback" buys at the close of the 10th session. In every setting one
  of the two orders filled, so "skip" and "fallback" gave the same trades.
- **Exits as Z:** +3% target, 15% stop, 60 sessions.

| Choice | Options |
|---|---|
| Limit depth d | 3% / 1.5% |
| Buy-stop height u | 1.5% / 2.5% |
| If neither fills | skip / fallback |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BF, 374), plus BG's 8.

## Result (2021–2023)

| Setting | Profit / trade | Confirmation buys | Dip buys | Months of +5% | Worst months | P(all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | +2.13% | — | — | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| d 3%, u 1.5% | +1.81% | 20 at +1.21% | 8 at +0.97% | 7 / 9 / 8 | −30 / +6 / −12 | 0.34 |
| d 3%, u 2.5% | +1.83% | 17 at +0.95% | 11 at +1.52% | 6 / 9 / 8 | −46 / +6 / −12 | 0.39 |
| d 1.5%, u 1.5% | +1.78% | 17 at +0.89% | 11 at +1.38% | 7 / 9 / 8 | −30 / +6 / −12 | 0.34 |
| d 1.5%, u 2.5% | +1.79% | 15 at +0.66% | 13 at +1.63% | 6 / 9 / 8 | −46 / +6 / −12 | 0.39 |

- **Buying strength after the signal is the wrong addition.** Confirmation buys had a higher entry and less of the
  move left, and 2023 lost a month to a −12% total.
- **The dip buy is good only when it is the real dip.** In BF, a limit at 3% that waited for its level earned +2.41%.
  Here the buy-stop often filled first, and the dip buys that remained came from weaker months.
- **Gates:** none passed. Deflated Sharpe ratio 0.09–0.14, PBO 0.76, at most 7 of 18 peer stock-years at level 1.

## What it means

The second stake should be bought on a dip or not at all. Adding it on strength only raises the cost of a move the
signal has mostly finished.
