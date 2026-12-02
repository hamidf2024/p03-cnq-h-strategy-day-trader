# Stage 25b: the three open tests, then runs 29–31 on 2024–2026 (2026-12-02)

Owner's request: "before moving to stage 26, can you complete your test for: Stage 25 closest setting,
Constant-risk variant, Stage 24 with capped risk", then "and test on unseen years", "and then publish the results
on the website".

**Summary**

- **AB** (model Z with a volatility-sized target) looked best on the training years. On 2024–2026 (run 29) it did
  slightly *worse* than model Z: +1.29% per trade against +1.38%, with the same 90.7% win rate. It ranks 3rd of 37.
- **AC** (many trades a month, open risk capped) never came close on the training years. On 2024–2026 (run 30) it
  made +0.73% per trade at a 63% win rate.
- **AD** (AB's trades with the stake scaled to volatility) had the highest bootstrap chance yet of a test year
  passing all four goals: 0.40, against model Z's 0.35. But its largest loss was −18.9% of the $1,000 stake, which
  breaks the 15% limit, so it is scored but not ranked.
- None of the three passed the gate. All three runs are logged with gate_passed = false. The test years have now
  been used 31 times.

**Code and results**

- Code: `src/stage25b.py`, with modes `train`, `freeze`, `leak`, `blind` and `verify`.
- Results:
  - `results/experiments/stage25b_training.json`
  - `stage25b_frozen_manifest.json`
  - `stage25b_leak_check.json`
  - `stage25b_blind_trades.csv` (no prices)
  - `stage13_blind_results.json` and the run log
- Priced trade list (kept on the Mac only): `data/raw/stage25b_blind_trades_LOCAL_ONLY.csv`.

## 1. Training years (data cut at 2023-12-29)

### AB: checks on the Stage 25 closest setting

The setting: model Z's campaign, with a target of 1.25 × ATR20 (clipped 1.5–6%), a 15% stop and a 60-session limit.

| Check | Result |
|---|---|
| Overall | 56 trades, +2.62% (95% range +1.31 to +3.60), 94.6% winners, S 7/9/10, months of +5% 7/9/8, losing months 2/0/0, worst month −30% |
| Range of the average trade, by year | 2021: −2.74 to +3.58 · 2022: +3.96 to +4.81 · 2023: +2.74 to +3.15 |
| Neighbouring multipliers | 1.0×: +1.89%, P(all four) 0.21 · 1.125×: +2.25%, 0.39 · **1.25×: +2.62%, 0.55** · 1.375×: +2.31%, 0.28 · 1.5×: +1.91%, 0.16 |
| Regime filter off | +2.05%, two −30% months, P(all four) 0.34 |
| Six stocks, each with its own forecast | Level 1 on S and on goal 4 in 4 of 18 stock-years. G: SU +1.56, CVE +1.67, IMO +2.34, XOM +1.19, CVX +1.74 |
| Shifted entry (10:00 and 13:00 next session) | +1.97%, months of +5% 7/9/7, worst month −30% / −11.8% |
| Beats "any day, same exit" | 2021 −1.01 · 2022 +3.40 · 2023 +1.85 points |
| Gate | A no (no spare month in 2021; −30% month) · B no · C no · D no · E yes · F no (deflated Sharpe 0.32) |

**The 1.25× setting is a narrow peak.** Its nearest neighbours lose a third to two-thirds of its chance of a passing
year. That is a sign of fitting the training years.

### AC: Stage 24's many-trade engine with open risk capped

24 settings, fixed in advance:

- **Score:** model R's forecast, or the three-forecast consensus.
- **Exit** (10 sessions): +2% target / 2% stop, +3% / 3%, or +3% / 5%.
- **Cap:** at most 2 trades open, or open stops adding up to at most 10%.
- **Profit lock:** off, or no new trade once the month is up +5%.
- **Floor guard (every setting):** no new trade if the month's closed result, minus every open stop, minus the new
  stop, would fall below −10%.

**Result:** none reached gate A. The best chance of a passing year was 0.012, and the PBO is 0.17. The cap cut the
worst months from −21%…−33% (Stage 24) to −10%…−18%; gaps and 10-session time exits still pass the guard.

**Chosen by the fixed rule:** consensus, +3% / 3%, open stops ≤ 10%, lock on. Training: 113 trades, +0.66%, 61.1%
winners, S 4/4/5, months of +5% 4/4/5, worst month −12.3%.

### AD: constant risk (volatility-scaled stake)

The size of each trade is

    size = $1,000 × (median ATR20 over the past 250 sessions) / (ATR20 on the signal day)

clipped to 0.5–1.5× or 0.5–2.0×. Results are counted per $1,000 of stake: a $1,500 trade that makes 3% counts
as +4.5%.

| Engine × size cap | Profit per $1,000 stake | Months of +5% | Worst month | P(all four) |
|---|---|---|---|---|
| Z campaign × 0.5–1.5 / 0.5–2.0 | +2.23% / +2.25% | 7/8/10 | −39% | 0.53 |
| **AB × 0.5–2.0 (chosen)** / AB × 0.5–1.5 | +2.66% / +2.64% | 7/9/10 | −39% | 0.56 |
| AC × either cap | +0.67% | 4/4/5 | −14% | 0.01 |

In calm months the stake grows, so a stop there costs more than $150. That is why the worst month deepened from −30%
to −39%.

## 2. Before the runs

| Check | Result |
|---|---|
| Freeze | All three chosen settings reproduced their training results exactly. AB and AD re-use model Z's frozen artefact (sha256 fed0ae5f…); AC re-uses model AA's (7a84d6d0…). Nothing was refitted. |
| Leak check | ATR20, regime age and all 108 inputs were identical on 2020–2023, with or without the test years in the data. Maximum difference 0.0 over 864 rows; missing values matched. |
| After the runs | The verify mode reproduced all three results exactly, and a second run is refused by the code. |

## 3. Runs 29–31 on 2024–2026

Columns show the years 2024 / 2025 / 2026 (2026 has 11 months).

| Run | Model | Trades | Profit / trade (95% range) | Win rate | Steady months | Months of +5% | Losing months (worst) | P(year passes all four) |
|---|---|---|---|---|---|---|---|---|
| — | Z (reference, run 27) | 54 | +1.38% (−0.05 to +2.72) | 90.7% | 7 / 8 / 9 | 7 / 8 / 9 | 1 / 2 / 0 (−31.6 / −30) | 0.35 |
| 29 | **AB. Volatility-sized target** | 54 | +1.29% (−0.15 to +2.60) | 90.7% | 7 / 8 / 9 | 7 / 6 / 9 | 1 / 2 / 0 (−31.6 / −30) | 0.28 |
| 30 | **AC. Capped many-trade engine** | 81 | +0.73% (+0.03 to +1.36) | 63.0% | 4 / 4 / 4 | 4 / 2 / 4 | 2 / 2 / 3 (−3 / −11.4 / −12.1) | 0.003 |
| 31 | **AD. Volatility-sized stakes** | 54 | +1.18% per $1,000 (−0.33 to +2.50) | 90.7% | 7 / 8 / 9 | 7 / 8 / 9 | 1 / 2 / 0 (−36 / −29) | **0.40** |

**By year (profit per trade)**

| Model | 2024 | 2025 | 2026 |
|---|---|---|---|
| AB | +0.59% | +0.16% | +3.17% (all 18 trades won) |
| AC | +1.28% | +0.42% | +0.40% |
| AD | +0.22% | +0.36% | +2.95% |

**Scoreboard**

- 37 models. Ranking: M, Z, **AB (3rd)**, U, T, Y.
- AC ranks 13th and keeps the 5% limit by design: 3% stop, worst trade −6.7% through a gap.
- AD is not ranked: its worst trade is −18.9% of the $1,000 stake.
- **Goal 4:** 2026 meets it for AB, as it did for Z.

**Validation (Stage 22, refreshed)**

- Trials: 20,113.
- PBO across the 33 ranked models: 0.74.
- The Gate F reference is still Z at 0.349. AD's 0.40 is on the stake basis and outside the loss limit.

## 4. What it means

- **The volatility-sized target was a training-years peak.** Its neighbours were much weaker, it failed every
  robustness gate, and on new data it did a little worse than the fixed +3% it was meant to improve. This is the
  overfitting that Gate F is designed to catch.
- **Capping open risk works as a seat belt, not as an engine.** AC's months were shallower than Stage 24's
  (−3% to −12% instead of −21% to −33%), but the daily entries are weak: +0.7% a trade, a 63% win rate, and 2–4
  months of +5% a year.
- **Volatility-scaled stakes reshape the months; they do not add edge.** AD had the best chance of a passing year
  on the test years because 2025 got 8 months of +5% instead of 6. But calm-month stakes of up to $2,000 made the
  worst loss −18.9% of $1,000 and the worst month −36%. It does not keep the 15% limit as scored.
- **No change to the next step:** goal 4 still needs more independent trades, not a different exit or size. Next is
  Stage 26, the oil-event engine.
