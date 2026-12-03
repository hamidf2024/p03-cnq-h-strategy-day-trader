# Runs 37–39: the three best RL models once on 2024–2026 (2026-12-03)

**Owner's request (2026-12-03):** "now choose top 3 RL models we gained so far and test them on unseen years and then
publish results".

None of the three passed its training gate, so each run is logged with `gate_passed = false`. They are the 37th,
38th and 39th uses of the test years.

- Code: `src/stage74_rl_blind.py`, with modes freeze, blind and verify.
- Manifest: `results/experiments/stage74_frozen_manifest.json`. It records the settings, the code hashes and the
  hashes of the frozen artefacts.
- Frozen artefact: `results/experiments/stage74_frozen_RL.pkl`. It holds:
  - the six stocks' out-of-fold forecasts for 2020–2023;
  - BT2's rules for 2021–2023;
  - the training signal days;
  - a fingerprint of every training trade.
- Forecast models: model Z's artefact (`stage20_frozen_Z20.pkl`, pooled models trained to 2023).
- Trades, without prices: `results/experiments/stage74_blind_trades.csv`. The priced list stays on the owner's Mac
  only (`data/raw/stage74_blind_trades_LOCAL_ONLY.csv`).

## How the three were chosen (rule fixed before the runs)

Among the RL models with their own trade rules, the three with the best training chance of a passing year were taken,
each in its best setting:

| Run | Model | Setting | Training chance of a passing year |
|---|---|---|---|
| 37 | **BM**, constrained RL (Stage 69) | base actions, η 0.5, exploration 1.0 (all four base settings identical) | 0.618 |
| 38 | **BW**, ESPER-style outcome-conditioned cloning (Stage 73) | signal-close features, k 4, λ 2 | 0.602 |
| 39 | **BT2**, CMA-ES on the yearly scorecard (Stage 73b) | conditional family, L 30, q20 fitness | 0.586 |

BT2's conditional L 30 and structural L 10 settings tied on the chance of a passing year. The tie was broken by profit
per trade (1.66% against 1.61%).

AV (exponential weights over engines, up to 0.67) was not counted. It chose model AQ, which already had its run
(run 35).

## Fair-test checks

- **Exact reproduction.** Rebuilt on the data cut at 2023-12-29, all three training results matched:
  - BM: 80 trades at +2.696%;
  - BW: 54 trades at +2.379%;
  - BT2: 56 trades at +1.661%.
- **Leak check:** on the full data, every 2021–2023 signal day of all six stocks, and every training trade of all
  three models, was identical to the cut-data run.
- **Online learning carried on as designed.** Each model kept learning only from data and outcomes known before each
  decision:
  - BM went on updating its value estimates and its price on floor breaches;
  - BW refitted its clusters each month;
  - BT2 refitted its rule each January for 2024, 2025 and 2026.

  No setting was changed.
- **Verify:** a second full run reproduced all three results exactly. A second blind run is refused.

## Result on 2024–2026 ($1,000 per trade)

| Model | Trades | Profit / trade (95% range) | Win rate | Steady months 2024 / 25 / 26 | Months of +5% | Losing months | Worst months | P(a year passes all four) |
|---|---|---|---|---|---|---|---|---|
| **BM** | 72 | **+1.72%** (+0.57 to +2.72) | **91.7%** | 7 / 8 / 9 | 7 / 8 / 9 | 1 / 2 / 0 | −34.6 / −27.0 / +6.0 | **0.40** |
| BW | 59 | +1.28% (+0.11 to +2.32) | 86.4% | 6 / 8 / 8 | 6 / 7 / 8 | 2 / 2 / 1 | −20.4 / −20.4 / −6.5 | 0.26 |
| BT2 | 54 | +0.51% (−0.77 to +1.62) | 83.3% | 5 / 8 / 6 | 1 / 1 / 6 | 3 / 2 / 3 | −19.9 / −7.9 / −7.8 | 0.00 |

For comparison, model Z (run 27) made +1.38% a trade with 90.7% winners; its chance of a passing test year was 0.35.

### BM

**BM is now first on the scoreboard's overall ranking (progress 0.634 against model M's 0.632).**

- It has the best win rate of any model inside the 15% loss limit (91.7%).
- Its **2026 meets goal 4**: 9 months of +5% out of 11, no losing month, 26 trades at +3.16%, all of them winners.
- It chose model Z plus the dip ladder in 20 of 27 test months and model Z's two buys in 7.
- It did **not** protect the crash months:
  - May 2024 lost −34.6%. Both stakes were stopped, one gapping through to −16.6%, and a ladder stake ended −3% at
    its time limit.
  - January 2025 lost −27.0%. Both stakes were stopped at −15%; a ladder stake made +3%.
- Its learned price on breaches rose to 1.5 after those months, but the policy still preferred the ladder.
- Level 1 on profit and level 3 on win rate. It missed steady months and goal 4 by one month in 2024 (7 of 12 against
  8).

### BW

- Its **2026 also meets goal 4**: 8 months of +5% out of 11, one losing month of −6.5%.
- 2024 lost money (−0.21% a trade): two −20% months, May and July 2024.
- It chose the second buy at the next close in 18 of 27 months.
- Its 10% stops kept every month above −21% (none below −30%), but two stopped stakes still break the −10% floor.
- The tighter stops also cut trades that recovered: in July 2024 both of BW's stakes were stopped at −10%, while BM's
  15% stops survived the same dip and both reached +3%.

### BT2

- Its rules for 2024–2026 kept stops near 10% and a target of 2.5%. A 2.5% target and two stakes rarely add up to +5%,
  so it had only 1, 1 and 6 months of +5%.
- Its month budget and sector check fired twice.

## What it shows

- **The best training RL model held up best.** BM's +2.70% on the training years became +1.72%, and its training
  chance of 0.62 became 0.40 on the test years. That is short of training, as every run made without passing the gate
  has been. It is still the highest chance of a passing year any model has shown on the test years (Z had 0.35).
- **The floor problem is unchanged.** All three lost more than 10% in May 2024. That was the same oil-sector slide
  that stopped most of the project's models, and the RL training had seen only one such slide (July 2021).
- **Goal 4 is still met only one year at a time.** BM and BW join U (2025) and Z, AB, AE and AG (2026).
- The test years have now been used 39 times. These results are not independent confirmation. BM can be added to the
  pre-registered forward test by an addendum if the owner wants it there.
