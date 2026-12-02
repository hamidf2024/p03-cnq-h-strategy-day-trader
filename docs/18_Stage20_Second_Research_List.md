# Stage 20: the second research list, and does more data help? (2026-12-02)

Owner's requests:

- "I don't think adding more data could be helpful, like back to 2016 cnq 2016, only add more noise, proof that
  based on current data we have, more data help for training and learning winning pattern"
- "also do below models one by one": pre-trained forecasters and TabPFN; deep sequence models (LSTM, TCN,
  N-BEATS/N-HiTS, PatchTST, Temporal Fusion Transformer); reinforcement learning; image models on chart pictures;
  symbolic regression, Gaussian processes, online learning and bandits, change-point detection, synthetic data;
  news sentiment, options data, order flow and analyst revisions.

**Answer in short.**

- I could not show that more data helps. Longer history gave no steady gain, and pooling five more stocks made
  CNQ's forecasts worse. The 2016 download is dropped, as the owner proposed.
- 36 forecasts and filters from 14 methods went through the Stage 15 bench and gate. Goal 4 was scored with its current
  -10% floor. **None passed the gate.**
- Two came closer than anything before: they meet goal 4 (with goals 1 to 3) in two of the three training years.
  - The LSTM with a 5-session target.
  - Model R's forecast traded only once the current price regime has lasted 20 sessions (change-point filter).
- At the owner's request both were then run once on 2024-2026 (runs 26 and 27, recorded as runs without passing
  the gate; section 9). **Model Z** (regime-age filter): +1.38% per trade, 90.7% winners, and a 2026 that meets
  goal 4; **model Y** (LSTM): +0.80%, 85.0% winners, steady months in every year. Now 33 models, 27 runs.
- Pre-trained models, news and options data need downloads that only the owner can run (section 8).

All work used the training years only. The data copies were cut at 2023-12-29 and deleted from the cloud
afterwards.

## 1. Does more training data help?

`src/stage20_data_amount.py` -> `results/experiments/stage20_data_amount.json`

Setup:

- Model: model R's forecaster (pooled gradient-boosted trees, 108 features) and a ridge regression.
- Each year is forecast by a model trained only on earlier rows.
- Skill is the rank correlation (IC) of CNQ's forecast with its realised 5- or 20-session return.
- 90% intervals come from a block bootstrap.

| Test | Result |
|---|---|
| Longer history: train on the last 6 / 12 / 18 / 24 months or all (about 26), forecast 2023 | 20-session tree model rises 0.03 -> 0.14 -> 0.19 -> 0.19 -> 0.26; 5-session tree model peaks at 12 months (0.36) and falls to 0.19-0.30; ridge levels off after 12 months at both horizons |
| Same, forecast 2022 (at most 14 months available) | No pattern; every interval spans zero |
| Old against recent rows (2023): last 12 months only / the older 14 months only / both | 20 sessions: 0.14 / 0.24 / 0.26 (trees), 0.27 / 0.41 / 0.28 (ridge). 5 sessions: 0.36 / 0.29 / 0.30 (trees) |
| More stocks: CNQ's rows only against all six stocks (6x the rows) | 2023: CNQ alone 0.42 vs pooled 0.26 (20 sessions), 0.38 vs 0.30 (5 sessions). 2022: 0.21 vs 0.10 and -0.02 vs -0.02 |

**Reading.**

- More history did not bring a steady gain. Only the 20-session tree model for 2023 kept improving.
- The older rows are not pure noise: on their own they still forecast 2023.
- Adding other stocks' rows diluted CNQ's pattern.
- The intervals overlap everywhere, so none of these differences is proven. Two folds are too few.
- On this evidence I agree with the owner: a download back to 2016 is not worth it. CNQ-only training is a
  variant worth keeping.

## 2. Deep sequence models (`src/stage20_deep.py`)

Setup:

- Input: each stock's last 60 trading days of 20 daily channels, all known at 15:50 of their day. Channels:
  - its own returns, overnight, intraday and last-hour moves, range, close location, volume
  - relative and residual moves
  - oil, sector, market, VIX, gas and credit
