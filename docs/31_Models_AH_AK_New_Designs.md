# Models AH–AK: new designs toward the four goals (2026-12-02)

Owner's request: "keep continue to design and develop new, unique, innovative models and methods until reach our 4
goals ... ensure that leak data, or over rule, or artificial achievement not happen; update me here whenever complete
each model".

**Summary**

- **None of the four passed.** Each was designed and scored on the training years only (data copies cut at
  2023-12-29), on the shared bench `src/stage30_lib.py` with gates A–F. Every setting is counted in the trial ledger.
- **No test-year run was made**, because none passed the gates. The count stays at 34.
- **The one step forward:** a monthly loss budget holds the −10% floor by construction (AI, AJ).
- **The limit:** on CNQ, more trades means weaker trades.

## AH: two-sided campaign (Stage 36)

Code: `src/stage36_two_sided.py`. Results: `results/experiments/stage36_two_sided.json`.

**Design**

- Model Z's long campaign, plus a short campaign (sell first, buy back lower) in months whose first signal finds
  model R's forecast in its bottom 20% or 30%.
- Short exits: −3% target / 15% stop, −3% / 8%, or −2% / 5%.
- Family: 24 settings, varying the trigger, the short side's regime filter and exit, and long side on / off.

**Result**

- **The short side lost money in every setting:** −0.2% to −0.9% a trade, at 64–79% winners. The forecast picks
  rising days well but does not predict falls, and 2021–2023 was a rising period for CNQ.
- With Z's long side, the best chance of a passing year was 0.23 (Z alone: 0.56).

## AI: sequential campaign with a monthly loss budget (Stage 37)

Code: `src/stage37_sequential.py`. Results: `stage37_sequential.json`.

**Design**

- One $1,000 trade at a time, on any day the forecast rank is at least q and CNQ's regime is settled.
- After each exit, the next strong day may buy again.
- Each new trade's stop = min(15%, budget + profit already closed in the month), so the month cannot lose more than
  the budget.
- Optional +5% lock.
- Family: 24 settings (target 2.5 / 3 / 4%, budget 10 / 8%, lock, q 0.5 / 0.7).

**Result**

- **The floor held:** 20 of 24 settings kept every month of all three years within the budget, a first on this
  scale.
- **The best setting** (target 2.5%, budget 10%, lock, q 0.5): 45 trades, +2.08% per trade, 95.6% winners, steady
  months 8 / 8 / 7.
- **But only about 1.4 trades a month:** months of +5% were 4 / 5 / 2, and the chance of a passing year was at most
  0.02.

## AJ: faster sequential campaign (Stage 38)

Code: `src/stage38_fast_sequential.py`. Results: `stage38_fast_sequential.json`.

**Design**

- AI's budget and lock, with shorter trades (10 or 20 sessions at most) and wider entry (q 0.3 / 0.5; regime filter
  on / off).
- Family: 16 settings.

**Result**

- About 2 trades a month. The best setting had months of +5% of 8 / 6 / 3, and a chance of a passing year of 0.21.
- 2023 had only 1–4 months of +5%.
- Shorter trades won less often (73–93%).
- 9 of 16 settings held the floor.

## AK: budgeted price grid (Stage 39)

Code: `src/stage39_budget_grid.py`. Results: `stage39_budget_grid.json`.

**Design** (an idea from market making)

- On a strong-forecast day, buy one lot at the anchor and one at each of 1–2 steps below it (1.5% or 2.5% apart).
- Each lot sells at +1 step and re-arms for 10 sessions.
- A common stop is set so that the whole grid stopped out loses 10%.
- Family: 16 settings.

**Result**

- 2.7–4.9 trades a month, but only 0.0% to +0.5% per trade, at 61–81% winners.
- 3–7 losing months a year; gaps took some months below −10%.
- The chance of a passing year was at most 0.02.
- PBO 0.91.

## What it means

- **The −10% floor can be engineered.** A loss budget that sets each trade's stop from the month's remaining room
  works (AI).
- **The eight months of +5% cannot be engineered on one stock with these signals.** The good trades (about +2–3%,
  90–95% winners) come about twice a month. Adding more trades (looser entries, shorter holds, grids) adds near
  break-even trades.
- **This matches the conclusion of Stages 13–35.** Within CNQ, the next designs must find genuinely new, independent
  sources of good trades, rather than reshape the same ones.
