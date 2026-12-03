# Stage 78: seven mathematical designs on the training years (2026-12-03)

**Owner's request (2026-12-03):** "Develop Seven Novel Models and Methods Based on Mathematics": two models from one
mathematical perspective, two from a different perspective, three hybrids. Each aims at all four goals and is reported
under 13 headings, with a literature review of at least 100 papers and use of the Mac's CPU and GPU.

**Review and designs:** `docs/73_Mathematical_Methods_Review_and_Seven_Designs.md`. It contains the review of 216
verified papers, the seven designs with derivations, the novelty searches and the comparison table.
**Code:**
- `src/stage78_math_lib.py` (shared mathematical layer) and `src/stage78_math_designs.py` (the seven designs).
- `tools/stage78/verify_stage78.py`: accuracy and repeat-run checks.

**Results (no prices):**
- `results/experiments/stage78_math_designs.json`: all 56 settings, gates, diagnostics, timings.
- `results/experiments/stage78_verify.json` and `results/experiments/stage78_hardware.json`.

**Bottom line:**
- **None of the 56 settings passes the gates.** Nothing is frozen and 2024–2026 is not used (test-year uses stay at 43).
- **The best result of the whole loop is M3 SIGNATURE TYPICALITY.** It is the first learned design that both holds the
  −10% floor in every training year and beats model Z with 10% stops (Z10) on the chance of a passing year: 0.680
  against 0.645. Its deflated Sharpe ratio is 0.96, with every project trial counted.
- **It still fails gates A, B, C, D and F:**
  - 2022 has only 6 months of +5% after three false alarms;
  - it works on few of the peer stocks;
  - it is weaker with the other buy pattern;
  - its result depends on the setting (PBO 0.11).

## 1. Hardware and software (measured on the owner's Mac, 2026-12-03)

| Item | Value |
|---|---|
| Machine | Apple M3 Pro (Mac15,6), macOS 15.7.9 |
| CPU | 11 cores (5 performance + 6 efficiency) |
| GPU | 14-core Apple GPU, Metal 3 |
| Memory | 18 GB unified |
| Software | Python 3.14.7, PyTorch 2.15.0 (MPS), NumPy 2.5.5 (Accelerate BLAS), pandas 3.1.2, scikit-learn 1.9.1, SciPy, LightGBM 4.7.0 |
| GPU precision | float16, bfloat16 and float32 supported; **float64 not supported on MPS** |
| GPU operations checked | Cholesky, solve, sort, quantile, searchsorted, FFT, cdist and matrix exponential work. eigh and SVD work but warn at 512×512 ("matrix too large to stage in threadgroup memory"), so eigen-decompositions stay on the CPU |

**LightGBM setup:** it needs `libomp`. The copy inside PyTorch is used, through `DYLD_FALLBACK_LIBRARY_PATH` for the
job's child processes; nothing was installed system-wide.

**How the work was split:**

| Work | Where | Precision |
|---|---|---|
| Hidden-Markov calibration (Baum–Welch), Hawkes maximum likelihood (L-BFGS), 26×26 eigen-decompositions (RMT cleaning), O-information, Forman curvature, gradient boosting, isotonic calibration, Clopper–Pearson bounds | CPU | float64 |
| Regime-switching path simulation, Hamilton filter on simulated paths, Brownian-bridge barrier exits, least-squares Monte-Carlo regressions (the solve itself on the CPU), path signatures | GPU (MPS) | float32 |

**Timings and memory:**

| Run | Time | Notes |
|---|---|---|
| Full run, all 56 settings | **339 s** | 4 processes in parallel |
| DB (dynamic program, GPU) | 160 s | |
| DC (signatures) | 156 s | |
| DD (geometry) | 169 s | |
| DE (fair win rate) | 130 s | |
| DF (Hawkes) | 105 s | |
| DA | 24 s | |
| DG | 8 s | |

- Peak resident memory per process was 540–665 MB; peak MPS driver memory was 3.1 GB (DB, 60,000 paths × 780 steps).
- Stage 14 forecasts rebuilt on cut data: 8 s. They reproduced the published 0.114 → 0.166 exactly.
- Simulating 60,000 paths × 780 thirty-minute steps took 0.95 s on the GPU against 2.87 s on the CPU. A simpler
  vectorised path benchmark ran 18× faster on the GPU.