- The network is also told which stock it is.
- Target: the 5- or 20-session forward return scaled by volatility, as for model R.
- Training: pooled over six stocks; walk-forward 2021, 2022, 2023; early stopping on the last 15% of training
  dates; three seeds averaged.
- Model sizes: compact, about 5,000 samples. PyTorch on CPU.

| Model | IC CNQ 20 sessions (2021 / 2022 / 2023 / all) | IC CNQ 5 sessions (all) | Best G (WR) on the bench | Training years meeting all four goals |
|---|---|---|---|---|
| Model R (reference) | 0.25 / 0.10 / 0.26 / 0.17 | 0.07 | 1.71% | 1 |
| LSTM | 0.21 / 0.31 / 0.12 / 0.12 | 0.07 | 2.50% (91%) | **2 (5-session target)** |
| TCN | 0.28 / 0.18 / 0.17 / 0.11 | 0.07 | 2.41% (90%) | 1 |
| N-BEATS | 0.03 overall | -0.02 | 2.19% | 1 |
| N-HiTS | 0.43 / -0.14 / 0.08 / 0.10 | 0.02 | 2.07% | 1 |
| PatchTST | 0.33 / -0.13 / 0.19 / 0.06 | -0.03 | 2.16% | 1 |
| Temporal Fusion Transformer | 0.06 / 0.23 / -0.20 / 0.04 | 0.02 | 2.51% (92%) | 1 |

- No model's IC is steadier than model R's. Every deep model had at least one year near zero or negative.
- On the bench they often reach a higher profit per trade than model R's forecast (for most models, 27-40 of
  the 40 settings beat it). That is a selection among many settings on the same years, so it is not proof.
- None passes the gate. The failure is always the same: a month in which the monthly campaign's two buys both hit
  the 15% stop (-30%), far below the -10% floor.
- Closest: **LSTM, 5-session target**, monthly campaign (q 0.5, +3% target, buys at the close and 10:00 next
  session).
  - 58 trades, +2.01% per trade, 93% winners.
  - Steady months 9 / 9 / 7, months of +5% 9 / 9 / 7.
  - Losing months 0 / 2 / 0; worst months +6% / -30% / +1%.
  - Goal 4 is met in 2021 and 2023. 2022 fails on one month.

## 3. Reinforcement learning (`src/stage20_rl.py`)

Setup:

- A PPO agent decides each day, at the close: buy, hold or sell. A trade is forced out after 60 sessions.
- It sees the 20 channels plus its own state: in a trade or not, sessions held, open profit, the month's closed
  profit so far, trades this month, day of month.
- Reward built from the goals:
  - each closed trade: r/5, +0.5 if it made more than 1%, -0.5 otherwise
  - each month: +1 if the month reached +5%, -1 if negative, -3 more if below -10%
- Training: episodes of 120 sessions from the six stocks' earlier rows; three seeds.

Results on CNQ's own trades (2021-2023, out of fold):

| | 150 updates per fold | 600 updates per fold |
|---|---|---|
| Profit per trade | +0.55% to +1.04% | +0.90% to +1.08% |
| Winners | 62-71% | 67-71% |
| Steady months | at most 6 in a year | at most 7 in a year |
| Months of +5% | at most 5 in a year | at most 6 in a year |
| Worst month in 2022 | -18% to -28% | -17% to -32% |

- The agent learned to trade, but not well enough. It did not avoid the 2022 losses, and its buy probability
  has no forecasting skill (IC -0.10).
- Three years of one stock give a learner of this kind very few months to learn the monthly reward from.

## 4. Image models on chart pictures (`src/stage20_cnn.py`)

Pictures follow Jiang, Kelly and Xiu, "(Re-)Imag(in)ing Price Trends" (2023): black-and-white charts drawn only
from bars known at 15:50.

- **DAILY20:** 20 sessions of OHLC bars, a 20-day average and volume; 64 x 60 pixels.
- **INTRA2:** the last two sessions of 5-minute bars, the picture a 5-minute screenshot shows; 64 x 156 pixels.

A CNN learned which pictures were followed by an above-median rise.

