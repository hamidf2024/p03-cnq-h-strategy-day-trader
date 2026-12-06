# Risk control, sizing, trade management, regimes and validation for a single-stock CNQ strategy with monthly goals

Scope note: the project trades CNQ on 5-minute bars with $1,000 per trade and 5% or 15% stops. The key failure is months where two buys both hit the 15% stop (-30% month). Goals: average trade >=1%, win rate >=50%, 8 of 12 months with average trade >1%, 8 months per year summing to >=+5%, at most 2 losing months, each >= -10%. Forecast rank IC is 0.15-0.3. 28 test runs used on the 2024-2026 holdout.
Two small Monte Carlo runs were made for this note (scripts in the session scratchpad; i.i.d. normal trade returns, 20,000 simulated years). Their outputs are labelled "[own simulation]". They are illustrations, not empirical evidence.

## Q1. Is "+5% in 8 of 12 months, <=2 losing months, none below -10%" attainable? (realistic evidence + arithmetic)

### Takeaway
The goal set implies a monthly Sharpe of roughly 1 (annualized about 3.3) on the sum of trade returns. That is very rare for a single-stock, long-only, low-breadth strategy. With 2-4 trades per month, even a true +1%/trade edge passes the full set of goals in only about 1-6% of years. The main lever is breadth: more independent trades per month at controlled risk per trade. Tighter or cleverer exits on two trades a month are not enough. Retail day-trading evidence is strongly negative overall.

### Cited Findings
- Brazil mini-index futures day traders, 2013-2015: of 1,551 who day-traded more than 300 days, 97% lost money. Only 1.1% earned more than the Brazilian minimum wage (US$16/day), and about 0.5% earned more than a bank teller's starting pay. The profitable share fell as time spent trading rose: 29.8% after one day versus 3.0% for those trading more than 300 days. — [Quantpedia summary of Chague, De-Losso, Giovannetti, "Day Trading for a Living?"](https://quantpedia.com/retail-day-trading-is-an-uphill-battle/); [SSRN/RePEc listing](https://ideas.repec.org/p/fgv/eesptd/525.html)
- Comparing strategies with noisy returns needs long samples. With means of 20% vs 10% and 10% volatility, A beats B with 95% confidence after 5 years. At 20% volatility it takes 157 years. — [MacLean, Thorp, Ziemba, "Good and bad properties of the Kelly criterion"](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)
- [own simulation] Each simulated year has 12 months of n trades at $1,000 each. The monthly result is the sum of trade % returns. A year "passes" if it has >=8 months at >=+5%, <=2 losing months and a worst month >= -10%. Per-trade mean is mu and per-trade standard deviation is sd.

  | trades/month | mu | sd | avg months >=+5% | avg losing months | P(year passes all) | monthly SR |
  |---|---|---|---|---|---|---|
  | 2 | 1.0 | 7.0 | 4.6 | 5.0 | 1.3% | 0.20 |
  | 4 | 1.0 | 7.0 | 5.7 | 4.7 | 2.6% | 0.28 |
  | 4 | 1.0 | 4.0 | 5.4 | 3.7 | 6.4% | 0.50 |
  | 8 | 1.0 | 4.0 | 7.2 | 2.9 | 21% | 0.71 |
  | 12 | 1.0 | 4.0 | 8.3 | 2.3 | 34% | 0.87 |
  | 12 | 1.0 | 2.5 | 9.5 | 1.0 | 83% | 1.39 |
  | 20 | 1.0 | 4.0 | 9.6 | 1.6 | 51% | 1.12 |
  | 20 | 1.0 | 7.0 | 8.2 | 3.1 | 9% | 0.64 (fails mostly on the -10% floor) |