**Accuracy of the GPU (float32) against the CPU (float64), with identical random numbers** (`stage78_verify.json`):
- Barrier exits for 20,000 paths over 60 sessions: every path exits at the same step with the same return. The mean
  return is 0.89335% on both devices, and P(gain) is 0.83795 on both.
- Depth-3 path signatures: largest relative error 2.2 × 10⁻⁷.
- Repeat run: DC re-run from scratch reproduced all eight settings exactly. The re-run used the library after one change
  made for this check: an optional `uniforms` argument to `barrier_exit`. The default path is unchanged.

## 2. What was built (all walk-forward on data cut at 2023-12-29)

**Shared setting:**
- **Signals:** model Z's, from the frozen Stage 14 forecast.
- **Trades:** $1,000 stakes, +3% target, 10% stops unless the design changes them, 60-session limit.
- **Refits:**
  - Detection designs (DB, DC, DD, DF) refit every half year: 2021-01, 2021-07, …, 2023-07.
  - Decision designs (DA, DE, DG) refit every January.
  - Each refit uses only data and outcomes known before it.
- **Detection thresholds:** set by a 4% (or 10%) false-alarm budget over "good dips", meaning earlier signals whose Z10
  month made +5%.
- **Scoring:**
  - Gates A–F on the Stage 30 bench.
  - Trial ledger: 568 + 20 smoke settings + 56. All 20,857 project trials are counted in the deflated Sharpe ratio.
  - The P4 reference for gate E is model Z with 15% stops (0.562). The Z10 reference on the same months is 0.645.

| Code | Model | What it does in the code |
|---|---|---|
| DA | M1 KELLY-LEDGER | For a stake configuration c (one stake 10% or 8%; two stakes 10/10, 5/5, 6/4, 8/8, 4/4 or 5/3), it admits c only if two conditions hold. (i) Floor gap: the stops of all open stakes sum to no more than the budget left above −10%. (ii) The conditional Busseti–Ryu–Boyd / Ville condition E[(1+R_c/W)^(−λ)] ≤ 1, with λ = log β / log 0.9. The expectation is taken over pre-refit signal-like pseudo-entries (forecast rank ≥ 0.5, regime age ≥ 20), either all of them or the 400 nearest in feature space. Of the admissible configurations it takes the one with the best mean; if none is admissible it does not trade |
| DB | M2 BUDGETED TWO-ENTRY | A two-regime Gaussian HMM of a 30-minute sector factor (energy block, or energy block plus oil), with a separate variance for the overnight slot. Each stock is modelled as a factor loading plus bootstrapped residuals. It simulates 60,000 paths per stock and refit on the GPU, with Brownian-bridge barriers. Longstaff–Schwartz regressions with 14 basis terms in (x1, x2, P(slide), open flags) give three decisions: add stake 2 at the next 10:00, and exit or hold at the session-1 and session-2 closes. Utility = total − κ·(−10 − total)⁺ |
| DC | M3 SIGNATURE TYPICALITY | A path from the signal close to the checkpoint on the 30-minute grid, with 8 channels each scaled by its own pre-entry volatility: the stock, Canadian peers, US majors, oil, sector funds, SPY, the Canadian dollar and HYG. A time channel is added. It takes the truncated signature of this path (depth 2: 90 terms; depth 3: 819 terms), with each level scaled to unit variance on the library. The nonconformity score is the mean distance to the 5 nearest earlier winning entries, leaving the entry itself out. The design sells all open stakes at the first checkpoint whose score is above the good-dip threshold |
| DD | M4 ENERGY-BLOCK GEOMETRY | An exponentially weighted correlation of the 26 series (half-life 13 or 26 slots), cleaned with Marchenko–Pastur eigenvalue clipping, compared with the cleaned correlation of the 20 sessions before entry. It measures the change in the weighted Forman–Ricci curvature contrast (energy-internal edges minus energy–macro edges, |C| ≥ 0.3) and in the Gaussian O-information of the 8-name energy block. Signs were fixed in advance: a slide should show both rising. Exit lever as DC |
| DE | M5 FAIR-WIN-RATE | P_ML: gradient boosting on 32 hand features plus the forecast rank, calibrated by isotonic regression on the latest 20% of the pool. P_fair: GPU Monte Carlo (20,000 paths) of stake 1's chance of a gain under the regime model started from the filtered P(slide). "nodrift" removes the normal regime's drift; "fitted" keeps it. Certificate c = P_ML − P_fair decides 2 / 1 / 0 stakes |
| DF | M6 CO-EXCEEDANCE HAWKES | Sector co-exceedance events: at least k of the 8 energy names with a 30-minute z ≤ −q. A marked discrete-time Hawkes process with an oil driver (USO or BNO z ≤ −2) and a time-varying baseline (trailing 60-session event rate). Bernoulli likelihood, fitted by L-BFGS. The slide-hazard ratio vetoes stake 2 or triggers an exit, or (delay rule) stake 2 waits until the intensity has decayed to 1.5× the baseline |
| DG | M7 ROBUST SATISFICING | Scenarios: the 300 nearest pre-refit signal-like pseudo-entries, each with the outcomes of A0–A4. Goal utility u = 1{y ≥ 5} + ½·1{0 < y < 5} − η·(−10 − y)⁺/10. Fortified mean = mean − 1 standard error. Fragility k = (τ − L)/(m − L). A Clopper–Pearson bound on P(y < −10) ≤ 0.25 at 95%, with a Holm step-down over the five actions. It picks the least fragile certified action, or falls back to "skip" or "one stake" |

