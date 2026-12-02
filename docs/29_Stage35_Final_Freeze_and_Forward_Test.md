# Stage 35: final freeze and the 12-month forward test (2026-12-02)

The last stage of the plan in docs/20.

**What was done**

- No model from Stages 26–33 passed its gate, so nothing new was frozen.
- **The final frozen set is the 12 models already frozen:**
  - the nine pre-registered in Stage 23: M (R9), L (R8), O (R13), T, U, V, Y, Z, AA;
  - plus the three frozen in Stage 25b before any forward trade existed: AB, AC, AD.
- The three Stage 25b models were added to the forward test by an **addendum**. The original record was not changed.
- The forward harness reproduces runs 29–31 exactly.

## 1. The addendum

**File:** `results/forward/preregistration_addendum_stage35.json`, written 2026-12-02 22:13 UTC. It records:

- the original pre-registration's time and sha256;
- the three added models, with the sha256 of their frozen manifest and of the base artefacts they re-use (model Z's
  and model AA's);
- the final frozen set of 12;
- the same goals, reporting and falsification rules.

The harness (`src/stage23_forward.py`) refuses to overwrite the addendum. It records that **AD** is scored per $1,000
of stake and breaks the 15% loss limit: it is followed but not ranked.

**The forward window has not been looked at.** The addendum was written before any trade opened on or after
2026-11-23 had been scored; the data ended on 2026-11-23, a partial session.

## 2. Mechanics check

With the full data and the check started at 2024-01-01, the harness rebuilt each added model from its frozen
manifest in a separate work folder with an empty run log:

| Model | Trades | Profit / trade | Win rate | Run |
|---|---|---|---|---|
| AB | 54 | +1.29% | 90.7% | 29: identical |
| AC | 81 | +0.73% | 63.0% | 30: identical |
| AD | 54 | +1.18% | 90.7% | 31: identical |

The nine original models were checked the same way in Stage 23.

**Two small fixes made this possible:**

- `stage25b.run` now starts an empty run log when there is none, as the forward work folder has none.
- The harness clears the Stage 24/25 modules between models.

## 3. How the forward test runs (owner, once a month)

1. `python3 src/stage13_download_peer_oil_data.py all` (on the Mac; it asks for the Alpaca key).
2. `python3 src/stage23_forward.py score`

Step 2 appends the month to `results/forward/forward_log.json`.

**Rules (pre-registered)**

- No model is changed, re-selected or re-tuned on forward data.
- At least 12 full months are needed before any goal level counts.
- **Monthly report per model:** trades, profit per trade, win rate, month total, and the bootstrap chance of a
  passing year. Trades still open are listed apart.
- A model whose forward win rate falls below its break-even win rate after 24 closed trades is flagged as
  falsified.

## 4. End of the plan

**Stages 22–35 are complete**, except 29 and 31, which wait for the owner's downloads. The scope decision is in
docs/28. Until the owner chooses, the project's work is the monthly forward scoring.
