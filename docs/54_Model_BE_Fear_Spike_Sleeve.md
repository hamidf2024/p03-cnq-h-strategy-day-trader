# Model BE: a "buy the fear spike" sleeve in SPY (2026-12-03)

Field: volatility and investor fear. Whaley (2000) called the VIX the "investor fear gauge". Giot (2005) and Banerjee,
Doran and Peterson (2007) found that high or sharply rising implied volatility is followed by above-average stock-index
returns over the next weeks: a premium paid for bearing fear. The signal comes from the volatility market, not oil.

**Result: no setting passed.** The SPY trades came in different months from CNQ's (monthly correlation −0.18 to +0.01).
With the strictest signal they made only +0.2% to +0.6% a trade. Bought one day later, they lost −0.2% to −1.1%
a trade, so the small edge depended on buying at the spike's own close. The best chance of a passing year was 0.46,
against model Z's 0.56.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 36.

- Code: `src/stage61_fear_spike_sleeve.py`.
- Results: `results/experiments/stage61_fear_spike_sleeve.json`.

## Design (fixed before any result)

- **CNQ engine:** model Z or model AT, as in model BD.
- **Fear signal:** at the 15:50 price, VIXY's 5-session return is at or above the q quantile of its previous 250
  close-to-close 5-session returns.
- **Sleeve:** when the signal fires and no SPY sleeve trade is open, SPY is bought at that day's close.
- **Exit:** +3% target, stop S%, 60 sessions, checked on 5-minute bars.

| Choice | Options |
|---|---|
| CNQ engine | Z / AT |
| Signal quantile q | 0.90 / 0.80 |
| Stop S | 5% / 10% |

**Gates** as in Stage 49, adapted to one fund:

- B: the SPY trades make at least 1% a trade in every year.
- C: the SPY trades must make at least 1% a trade when bought one day later.
- D: the other buy pattern.

Trials counted: the ledger, plus the loop (AH–BD, 356), plus BE's 8.

## Result (2021–2023)

| Setting | Trades | Profit / trade | Win rate | Months of +5% | Worst months | P(all four) | SPY trades (bought next day) |
|---|---|---|---|---|---|---|---|
| Model Z alone (reference) | 56 | +2.13% | 94.6% | — | −30 in 2021 | 0.56 | — |
| Best: Z, q 0.90, stop 10% | 69 | +1.76% | 91.3% | 7 / 7 / 9 | −30 / −4 / −2.3 | 0.46 | 13 at +0.17% (−0.16%) |
| Z, q 0.90, stop 5% | 73 | +1.76% | 89.0% | 7 / 6 / 9 | −30 / −4 / +1.0 | 0.43 | 17 at +0.56% (−0.17%) |
| Z, q 0.80 | 70–79 | +1.45% to +1.63% | 85–90% | 5–6 / 5–7 / 8–9 | −30 / −0.7 to −4 / −2.3 to +1.0 | 0.23–0.41 | 14–23 at −0.2% to −0.4% (−0.7% to −1.1%) |
| AT engine (four settings) | 73–83 | +1.02% to +1.28% | 78–84% | 4–6 / 6–7 / 5–6 | −10 / −10 to −12 / −6.7 to −10 | 0.08–0.16 | as above |

- **The fear signal fired in different months from the CNQ trades** (monthly correlation about 0). It also did not
  come before July 2021, so that month stayed at −30% with model Z.
- **The edge was small and fragile.** The 2021 SPY trades made +3.0% a trade (q 0.90); 2022, a falling year with many
  fear spikes, lost −0.7% to −1.2% a trade.
- **Gates:** none passed. Deflated Sharpe ratio 0.04–0.26, PBO 0.50.

## What it means

Buying index fear is a well-documented premium, but over a few weeks it is worth well under 1% a trade on SPY. The
2022 bear market, with repeated fear spikes, shows its risk. Like model BD, it adds independent trades without adding
profit.
