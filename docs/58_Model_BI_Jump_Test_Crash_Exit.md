# Model BI: a crash exit triggered by a jump test (2026-12-03)

Field: jump detection in financial econometrics. The model follows Lee and Mykland (2008), "Jumps in financial
markets: a new nonparametric test and jump dynamics". Each return is standardised by a local volatility estimated with
bipower variation (Barndorff-Nielsen and Shephard 2004), which earlier jumps do not inflate. A return beyond a few local
standard deviations is a jump. The loop's remaining gap is one kind of month, a sudden sector crash right after a
signal, while the ordinary dips after a signal pay well (BF, BH). So the exit was meant to act only on true jumps.

**Result: no setting passed, because July 2021 was not a jump.**

- The crash was a four-day staircase: CNQ fell −2.7%, −1.9%, −4.2% and −5.3% from July 14 to 19, from 17.70 to 15.37,
  and volatility rose along the way. No day crossed 3 local standard deviations on XLE or on CNQ.
- At 3 standard deviations the test flagged 8 XLE days and 5 CNQ days in 2020–2023; at 4, one each (2023-03-15 for
  XLE).
- The few trades it sold (1–3 a setting) lost −2.9% to −9.7% at the exit; most would have recovered.
- At 4 standard deviations on CNQ, nothing was sold and the results equal model Z or model BH exactly.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage65_jump_exit.py`.
- Results: `results/experiments/stage65_jump_exit.json`.

## Design (fixed before any result)

- **Engine:** model Z alone, or Z plus BH's best ladder (extra stakes 3% and 6% below the signal-day close).
- **Jump statistic:** at the 15:50 price, J = today's log return divided by the bipower local volatility of the
  previous 20 days.
- **Crash exit:** on a day with J at or below −c, every open trade is sold at that day's close, and no new buy is made
  for 5 sessions.
- **Series:** XLE (the sector fund) or CNQ itself.

| Choice | Options |
|---|---|
| Engine | Z / Z + ladder |
| Series | XLE / CNQ |
| Threshold c | 3 / 4 |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BH, 386), plus BI's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Months of +5% | Worst months | P(all four) | Sold by the jump exit |
|---|---|---|---|---|---|---|
| Z (reference) | 56 | +2.13% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 | — |
| Z, c 3 | 54–55 | +1.84% to +1.88% | 5–7 / 9 / 8–10 | −30 / +6 / −8.9 to +6 | 0.51–0.55 | 2 trades at −2.9% to −4.5% |
| Z, c 4 | 56 | +2.13% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 | none |
| Ladder, c 3 | 80 | +1.96% to +2.06% | 5–7 / 9 / 9 | −39 / +6 / −0.8 to −8.9 | 0.49–0.55 | 2–3 trades at −4.5% to −5.2% |
| Ladder, c 4, XLE | 85 | +2.16% | 7 / 9 / 9 | −39 / +6 / −0.8 | 0.55 | 1 trade at −9.7% (2023-03-15) |
| Ladder, c 4, CNQ | 85 | +2.31% | 7 / 9 / 10 | −39 / +6 / +6 | 0.56 | none |

- **Gates:** B passed for the ladder at c 4 on CNQ, which is model BH unchanged. A, C, D, E and F failed. Deflated
  Sharpe ratio 0.16–0.39. PBO 0.01: the ranking was stable, because most settings were the same as Z or BH.

## What it means

The crashes that break goal 4 build over several days of large but ordinary-sized falls. A jump test tuned to catch
them would also fire on many ordinary dips, which is what model BC's kill switch did.
