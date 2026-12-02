# Stage 15: the methods on the Stage 14 research list (2026-12-02)

Owner's request: "Try below one by one", followed by the list of methods named in Stage 14 as listed but
not yet tried: pre-trained time-series forecasting models (TimesFM, Chronos, Moirai, Lag-Llama), TabPFN,
conformal prediction, quantile forecasts, meta-labelling, hidden Markov regime models, and others (Hawkes
jump models, wavelet analysis, transfer entropy, Kalman filters for a changing oil beta, model-predictive
control for exits).

**Result: no method passed the gate.** At the owner's request the two closest were afterwards run once on
2024-2026 anyway (runs 23 and 24, Section 6): both reached G1 and WR3, not S1 or goal 4. 1,640 method settings were scored on the training years, against 40
for the reference forecast. None reached level 1 on all four goals. Several reached level 1 on profit, win
rate and steady months. In every case the barrier was goal 4: losing months are too deep, because when both
buys of a monthly campaign hit the 15% stop in the same month, that month loses about 30%.
The pre-trained models could not be tried yet (Section 2).

## 1. How every method was tested

All work used the training years only. The copies of the 26 price files used in this session were cut at
2023-12-29 before any computation (the rows from 2024 onward were deleted from the copies), and every
script also runs with `S13_CUTOFF=2023-12-29`. The copies were deleted afterwards.

One shared test bench, `src/stage15_lib.py`, was written before any method was computed:

- **Out-of-fold scores:** each method gives a daily score per stock, walk-forward on 2021, 2022, 2023 (each
  year scored by a model fitted only on earlier rows), and optionally a filter of allowed days or its own exit levels.
- **Reference:** model R's 20-session forecast (Stage 14). It was rebuilt here, and its scores matched the
  Stage 14 numbers exactly (rank IC CNQ 0.114 -> 0.166, six stocks 0.056 -> 0.109).