**Simplifications against docs/73, kept small and recorded here:**
- Paths use 30-minute closes with a Brownian-bridge correction, not 5-minute bars.
- The LSM decides at three points: the next 10:00, the session-1 close and the session-2 close.
- The Hawkes process uses a Bernoulli likelihood on slots instead of continuous time.
- M3 uses a k-nearest-neighbour distance in standardised signature space, the variance-norm idea, instead of a
  signature-kernel MMD.

**Changes after the smoke run** (two settings per design, training years, counted as 20 trials):
1. **DA:** β = 1/4 was replaced by β = 1/2, because at β ≤ 1/3 no stake was admitted in 2022–2023.
2. **DA and DG:** the scenario pool changed from all pseudo-entries to signal-like pseudo-entries (forecast rank ≥ 0.5,
   regime age ≥ 20).
3. **DG:** the goal utility changed from min(y, 5)/5 − … to the one above. Under the old one a −20% month counted −4,
   so no action could reach any target.

## 3. Results on the training years (CNQ, close + next 10:00, $1,000 per trade)

Need per year (months available × 8/12): 7 / 8 / 7. Gate A needs need + 1 in every year.

| Model | Best setting | Trades | Profit / trade | Win rate | S 2021/22/23 | GM 2021/22/23 | Losing months | Worst months | July 2021 | P4 | Gates |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Z10 reference | — | 54 | +2.38% | — | — | — | — | — | −20.0 | 0.645 | — |
| M1 DA | β ½, k-nearest, wide | 2 | +3.21% | 100% | 0 / 1 / 1 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 3.0 / 3.4 | 0 | 0.000 | – |
| M2 DB | energy + oil, κ 1, stake 2 always | 54 | +2.04% | 88.9% | 7 / 9 / 8 | 7 / 9 / 7 | 2 / 0 / 1 | −20.0 / +6.0 / −7.9 | −20.0 | 0.597 | E |
| **M3 DC** | **depth 2, both checkpoints, budget 4%** | **54** | **+2.58%** | **90.7%** | **8 / 8 / 9** | **7 / 6 / 9** | **1 / 1 / 0** | **−4.4 / −3.3 / +6.0** | **−4.4** | **0.680** | **E** |
| M4 DD | curvature, h 26, budget 4% | 54 | +2.21% | 90.7% | 7 / 8 / 9 | 7 / 8 / 9 | 2 / 1 / 0 | −20.0 / −3.3 / +6.0 | −20.0 | 0.625 | E |
| M5 DE | nodrift, m 0, low = one | 38 | +2.77% | 97.4% | 8 / 9 / 9 | 0 / 9 / 2 | 1 / 0 / 0 | −10.0 / +6.0 / +3.0 | −10.0 | 0.067 | – |
| M6 DF | q 1.5, k 3, delay | 53 | +2.37% | 94.3% | 7 / 9 / 9 | 7 / 8 / 9 | 2 / 0 / 0 | −20.0 / +3.0 / +6.0 | −20.0 | 0.630 | B, E |
| M7 DG | τ 0.4, η 1, fallback one | 36 | +2.53% | 97.2% | 8 / 9 / 9 | 0 / 4 / 5 | 1 / 0 / 0 | −10.0 / +3.0 / +3.0 | −10.0 | 0.001 | – |

