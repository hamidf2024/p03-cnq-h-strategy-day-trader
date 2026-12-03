# Model BK: a contextual bandit that learns how to buy the second stake (2026-12-03)

Field: reinforcement learning, contextual bandits. The model uses LinUCB (Li, Chu, Langford and Schapire 2010) and
UCB1 (Auer, Cesa-Bianchi and Fischer 2002), plus risk-aware rewards (Sani, Lazaric and Munos 2012):

- Each action keeps an estimate of its reward, with LinUCB also using a context.
- The action with the highest upper confidence bound is taken, and only that action's result is observed.

The loop had found that the four goals conflict at the second stake. A fixed-time second buy breaks the floor in a
slide; a dip buy holds the floor but fills too rarely. BK lets a learner choose, signal by signal, from past results
only.

**Result: no setting passed. The best learner beat every fixed rule on quality, but not on months of +5%.**

- UCB1 on CNQ's own history made +2.47% to +2.54% a trade with 96.4–96.6% winners, the best win rate of any CNQ
  design so far.
- It cut July 2021 from −30% to −24%. Its chance of a year passing G, WR and S was 0.94.
- But 2021 reached only 4 months of +5%: the learner was still exploring that year, often choosing no extra stake or a
  single one. The chance of a passing year for all four goals was 0.52 at best, against model Z's 0.56.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage67_contextual_bandit_stake.py`.
- Results: `results/experiments/stage67_contextual_bandit_stake.json`.

## Design (fixed before any result)

- **Signals:** model Z's, on each stock. Stake 1 is always bought at the signal-day close (+3% / 15% / 60).
- **Actions for the extra stakes:**
  - a0: none;
  - a1: model Z's next-day 10:00 buy;
  - a2: a limit 3% below the signal close (10 sessions);
  - a3: limits at 3% and 6% below.
- **Reward:** the sum of the chosen stakes' returns, plus lam × the sum of their losses (lam 0 or 1).
- **Context (LinUCB):** a constant, the stock's 20-session volatility percentile, and its 5-session return.
- **Strictly online:** a decision uses only signals whose outcome was fully known before the signal day.
- **Pool:** CNQ's own history, or all six oil stocks.

| Choice | Options |
|---|---|
| Algorithm | LinUCB (with context) / UCB1 (without context) |
| Loss weight lam | 0 / 1 |
| Pool | CNQ / six oil stocks |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BJ, 400), plus BK's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(G, WR, S) | P(all four) | Actions chosen (2021 / 2022 / 2023) |
|---|---|---|---|---|---|---|---|---|
| Model Z (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | — | 0.56 | a1 always |
| **UCB1, CNQ, lam 0** | 55 | +2.47% | 96.4% | 4 / 9 / 8 | **−24** / +6 / +3 | 0.94 | **0.52** | mixed / a1 ×9 / a3 ×6, a1 ×4 |
| UCB1, CNQ, lam 1 | 58 | **+2.54%** | **96.6%** | 4 / 8 / 8 | −24 / +3 / +3 | 0.94 | 0.45 | mixed / a3 ×8 / a3 ×10 |
| LinUCB, CNQ | 56 | +2.22% | 94.6% | 3 / 8 / 8 | −30 / +3 / +3 | 0.74 | 0.36 | mixed / a3 ×9 / a3 ×10 |
| LinUCB, six stocks | 51–55 | +2.10% to +2.16% | 94.1–94.5% | 5 / 8 / 6–8 | −30 / +3 / +3 | 0.73–0.74 | 0.31–0.45 | mostly a2 and a3 |
| UCB1, six stocks | 49–50 | +2.08% to +2.10% | 93.9–94.0% | 4 / 8 / 6–7 | −30 / +3 / +3 | 0.72–0.73 | 0.26–0.33 | a2 almost always |

- **The learner moved away from Z's fixed next-morning buy towards the dip stakes**, especially the 3% and 6% ladder in
  2022 and 2023, as BF and BH had found by hand.
- **Pooling the six stocks did not help.** The learner settled on the 3% dip alone, which fills too rarely for CNQ.
  Learning on CNQ's own signals was better, consistent with Stage 20's finding that pooling dilutes CNQ's pattern.
- **Every learner paid for exploring in 2021.** With few outcomes known, early choices were mixed, and 2021 fell to 3–5
  months of +5%.
- **Gates:** B passed for UCB1, CNQ, lam 1. A, C, D, E and F failed. Deflated Sharpe ratio 0.19–0.53, PBO 0.09.

## What it means

A bandit can learn the right type of second stake, and it does so with no hand-tuning. But with one signal a month,
learning takes a year, and that year costs the +5% months. The learner arrives at the same place as the hand-designed
ladder (BH), which kept Z's months and still could not fix the crash month.
