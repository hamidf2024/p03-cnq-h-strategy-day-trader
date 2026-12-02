# Stage 28: labels matched to the exit (triple barrier) and a drift switch (2026-12-02)

Owner's request: "MOVE Forward" (next stage of the plan in docs/20).

**Result: no setting passed.** Training the forecast on the trade's own outcome did not beat model R's ordinary
20-session forecast when both are compared on the same months. The drift switch removed good trades along with bad
ones.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No run on 2024–2026 was made;
the count stays at 31.

- Code: `src/stage28_triple_barrier.py` (`select`)
- Results: `results/experiments/stage28_triple_barrier.json`, including the same-month comparison

## 1. Design (fixed before any result)

**Triple-barrier label.** The pooled tree model (model R's features, settings and seeds, walk-forward) is trained
on

    label = 1 if a buy at the day's close reaches the target before the stop within the time limit, else 0

using 5-minute highs and lows; a day that touches both counts as the stop. Training rows are purged by the full time
limit.

**Uniqueness weights (optional).** Overlapping labels share weight (López de Prado's average uniqueness).

**Drift switch (optional).** Stand aside on days when the forecast's rank correlation with the finished labels of
the last 120 sessions is below zero.

**Trades.** Model Z's campaign rules, with the same exit as the label.

| Choice | Options |
|---|---|
| Barrier (= exit) | +3% / 15% / 60 sessions (model Z's) / +3% / 5% / 20 / +2% / 3% / 10 |
| Weights | none / uniqueness |
| Drift switch | off / on |
| Regime filter | off / on |

Each setting is compared with its **model-R twin**: model R's forecast with the same exit, drift switch and regime
filter.

## 2. Results (CNQ, training years)

**Important caveat.** With 60-session labels, the 2021 fold has too little purged history, so those forecasts start
in 2022. Their months are 2022–2023 only: Z's good years, without the −30% month of 2021. The fair comparison is
therefore with model R's forecast on the same 2022–2023 months.

**Barrier +3% / 15% / 60 (model Z's exit), 2022–2023**

| Setting | Trades | Profit / trade | Win rate | Losing months | P(year passes all four) | Model R on the same months |
|---|---|---|---|---|---|---|
| no weights, regime on | 32 | +3.11% | 96.9% | 0 / 0 | 0.92 | +3.13%, **0.98** |
| uniqueness weights, regime on | 36 | +2.99% | 97.2% | 0 / 0 | **0.98** | +3.13%, 0.98 |
| no weights, regime off | 36 | +1.46% | 88.9% | 0 / 2 (−30%) | 0.38 | +1.79%, 0.44 |
| drift switch on (any) | 24 | +3.0% to +3.4% | 100% | 0 / 0 | 0.37 – 0.47 | 0.85 |

**Shorter barriers, 2022–2023** (+3% / 5% / 20 and +2% / 3% / 10)

- Profit per trade: −0.63% to +0.36%.
- 1–6 months of +5% a year.
- Months down to −15%.
- Chance of a passing year: at most 0.03. Model R's twins are just as poor (at most 0.01).

**Effect of each choice** (paired twins):

| Choice | Profit / trade | P(all four) |
|---|---|---|
| Uniqueness weights | −0.10 points | −0.01 |
| Drift switch | +0.21 points | **−0.09** |
| Regime filter | +0.52 points | +0.10 |
| Triple-barrier forecast instead of model R's (same months) | −0.06 points | −0.04 |

**Forecast quality** (rank correlation with the label, CNQ):

- Barrier +3% / 5% / 20: 0.26 in 2023 (model R: 0.20), but −0.04 in 2022 (model R: −0.05).
- Barrier +2% / 3% / 10: 0.15 in 2023 (model R: 0.12).

The new forecasts track the same 20-day moves as model R: correlation with the 20-day return 0.29–0.40.

**Gates**

- No setting passed A. A setting without forecasts for 2021 cannot show a spare month in all three years.
- No setting passed C: at most 3 of 18 stock-years on the six stocks.
- No setting passed D or F.
- E (beats the model-R twin on the same months): 3 of 24. Two are short-barrier settings that are poor on every
  measure; the third is the uniqueness-weighted Z barrier at 0.98 against 0.98.

**PBO:** 0.11.

## 3. What it means

- **The label was not the bottleneck.** Training on "target before stop" gives a forecast that ranks days almost
  exactly like model R's. CNQ's trades are decided by the same 20-day oil and sector moves either way.
- **The drift switch backfires.** A trailing check of the forecast's recent accuracy stood aside in 2023's good
  months as well as the bad ones. The gain in profit per trade came from trading less, and it cost months of +5%.
- **Z's −30% months are not visible in advance** to a forecast trained on these labels. In the regime-filtered
  version, 2022–2023 had no losing month either way, while 2021 (the year with the −30% month) could not be tested
  with 60-session labels.

**Next:** Stages 29–31 need your downloads (pre-trained models, oil-volatility and positioning data, news), then
Stage 32 (tail-aware filters) can run on the existing data.
