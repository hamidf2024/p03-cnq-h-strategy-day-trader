# Stages 22-24: validation layer, forward test, month accounting (2026-12-02)

Owner's request: "move forward to those stages" (the plan in docs/20, Stages 22-35, done one by one).

**Summary**

- **Stage 22 (validation layer).** Built. After allowing for the roughly 20,000 configurations the project has
  tried, no model's 2024-2026 result can be told apart from luck: every deflated Sharpe ratio is close to 0. Model
  Z has the best bootstrap chance of a year passing all four goals (0.35), so it sets the bar for the new Gate F.
- **Stage 23 (forward test).** Built and pre-registered. The harness reproduced all nine frozen models exactly.
  From now on, only trades opened on or after 2026-11-23 count, with at least 12 months needed before any result
  counts.
- **Stage 24 (month accounting).** Tested on the training years. None of the 24 settings passed. The profit lock
  helped a little; scale-out did not. Neither comes close to model Z's design.

No run on 2024-2026 was made in these stages; the project's test-run count stays at 28.

## 1. Stage 22: the validation layer

Code: `src/gate_f.py` (statistics), `src/stage22_validation.py` (the run).
Results: `results/experiments/stage22_validation.json`.
It needs no prices: it works on the published monthly results (`goals_monthly_2024_2026.csv`).

**Trial ledger.** The documented searches add up to **20,030 configurations** (a lower bound; the list is in the
code and the json).

**Per model, on 2024-2026 (35 months)**

| Rank | Model | Annual Sharpe | P(Sharpe > 0) | Deflated, N = 20,030 | Deflated, N = 34 | P(year passes all four) | P(year passes G, WR, S) |
|---|---|---|---|---|---|---|---|
| 1 | M. One-a-month, 15% stop | 1.03 | 0.90 | 0.02 | 0.32 | 0.00 | 0.60 |
| 2 | Z. Regime-age campaign | 0.81 | 0.85 | 0.01 | 0.23 | **0.35** | 0.52 |
| 3 | U. Meta-labelled campaign | 0.91 | 0.89 | 0.01 | 0.25 | 0.08 | 0.25 |
| 4 | T. Wavelet-feature campaign | 0.95 | 0.89 | 0.01 | 0.28 | 0.11 | 0.48 |
| 5 | Y. LSTM campaign | 0.48 | 0.76 | 0.00 | 0.09 | 0.11 | 0.46 |
| 6 | AA. Guarded pyramid | 0.62 | 0.84 | 0.00 | 0.11 | 0.03 | 0.11 |
| 7 | O. One-a-month, two buys | 0.11 | 0.57 | 0.00 | 0.02 | 0.11 | 0.41 |
| 8 | P. Dip-timed campaign | -0.11 | 0.42 | 0.00 | 0.00 | 0.13 | 0.38 |

The bootstrap draws 12-month years from each model's own months in blocks of about 3 months (4,000 draws).

**Across the 31 ranked models**

- **Probability of backtest overfitting** (8 blocks of months, 70 splits): 0.67 on mean monthly result, 0.41 on
  Sharpe ratio. In most splits, the model that is best on one half of the months is below the median on the other
  half.
- **White's reality check:** the best model's monthly mean, T at +2.46%, has p = 0.35. That is not significant
  once the search over the 31 models is allowed for.
- **Purging:** confirmed from the code. Training rows whose label ends inside the fold are dropped, and folds run
  forward only, so no embargo is needed.

**Gate F (added to the gate, from Stage 24 on).** A candidate must pass all three:

1. Its bootstrap chance of a year passing all four goals beats the reference engine's on the same months.
2. Its family's PBO is at most 0.05.
3. Its deflated Sharpe probability is at least 0.95.

The reference on 2024-2026 is Z at 0.349. On the training years, the reference is the better of model Z's setting
and model M's design, run on the same months.

## 2. Stage 23: the forward test