| Model | Settings | Holding the floor in all years | Gate E | PBO | Best DSR |
|---|---|---|---|---|---|
| M1 DA | 8 | 8 (trivially: almost no trades) | 0 | 0.43 | – |
| M2 DB | 8 | 4 | 1 | 0.03 | 0.63 |
| M3 DC | 8 | 6 | 2 | 0.11 | **0.96** |
| M4 DD | 8 | 0 | 4 | 0.01 | 0.44 |
| M5 DE | 8 | 8 | 0 | 0.00 | 0.75 |
| M6 DF | 8 | 0 | 6 | 0.36 | 0.54 |
| M7 DG | 8 | 8 | 0 | 0.00 | 0.71 |

- **G and WR** (best setting of each design that trades): level 3 on win rate in all six; profit per trade at level 2
  (2% or more) in all six. Level 3 (above 3%) is impossible with a 3% target (docs/73, fact 1).
- **S:** level 1 (8 of 12) in every training year only for M3 DC, M5 DE and M7 DG.
- **GM:** no design reaches level 1 in every year. M3 misses in 2022 (6 against a need of 8).
- **After-cost check:** 1 cent a share round trip is about 0.03 percentage points per trade at CNQ's price, so it
  changes no level. Stops are filled at the worse of the stop and the next bar's open; checkpoint exits are at the
  30-minute close.

## 4. What each model shows

1. **M1 KELLY-LEDGER refuses almost every stake (2 trades in 34 months).**
   - On signal-like days in 2022–2023, a single 10% stop has an empirical BRB value of 1.01 at β = 1/2 (needs ≤ 1).
     Two stakes with 5/5 or 6/4 stops reach 1.12.
   - The floor-gap check correctly rules out Z's unprotected pair in every month.
   - As docs/73 predicted, the condition is a sufficient bound, and it is loose for one large bet. The true chance of a
     single stake touching the floor (about 0.10–0.15) is far below β, yet the bound refuses it.
   - The design holds the floor by not trading.
2. **M2 BUDGETED TWO-ENTRY: the optimal policy under a calibrated regime model either keeps July 2021 or gives up the
   +5% months.**
   - With κ = 4 (strong floor penalty) and the DP choosing stake 2, it withholds stake 2 in 22 of 27 months, including
     July 2021. P(slide) at that signal close was 0.87. The month is −10% but GM is 1 / 1 / 0.
   - With κ = 1 it adds stake 2 in July 2021 and loses 20%.
   - The HMM's "slide" state is really a high-volatility state: it holds about 38% of the time, with an expected spell
     of 5–7 thirty-minute slots. It flags too many ordinary days to be used without losing +5% months.
   - Exiting at checkpoints when stake 2 is always bought cuts the win rate to about 50% at κ = 4.
3. **M3 SIGNATURE TYPICALITY is the strongest result of the loop on the training years.**
   - In its best setting it sold at a checkpoint 5 times in 34 months:
     - after the 2021-06-29 signal, on 2021-07-01 at the close;
     - after the 2021-07-02 signal, on 2021-07-07 at the close;
     - after the January, March and May 2022 signals.
   - It turned July 2021 into −4.4% instead of −20%, but cost three +5% months in 2022. Against Z10 it was better in 1
     month and worse in 3.
   - Robustness is weak:
     - depth 3 with the 4% budget misses July 2021 (−20%);
     - the 10% budget catches July but makes more false alarms (P4 0.25–0.59);
     - only 4 of 18 peer stock-years reach level 1;
     - the other buy pattern gives +2.16% and level 1 in only 1 year;
     - PBO across the eight settings is 0.11.
   - It shows that the joint shape of the multi-asset path over sessions 1–2 carries some information that 2-day
     z-scores did not (the dip audit). It is one event, though, and not yet a rule.