| Pictures | IC CNQ 20 sessions (2021 / 2022 / 2023 / all) | IC 5 sessions (all) | Training years meeting all four goals |
|---|---|---|---|
| DAILY20 | 0.14 / -0.05 / 0.19 / 0.12 | 0.09 | 1 |
| INTRA2 (5-minute screenshot) | 0.11 / 0.04 / -0.14 / 0.02 | -0.01 | 1 |

**The 5-minute chart pictures carry no usable forecast**, which matches the project's early stages: patterns
read from 5-minute screenshots did not hold up. The daily pictures carry a weak signal, below model R's.

## 5. Other approaches (`src/stage20_others.py`)

| Method | What it did | IC CNQ (all) | Training years meeting all four goals |
|---|---|---|---|
| Symbolic regression (genetic programming) | Evolved readable formulas. They change every fold, e.g. 20 sessions: rv5 - xle20 (2021), min(hyg20, brent_z60) (2022), -oil_res20 (2023) | 0.06 (20), 0.08 (5) | 1 |
| Gaussian process | RBF kernel on 10 principal components; also mean / uncertainty as the score | 0.20 (20), 0.02 (5) | 0 |
| Hedge (online weights over 10 signals) | Weights collapsed onto one signal each year (momentum in 2021-22, the LSTM in 2023) | 0.19 | 1 |
| Thompson-sampling bandit (one signal a month) | Picked a different signal almost every month; good ranking skill, but trades lost | 0.24 | 2, but G +0.09% |
| Change points (Bayesian online detection) | Model R's forecast traded only when the price regime is at least 10 / 20 sessions old; also regime age as a score | - | **2 (price regime >= 20 sessions)** |
| Synthetic data | LSTM retrained on real + resampled jittered windows, or + TimeGAN-style generated windows | 0.11 vs 0.12 real only | 1 / 0 |

- **Change-point filter (closest, with the LSTM).** Model R's forecast, trading only on days when the current
  price regime has lasted 20 or more sessions (72% of days). Monthly campaign, q 0.5, +3% target:
  - 56 trades, +2.13% per trade, 94.6% winners.
  - Steady months 7 / 9 / 10, months of +5% 7 / 9 / 10.
  - Losing months 2 / 0 / 0; worst months -30% / +6% / +6%.
  - Goal 4 is met in 2022 and 2023. 2021 fails on one month, and its profit per trade that year was about 0%.
- **Synthetic data.** Neither generator added skill. Like the real-data result in section 1, extra
  (here invented) rows did not help.

## 6. Order flow and microstructure (`src/stage20_orderflow.py`)

Eleven estimates from the 5-minute bars, known at 15:50:

- order imbalance by bulk-volume classification (today, 5 and 20 sessions, last hour)
- a VPIN-style toxicity measure
- Amihud illiquidity, Kyle's lambda, Roll's spread
- volume surprise, share of up-volume, intraday skew

Results:

- On their own, illiquidity measures carried some signal: Kyle's lambda IC 0.16, Amihud 0.11 at 20 sessions.
- Added to model R, they raised CNQ's 20-session IC only from 0.166 to 0.182 (all six stocks: 0.109 to 0.122).
  There was no gain at 5 sessions.
- Bench: 1 training year with all four goals, no pass.

## 7. Overall reading

- Thirteen more methods give the same picture as Stages 13-19.
  - Forecasts of CNQ's next weeks reach a rank IC of about 0.1-0.25. No method is steadily better than model R.
  - The gate fails on goal 4, through months in which two stopped trades fall together.
- The two closest designs meet all four goals in two of three training years and break the -10% floor in the
  third year through one month. They were picked as the best of many settings and methods on the same years, so
  their real chance is lower than that count suggests.

## 8. What needs the owner (cannot be done from Claude's sessions)

The cloud and the Mac sandbox cannot reach Hugging Face, Alpaca's news service, Cboe or FRED.

1. **Pre-trained models and FinBERT.** In the Mac's own Terminal, from the project folder:
   - `python3 -m pip install --user huggingface_hub`
   - `python3 src/stage15_download_pretrained.py`

   This downloads Chronos-Bolt, TimesFM, Moirai, Lag-Llama and TabPFN, and now also FinBERT for news
   sentiment. The Python packages that run them are available here.
