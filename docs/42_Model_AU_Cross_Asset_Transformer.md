# Model AU: a cross-asset attention transformer trained on the exit (2026-12-03)

Field: transformers (owner, 2026-12-03: "check field by field ... for transformers you can design and develop ...").

**Result: no setting passed.** The transformer's forecasts had little or no skill. On the oil group they were
slightly worse than random for the next 20 sessions.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 35.

- Code: `src/stage50_cross_asset_transformer.py` (modes `export`, `select`).
- Results: `results/experiments/stage50_cross_asset_transformer.json`.

## What is new about it

Stage 20 tried time-series transformers on CNQ alone (PatchTST and TFT, on 5- and 20-session returns). None beat the
tree model. AU differs in two ways.

1. **The tokens are stocks, not time steps.**
   - On each day, the group's stocks form a set of tokens: the six oil producers for CNQ, and the five added symbols
     for the refiners.
   - Each token is that stock's 108 causal inputs (model R's inputs, standardised with the training fold's median
     and spread), plus a learned stock embedding.
   - Two self-attention layers (width 32, 4 heads, dropout 0.2) let each stock's forecast use the state of the
     others. This is an "iTransformer over assets".
2. **The target is the trade itself.**
   - Label: 1 if a buy at the close reaches +3% before falling 10% within 20 sessions (a triple-barrier label),
     otherwise 0. The loss is binary cross-entropy.
   - Walk-forward by year: each fold trains only on rows whose label ended before the year starts.
   - Early stopping on the last 15% of training dates; three seeds averaged.

**Family (8 settings)**

| Choice | Options |
|---|---|
| Forecast | transformer / average of the transformer's and the existing forecast's ranks |
| Engine | model AT's best setting (two slots, breakeven) / model AQ's best setting (CNQ model Z + refiners) |
| Target | 3% / 3.5% |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AT, 256), plus AU's 8.

## Result (2021–2023)

**Forecast skill** is the rank correlation of the out-of-fold forecast with the trade label, and with the next 20
sessions' return:

| Group | Trade label | Next 20 sessions |
|---|---|---|
| CNQ | +0.02 | −0.15 |
| Other oil producers | −0.08 to +0.03 | −0.06 to −0.18 |
| Refiners and pipelines | +0.05 to +0.15 | +0.04 to +0.14 |
| Model R on CNQ (reference) | — | about +0.3 |

The 2021 fold had only 91 training days, and the 2022 fold 342.

**Trading results**

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| Transformer, AT engine, +3% | 62 | +0.94% | 79.0% | 5 / 10 / 6 | −10 / −10 / −10 | 0.33 |
| Average, AT engine, +3% | 55 | +1.22% | 81.8% | 4 / 9 / 6 | −10 / −10 / +3 | 0.31 |
| Average, AQ engine, +3% | 147 | +1.64% | 91.8% | 7 / 11 / 7 | −57 / −27 / −3 | 0.21 |
| Transformer, AQ engine, +3% | 150 | +1.39% | 90.0% | 8 / 10 / 7 | −57 / −45 / −21 | 0.19 |

- **Floor:** held in all three years in 4 of 8 settings, all with the AT engine.
- **Best chance of a passing year:** 0.33 (model Z 0.56). No gate A or E passed.
- **The PBO of 0.0 means little here.** With 8 settings and only 6 combinations, the test has almost no power.

## What it means

Attention across stocks did not find structure that the tree model on the same inputs missed. On the oil producers
its forecasts pointed slightly the wrong way. With 91–594 training days and 108 inputs, a transformer is badly
under-supplied with data. This matches the research map's evidence that deep sequence models are weak on daily
single-stock returns.