4. **M4 ENERGY-BLOCK GEOMETRY: curvature helps a little, O-information does not.**
   - The curvature contrast (h = 26) gives P4 0.625. It exited once (January 2022) and never in July 2021: its score
     was 0.68 against a threshold of 1.48.
   - O-information alone scores below Z10 (P4 0.35–0.48). The "redundancy surge" hypothesis was not supported at this
     window length.
   - PBO 0.01: the settings rank consistently, and none holds the floor.
5. **M5 FAIR-WIN-RATE: the calibrated ML win probability barely exceeds the no-skill first-passage probability.**
   - Means over the 27 CNQ signals: P_ML 0.767 against P_fair 0.754 (nodrift). With fitted drift, P_fair is 0.842,
     above P_ML.
   - So the certificate mostly chooses one stake, or none. The floor holds, but GM collapses (0 / 9 / 2 at best).
   - The 2021 refit's HMM had only 108 sessions and fitted a degenerate transition matrix (stationary slide share 0.95).
     2021 decisions therefore rest on a poor model.
   - This is the clearest measurement yet that the forecast's edge per signal is thin compared with what the barrier
     geometry alone implies.
6. **M6 CO-EXCEEDANCE HAWKES: sector co-exceedances do self-excite, but the hazard did not flag July 2021.**
   - Branching ratio 0.39–0.57 (CNQ's own jumps showed none), with oil-driver weights 0.01–0.25.
   - At the 2021-07-02 signal the hazard ratio was 1.6 against a threshold of 3.1, so stake 2 was bought. July stayed
     at −20%.
   - The delay rule improved the win rate (94.3%) and passes gate B, but P4 0.630 is still below Z10.
7. **M7 ROBUST SATISFICING: with a goal utility that penalises the size of a breach, the least fragile certified
   action is almost always one stake or the 2.6% target.**
   - In the best setting: one stake 18 times, 2.6% target 9 times, Z10 never. A0 is certified and feasible but slightly
     more fragile than A4.
   - The floor holds, but there are no +5% months in 2021 and only 4–5 in 2022–2023.
   - With η = 3 and "skip", nothing is ever certified-and-feasible.

## 5. Uncertainty and the effect of selection

- **Uncertainty measures:**
  - P4 is a block-bootstrap probability over the training months.
  - DSR deflates for all 20,857 project trials.
  - PBO is measured across each design's eight settings.
- **M3 in particular:**
  - Its P4 of 0.680 and DSR of 0.96 come after 644 loop trials. Its family PBO is 0.11, above the 0.05 limit.
  - Most of its edge over Z10 comes from one month (July 2021: −4.4 against −20). By 2022 it is 0.83 points per trade
    worse than Z.
  - **By year:** gate A fails in 2022 (GM 6 against a need of 8). Its profit per trade against Z15 is +2.28 / −0.83 /
    +0.01.
- **A test-year run would not be an independent confirmation.** The test years have been used 43 times, and M3 was
  designed after the July 2021, May/July 2024 and January 2025 slides were known.

## 6. Decisions and next steps

- **No setting passed gates A–F, so no run on 2024–2026.** If the owner asks, M3's best setting can get one logged run
  (gate_passed false), frozen first. It would be the 44th use of the test years.
- **Training-years work suggested by these results**, each pre-registered and counted:
  1. Robustness of M3:
     - calibrate the false-alarm budget on the peers' good dips, so there are more than 30 calibration points;
     - a signature-kernel MMD version;
     - a pooled six-stock library.
  2. Combine M3's exit with the M1 floor-gap check, so that stake 2 is placed only after the signature score at the
     10:00 decision is typical.
  3. Use M6's co-exceedance intensity as a further channel for M3, rather than as a rule on its own.
- **Lessons** are filed in docs/06 (dated entry) and docs/08 (section 64). Queue items are in docs/46 (items 35–41).
