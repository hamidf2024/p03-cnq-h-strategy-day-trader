# Stage 34: scope decision (2026-12-02)

This is the decision point named in the plan (docs/20). **It is the owner's decision.** This note sets out what the
evidence supports. It is research, not investment advice.

## 1. Where the evidence stands after Stages 1–33

| Question | Answer |
|---|---|
| Profit per trade ≥ 1% (G1) | Reached on 2024–2026 by M, U, T, E, Z, AB, L |
| Win rate ≥ 50% (WR1) | Reached by many; Z and AB 90.7% |
| 8 of 12 months with average trade > 1% (S1) | Reached by M, O, Y |
| Goal 4 (8 months of +5%, at most two losing months, each ≥ −10%) | Met only one year at a time on 2024–2026: U 2025, Z 2026, AB 2026 |
| All four goals in the same year, every year | Never. On the training years, only model Z's family managed 2022 and 2023, and it failed 2021 |
| Can the result be told apart from luck? | No. Deflated Sharpe about 0 after about 20,000 tries; PBO 0.74 across ranked models |
| Is more history the fix? | Not shown (Stage 20) |
| Is a bigger or newer model the fix? | No: deep nets, RL, CNNs and triple-barrier labels did not beat the tree model |
| Are changes to exits, sizing, filters or accounting the fix? | No (Stages 24–33): each traded one failure for another |
| What is the binding limit? | The number of independent bets. CNQ gives about 12–25 a year, all moved by the same oil and sector swings. Goal 4 needs months that rarely all lose together, about 170 bets a year at the forecast quality found (Stage 17) |

## 2. The options

| Option | What it means | What it needs | What the evidence says |
|---|---|---|---|
| **A. Keep the scope and wait for the forward test** | Score the 12 frozen models on trades opened from 2026-11-23, for at least 12 months | Monthly data refresh (`stage13_download_peer_oil_data.py all`) and `stage23_forward.py score` | The only clean evidence left. Cheap. Answers whether M, Z or AB hold up, but cannot make goal 4 reachable |
| **B. Widen the scope: many independent bets** | Trade the same kind of model on a basket of stocks from *unrelated* sectors (not oil, which moves together: Stage 19) | New price data for 20–50 symbols, then a new bench | The only route the arithmetic supports for goal 4. Large new project |
| **C. Restate goal 4** | e.g. count the +5% months over the whole period, or 6 of 12 months, or allow deeper losing months | Owner's choice; must be restated as a formula with an example and confirmed before scoring | Checked on 2026-12-02 against the tested models' monthly results: even with the +5% months counted over the whole period, lowered to 6 of 12, or the losing-month rule dropped, no model reached level 1 on all four, because the models strong on G and S are weak on GM and vice versa. C alone does not reach the goals |
| **D. Options with real quotes** | Defined-risk spreads priced from real option quotes | CNQ option history (the owner's `options_data` folders?) and broker approval | The model-priced test (Stage 33) held the floor but lost the win rate |
| **E. Finish Stages 29 and 31** | Pre-trained forecasters and news scores as extra inputs or filters | The two owner-run downloads | Likely small. In every earlier stage, new inputs changed the forecast but not the failure month |

## 3. What the research recommends (owner to choose)

1. **A in any case.** The forward test is already set up and pre-registered (Stage 35). It costs a monthly download.
2. **Then B.** It is the only route the evidence supports for goal 4. C (restating goal 4) was checked and does not
   by itself bring any tested model to level 1 on all four. Further single-stock CNQ variants (more filters, exits or models) are not
   recommended: Stages 13–33 show they move the failure around rather than removing it.
3. **D and E only if the data is already at hand.**

## 4. Default until the owner decides

Option A runs (Stage 35). No other work is started without the owner's choice.
