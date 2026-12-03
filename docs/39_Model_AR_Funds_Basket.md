# Model AR: CNQ plus non-energy funds (GLD, TLT, SPY, HYG) (2026-12-03)

**Owner's choice (2026-12-03):** "data for non-energy stocks (GLD, TLT, SPY, HYG)" (data already on the Mac). The
goals are scored the same way on the combined trade list, as confirmed for Stage 45.

**Result: no setting passed.** The funds' months did move differently from CNQ's, but their own forecasts had no
skill, and their trades lost money.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run.

- Code: `src/stage47_funds_basket.py` (modes `others`, `select`).
- Results: `results/experiments/stage47_funds_basket.json`.

## Design (fixed before any result)

- **CNQ:** model Z, unchanged.
- **Funds:** the same campaign on each fund, with its own forecast. The forecast uses model R's features and
  walk-forward method, trained on the four funds together. Each fund also has its own price regime.
- **Target:** because these funds move much less than CNQ (median daily range: HYG 0.5%, GLD 0.9%, TLT 1.0%,
  SPY 1.2%), the family includes a target scaled to each fund's recent range: 1.25 × ATR20, clipped to 1.5–6%.
- **Stop and hold:** 15% stop, 60 sessions.
- **"Funds + refiners" group:** adds model AQ's refiner setting, unchanged.

| Choice | Options |
|---|---|
| Group | all four funds / GLD + TLT / SPY + HYG / all four funds + refiners |
| Fund engine | two buys / one buy |
| Fund regime filter | on / off |
| Fund target | +3% / scaled |

That makes 32 settings. The gates are as in Stage 45. Trials counted: the ledger, plus the loop (AH–AQ, 192), plus
AR's 32.

## Result (2021–2023)

**The funds' forecasts had no skill.** Their rank correlation with the next 20 sessions was GLD −0.06, TLT −0.21,
SPY −0.09 and HYG −0.05. For comparison: model R on CNQ about 0.3; refiners 0.12–0.19.

| Group (best setting) | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) | Funds' own trades |
|---|---|---|---|---|---|---|---|
| Model Z alone (reference) | 56 | +2.13% | 94.6% | 7 / 9 / 10 | −30 / +6 / +6 | 0.56 | — |
| Funds + refiners, one buy, regime, scaled | 256 | +1.10% | 85.2% | 8 / 7 / 8 | −53 / −10 / +1 | 0.37 | −0.33%, 73.5% |
| SPY + HYG, one buy, scaled | 114–116 | +1.05% | 82% | 5 / 5 / 9 | −29 / −6 / −6 | 0.27 | 0.0%, 70% |
| GLD + TLT, one buy, regime, scaled | 111 | +0.73% | 86.5% | 7 / 2 / 9 | −27 / −7.5 / +2.4 | 0.19 | −0.69%, 78.2% |
| All four funds, one buy, regime, scaled | 169 | +0.48% | 80.5% | 7 / 5 / 8 | −26 / −19 / −3 | 0.15 | −0.33%, 73.5% |

- **The funds' months were not tied to CNQ's.** Monthly correlation with CNQ was −0.06 to −0.27, the
  diversification Stage 45 lacked. But the fund trades lost money in 2022 in every setting (−0.5% to −3.0% a trade),
  when bonds, gold and stocks all fell as rates rose.
- **Scaled targets were better than +3%** for the funds (higher win rate), but still near break-even.
- **July 2021 stayed bad:** −19% to −60%, because the fund trades did not offset CNQ's −30%.
- **Overall:** best chance of a passing year 0.37 (Z 0.56); no setting held the floor; PBO 0.10.

## What it means

Independence alone is not enough: an added symbol also needs a forecast with skill. Model R's features are built
around oil and the energy sector, so on gold, Treasuries, the S&P 500 and high-yield bonds they forecast nothing.
A non-energy leg would need its own drivers (rates, the dollar, credit spreads, volatility) and its own model. That
is a different research project from extending model R.