### Inferences
- Analytic version, assuming normal monthly sums: <=2 losing months in 12 needs P(month<0) <=~0.17, so the monthly mean must be at least ~0.95 monthly standard deviations. That is a monthly Sharpe of ~0.95, or annualized ~3.3. Requiring >=8 months at >=+5% then pins the monthly mean at about 9-10% with a standard deviation of about 10%.
- Under the fundamental law (IR ~= IC x sqrt(breadth)), an annual IR near 3.3 with IC 0.2 needs about (3.3/0.2)^2 ~= 270 independent bets per year, or about 23 per month. IC 0.3 needs about 120 per year (~10 per month). A long-only subset of signals has a transfer coefficient below 1, so the real requirement is higher. The fundamental-law formula is standard Grinold & Kahn; no source was fetched for it in this session.
- The -30% double-stop month is a symptom of low breadth combined with large risk per trade. With 15% stops and 2 trades, a single bad regime week produces the worst case. The simulation shows sd per trade matters as much as count. 12 trades at sd 2.5% passes 83% of years; 12 trades at sd 4% passes 34%.
- The goal is realistic only if the system can generate about 8-20 roughly independent trades per month, each with risk per trade around 2.5-4% of the $1,000 unit and an edge of about +1%. On CNQ alone that probably means shorter holding periods and/or a short side and/or other instruments.

### Gaps
- No published study was found that reports the share of single-stock systematic strategies achieving ">=8 of 12 positive +5% months". The attainability judgement rests on the arithmetic above, not on direct empirical base rates.
- Barber, Lee, Liu, Odean (Taiwan day traders) figures were not retrieved in this session.

## Q2. Position sizing and bet sizing (Kelly, vol targeting, confidence sizing, CPPI / drawdown control, martingale, target-aware sizing)

### Takeaway
Sizing cannot create edge, but it shapes the monthly distribution. Volatility targeting reliably shrinks left tails for equities. Fractional Kelly trades growth for safety at a favourable rate. Grossman-Zhou drawdown control scales risk to the cushion above a moving floor. A profit-lock rule ("stop trading for the month after reaching +5%") is the single sizing rule that most directly raises the count of +5% months [own simulation]. It costs about half the annual total. Martingale-type doubling is contraindicated.

### Cited Findings
**Kelly / fractional Kelly**
- Blackjack example with a 2% edge (MacLean & Ziemba table):

  | Kelly fraction | P(double before halving) | Relative growth |
  |---|---|---|
  | 0.1 | 0.999 | 0.19 |
  | 0.5 | 0.89 | 0.75 |
  | 1.0 | 0.67 | 1.00 |
  | 1.5 | 0.56 | 0.75 |
  | 2.0 | 0.50 | 0.00 |

  — [MacLean, Thorp, Ziemba](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)
- Betting 2x Kelly in continuous time yields growth equal to the risk-free rate. Above that, growth turns negative. Full Kelly still produces bad paths: in a 700-bet simulation, half Kelly reached $100k only 0.1% of the time and full Kelly 16.6%. — [same](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)
- For lognormal assets, fractional Kelly with fraction alpha is equivalent to power utility with alpha = 1/(1-delta). Half Kelly corresponds to delta = -1. — [same](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)

**Volatility targeting**
- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison, Van Hemert (2018) studied 60+ assets. Vol scaling raised the US equity Sharpe ratio from 0.40 to 0.48-0.51 (1927-2017). Gains were negligible for currencies, commodities and most futures. For bonds, it reduced the Sharpe ratio over 1963-2017. It "consistently reduces the likelihood of extreme returns" and improved mean shortfall for almost all assets. Equity vol-of-vol fell from 4.6% to 1.8%. — [Harvey et al., "The Impact of Volatility Targeting"](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)
- Mechanism: the leverage effect, where returns and volatility are negatively correlated. It appears consistently only in risk assets (equities, credit). Vol scaling then adds time-series momentum. Momentum explains 45-60% of the cross-asset variation in Sharpe improvement. Turnover is about 5 round trips per year for fast estimators. Intraday vol estimates improved results slightly. — [same](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)

