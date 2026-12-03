# Model BF: limit-order entries on model Z's signals (2026-12-03)

Field: market microstructure and optimal execution. A resting limit order buys below the market, but it mostly fills
when the price is falling. This is adverse selection: Glosten and Milgrom (1985); Handa and Schwartz (1996), "Limit
order trading", found that limit orders pay only against uninformed price moves. Models AM and AN had shown that
model Z's winners often dip first. If those dips are noise, a second stake bought lower should earn more and be
stopped less often. If the dips carry information, the limit fills will be the bad trades.

**Result: no setting passed, but the dips proved to be mostly noise.** A second buy filled 3% below the first, within
10 sessions, made +2.41% a trade. That is close to the first buys' +2.48%, and well above Z's own second buy (next day
10:00, about +1.78%). Only 21 of 28 limits filled, though, and the months without a second buy fell short of +5%
(months of +5% 3 / 8 / 7). The best chance of a passing year was 0.53, just below Z's 0.56. Buying both stakes by limit
3% and 6% down held every training month within −10% (worst −9%). But only 29 of 56 possible buys filled: months of +5%
0 / 2 / 4.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage62_limit_entry.py`.
- Results: `results/experiments/stage62_limit_entry.json`.

## Design (fixed before any result)

- **Signals:** model Z's (model R forecast rank at least 0.5 on the month's first strong day, CNQ regime age at least
  20).
- **First buy:** as Z, at the signal day's close (next day 10:00 in the shifted pattern). Re-running these reproduced
  Z's 28 first buys exactly.
- **Second buy:** a limit order d% below the first buy's price, live for K sessions. It fills at the first 5-minute
  bar whose low reaches it, or at that bar's open if the open is lower. If it does not fill:
  - "skip" makes no second buy;
  - "fallback" buys at the close of the K-th session.
- **"both":** the first buy is also a limit, d% below the signal-day close, and the second is 2d% below. Unfilled
  limits mean no buy.
- **Exits as Z:** +3% target, 15% stop, 60 sessions, checked from the bar after the fill.

| Choice | Options |
|---|---|
| Mode | skip / fallback (K 3 or 10) ; both (K 10) |
| d | 1.5% / 3% |

**Gates** as in Stage 30, kind "change":

- B: profit per trade above Z's in every year.
- C: at least 14 of 18 peer stock-years at level 1.
- D: the shifted pattern.

Trials counted: the ledger, plus the loop (AH–BE, 364), plus BF's 10.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Second buys | Months of +5% | Worst months | P(all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 28 at about +1.78% (next day 10:00) | — | −30 in 2021 | 0.56 |
| Skip, d 3%, K 10 | 49 | +2.45% | 21 filled at +2.41% | 3 / 8 / 7 | −27 / +3 / +3 | 0.32 |
| Skip, d 1.5%, K 10 | 51 | +2.04% | 23 filled at +1.50% | 4 / 9 / 7 | −45 / +6 / +3 | 0.43 |
| Skip, K 3 | 39–44 | +2.25% to +2.30% | 11–16 at +1.65% to +1.97% | 0–3 / 5–7 / 5 | −30 / +3 / +3 | 0.01–0.10 |
| **Fallback, d 1.5%, K 10** | 56 | +1.79% | 28 at +1.10% | 5 / 9 / 9 | −45 / +6 / +3 | **0.53** |
| Fallback, other | 56 | +1.72% to +1.86% | 28 at +0.97% to +1.24% | 5–7 / 8–9 / 8–9 | −27 to −45 / +6 to −12 / +3 to −12 | 0.31–0.40 |
| Both, d 1.5% | 44 | +1.94% | 44 limit buys at +1.94% | 3 / 8 / 7 | −42 / +3 / +6 | 0.32 |
| Both, d 3% | 29 | +2.65% | 29 limit buys at +2.65% | 0 / 2 / 4 | **−9 / +3 / +3** | 0.00 |

- **Adverse selection was weak.** Buying the dip 3% below did not pick out the losers: 1 of 21 such buys was stopped.
  The limit at 1.5% filled more often and earned less, because it also caught the first small wiggle after weak
  signals.
- **The "fallback" buy at the end of the window was the worst trade** (+1.0% to +1.2%). It is what is left when the
  price ran away, which suggests the run-ups already used up the signal's move.
- **Gates:** B passed for two settings (skip 3% / K 10, both 3%). A, C, D, E and F failed. Peers reached level 1 in at
  most 9 of 18 stock-years, deflated Sharpe ratio 0.08–0.47, PBO 0.54.

## What it means

The second stake is better bought on a dip than at a fixed time the next morning. That supports the earlier finding that
the signal's edge is a dip that has settled. But a limit fills in only about three months of four, and goal 4 needs two
winning stakes in most months. As with every model since Stage 13, the trade-off between more trades and better
trades did not tip far enough.
