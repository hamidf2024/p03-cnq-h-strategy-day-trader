# Stage 21: model AA, a "guarded pyramid" built from each model's strengths (2026-12-02)

Owner's request: "now can you design and develop new model/method based on advantages of each model to reach our
4 goals".

**Result: the design fixed the failure that broke every earlier model, but it still did not reach the four goals.
None of 120 settings passed the gate. At the owner's request the closest setting was then run once on 2024-2026
(run 28, section 4).**

- **What worked.** In 50 of the 72 AA settings, no training-year month lost more than 10%; Stages 13-20 had
  months of about -30%.
- **What still failed.** Once a stop is small enough to protect the month, it is hit more often. The months of +5%
  fell to at most 6 in the weakest year, and losing months rose to two to four a year.

Training years only (data copies cut at 2023-12-29, deleted afterwards).
Code: `src/stage21_pyramid.py` (`select`, `select2`).
Results: `results/experiments/stage21_pyramid_selection.json` and `stage21_pyramid2_selection.json`.

## 1. What AA takes from each model

| From | Its strength | In AA |
|---|---|---|
| M | best profit per trade (+1.85%) | one campaign a month, first buy at the close of the signal day, sold at a target |
| Z | best win rate (90.7%); its 2026 met goal 4 | trade only when CNQ's price regime is at least 20 sessions old (setting on / off) |
| R (E), Y, T | three different forecasts | entry score = average trailing rank of model R's 20-session forecast, the LSTM's 5-session forecast and model T's wavelet forecast (out of fold) |
| O | most months of +5% (two buys a month) | a second $1,000 buy in the same month |
| V | shallow losing months | losses capped by design instead of a hedge (the hedge removed the profit) |

**The new part, aimed at the -30% months.**

- The stop is at most 9.5%, so one stopped trade keeps the month inside the -10% floor.
- The second buy is made only once the first is already up a% (bought at that price, in the same month). At that
  moment the first buy's stop moves to its entry price.
- So a month loses at most about one stop, while a month in which both trades reach the target makes 2 x T%.
- After a stopped first buy, nothing more is bought that month.
- **AA2** (decided after AA's result, before computing it): up to three campaigns a month. A new campaign starts
  only once all the month's trades have closed with a positive total.

**Settings.**

- AA: q 0.5 / 0.6; regime filter on / off; target 3 / 4 / 5%; stop 5 / 7 / 9.5%; trigger 1.5 / 2.5%; 60 sessions
  (72 settings).
- AA2: the same with targets 2.5 / 3% (48 settings).

The gate is that of Stages 15-20, with goal 4 at its -10% floor. Check E: beat model M's design (+1.71% per trade on
these years).

## 2. Results (2021-2023)

| | AA (72 settings) | AA2 (48 settings) |
|---|---|---|
| Pass the gate | 0 | 0 |
| Every training-year month within -10% | **50** | 36 |
| Level 1 on G, WR and S in every year | 0 | 0 |
| Most years with all four goals | 1 | 0 |
| Months of +5% in the weakest year (best setting) | 6 | 5 |
| Best profit per trade | +2.13% | +1.06% |
| Best win rate | 84.1% | 85.9% |
| Beat "first allowed day each month, no forecast" (B) | 37 | 16 |
| Beat model M's design (E) | 6 | 0 |

**Closest setting:** AA with q 0.5, regime filter on, +3% target, 9.5% stop, trigger 2.5%.

- 51 trades (24 of them second buys), +1.48% per trade, 82.4% winners.
- Steady months 7 / 8 / 6; months of +5% 5 / 8 / 6 (need 7 / 8 / 7).
- Losing months 2 / 1 / 3; worst months -9.5 / -9.5 / -9.9%.
- **The losing-month floor held in every year**, but there are too few months of +5%, and 2023 had three losing
  months.

**The three forecasts.** They agree only partly (rank correlation 0.23-0.66). Their average forecast CNQ's next 20
sessions with a rank correlation of 0.23, which is better than model R alone (0.14 over the same days) but below
the LSTM alone (0.27).

AA2 was worse. A later campaign in a month that was already up often lost a stop and turned the month negative.

## 3. Reading

AA shows that the -10% floor can be guaranteed by construction. The second buy only after the first is winning,
with the first buy's stop then moved to break-even, does it. The cost is clear:

- **Smaller stops are hit more often.** A 9.5% stop is touched far more often than a 15% one. That means more
  losing months (each about -9.5%) and fewer months in which both buys reach the target.
- **Two targets are needed for a +5% month.** Both buys must reach a +3% target, and the second is bought only on
  strength, so many months end with one win (+3%) and do not count.

Goal 4 needs, every year, 8 months of +5% and at most two losing months. AA reaches one half or the other, never
both, which is the same trade-off as in Stages 16-18. With the information available (forecast rank correlation
about 0.2-0.3, one stock), no combination of the earlier models' strengths has met all four goals on the training
years.

## 4. Run 28: the closest setting on 2024-2026 (owner's request, without passing the gate)

Owner: "run the closest setting once on 2024-2026", and "still ensure no data leak, or over rule happen".
`src/stage21_blind.py` (freeze / dry / blind / verify).

**Checks before the run**

- `freeze` on data copies cut at 2023-12-29 reproduced the training result exactly (51 trades, +1.478%, 82.4%),
  then fitted the three forecasters on all of 2020-2023. Artefact: `stage21_frozen_AA21.pkl` (sha 7a84d6d0...).
- **Leak check:** all 127 inputs (108 features and 19 wavelet features), the valid-day flags and the regime-age
  filter are identical on every 2020-2023 day whether the data ends in December 2023 or November 2026 (largest
  difference 0.0).
- **Rules:** the setting is exactly the reported closest one, nothing was re-selected, and there is one logged run
  (blind look 18, project test run 28, `gate_passed: false`).
- `verify` reproduced the result identically, and a second run was refused.

**Results**

| 2024-2026 | AA. Guarded pyramid |
|---|---|
| Trades | 43 (24 first buys, 19 second buys) |
| Profit per trade (95% range) | +0.78% (-0.71 to +2.07) |
| Winners | 80.5% of decided trades (76.7% of all; 3 break-even exits) |
| Steady months 2024 / 2025 / 2026 (need 8 / 8 / 8) | 6 / 6 / 5 |
| Months of +5% | 4 / 4 / 5 |
| Losing months (worst) | 2 / 2 / 3 (-9.7 / -9.5 / -9.5%) |
| Profit per trade by year | +0.79% / +1.09% / +0.53% |
| Exits (target / stop / break-even) | 33 / 7 / 3 |
| Worst trade | -9.8% |
| Consensus forecast rank correlation (20 sessions) | 0.20 |
| Goal levels | WR3 |

**Reading.** The floor held on unseen years: no month lost more than 9.7%. Several models that trade with
small stops or short holds (B, D, E, G, H, L, V and the same-day rules) had also kept every test month within -10%. The higher-profit monthly campaigns (M, O, P, T,
U, Y, Z) all had months near -30%. But AA reached level 3 only on win rate. Its profit per trade fell to +0.78%
(training +1.48%), its months of +5% were 4-5 a year, and 2026 had three losing months. By the fixed ranking it is
sixth of 34, and it enters the Top 10 at place 6. No model reaches level 1 on all four goals.
