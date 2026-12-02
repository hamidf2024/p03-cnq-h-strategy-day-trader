# Runs 32–34: the best model of Stages 28, 30 and 32 on the unseen years (2026-12-02)

Owner's request: "can you test top of 3 models from stage 28 to 35 on unseen years and then publish the results on
the website, main page". The owner chose "Best of 3 stages". Stages 34 and 35 produced no models (34 is a decision
note, 35 the final freeze); Stage 33's options were model-priced, so they were not offered for a test run.

**Result: all three did worse than model Z (+1.38%, 90.7% winners) on 2024–2026.**

- **AE** came closest. It ranks 4th of 40: steady months in every year, but +1.00% per trade and two −30% months.
- None passed its training-years gate. All three runs are logged with gate_passed = false.
- The test years have now been used 34 times.

**Code and results**

- Code: `src/stage35b_blind.py` (freeze / leak / blind / verify)
- Frozen: `results/experiments/stage35b_frozen_AE28.pkl` and `stage35b_frozen_manifest.json`. AF and AG re-use
  model Z's artefact.
- Results: `stage35b_leak_check.json`, `stage35b_blind_trades.csv` (no prices), the run log, and
  `stage13_blind_results.json`
- Priced list: kept on the Mac only, `data/raw/stage35b_blind_trades_LOCAL_ONLY.csv`

## 1. The three models (settings exactly as on the training years)

| Model | Stage | What it is | Training result |
|---|---|---|---|
| AE. Triple-barrier campaign | 28 | Model Z's campaign driven by trees trained on "+3% before −15% within 60 sessions", overlapping rows down-weighted; regime filter on; +3% / 15% / 60 | 36 trades, +2.99% (2022–2023 only) |
| AF. Oil-volatility filter | 30 | Model Z; when USO's 20-day volatility is in its worst 20% of the past year, the month's buy moves to the next allowed day | 52 trades, +2.13% |
| AG. Downside-swing filter | 32 | Model Z; a buy is skipped when CNQ's 20-day downside semi-deviation is in its worst 20% | 54 trades, +2.10% |

## 2. Checks before the runs

- **Freeze:** all three reproduced their training results exactly. AE's final trees were fitted on all purged
  training rows (rows up to 2023-10-03, so every label ends within the data, by 2023-12-29).
- **Leak check:** identical on 2020–2023 whether or not the test years were in the data (maximum difference 0.0 over
  864 rows; missing values matched), for all 108 inputs, the oil-volatility and downside-swing percentiles, and the
  regime age.
- **After the runs:** verify reproduced all three exactly, and a second run is refused.

## 3. Results on 2024–2026

Columns show the years 2024 / 2025 / 2026 (2026 has 11 months).

| Run | Model | Trades | Profit / trade (95% range) | Win rate | Steady months | Months of +5% | Losing months (worst) | P(year passes all four) |
|---|---|---|---|---|---|---|---|---|
| 27 | Z (reference) | 54 | +1.38% (−0.05 to +2.72) | 90.7% | 7 / 8 / 9 | 7 / 8 / 9 | 1 / 2 / 0 (−31.6 / −30) | 0.35 |
| 32 | **AE** | 62 | +1.00% (−0.72 to +2.24) | 88.7% | 10 / 8 / 9 | 10 / 8 / 9 | 1 / 3 / 0 (−32.6 / −30) | 0.29 |
| 33 | **AF** | 50 | +0.53% (−1.35 to +2.09) | 86.0% | 7 / 8 / 6 | 7 / 8 / 6 | 1 / 2 / 1 (−31.6 / −30 / −30.2) | 0.17 |
| 34 | **AG** | 40 | +0.76% (−1.14 to +2.59) | 87.5% | 4 / 7 / 6 | 4 / 7 / 6 | 1 / 2 / 0 (−31.6 / −30) | 0.17 |

**By year (profit per trade)**

| Model | 2024 | 2025 | 2026 |
|---|---|---|---|
| AE | +1.34% | **−1.08%** | +3.12% |
| AF | +0.68% | +0.31% | +0.68% |
| AG | −0.73% | 0.00% | +3.15% |

**Scoreboard (40 models)**

- **Ranking:** M, Z, AB, **AE (4th)**, U, T.
- **AE:**
  - level 1 on steady months in every year; the fourth ranked model to manage it, after M, O and Y;
  - the most months of +5% of any ranked model by progress;
  - level 3 on win rate;
  - profit per trade 0.997%, just under level 1;
  - its 2026 meets goal 4.
- **AG** ranks 9th (its 2026 also meets goal 4); **AF** ranks 11th.

**Validation (refreshed):** 20,261 trials; PBO 0.79 across the 36 ranked models. The Gate F reference is still Z at
0.349.

## 4. What it means

- **The triple-barrier forecast picked more good months than Z in 2024, but also more bad trades in 2025.** It is a
  different set of signals, not a better one. On the training years it already matched model R on the same months
  (Stage 28).
- **The filters removed Z's good months, not its bad ones**, exactly as on the training years. All three models kept
  the −30% months of 2024 and 2025.
- **Nothing changes in the conclusions or the plan.** The forward test of the 12 frozen models stays as registered.
  The three new models were run after the forward start and are not added to it.