2. **News, analyst actions and options-market data.** Run `python3 src/stage20_download_new_info.py`.
   - It asks for the Alpaca key and secret, as the price download did.
   - It saves every headline for CNQ, its peers, USO and XLE since July 2020. Analyst upgrades, downgrades and
     target changes are read from those headlines.
   - It saves Cboe's option-based volatility indexes (OVX for oil, VIX, GVZ, VXXLE) and daily put/call ratios.
   - CNQ's own option prices have no free history before February 2024, which is inside the test years.

Then each of these is tested the same way: copies cut at 2023-12-29, the same bench and gate, and one run on
2024-2026 only if it passes or the owner asks.

## 9. Runs 26 and 27: models Y and Z on 2024-2026 (owner's request, without passing the gate)

Owner: "run either one once on 2024-2026"; asked which, answered "Both (runs 26 and 27)".
`src/stage20_blind.py` (freeze / dry / blind / verify, as Stage 15). The settings are exactly the closest ones
reported on the training years; nothing was re-selected.

- `freeze` (data copies cut at 2023-12-29) rebuilt both out-of-fold scores, checked that they reproduce the
  training-year results exactly (Y: 58 trades, +2.005%, 93.1%; Z: 56, +2.129%, 94.6%), and fitted the final
  models on all of 2020-2023.
  - Artefacts: `stage20_frozen_Y20.pkl` (sha 231124ae...) and `stage20_frozen_Z20.pkl` (fed0ae5f...).
  - Manifest: `stage20_frozen_manifest.json`.
- `dry` rehearsed the code on 2023.
- `blind` ran each model once on the full data.
- `verify` reproduced both results identically, and a second blind run was refused.
- Logged in `stage13_BLIND_RUN_LOG.json` as blind looks 16 and 17, project test runs 26 and 27,
  `gate_passed: false`.

| 2024-2026 | Y. LSTM campaign | Z. Regime-age campaign |
|---|---|---|
| Trades | 60 | 54 |
| Profit per trade (95% range) | +0.80% (-0.78 to +2.09) | **+1.38%** (-0.05 to +2.72) |
| Winners | 85.0% | **90.7%** |
| Steady months 2024 / 2025 / 2026 (need 8 / 8 / 8) | **9 / 8 / 8** | 7 / 8 / 9 |
| Months of +5% | 8 / 8 / 8 | 7 / 8 / 9 |
| Losing months (worst) | 2 / 1 / 2 (-30.0 / -12.0 / -18.6%) | 1 / 2 / 0 (-31.6 / -30.0 / +6.0%) |
| Profit per trade by year | -0.36% / +2.00% / +0.99% | +0.68% / +0.31% / +3.20% |
| Exits (target / stop / time) | 51 / 6 / 3 | 49 / 5 / 0 |
| Excess over buying every day, same exit | +0.94% | +1.36% |
| Forecast rank correlation on these years | 0.16 (5 sessions) | 0.26 (20 sessions) |
| Goal levels | WR3, S1 | **G1, WR3** |

**Z** reaches level 1 on profit per trade and level 3 on win rate.

- Its 90.7% is the best win rate of any model inside the 15% loss limit.
- It misses steady months by one month in 2024 (7 of 8).
- Its 2026 meets goal 4: 9 months of +5%, no losing month, all 18 trades winners. After U's 2025, this is only
  the second year of any model to meet goal 4.
- By the scorecard's fixed ranking it is second of 33, behind M.

**Y** reaches level 1 on steady months in every year and level 3 on win rate.

- Its profit per trade is only +0.80%: it lost in 2024.
- Its months of +5% reach 8 every year, but each year has a losing month below -10%, so goal 4 fails.
- It ranks fifth.

Both are below their training results (+2.13% and +2.01%). As for every model since Stage 13, the stopped months
(two buys at -15% each) break goal 4. No model reaches level 1 on all four goals.

The scoreboard was re-scored on the Mac with the seventh trade list,
`data/raw/stage20_blind_trades_LOCAL_ONLY.csv`, kept local only. New ranking: M, Z, U, T, Y.
