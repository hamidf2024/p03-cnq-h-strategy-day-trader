# Runs 40–43: four deep-learning settings once on 2024–2026 (2026-12-03)

**Owner's requests (2026-12-03):**

- "then do test on unseen year for top 2 of them and publish the results";
- "also do the same thing on CC (real events, full objective) and CB (Deep SAD, group, session-1 close)".

None of the four passed its training gate, so each run is logged with `gate_passed = false`. They are the 40th to 43rd
uses of the test years.

| Run | Model | Setting | Why it was run |
|---|---|---|---|
| 40 | **CG** SLIDE-PRIOR PFN | uniform ρ prior, slide share ×2, context with pseudo-entries | Best training chance of a passing year (0.645) |
| 41 | **CB** CONTAGION-MAE | Mahalanobis head, group masks, session-1 and session-2 closes | Second-best family (0.628) |
| 42 | **CC** SOFT-SCORECARD | real events, full four-goal objective | Owner's choice: held the floor in every training year |
| 43 | **CB** CONTAGION-MAE | Deep SAD head, group masks, session-1 close | Owner's choice: held the floor in every training year |

Code:

- `src/stage76_dl_blind.py` (runs 40–41) and `src/stage77_dl_blind2.py` (runs 42–43), each with modes freeze, blind and
  verify.
- Manifests: `stage76_frozen_manifest.json` and `stage77_frozen_manifest.json`.
- Trades, without prices: `stage76_blind_trades.csv` and `stage77_blind_trades.csv`. The priced lists stay on the
  owner's Mac only.

## Fair-test checks

- **Signals:** they come from the frozen artefacts already used for runs 37–39 (model Z's forecast models and the six
  stocks' 2020–2023 out-of-fold forecasts). Every 2021–2023 signal of the six stocks matched the cut-data run exactly.
- **Refits on schedule:** each design refits as in training, from data and outcomes known before the refit date.
  - CB and CG refit every half year (2024-01 to 2026-07).
  - CC refits every January.
- **Training trades unchanged:** on the full data, every training-year trade of all four settings was identical to its
  frozen fingerprint.
- **Changes recorded openly.** Two changes were made before scoring; the run log records both.
  1. **CB's group masks** used numpy's unseeded generator in Stage 75, so its training run was not exactly repeatable.
     Each refit is now seeded. The re-frozen training results also include one late-2023 signal that Stage 75 left
     out because its 60-session hold did not fit before the data cut. They are:

     | Setting | Re-frozen training result | Stage 75 result |
     |---|---|---|
     | CG | 56 trades, +2.40%, P4 0.65 | 54 trades, +2.38%, P4 0.65 |
     | CB Mahalanobis | +2.00%, P4 0.60 | +2.26%, P4 0.63 |
     | CB Deep SAD | +2.19%, P4 0.59, **July 2021 −20%** | +2.16%, P4 0.53, July 2021 −2.1% |
     | CC | +2.75%, P4 0.49, worst month −10.0% | +2.71%, P4 0.42 |

     **CB Deep SAD's floor-holding result in Stage 75 depended on the random draw.** With a fixed seed it no longer
     caught July 2021.
  2. **CG's context builder** assumed at most 256 earlier real signals. That first happens in 2024, so the first blind
     attempt crashed before scoring anything; nothing was logged. With the owner's approval, the fix keeps the 256 most
     recent signals, which matches the PFN's training contexts of 40–256 items. It cannot change a 2020–2023 decision,
     and the training trades were re-checked.

## Result on 2024–2026 ($1,000 per trade)

| Run | Model | Trades | Profit / trade (95% range) | Win rate | Steady months 2024 / 25 / 26 | Months of +5% | Losing months | Worst months | P(a year passes all four) | Scoreboard rank (of 49) |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 | CG | 54 | +1.37% (+0.13 to +2.41) | 87.0% | 6 / 8 / 9 | 6 / 8 / 9 | 2 / 2 / 0 | −21.0 / −20.4 / +6.0 | 0.31 | 5 |
| 41 | CB Mahalanobis | 54 | +1.37% | 87.0% | 6 / 8 / 9 | 6 / 8 / 9 | 2 / 2 / 0 | −21.0 / −20.4 / +6.0 | 0.31 | 6 |
| 42 | **CC** | 70 | +1.38% (+0.23 to +2.33) | 87.1% | 5 / 8 / 8 | 5 / 8 / 8 | 3 / 2 / 1 | **−30.0** / −17.4 / −0.5 | 0.34 | 9 |
| 43 | CB Deep SAD | 54 | +1.37% | 87.0% | 6 / 8 / 9 | 6 / 8 / 9 | 2 / 2 / 0 | −21.0 / −20.4 / +6.0 | 0.31 | 7 |

For comparison:

| Model (run) | Profit / trade | Win rate | P(a year passes all four) |
|---|---|---|---|
| BM (run 37) | +1.72% | 91.7% | 0.40 |
| Z (run 27) | +1.38% | 90.7% | 0.35 |

- **The three detection settings (runs 40, 41, 43) made no exit at all on 2024–2026.** Their trades are model Z's two
  buys with 10% stops. This is the first test-year record of "Z with 10% stops":
  - **2026 meets goal 4** (9 months of +5% out of 11, no losing month, 18 trades, all winners);
  - 2024 lost money (−0.28% a trade);
  - May 2024 (−20%), July 2024 (−21%) and January 2025 (−20%) broke the floor.

  None of the three detectors fired in those months. Their thresholds came from good dips, as designed, and the 2024
  and January 2025 slides scored below them.
- **CC (run 42)** chose the dip ladder in 24 of 27 months, a target of 2.6% in 2 and model Z's buys in 1. The ladder
  added trades (70) and turned July 2024 into −8% instead of −21%, but deepened May 2024 to −30%. January 2025 was
  −17%. It ranks 9th.
- No model reaches level 1 on monthly profit in every year. 2026 meets goal 4 for all four, joining BM, BW, Z, AB, AE
  and AG.

## What it shows

- **The deep-learning designs added nothing on the unseen years beyond 10% stops.** Their best training results either
  never acted (CG) or did not survive a fixed random seed (CB Deep SAD).
- **The slides of May 2024, July 2024 and January 2025 were invisible to every detector**, as July 2021 was in training. This is
  the same information wall the dip audit and the PFN's separability estimate found.
- BM (run 37) remains the best model on the test years.
- The test years have now been used 43 times. None of these runs is independent confirmation.
