# Runs 44–45: the two best mathematical designs once on 2024–2026 (2026-12-04)

**Owner's request (2026-12-04):** "now run test M3 and M6 on unseen years, then publish the results".

Neither design passed its training gate (docs/74), so each run is logged with `gate_passed = false`. They are the 44th and
45th uses of the test years.

| Run | Model | Setting | Training result (Stage 78) | Why it was run |
|---|---|---|---|---|
| 44 | **DC** SIGNATURE TYPICALITY (M3) | depth-2 signature, both checkpoints, 4% false-alarm budget | P4 0.680, floor held every year (July 2021 −4.4%) | best training chance of a passing year |
| 45 | **DF** CO-EXCEEDANCE HAWKES (M6) | co-exceedance of at least 3 of 8 energy names at z ≤ −1.5, hazard-decay delay of stake 2 | P4 0.630, July 2021 −20% | second best |

**Code:**
- `src/stage79_math_blind.py`: modes freeze, blind and verify.
- Manifest: `stage79_frozen_manifest.json`. Artefact: `stage79_frozen_MATH.pkl` (training-trade fingerprints, no prices).
- Trades without prices: `stage79_blind_trades.csv`.
- The priced list stays on the owner's Mac only: `data/raw/stage79_blind_trades_LOCAL_ONLY.csv`. It was written there
  directly, because the whole run happened on the Mac.

## Fair-test checks

- **Signals:** they come from the frozen artefacts used for runs 37–43:
  - model Z's forecast models (`stage20_frozen_Z20.pkl`);
  - the six stocks' 2020–2023 out-of-fold forecasts (`stage74_frozen_RL.pkl`).

  Every 2021–2023 signal of the six stocks matched the cut-data run.
- **Refits on schedule:** both designs refit every half year (2024-01 to 2026-07) from data and outcomes known before
  each refit, as in training:
  - DC: the signature library of earlier winning entries and its good-dip threshold;
  - DF: the Hawkes fit and its threshold.
- **Training trades unchanged:** every training trade closed before the data cut was identical on the full data, for
  both designs.
  - The re-frozen training results also include two late-2023 trades that Stage 78 left out (its 60-session rule). On
    the cut data these trades end at the data end, so the fingerprint covers closed trades only.
  - Re-frozen training results: DC 56 trades, +2.33%, P4 0.66; DF 55 trades, +2.39%, P4 0.64.
- **Repeat run:** verify reproduced both results exactly. A second blind run is refused by the code.
- **One change, recorded openly and approved by the owner:**
  - **What happened:** the first blind attempt stopped at the training-trade fingerprint check, before anything was
    scored or logged.
  - **Cause:** the run script cached each signal's outcome by Python object id and skipped ids already in the cache.
    The ids of the freed Stage 78 events were reused by the new events, so some good-dip labels belonged to other
    signals.
  - **Fix:** the cache is now always recomputed. The designs themselves are unchanged. Both were re-frozen on the cut
    data, and the check then passed.

## Result on 2024–2026 ($1,000 per trade)

| Run | Model | Trades | Profit / trade (95% range) | Win rate | Steady months 2024 / 25 / 26 | Months of +5% | Losing months | Worst months | P(a year passes all four) | Scoreboard rank (of 51) |
|---|---|---|---|---|---|---|---|---|---|---|
| 44 | DC Signature typicality | 54 | +1.09% (−0.18 to +2.22) | 83.3% | 5 / 8 / 9 | 5 / 8 / 9 | 3 / 2 / 0 | −21.0 / −20.4 / +6.0 | 0.31 | 13 |
| 45 | DF Co-exceedance Hawkes | 54 | +1.37% (+0.13 to +2.41) | 87.0% | 6 / 8 / 9 | 6 / 8 / 9 | 2 / 2 / 0 | −21.0 / −20.4 / +6.0 | 0.31 | 8 |

For comparison:

| Model (run) | Profit / trade | Win rate | P(a year passes all four) |
|---|---|---|---|
| BM (run 37) | +1.72% | 91.7% | 0.40 |
| Z with 10% stops (= runs 40, 41, 43) | +1.37% | 87.0% | 0.31 |

- **DF never acted on the test years.**
  - Its slide-hazard ratio stayed below the threshold at every signal: 1.5 against 3.3 in July 2024, 1.4 against 3.2 in
    January 2025. The highest was 2.97 against 3.27, in December 2024.
  - So stake 2 was never delayed, and its trades equal model Z with 10% stops: +1.37% a trade, 87.0% winners, 2026
    meets goal 4.
  - May 2024 (−20%), July 2024 (−21%) and January 2025 (−20%) broke the floor.
- **DC acted once, and wrongly.**
  - It did not flag the three slides. Scores against thresholds: 1.08 against 2.65 in May 2024, 0.57 against 2.79 in
    July 2024, 0.89 against 2.85 in January 2025.
  - It did flag the August 2024 signal, at the 2024-08-05 close: the global sell-off day, score 4.43 against 2.79. CNQ
    then recovered, so August 2024 became −8.8% instead of Z10's +6.1%.
  - Result: 2024 lost 1.21% a trade with 3 losing months. 2025 and 2026 equal Z10, and 2026 meets goal 4.
- **The training result did not carry over.** On 2020–2023, DC's one useful exit (July 2021) made it the first design to
  hold the floor with P4 above Z10. On 2024–2026, the slides' joint paths looked typical of earlier winners, and the
  one atypical path (a market-wide shock) recovered.
- No model reaches level 1 on monthly profit in every year. 2026 meets goal 4 for both, as for BM, BW, Z, AB, AE, AG
  and the Stage 75 detectors.

## What it shows

- **The path-shape information found on the training years was one event, as docs/74 warned.** The three later slides
  were invisible to the signature score. It flagged a market-wide crash instead, one that recovered within days.
- **Sector co-exceedance clustering did not separate the 2024–2025 slides either.** This is the fourth family whose
  detectors never fired on the test years (after CG, CB and CB Deep SAD).
- **BM (run 37) remains the best model on the test years.**
- **The test years have now been used 45 times.** None of these runs is independent confirmation. The forward test
  (Stage 35) remains the only clean evidence.