Code: `src/stage23_forward.py`.
Pre-registration: `results/forward/preregistration.json`, written 2026-12-02 19:32 UTC.

- **Models:** R9 (M), R8 (L), R13 (O), T15, U15, V16, Y20, Z20 and AA21. Each frozen artefact is recorded with its
  sha256 hash.
- **How it runs:** each model's own blind code is re-used unchanged, in a separate work folder with an empty run
  log. Only trades opened on or after **2026-11-23** are kept. Trades still open at the data end are listed apart
  and left out of the goal figures.
- **Mechanics check:** starting 2026-09-01 on the existing data, the harness reproduced every model's blind result
  exactly. Examples: M had 35 trades at +1.85% per trade; AA had 43 at +0.78%.
- **Rules:**
  - At least 12 full months before any level counts.
  - No changes, re-selection or re-tuning on forward data.
  - A model is flagged as falsified if its win rate is below its break-even win rate after 24 closed trades.
- **Owner, each month:**
  1. `python3 src/stage13_download_peer_oil_data.py all`
  2. `python3 src/stage23_forward.py score`

  Step 2 appends the month to `results/forward/forward_log.json`.

## 3. Stage 24: managing the month (training years only)

Code: `src/stage24_accounting.py`.
Results: `results/experiments/stage24_accounting.json`.
The data copies were cut at 2023-12-29 and deleted afterwards.

**The idea (from docs/20).** Change how a month is managed before changing the trades:

- **Profit lock:** stop opening trades once the month's closed trades add up to +5%.
- **Scale-out:** sell half of each trade at the target. The other half's stop moves to entry and its target
  doubles.

Both rules need several trades a month, so they were tested on a daily-entry engine:

- Buy at the close of each allowed day whose forecast rank is at least 0.6.
- At most 5 trades open at once, 10-session time limit.
- Only when CNQ's regime is at least 20 sessions old.
- The month stops opening trades after −6% of closed losses.

**The family (24 settings, fixed in advance):**

| Choice | Options |
|---|---|
| Forecast | model R's, or model AA's three-forecast consensus |
| Exit | +2% / 2% stop, +3% / 3% stop, +3% / 5% stop |
| Profit lock | off / on |
| Scale-out | off / on |

**Result: no setting passed gate A, B, E or F.**

| Measure | Best of the 24 | References on the same months |
|---|---|---|
| Profit per trade | +0.55% (consensus, +3% / 3%, lock and scale-out on) | M design +1.71%; Z setting +2.13% |
| Trades a month | 3.5-5.4 | about 2 |
| Training years passing S and goal 4 | 0 of 3 | |
| P(year passes all four) | 0.023 | Z setting **0.56**, M design 0.15 |
| Worst month | -10.5% to -33% | |
| PBO across the 24 | 0.53 (Gate F needs ≤ 0.05) | |
| Reality check | best p = 0.23 | |

**Effect of each rule** (each setting with the rule on, compared with its twin with the rule off):

| Rule | Profit per trade | Losing months (3 years) | Months of +5% (3 years) | P(year passes all four) |
|---|---|---|---|---|
| Profit lock | +0.13 points | -0.9 | +1.5 | +0.002 |
| Scale-out | +0.14 points | +0.6 | -0.7 | +0.003 |

**What it means**

- The profit lock does what it was meant to do: fewer losing months and more months of +5%. It is the rule worth
  carrying forward.
- Scale-out raises profit per trade but costs months, because the half that rides on often comes back to entry.
- Trading every day is far worse than one campaign a month. The daily forecast ranks are not good enough to pick 4-5
  winners a month. With up to 5 trades open at once, a month can lose far more than the −6% closed-loss stop allows
  (worst −21% to −33%).
- The lock cannot help the campaign engines (M, Z), because they make only about two trades a month. On these data
  it is a feature of a many-trade engine, and no such engine is good enough yet.

**Next (Stage 25):** adaptive exits on the campaign engines, judged with Gate A-F (training-year reference: Z
setting, 0.56).
