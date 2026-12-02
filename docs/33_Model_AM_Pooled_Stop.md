# Model AM: model Z's two buys with one pooled stop for the month (2026-12-02)

Part of the owner's standing request to keep designing new models until the four goals are reached.

**Result: no setting passed.** A shared stop tight enough to protect the month also stops out many of model Z's
eventual winners.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 34.

- Code: `src/stage41_pooled_stop.py`
- Results: `results/experiments/stage41_pooled_stop.json`

## Why this model

Model Z buys CNQ twice on the first strong day of a month: at the close, and at 10:00 the next session. Each buy has
a +3% target and its own 15% stop. On the training years it has the best months of +5% in the project (7 / 9 / 10).
But in one 2021 month both buys were stopped, for −30%. That breaks goal 4's −10% floor and pulls 2021's profit
per trade to about zero.

Model AI held the floor with a monthly loss budget, but it bought one lot at a time and found too few winners.
AM keeps Z's two buys and adds AI's budget, as **one stop shared by the open buys**:

    closed buys of the month + open buys valued at the bar's low  <=  −budget   →  sell every open buy

- The exit price is the one at which the open buys together lose the remaining budget, or the bar's open if price
  gaps below it.
- A buy that reaches its target is sold, and its profit widens the room left for the other buy.
- Each buy keeps its own 15% hard stop.

**Check of the code:** with a 30% budget (never tighter than two 15% stops), AM reproduces model Z exactly: 56
trades, +2.13%, no difference in any trade.

## Family (16 settings, fixed before any result)

| Choice | Options |
|---|---|
| Budget | 10% / 8% of one $1,000 stake |
| Second buy | always / only if its price is at or above the first buy's ("add on strength") |
| Target | 3% / 2.5% |
| Time limit | 60 / 30 sessions |

Trials counted for the deflated Sharpe ratio: the ledger (20,261), plus every family of this loop so far (AH–AL,
104), plus AM's 16.

## Result (CNQ, 2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% a year | Worst months | P(year passes all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 |
| Budget 10%, always, +3%, 60 sessions | 56 | +0.64% | 73.2% | 5 / 7 / 8 | −12.3 / −14.9 / −11.3 | 0.09 |
| Budget 10%, strength, +3%, 60 sessions | 44 (1.4 a month) | +1.66% | 86.4% | 4 / 5 / 4 | −12.3 / −10.0 / +3.0 | 0.02 |
| Budget 8%, always, +3%, 60 sessions (best chance) | 56 | +0.54% | 66.1% | 5 / 5 / 8 | −8.4 / −8.0 / −8.0 | 0.16 |

- **Floor:** all 8 settings with the 8% budget kept every month within −10%. The 10% settings missed it (worst
  months −11% to −15%): the shared stop is checked bar by bar, so a gap through it, or a second buy made after the
  room was used up, can take the month past the budget.
- **Best chance of a passing year:** 0.16, against model Z's 0.56. PBO 0.84. No setting beat model Z's profit per
  trade in any year.
- **Targets of 2.5%:** two buys at exactly +2.5% make 5.0%, but the scorer reads the sum as 4.99999…, so those
  months were not counted as +5%. This does not change the result (those settings also fail the floor and gate B),
  but it is noted for the scorer.

## What it means

Model Z's winners need room. Of its 53 winning buys on the training years, **16 fell more than 5% below their entry
before reaching +3%**, 4 fell more than 8%, and none fell more than 10%. A 10% stop shared by two buys is about 5%
each, so it sells most of those 16 at a loss. Win rate drops from 94.6% to 66–86%, and the months of +5% fall with
it.

So a per-buy stop of 10% would keep every winner, but two buys at 10% each can lose 20% in a month. That is the
same trade-off model AA met in Stage 21. On CNQ alone, with two buys, the −10% floor and the months of +5% cannot
both be held.
