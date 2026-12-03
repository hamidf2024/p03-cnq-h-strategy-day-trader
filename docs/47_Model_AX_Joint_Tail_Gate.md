# Model AX: a Monte-Carlo joint-tail gate on every new buy (2026-12-03)

Fields: risk management, conditional value-at-risk and conformal risk control. See docs/46 for the papers.

**Result: no setting passed.** The gate could not tell good buys from bad ones: the buys it skipped made about as
much as the buys it kept. The main thing it showed is an arithmetic fact: one 15% stop alone breaks the −10% floor.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage54_joint_tail_gate.py`.
- Results: `results/experiments/stage54_joint_tail_gate.json`.

## Design (fixed before any result)

**Candidate buys:** model AQ's best setting (CNQ model Z plus one buy a month in VLO, MPC and PSX; +3%, 15% stop,
60 sessions): 143 candidates at +2.24%.

**Before each candidate buy, the month it belongs to is simulated:**

- The month's closed trades count at their actual result.
- Each open trade of the month, plus the candidate, is valued from its current return (previous close against
  entry).
- 2,000 joint paths of the next H sessions are drawn by stationary block bootstrap (mean block 5) from the last L
  sessions of the four stocks' joint daily returns. So the stocks fall together whenever they fell together in the
  past.
- A path that reaches −15% stops there; one that reaches +3% stops there.
- The buy is skipped if the estimated P(month total < −10%) is above α.
- Only returns up to the previous close are used.

**Family (12 settings)**

| Choice | Options |
|---|---|
| α | 0.05 / 0.10 / 0.20 |
| Horizon H | 10 / 20 sessions |
| Lookback L | 250 / 500 sessions |

Gates as in Stage 49. Trials counted: the ledger, plus the loop (AH–AW, 296), plus AX's 12.

## Result (2021–2023)

| Setting | Trades kept | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) | Skipped buys |
|---|---|---|---|---|---|---|---|
| AQ, no gate (reference) | 143 | +2.24% | 94.4% | 8 / 11 / 9 | −57 / +3 / +0.1 | 0.67 | — |
| α 0.20, H 10, L 500 (best) | 105 | +2.29% | 94.3% | 7 / 10 / 8 | −30 / +3 / +0.1 | 0.64 | 38 at +2.10% |
| α 0.20, H 20 | 109 | +2.13% to +2.15% | 93.6% | 6 / 9–10 / 8 | −45 / +3 / 0 | 0.58–0.61 | 34 at +2.5% |
| α 0.10 | 37–63 | +2.3% to +3.1% | 94–100% | 1–5 / 4–6 / 3–4 | down to −15 | 0.00–0.06 | 80–106 |
| α 0.05 | 0–24 | — | — | 0–4 a year | — | 0.00 | 119–143 |

- **The gate did not separate good buys from bad.** In the best setting, the 38 skipped buys made +2.10% a trade,
  about the same as the 105 kept (+2.29%). July 2021 improved from −57% to −30%, but was not avoided.
- **Strict settings (α ≤ 0.10)** skipped most buys: a single new trade with a 15% stop already has roughly a 5–10%
  chance of being stopped within 10–20 sessions, and one stop alone takes the month below −10%.
- **Gates for the best setting:** B, C and E passed. A, D and F failed: deflated Sharpe 0.65, and the other buy
  pattern was at level 1 in 2 of 3 years. PBO 0.00 for the family; its best and worst settings were consistently
  ranked.
- **Floor:** held in 6 of 12 settings, all strict settings with few trades.

## What it means

A forward-looking estimate of the month's joint tail, built only from past joint returns, does not know which month
will crash. In calm months it lets almost everything through, and in strict form it blocks almost everything. The
more useful lesson is the arithmetic: with 15% stops, one stop breaks the floor. So the floor is held only by a
design in which stops almost never happen in a month, or by one whose stops are at most 10% in total. The next models
in the queue (docs/46) work on that limit directly.
