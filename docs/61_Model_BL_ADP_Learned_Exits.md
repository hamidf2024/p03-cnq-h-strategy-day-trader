# Model BL: exits learned by approximate dynamic programming (2026-12-03)

Field: reinforcement learning for optimal stopping. The model draws on:

- Longstaff and Schwartz (2001), who learn when to stop by estimating the continuation value from paths;
- Becker, Cheridito and Jentzen (2019), "Deep optimal stopping";
- Tsitsiklis and Van Roy (1999), Q-learning for optimal stopping;
- risk-sensitive RL (Mihatsch and Neuneier 2002).

Every day a trade is open is a state, and the learned policy decides at each close whether to hold or to exit.

**Result: no setting passed, and learned exits hurt.**

- The risk-neutral policy with the simple state almost never acted (2 early exits) and stayed close to model Z: chance
  of a passing year 0.54 against 0.56.
- Every other policy sold trades early that would have recovered:
  - with losses weighted three times (kappa 2), it sold 24–38 trades and profit fell to +0.4% to +0.7% a trade;
  - adding the sector's 5-day move to the state made the policy sell in sector dips, which this strategy buys.
- July 2021 was untouched (−30%) in every setting. Policies trained before mid-2021 had too few past trades to act.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage68_adp_exit.py`.
- Results: `results/experiments/stage68_adp_exit.json`.

## Design (fixed before any result)

- **Trades:** model Z's stakes on the six oil stocks; the intraday +3% target and 15% stop are unchanged.
- **State at each close:** the open result in five buckets (from below −8% to above +2%) × days held in three buckets
  (0–5, 6–20, 21+). Optionally also XLE's 5-session return in three buckets (below −5%, −5% to 0%, above 0%).
- **Actions:** hold, or exit at the close.
- **Utility:** u(r) = r for gains and (1 + kappa) × r for losses.
- **Policy iteration on past trajectories:**
  - start from "always hold";
  - estimate each state's continuation value as the mean utility of the final result under the current policy;
  - exit when u(current) exceeds it and the state has at least 10 observations;
  - repeat 4 times.
- **Strictly online:** the policy for trades entered in month m is trained only on trades, from all six stocks, that
  exited before month m.

| Choice | Options |
|---|---|
| kappa | 0 / 2 |
| State | basic / basic + sector |

Gates as in Stage 30, kind "change". Trials counted: the ledger, plus the loop (AH–BK, 408), plus BL's 4.

## Result (2021–2023)

| Setting | Profit / trade | Win rate | Months of +5% | Losing months | Policy exits | P(all four) |
|---|---|---|---|---|---|---|
| Model Z (reference) | +2.13% | 94.6% | 7 / 9 / 10 | 2 / 0 / 0 | — | 0.56 |
| kappa 0, basic | +2.01% | 92.9% | 6 / 9 / 10 | 3 / 0 / 0 | 2 at −0.2% | 0.54 |
| kappa 0, sector | +1.43% | 85.7% | 4 / 7 / 8 | 3 / 1 / 0 | 11 at −0.4% | 0.31 |
| kappa 2, basic | +0.40% | 82.1% | 4 / 0 / 1 | 3 / 2 / 0 | 38 at +0.6% | 0.00 |
| kappa 2, sector | +0.68% | 73.2% | 4 / 3 / 6 | 3 / 4 / 2 | 24 at −0.2% | 0.04 |

- **The data say "hold".** With +3% targets and dips that recover, holding has the higher continuation value in almost
  every state. A risk-averse utility overrides that and sells the dips.
- **Gates:** none passed. Deflated Sharpe ratio 0.00–0.24.

## What it means

Optimal-stopping RL learns, correctly, that this strategy's trades should be held through dips. The one month that
breaks goal 4 cannot be learned from past trades that never saw a slide like it.