- **Family F1, monthly campaign (8 settings):** the first allowed day of each month whose trailing rank is at
  least q (0.5 or 0.7); two buys at different times ("10:00 and 13:00 next session" or "close and 10:00
  next session"); target 3% or 4%; 15% stop; 60 sessions.
- **Family F2, many trades a month for goal 4 (32 settings):** buy at the close of every allowed day with rank
  >= q (0.5 or 0.7), at most K (3 or 5) open at once, target 2 or 3%, stop 2 or 3%, 10 or 20 sessions. A
  month takes no new trade once its already closed trades have lost more than 2%.
- **Gate:** (A) CNQ, each of 2021-2023: S and GM at least need + 1, at most two losing months, none worse
  than -3%; G >= 1.25% and WR >= 55% overall. (B) Above "enter every day, same exit" in every year. (C) Peers:
  14 of 18 stock-years at level 1 on S and GM, and G >= 1.0% across the six. (D) Entry shift still at level
  1 on S and GM, with G >= 1.0%. (E) Better G than the reference with the same setting. A method gets its one
  run on 2024-2026 only if a setting passes all five.

The reference itself: 40 settings, none passes gate A; four reach level 1 on G, WR and S. Best: q 0.5, 4%,
close + next 10:00: +1.71% per trade, 86.7% winners, S 8/9/7, GM 8/9/7, losing months 1/2/3, the worst
-30%, -30% and -11%.

## 2. Pre-trained forecasting models and TabPFN: waiting for the weights

The weights of TimesFM, Chronos(-Bolt), Moirai, Lag-Llama and TabPFN are hosted on Hugging Face, which
neither this session nor the Mac's sandbox can reach. Claude did not try to get them another way.
`src/stage15_download_pretrained.py` downloads them into `models/pretrained/` (ignored by git). The owner runs
it in the Mac's own Terminal:

    python3 -m pip install --user huggingface_hub
    python3 src/stage15_download_pretrained.py

Files over 350 MB are split so the session can copy them. Once the weights are there, the plan is: forecasts
from each model with no further training ("zero-shot"), and their outputs as extra features, scored on the
same bench.

## 3. Results, method by method (training years 2021-2023)

| Method | What was tried | Settings | Gate A | Level 1 on G, WR, S | Best result | Why it failed |
|---|---|---|---|---|---|---|
| Conformal prediction | Split and conformalised quantile regression; one-sided lower bound at 50/60/70/80% coverage; trade only when the bound is above zero (as a filter, or ranking by the bound) | 640 | 0 | 9 | +1.89% (filter, 70%), but S 8/4/8 | Promised coverage did not hold: a 70% bound held 22%, 66%, 57% of the time. Allowed days did have better returns (CNQ next 20 sessions +5.1% vs +3.1%) |
| Quantile forecasts | Quantile models of the next 20 sessions' highest rise (30%, 50%) and deepest fall (70%, 80%) set each trade's target and stop | 120 | 0 | 0 | +2.49% per trade, but S 4/3/6 | Forecasts mostly worse than the unconditional quantile (pinball skill below 0 in most years); wide levels (target ~8%, stop ~6-7%) give few steady months and 3-5 losing months a year; gate B fails |
| Meta-labelling | A second model estimates each signal's chance of reaching its target first; take it only if above the training hit rate + 0/5/10 points | 120 | 0 | 12 | **+2.18%, 89.7% winners, S 8/9/8, GM 8/9/8, losing months 1/2/1** | Losing months -30%, -30%, -11%. The second model ranked trades backwards in 2022 (AUC 0.34 against 0.67 and 0.64-0.66) |
| Hidden Markov regimes | 2 or 3 states on the stock's, oil's and sector's daily moves and volatility; forward filtering only; skip likely-falling days, trade only rising days, or regimes as features | 320 | 0 | 5 | +2.74% (3 states, rising only), but S 3/6/1 | The 2-state model flags the bad months (P(falling) 0.63 at their entries against 0.30), but filtering removes good months too and does not remove every -30% month |
| Hawkes jumps | Self-exciting model of down- and up-jumps beyond 2 daily standard deviations; skip days of high down-jump intensity; intensities as features | 120 | 0 | 9 | Same as the reference | Daily jumps barely cluster: self-excitation 0 for CNQ in every fold, at most 0.14 for the peers; the filter almost never fired |
| Wavelets | Causal Haar multi-scale trend and detail (2-64 sessions) of the stock, oil and the sector as features; or trade only in a rising 64-session trend | 80 | 0 | 4 | **+2.79%, 92.9% winners, S 8/10/8, GM 8/10/8, losing months 1/1/0** (2023 keeps goal 4) | 2021 and 2022 each have one -30% month; with buys moved to the next session S falls to 7/9/8; the forecast score fell (0.148 against 0.166), so the trades may be luck |
| Transfer entropy | Information flow from oil, the sector and the peers to the stock and back over 120 sessions; a lead-lag signal; as features | 40 | 0 | 4 | +1.75%, S 8/10/8 | Flows are small (oil to CNQ 0.067); the forecast score fell (0.151); losing months 1-2 a year of -11% to -30% |
| Kalman oil beta | CNQ's sensitivity to oil tracked day by day (about 1.04 in 2021 to 0.74 in 2023); how far CNQ lags oil over 20 sessions, as the score or as features | 80 | 0 | 4 | As score: +3.08%, 94.7% winners, S 3/6/9. As features: +2.11%, S 8/10/8, losing months 1/1/2 | The strongest signal of the stage: rank IC 0.40 with the next 20 sessions (0.33/0.39/0.47; delayed placebo -0.06), and the best forecast with it added (0.205). But it changes slowly, so few months qualify, and the -30% months remain |
| Model-predictive exits | Daily controller: close when the expected 5-session gain is below a risk charge (lambda 0 / 0.5 / 1); hard monthly floor at -2% | 120 | 0 | 0 | Worst month only -3.7% (best case) | The floor closes half of the campaign's trades on ordinary dips; profit falls to +0.3% per trade at best, 5+ losing months a year |

Total: 1,640 method settings plus 40 for the reference; 0 pass gate A, 0 reach level 1 on all four goals.

## 4. What Stage 15 shows

1. **Goal 4 fails on the size of losing months, not their number.** The best monthly settings (meta-labelling,
   wavelets, Kalman features) have only 0 to 2 losing months a year, within the two allowed. But such a month
   loses about 30%, because both $1,000 buys hit the 15% stop. To keep a month above -3%, a trade would need a
   stop near 1.5%, which costs most of the win rate (Stage 13, round 12). Methods that cap the month directly
   (the -2% floor in the controller) cut profit to almost nothing.
2. **A better forecast does not by itself give better campaigns.** The Kalman signal had by far the best rank
   correlation (0.40), yet its trades qualified in fewer months. Wavelets had a worse forecast score than the
   reference and the best trades. With three training years and monthly entries, campaign results are noisy;
   picking the best of 40 settings overstates them.
3. **New information keeps helping more than new model types.** The one input that clearly carried
   information was a new measurement (CNQ against oil with a moving beta), not a new learner.
4. **The calibration promises of conformal and quantile methods did not hold** across CNQ's very different
   years (the 2021 rally, 2022, 2023). Their guarantees assume the future looks like the calibration period.

## 5. Next steps

- Pre-trained models once the owner has downloaded the weights (Section 2).
- The Kalman lag-to-oil signal deserves its own campaign design (an entry rule that waits for the signal
  within the month instead of the first day of the month), built on the training years only.
- Forward test of the frozen models M, O and L on trades after 2026-11-20 is still the cleanest evidence.
- Goal 4 as written (8 months of +5% with no losing month below -3%) conflicts with 15% stops; if the
  owner wants a model that can reach it, the goal or the risk rule would have to change. That is the
  owner's decision.

## 6. The two closest, run once on 2024-2026 anyway (owner's request, 2026-12-02)

The owner asked for the top two of Stage 15 to be run once on the test years "like model O earlier",
recorded as runs made without passing the gate. The two are the methods closest to the goals on the
training years, both at the same setting (monthly campaign, first day the score's trailing rank is >= 0.5,
buys at the close and 10:00 the next session, +4% target, 15% stop, 60 sessions):

- **T, wavelet-feature campaign** (`T15_wavelet_campaign`): the Stage 14 forecast with the wavelet features.
- **U, meta-labelled campaign** (`U15_meta_label_campaign`): model R's forecast, a signal taken only if the
  meta-label model's chance of reaching the target is at least the training hit rate (0.823) + 0.10.

Procedure (`src/stage15_blind.py`): `freeze` on training data only (copies cut at 2023-12-29) rebuilt the
out-of-fold scores and checked they reproduce the training-year results exactly (T: 56 trades, +2.791%,
92.9%; U: 58 trades, +2.181%, 89.7%), then fitted the final models on all of 2020-2023 and wrote
`stage15_frozen_T15.pkl` (sha256 99ec167ffea692b2...) and `stage15_frozen_U15.pkl` (1a4f9ae0b2d33453...),
manifest `stage15_frozen_manifest.json`. `dry` rehearsed on Jan-Sep 2023. `blind` ran each once on
2024-01-02 to 2026-11-18 entries (data to 2026-11-20); a second `blind` call is refused; `verify`
reproduced both results identically. Logged in `stage13_BLIND_RUN_LOG.json` as looks 13 and 14 of that log,
project test runs 23 and 24, `gate_passed: false`.

| | T. Wavelet-feature campaign | U. Meta-labelled campaign |
|---|---|---|
| Trades (signals) | 58 (29) | 48 (24) |
| G, average gross % per trade | **+1.48%** (95% range -0.2 to +2.9) | **+1.56%** (-0.2 to +3.1) |
| WR | **82.8%** | **81.2%** |
| S months 2024 / 2025 / 2026 | 5 / 10 / 7 | 5 / 8 / 6 |
| GM months (5% or more) | 4 / 10 / 7 | 4 / 8 / 5 |
| Losing months | 3 / 1 / 3 | 2 / 0 / 3 |
| Worst month | -31.6% / -11.0% / -11.0% | -18.3% / +8.0% (none losing) / -25.4% |
| By year, G | -0.81% / +3.14% / +1.49% | +0.56% / +4.00% / +0.17% |
| Exits | 48 target, 6 stop, 4 time | 39 target, 5 stop, 4 time |
| Excess over "enter every day, same exit" | +1.49% | +1.62% |
| Forecast rank IC, 20 sessions | 0.238 | 0.264 |
| Levels | G1, WR3 | G1, WR3 |

Reading: both reached level 1 on profit and level 3 on win rate but not steady months (2024: 5 of 12, need
8), and not goal 4. Both are well below their training results; 2024, when CNQ slid with the oil sector,
was the weak year again. U's 2025 is the only year of any of the 30 models that meets goal 4 (8 months of
+5%, no losing month). On the scoreboard (re-scored with the fifth trade list
`data/raw/stage15_blind_trades_LOCAL_ONLY.csv`, local only): M, **U**, **T**, O, P. Price-free trade list:
`results/experiments/stage15_blind_trades.csv`.

## Code and results

`src/stage15_lib.py` (bench and gate), `src/stage15_conformal.py`, `src/stage15_quantile.py`,
`src/stage15_metalabel.py`, `src/stage15_hmm.py`, `src/stage15_others.py` (hawkes, wavelet, te, kalman, mpc),
`src/stage15_download_pretrained.py`, `src/stage15_blind.py`. Results: `results/experiments/stage15_reference.json`,
`stage15_conformal.json`, `stage15_quantile.json`, `stage15_metalabel.json`, `stage15_hmm.json`,
`stage15_hawkes.json`, `stage15_wavelet.json`, `stage15_transfer_entropy.json`, `stage15_kalman_oil_beta.json`,
`stage15_mpc.json` (statistics only, no prices). Run: `S13_CUTOFF=2023-12-29 python3 src/stage15_<method>.py`
(and `src/stage15_others.py <name>`), after `src/stage14_information_test.py` has written the out-of-fold
forecasts.