**Confidence-based bet sizing (Lopez de Prado, AFML ch.10)**
- Size is computed from the classifier probability p: z = (p - 1/K)/sqrt(p(1-p)) and size = 2*Phi(z) - 1. Size is then averaged across concurrently open bets, which keeps total exposure within +/-1, and discretised (e.g. in 0.05 steps) to suppress overtrading. A dynamic sigmoid form, size = x/sqrt(w + x^2), maps forecast-minus-price divergence to size. — [MQL5 implementation article of AFML ch.10](https://www.mql5.com/en/articles/21824); [O'Reilly AFML ch.10](https://www.oreilly.com/library/view/advances-in-financial/9781119482086/c10.xhtml)
- Without averaging, overlapping signals in an example summed to 1.78x the intended maximum exposure. No backtest P&L evidence was reported in that source. — [MQL5](https://www.mql5.com/en/articles/21824)

**Drawdown-control sizing (Grossman-Zhou 1993) vs CPPI**
- Under the constraint that wealth stays above a fixed fraction of its running maximum, the optimal policy invests in risky assets in proportion to the cushion (wealth minus the moving floor). Unlike CPPI, the floor ratchets up with new highs, so exposure is expected to fall at highs and rise near the floor. — [Grossman & Zhou abstract, Mathematical Finance 1993](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html)

**Monthly-target-aware rules [own simulation]**
- Setup: i.i.d. normal trades, 15% per-trade loss clip. "Lock" means stop trading for the rest of the month once the month's closed sum reaches >=+5%. "Floor" means stop after the sum reaches <= -6%.

  | n, mu, sd | rule | months >=+5% | losing months | P(year passes) | annual sum (%) |
  |---|---|---|---|---|---|
  | 8, 1, 4 | none | 7.3 | 2.9 | 22% | 96 |
  | 8, 1, 4 | lock +5% | 9.0 | 2.2 | 41% | 54 |
  | 8, 1, 4 | floor -6% | 6.8 | 3.8 | 14% | 83 |
  | 12, 1, 4 | none | 8.3 | 2.3 | 34% | 143 |
  | 12, 1, 4 | lock +5% | 10.1 | 1.5 | 53% | 64 |
  | 4, 1, 4 | lock +5% | 6.7 | 3.4 | 16% (vs 6%) | 37 (vs 48) |
  | 8, 1, 7 | floor -6% | 5.3 | 6.2 | 0.6% (vs 5%) | 68 |

### Inferences
- **Profit lock** is a material gap. It was not tested, whereas the loss budget was. It optimises exactly the counted metric: about +1.7 to +1.8 more +5% months per year and roughly double the pass probability, at about 40-55% of the total return. The trade-off is the user's call. Lock only needs closed trades, which matches the closed-loss budget already used.
- **Loss floors** (stop after X% down) hurt the losing-month count under i.i.d. returns, because they forbid recovery within the month. This is consistent with the project's experience that the -2% loss budget did not solve the problem. A floor helps only if losses cluster (serial correlation of trade outcomes within a month), and that should be measured directly.
- **Constant-dollar-risk sizing** is a large gap. Size each trade so the loss at the stop is a fixed amount (e.g. $40-50 = 4-5% of the $1,000 unit). Combine it with a volatility-scaled stop. A two-stop month is then capped near -10% by construction. This differs from the tested break-even pyramiding: it caps risk per trade, not just the second trade. It changes the "$1,000 per trade" convention, so the goal must be restated as monthly $ P&L / $1,000.
- **Kelly**: a rough continuous-Kelly estimate is mean/variance per trade. At +1% mean and 7% sd that gives f* ~= 0.01/0.0049 ~= 2x unit capital. So $1,000 per trade is already far below Kelly on a per-trade basis. Kelly is not the binding constraint; monthly drawdown limits are. Use fractional Kelly (<=0.5) only as a ceiling if leverage is ever added.
- **Vol targeting** should help CNQ's tails, since CNQ is an equity and the leverage effect applies. The documented gain is modest: about +0.1 Sharpe for equity indices, and little for commodities. Better use: scale the position so each trade has equal ex-ante risk, using intraday ATR or realized vol.
- **Martingale** (adding after losses) contradicts every drawdown result above and directly creates -30% months. Anti-martingale (the tested pyramiding) caps losses but lowers breadth, which is why +5% months fell.
- **Lopez de Prado sizing**: with IC 0.15-0.3, calibrated probabilities will mostly sit at 0.5-0.6, which maps to small sizes. This works best as meta-labeling: a secondary model decides whether to act on the primary signal and how much.

### Gaps
- No quantitative evidence was found that Lopez de Prado bet sizing improves monthly consistency. The source reports formulas only.
- Moreira & Muir (2017, "Volatility-Managed Portfolios") figures were not retrieved in this session. From background knowledge (unverified here), they report sizable alpha for vol-managed factor portfolios, with later critiques on out-of-sample implementability. The report writer should not quote numbers without verification.
- Carver's "Systematic Trading" / "Leveraged Trading" rules (e.g. forecast scaling to an average absolute value of 10 and a cap of 20; volatility targets; half-Kelly caps) were not verified in this session.

## Q3. Exit and trade management (trailing / ATR stops, break-even, scale-out, optimal stopping, triple barrier, time-of-day)

### Takeaway
Theory and evidence agree that stop-losses add value only when returns show momentum (positive autocorrelation) or when the stop reliably identifies a bad regime. For mean-reverting entries, stops lower expected return. Short-horizon stops (daily/weekly) had negative stopping premiums. Stops on momentum portfolios cut the worst months dramatically (max monthly loss from -49.8% to -17.4%). For mean-reverting setups, the optimal stop sits close to the exit and entry rules (Leung-Li), not at a fixed 15%.

### Cited Findings
- **Kaminski & Lo (2014):** under a random walk, the stopping premium is always <=0. Under AR(1) momentum, a stop adds return if rho >= pi/sigma (the per-period Sharpe). For annual SR 1, that means monthly autocorrelation of at least ~0.29. Under mean reversion, stops reduce return. In a two-regime model, the stop must identify the bad regime with accuracy p >= (mu1 - rf)/(mu1 - mu2). — [Kaminski & Lo, "When do stop-loss rules stop losses?", J. Financial Markets 2014 (MIT DSpace PDF)](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Empirically, on S&P 500 and 10-year note futures (1993-2011, daily), daily and weekly stop rules had negative stopping premiums over wide parameter ranges. Lookbacks longer than a month could be positive. A monthly stop example added about 1.5% per year in return, cut volatility about 5%, and raised the Sharpe ratio by up to 20%. S&P serial correlation alternated between momentum and mean-reversion periods. — [same](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- **Han, Zhou & Zhu (2016), momentum with a 15% stop, 1926-2013, gross of costs:** average monthly return rose from 0.99% to 1.93%. Monthly standard deviation fell from 6.01% to 4.61%. Monthly Sharpe rose from 0.17 to 0.40. Max monthly loss improved from -49.8% to -17.4%. A 10% stop gave Sharpe 0.50 and max monthly loss -15.4%. About 10-11% of positions were stopped per month, and turnover rose from 39% to 49% on the long side. — [CXO Advisory summary](https://www.cxoadvisory.com/technical-trading/stop-losses-to-avoid-stock-momentum-crashes/); critique at [Alpha Architect](https://alphaarchitect.com/taming-the-momentum-roller-coaster-fact-or-fiction/)
- **Leung & Li (2015), optimal mean-reversion trading on an OU process:** a higher (tighter) stop-loss makes it optimal to take profit earlier at a lower level. The optimal take-profit level strictly decreases as the stop level rises. The optimal entry region is a bounded band strictly above the stop: do not enter just above the stop. Higher exit costs raise the optimal exit level. In their example (stop 2 standard deviations below the mean, c = 0.05), entry was at 0.4978, exit at 0.5570 and stop at 0.4834. — [Leung & Li, arXiv 1411.5062](https://arxiv.org/pdf/1411.5062.pdf)

### Inferences
- **Diagnose the setup's autocorrelation regime first.** If CNQ entries are dip-buys (mean reversion), a 15% stop is mostly a disaster stop. Kaminski-Lo predicts it lowers expected return. Losses then come from regime breaks: two dip-buys in the same down-trend. The fix is to make the stop regime-aware (exit or skip when a trend regime is detected) or to replace the stop with defined-risk options (Q5). Tuning the stop distance is not the fix.
- **Leung-Li implies the entry should be conditional on distance to the stop.** Skipping entries within roughly 1 ATR of the stop level is a cheap, untested rule. If the stop is tightened, the take-profit should also be lowered, which raises win rate and supports the >=50% win-rate goal.
- **Han-Zhou-Zhu is the closest analogue to the project's 15% stop.** Even with stops, max monthly losses were about -15 to -17% on a diversified portfolio. A two-position single-stock book with 15% stops cannot be expected to stay above -10% without lower per-trade risk.
- **Untested exit variants worth one combined test**, as a pre-registered ensemble rather than a sweep:
  - ATR/chandelier trailing stop (e.g. 3 x ATR(14) from the highest close) instead of a fixed %.
  - Scale-out: half at +1R, the rest trailing. This raises win rate and lowers the variance of monthly sums.
  - Session/time-of-day exits for 5-minute strategies (flat by close, avoid the first 15-30 minutes).
- Break-even stops are already tested inside the pyramiding design.
- Triple-barrier tuning is mostly a labelling choice. Barriers set as multiples of rolling volatility, not fixed %, are the material change.

### Gaps
- No quantitative study of partial profit-taking (scale-out) effects on monthly P&L distributions was retrieved.
- No intraday-specific (5-minute) stop-loss study was retrieved. Kaminski-Lo's negative result for short-horizon stops is the closest evidence.
- Bertram (2010) closed-form first-passage results were not retrieved in this session.

## Q4. Regime and state methods not yet tested (GARCH vol regimes, Markov-switching AR, variance ratio / Hurst, oil-curve regime, clustering)

### Takeaway
The useful regime question for this project is narrow: "is CNQ currently trending or mean-reverting, and is volatility elevated?" Kaminski-Lo shows the value of stops flips sign with that state. Harvey et al. show equity volatility clusters with drawdowns. Direct evidence that these filters fix single-stock monthly P&L was not found. Regime filters already failed twice in the project (HMM, BOCPD), so the prior for another latent-state filter is low. Simple observable-state filters are the more defensible remaining option.

### Cited Findings
- S&P 500 serial correlation alternates between momentum and mean-reversion periods. The fitted two-regime model had a +22.3%/yr mean (10.3% vol) state and a -39.0%/yr mean (33.0% vol) state. A stop helps only if it identifies the bad state with sufficient accuracy. — [Kaminski & Lo](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)
- Equities show a leverage effect (falling prices with rising vol). Inverse-vol scaling cut the probability of extreme returns across 60+ assets. — [Harvey et al. 2018](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)
- The bad regime is high-vol and negative-mean. The required detection accuracy falls as the gap between regime means widens. — [Kaminski & Lo](https://dspace.mit.edu/bitstream/handle/1721.1/114876/Lo_When%20Do%20Stop-Loss.pdf)

### Inferences
- **Ranked regime methods for this project:**
  1. Observable volatility state, e.g. GARCH(1,1) or realized-vol percentile on daily CNQ and/or OVX/XLE vol: reduce size or skip in the top vol quintile. Evidence in Harvey et al. is consistent. It is cheap and has few parameters.
  2. Trend/mean-reversion detector (variance ratio over 5-20 days, rolling lag-1 autocorrelation, or Hurst) used to switch exit logic, not entries. Tight stops plus trailing exits in a trend regime, and wider or no stops with option protection in a mean-reversion regime. This is the direct application of Kaminski-Lo's condition.
  3. Oil-curve state (WTI/WCS front-month vs 6-12-month spread: backwardation vs contango) as a slow macro filter for long-only oil-producer exposure. It is plausible but unverified for CNQ intraday.
  4. Markov-switching AR and clustering (k-means/GMM on vol, trend and correlation features) are close cousins of the already-failed HMM. Low priority unless materially different features are used.
- Regime filters reduce the number of trades, which works against breadth (Q1). Any filter must be judged on the full monthly scorecard, not on win rate alone.

### Gaps
- No peer-reviewed numbers were retrieved for GARCH- or variance-ratio-filtered single-stock day-trading strategies, or for oil-curve regimes applied to oil equities. These are left as hypotheses to test.

## Q5. Options overlays as risk tools (protective puts, collars, defined-risk spreads)

### Takeaway
A long put (or long call spread instead of stock) caps the loss of each trade exactly and is gap-proof. That is precisely what the -30% double-stop month needs. With CNQ implied volatility around 35%, a 1-month put 15% out of the money costs only a few tenths of a percent of notional, while a 10% OTM put costs about 0.7-1%. Costs scale steeply as the strike approaches the money.

### Cited Findings
- CNQ 30-day implied volatility (calls) was 34.9% on 2026-12-01. 30-day historical volatility was 39.9%. — [AlphaQuery CNQ IV](https://www.alphaquery.com/stock/CNQ/volatility-option-statistics/30-day/iv-call)
- Other CNQ IV and skew data sources: [FlashAlpha CNQ IV](https://flashalpha.com/stock/cnq/iv), [FlashAlpha skew](https://flashalpha.com/stock/cnq/skew), [OptionCharts CNQ](https://optioncharts.io/options/CNQ)

### Inferences
- Black-Scholes, my own calculation, assuming IV 35%, r ~0, 1-month expiry and no skew:

  | Strike | Approx. put cost (% of stock notional) |
  |---|---|
  | ATM | ~4.0% |
  | 10% OTM | ~0.7% |
  | 15% OTM | ~0.2% |

  Put skew makes real OTM puts more expensive, plausibly 1.5-2x these, plus bid-ask spreads. For a $1,000 position (~20-25 CNQ shares), contract granularity (100 shares) is a practical problem. The overlay only works at larger size, or by trading call spreads instead of stock.
- **Defined-risk replacement**: buying a call spread instead of stock makes the maximum loss equal the premium. That gives an exact -X% per-trade cap without whipsaw from intraday stop hits. It addresses Kaminski-Lo's point that stops hurt mean-reverting entries: a put lets the trade survive the dip.
- **Collars** (sell an OTM call to finance the put) cap upside. They suit a +1% per-trade target only if the call strike sits well above the typical take-profit.
- For 5-minute intraday holds, options are inefficient (spread cost relative to a ~1% target). The overlay fits the multi-day / 60-session holds.

### Gaps
- Actual CNQ option bid-ask spreads, open interest by strike, and historical IV over 2020-2026 were not retrieved. A real cost study needs historical option chains (e.g. ORATS, OptionMetrics, CBOE DataShop).

## Q6. Multi-strategy combination and diversification (fundamental law, uncorrelated signals, ensembles, rotation, other instruments)

### Takeaway
Breadth is the dominant lever for monthly consistency (Q1). Because oil stocks are too correlated, extra breadth must come from:
- different horizons on CNQ (intraday vs swing);
- a short side;
- uncorrelated instruments outside energy.

Adding more oil names will not supply it. Combining roughly uncorrelated return streams reduces monthly variance by ~1/sqrt(k) at constant mean per stream.

### Cited Findings
- More bets at the same edge raise monthly Sharpe roughly with sqrt(n). Monthly SR is 0.28 at 4 trades/month vs 0.64 at 20 (mu 1, sd 7), and 0.50 vs 1.12 at sd 4. [own simulation, table in Q1]
- Volatility scaling at the portfolio level of a balanced (multi-asset) portfolio gave a further Sharpe gain on top of asset-level scaling. — [Harvey et al. 2018](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf)

### Inferences
- Fundamental law: with IC 0.2, about 120 independent bets per year gives IR ~2.2 and about 270 gives ~3.3. Two CNQ buys in the same week are not independent, so effective breadth is much lower than the raw trade count.
- **Concrete sources of breadth, ranked:**
  1. A second, mechanically different CNQ strategy with low P&L correlation to the first, e.g. intraday mean reversion flat by close alongside the swing setup.
  2. Allowing shorts or inverse exposure on the same signal. Down-leg months that currently produce -30% could become positive.
  3. The same signal family on non-energy liquid names or ETFs (gold miners, financials, broad index) only if peer robustness holds.
  4. Ensembles of exit rules, which lower variance but add little breadth.
- Strategy rotation (choosing the best recent strategy) is itself a selection procedure. It must be counted in multiple-testing control (Q7).

### Gaps
- No source was retrieved quantifying CNQ's correlation with non-energy assets, or ensemble-of-exits results.

## Q7. Validation and overfitting control (DSR, PBO/CSCV, CPCV, White RC / Hansen SPA, FDR, MinBTL, forward testing)

### Takeaway
With 28 test-set runs already spent, the 2024-2026 holdout is no longer a clean out-of-sample test. Selection bias must be explicitly deflated. Bailey et al. show that on 5 years of daily data no more than about 45 strategy variations should be tried. Their CSCV examples show pure-noise strategies with in-sample Sharpe above 1 have PBO of about 55%. Use PBO/CSCV on the train period and the Deflated Sharpe Ratio with N = all trials. Then use a pre-registered paper-trading period as the genuine final test.

### Cited Findings
- **PBO** is the probability that the in-sample-best configuration ranks below the median out-of-sample. It is computed by CSCV: split the T x N performance matrix into S blocks, train on all C(S, S/2) half-combinations and test on the complement. S = 16 gives 12,780 combinations with estimation error below 0.01. Suggested rule of thumb: reject if PBO > 0.05. — [Bailey, Borwein, Lopez de Prado, Zhu, "The Probability of Backtest Overfitting"](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf)
- PBO examples:
  - A real backtest with all in-sample Sharpe ratios between 1 and 3 had 78% of out-of-sample Sharpe ratios negative and PBO 74%.
  - A random-walk seasonal strategy (about 4 years daily, no true effect) had an optimal in-sample Sharpe of 1.27 and PBO of about 55%.
  - With a planted real effect, PBO was about 13%.

  N must be well above 10 to detect PBO < 0.1. Avoid hold-outs with fewer than 1,000 observations. — [same](https://escholarship.org/content/qt4w1110bb/qt4w1110bb.pdf)
- With five years of daily data, "no more than 45 variations of a strategy should be tried", or a Sharpe of 1.0 or more is likely by chance. Their example had an in-sample SR of 1.59 and an out-of-sample SR of -0.18. — [Bailey, Borwein, Lopez de Prado, Zhu, "Pseudo-Mathematics and Financial Charlatanism"](https://escholarship.org/content/qt4hn4t174/qt4hn4t174_noSplash_2bb6c5b6dbbb66bcadbc3d0a05e3af6b.pdf)
- The Deflated Sharpe Ratio corrects for selection bias across trials, backtest overfitting and non-normality (skew, kurtosis). — [Bailey & Lopez de Prado, SSRN 2460551](https://papers.ssrn.com/abstract=2460551)
- Harvey, Liu & Zhu argue that, given hundreds of tested factors, a new factor needs a t-ratio greater than 3.0 rather than 2.0. — [NBER w20592](https://nber.org/papers/w20592)
- With noisy strategies, telling a 20%-mean strategy from a 10%-mean one takes 157 years at 20% volatility. Short forward tests cannot confirm modest edges. — [MacLean, Thorp, Ziemba](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)

### Inferences
- **The 28 test runs are 28 trials on the holdout.** Each look leaks information. Reporting the best of 28 without deflation is the selection bias DSR and PBO are built to remove. Recommended protocol:
  1. Freeze the holdout: no more design changes based on 2024-2026.
  2. Compute DSR for the chosen design with N = total distinct configurations tried (train and test), using the skew and kurtosis of trade returns.
  3. Run CSCV/PBO on 2020-2023 across the whole grid of configurations that were tried.
  4. Use combinatorial purged CV, with purge and embargo matching the 60-session holding period. It yields a distribution of monthly-goal pass rates, not a single path.
  5. Run White's Reality Check / Hansen SPA (stationary bootstrap) of the chosen rule against the family of tried rules, or Benjamini-Hochberg FDR at 10% on per-rule p-values.
- **Expected max Sharpe under the null grows with the number of trials.** After about 28-45 trials on 2-3 years of test data, an apparent annual Sharpe near 1 is consistent with zero skill. The monthly goals require far more (~3.3), so any design that "passes" on the holdout after many looks should be presumed overfit until forward-tested.
- **Forward / paper protocol:** pre-register the rule, sizing and goal metrics, and set a minimum of 12 months (the goal is defined per year). With only 12 monthly observations, the pass/fail verdict on "8 of 12" has large sampling error. Even a strategy whose true pass probability is 50% fails half the time. Report the binomial confidence interval of the pass rate, not a single year.
- **Monthly-goal-specific statistic:** bootstrap months (block bootstrap of trade sequences, preserving within-month clustering) to estimate P(year passes) with a confidence interval. Compare it with the i.i.d. simulation above to quantify how much clustering of stops worsens the goal.

### Gaps
- The exact MinBTL formula and the expected-maximum-Sharpe formula were not retrieved in this session (both are in Bailey et al. 2014, Notices of the AMS, and Bailey & Lopez de Prado 2014). Neither were Hansen SPA, CPCV or minimum-track-record-length numeric examples.

## Ranked gap list: methods NOT in the tested list, by likely impact on "8 months >= +5%, <= 2 losing months >= -10%"

Ranking is my judgement, combining the evidence above with the [own simulation] results.

1. **More breadth: more independent trades per month.** This means a second low-correlation CNQ strategy (different horizon), a short side, and non-energy instruments. It is the only lever that raises monthly Sharpe roughly with sqrt(n) (Q1, Q6). It is not in the tested list; the peer work was oil-only.
2. **Constant-risk-per-trade sizing with volatility-scaled (ATR) stops.** Size each trade so the stop-out loss is a fixed ~4-5% of the $1,000 unit. A two-stop month then cannot fall below about -10%, and per-trade sd drops, which the simulation shows matters as much as count. This is distinct from the tested fixed-% stops and pyramiding.
3. **Profit-lock rule: stop trading for the month after closed P&L reaches +5%.** In simulation it raised months >=+5% by about 1.7 per year and roughly doubled the pass rate, at about 40-55% of total return. Not tested; only the loss budget was.
4. **Defined-risk options in place of stock or stops** (long call spreads, or a protective put about 10-15% OTM, roughly 0.2-1% per month at 35% IV before skew). The per-trade loss cap is gap-proof with no whipsaw. Not tested.
5. **Regime-dependent exit logic** (variance ratio / autocorrelation / Hurst switch between trend and mean-reversion exits) plus a no-entry zone near the stop (Leung-Li). This applies Kaminski-Lo's condition directly. Distinct from the tested HMM/BOCPD entry filters.
6. **Scale-out / partial profit-taking with a trailing remainder (chandelier/ATR).** It raises win rate and lowers the variance of monthly sums. Not tested; break-even exists only inside pyramiding.
7. **Volatility-state sizing** (GARCH or realized-vol percentile; inverse-vol position size). There is consistent evidence of left-tail reduction in equities (Harvey et al.), with modest Sharpe gains.
8. **Meta-labeling / Lopez de Prado probability-based bet sizing.** It may raise win rate and average trade, but tends to cut breadth. Calibration matters at IC 0.15-0.3.
9. **Grossman-Zhou cushion sizing within the month** (exposure proportional to the distance above the monthly floor). It partially overlaps the tested MPC-with-floor and loss budget, but works through sizing rather than exits. Under i.i.d. trades, floors reduced pass rates in simulation.
10. **Oil-curve (backwardation/contango) macro regime filter.** Plausible for an oil producer, but no evidence was found. Slow signal, few observations.
11. **Ensembles of exit rules and strategy rotation.** These smooth P&L modestly and add selection risk.
12. **Kelly / fractional Kelly.** Not binding at the current size; useful only as a leverage ceiling.
13. **Martingale / averaging down.** Expected to make the -30% month problem worse. Do not test.

**Validation gaps, needed regardless of which method is chosen:**
- Deflated Sharpe with N = all trials.
- PBO via CSCV on the train grid.
- Combinatorial purged CV with embargo of at least 60 sessions.
- Hansen SPA or FDR control across the 28+ holdout looks.
- A pre-registered 12-month paper-trading period, with the holdout declared spent.
