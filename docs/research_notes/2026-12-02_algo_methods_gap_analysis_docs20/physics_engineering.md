# Physics-, Mathematics- and Engineering-Inspired Trading Methods: Catalogue and Gap Analysis for CNQ 5-min Day Trading

Scope note for the report writer: these notes cover econophysics, signal processing, stochastic processes, information theory, control, chaos and topology methods, judged for one stock (CNQ, 5-minute OHLCV, 2020-2026) plus 25 related instruments. The bar is high: an average trade of at least 1%, a win rate of at least 50%, and monthly consistency targets, with a single out-of-sample test on 2024-2026. Research budget: about 18 tool calls. The papers listed under each heading were fetched or found in this session. Where I give background on a method without a fetched source, it is marked "background (not verified this session)" and is not a cited finding. Methods the project has already tested are named as such and are not proposed again as new.

---

## 1. Signal processing: EMD/EEMD/CEEMDAN, Hilbert-Huang, SSA, Fourier/Ehlers cycle analysis, adaptive filters (KAMA, Ehlers), VMD, wavelet coherence with oil

### Takeaway
The headline evidence for decomposition methods (EMD, CEEMDAN, SSA, VMD, wavelets) has a basic flaw. Most papers decompose the whole series before splitting train and test, which leaks future information. When decomposition is done causally, the gains "shrink or disappear", and the models do slightly worse than a plain LSTM. Adaptive filters and Ehlers cycle tools are mostly practitioner material with no rigorous out-of-sample evidence. The broader literature on technical rules shows in-sample edge vanishing out-of-sample once costs are included.

### Cited Findings
- **Decomposition leakage (the key finding for this whole family).** Jiang, Wu & Chen, "Revisiting the Efficacy of Signal Decomposition in AI-based Time Series Prediction", show that decomposing the full series before the train/test split leaks future values into the inputs.
  - With causal decomposition, using only past data at each step, EMD, DWT and SSA models all perform "slightly worse than vanilla LSTM". Leaked versus non-leaked differences were significant at p < 0.001.
  - Example: LSTM+EMD wind-speed MAPE was 11.50 with leakage, 24.09 without, against 22.92 for a plain LSTM.
  - SSA showed "the most serious leakage problem", with errors cut by up to more than 90% under leakage (91.4% on one dataset).
  - The leak comes mainly from the high-frequency components, especially the first IMF, which "encode information about upcoming peaks and valleys".
  - The datasets were not financial (weather and energy), and CEEMDAN and VMD were not tested. The authors say the issue applies to "most signal decomposition methods". — [arXiv 2405.06986](https://arxiv.org/pdf/2405.06986v1.pdf)
- **Typical uncritical CEEMDAN stock papers.** "2LE-CEEMDAN" stock denoising (PMC 2024) is an example of the decomposition-plus-deep-learning genre that reports accuracy gains on stock series. The leakage critique above applies whenever decomposition precedes the split. — [PMC10909190](https://pmc.ncbi.nlm.nih.gov/articles/PMC10909190/)
- **SSA plus LSTM.** A 2026 arXiv paper couples SSA with a volatility-adaptive LSTM for stock price forecasting, in the same genre. The abstract alone does not show whether its SSA is causal. — [arXiv 2610.24384](https://arxiv.org/pdf/2610.24384)
- **VMD leakage awareness is growing.**
  - "VMDNet: Temporal Leakage-Free Variational Mode Decomposition" (electricity demand) exists specifically to fix leakage in VMD forecasting. — [arXiv 2509.15394](https://arxiv.org/pdf/2509.15394)
  - "Deep Learning-Based Financial Time Series Forecasting via Sliding Window and VMD" applies VMD inside a sliding window. — [arXiv 2508.12565](https://arxiv.org/html/2508.12565v2)
  - An MQL5 practitioner article, "Variational Mode Decomposition: Building the Solver, and Measuring What Hindsight Buys", explicitly measures how much of VMD's apparent edge comes from hindsight. — [MQL5 article 24045](https://www.mql5.com/en/articles/24045)
- **SSA in commodity seasonal trading.** An arXiv paper evaluates "Seasonal Trading in Commodity Futures: Evidence from Regression and Singular Spectrum Signals". It covers seasonal, daily or monthly horizons, not intraday. Detailed numbers were not fetched. — [arXiv 2609.12227](https://arxiv.org/pdf/2609.12227)
- **"Remarks on Singular Spectrum Analysis Applied to Trading Strategies Design"** exists as a paper on SSA-based strategy design. Contents were not fetched. — [AMiner](https://www.aminer.org/pub/5ff881b891e011c83266da75/remarks-on-singular-spectrum-analysis-applied-to-trading-strategies-design)
- **Ehlers cycle tools.**
  - Ehlers' own technical papers (MESA, Hilbert dominant cycle, MAMA/FAMA, Super Smoother and others) are published on his website. They are practitioner articles, not peer-reviewed out-of-sample studies. — [MESA Software technical papers](https://mesasoftware.com/TechnicalArticles.htm)
  - Current implementations are found mainly in retail venues such as MQL5 and TradingView: [MQL5 DSP for Traders Part 2](https://www.mql5.com/en/articles/23444), [TradingView MESA Adaptive Cycle Engine](https://www.tradingview.com/script/aSPpoUqP-MESA-Adaptive-Cycle-Engine-MarkitTick/).
  - I found no peer-reviewed out-of-sample test of MAMA or Hilbert cycle-period trading with costs.
- **Out-of-sample decay of technical (moving-average-family) rules.**
  - A study in Financial Markets and Portfolio Management (2023) tested the Sullivan-Timmermann-White universe of 6,406 rules, including 2,049 moving-average rules, on 41 stock indices. In-sample excess Sharpe ratios were mostly above 1.
  - Out-of-sample results were "mostly insignificant at zero cost". At 50 bp, equal-weighted excess Sharpe ratios were −0.315 (developed), −0.507 (emerging) and −0.385 (all markets).
  - Predictability "nearly disappear[ed] in developed markets after the early 2000s".
  - Adaptive moving averages (KAMA, MAMA and similar) were not tested. — [Springer FMPM s11408-023-00433-2](https://link.springer.com/10.1007/s11408-023-00433-2)
- **Data-snooping baseline.** Sullivan, Timmermann & White's Reality-Check framework for technical rules is the standard correction for searching over many rule variants. — [Sullivan, Timmermann, White](https://bashtage.github.io/kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf)

### Inferences
- **How each would generate a signal for CNQ:**
  - **EMD/CEEMDAN/VMD/SSA:** run a causal, rolling decomposition over the last N 5-minute bars. Use the reconstructed trend slope as a direction filter, and the residual or high-frequency component's z-score as a dip-buy trigger. This is close to the Haar à-trous wavelet decomposition the project already tested; the main difference is that the bases are data-adaptive.
  - **Hilbert-Huang:** take the instantaneous phase of a causal IMF and enter near the cycle trough.
  - **Ehlers Hilbert dominant cycle:** estimate the dominant period, then set lookbacks (RSI, channel length, hold time) adaptively to it.
  - **KAMA/MAMA/Super Smoother:** low-lag trend filters for trend-continuation entries.
  - **Wavelet coherence with oil:** take long CNQ positions only when CNQ-USO/XLE coherence at the 30-120 minute scale is high and oil leads. This substantially overlaps the project's tested transfer entropy and wavelet work.
- **Endpoint effects and causality.** Every decomposition method suffers endpoint effects at the most recent bar, which is the only one that matters for trading. If the project tests these, it must recompute the decomposition at each bar using only past data. Any EMD/SSA result computed on the full series is almost certainly inflated.
- **Expected value is modest.** The project's Haar à-trous test already spans much of this territory. EMD/SSA/VMD are "materially different" mainly in having adaptive bases, so they are worth at most one causal test as a regime or trend filter, not as a standalone alpha source.
- **Ehlers and adaptive MAs are cheap to test but unlikely to change much.** They reshape lag and noise trade-offs in trend filters. Evidence that trend filters alone deliver a 1% average per trade on 5-minute equity bars after costs is absent. The FMPM evidence suggests generic rules decay out-of-sample.

### Gaps
- No peer-reviewed, cost-inclusive, causal out-of-sample backtest of EMD/CEEMDAN/VMD/SSA on intraday single-stock data was found.
- No academic out-of-sample test of Ehlers MAMA or Hilbert cycle trading was found, only vendor and retail material.
- No out-of-sample evidence was found for wavelet coherence with oil as a trading signal (equity-oil coherence papers are descriptive). Not searched in depth.
- No academic out-of-sample comparison of KAMA against an SMA was retrieved. Some podcast/blog summaries exist ("Adaptive Moving Averages and Market Timing") but were not verified.

---

## 2. Stochastic processes and statistics: fBm/ARFIMA, Lévy/jump-diffusion, regime-switching OU, Heston filtering, particle filters, MF-DFA, LPPLS, EVT, copulas, time-varying cointegration

### Takeaway
Most of these are descriptive or risk models, not intraday signal generators. LPPLS is designed for multi-week to multi-month bubbles and has weak, contested out-of-sample validation. MF-DFA trading papers are largely in-sample and ignore costs. The most practically useful items for this project are risk and sizing tools: EVT for stops and tail risk, Leung & Li-style optimal stopping (already largely covered by the project's OU and first-passage tests), and possibly copula or tail-dependence conditioning on oil.

### Cited Findings
- **LPPLS validation is weak.** A verification-and-validation study of LPPL fitting used 565 simulations from a chaotic agent-based (ABCDE) model.
  - The phase-transition fitting algorithm had errors "about two orders of magnitude larger" than the subordinated algorithm.
  - For the subordinated algorithm, forecast error for the critical time did not improve significantly as the estimation window approached the event (adjusted p-values 0.98, 0.35, 0.81).
  - The study reports no hit rates or false-alarm rates. The author notes the simulated critical points are extreme compared with real crashes, so the results may not transfer to real markets. — [arXiv 2106.05116](https://ar5iv.labs.arxiv.org/html/2106.05116)
- **Further LPPL literature.** These papers were found but not fetched; their conclusions are not verified here.
  - "Testing for financial crashes using the Log Periodic Power Law model" (Brée & Joseph): [arXiv 1002.1010](https://ar5iv.arxiv.org/html/1002.1010)
  - Real-time LPPLS for Bitcoin bubble crashes: [arXiv 1905.09647](https://arxiv.org/pdf/1905.09647)
  - Sornette group's analysis "The 2020 Global Stock Market Crash: Endogenous or Exogenous?": [arXiv 2101.00327](https://arxiv.org/pdf/2101.00327)
- **MF-DFA papers are largely in-sample and cost-free.** "Research on Optimal Portfolio Based on Multifractal Features" (Li, 2024) replaces covariance with a multifractal detrended cross-correlation function on Chinese indices (2015-2023).
  - It reports beating mean-variance in 77.8-88.9% of subperiod cases.
  - These are model expected returns, not realised trading returns. There is no clear out-of-sample split and no transaction costs. — [arXiv 2411.15712](https://www.arxiv.org/pdf/2411.15712)
- **Fractal/multifractal descriptive literature.** Examples are the Fractal Markets Hypothesis applied to the global financial crisis ([arXiv 1203.4979](https://arxiv.org/pdf/1203.4979)) and the components of empirical multifractality in returns ([arXiv 0908.1089](https://arxiv.org/pdf/0908.1089)). These are descriptive, not trading tests.
- **Leung & Li, optimal mean reversion trading with transaction costs and stop-loss exit.**
  - The paper solves the optimal entry and exit problem for an OU spread as an optimal double-stopping problem, including transaction costs and a stop-loss.
  - Per the paper's abstract, the optimal entry region is a bounded price interval strictly above the stop-loss. A higher stop-loss leads to earlier liquidation at a lower take-profit level.
  - It is a theoretical/analytical paper; there is no empirical out-of-sample trading performance to cite. — [arXiv 1411.5062](https://arxiv.org/pdf/1411.5062.pdf)
  - Related: [Optimal Mean-Reverting Spread Trading: Nonlinear Integral Equation Approach, arXiv 1701.00875](https://arxiv.org/pdf/1701.00875)
- **Singular stochastic control for pairs trading with proportional costs.** Optimal no-trade bands for a mean-reverting spread. — [arXiv 1911.10450](https://arxiv.org/pdf/1911.10450)

### Inferences
- **Signal mechanics for CNQ:**
  - **ARFIMA/fBm:** test for a fractional d in 5-minute returns. Returns usually show little long memory in the mean; volatility does. This overlaps the project's Hurst test and is not materially new.
  - **Lévy/jump-diffusion (background, not verified this session):** separate jumps from diffusion and fade or follow post-jump drift. This overlaps the project's realised-volatility and jumps test.
  - **Regime-switching OU:** OU parameters conditioned on HMM states. This is a combination of two tested methods (OU spring and HMM). It is only materially different if the regimes are estimated jointly with the reversion speed.
  - **Heston/stochastic-volatility filtering and particle filters (background):** filter latent volatility or drift from 5-minute bars and use filtered volatility to scale stops and targets. This is incremental over realised volatility and the Kalman filter, both already tested. A particle filter would only add value for strongly non-Gaussian state models.
  - **MF-DFA:** use rolling multifractal spectrum width as a regime filter, trading only in "narrow-spectrum" calm regimes. This overlaps the Hurst test and has weak evidence.
  - **LPPLS:** fit daily CNQ or XLE closes to detect super-exponential bubble or anti-bubble regimes and avoid long dips during a "crash hazard" state. Its natural horizon is weeks to months, so it is a slow macro filter at best and irrelevant to 5-minute entries.
  - **EVT (background):** fit a generalised Pareto distribution to 5-minute or intraday loss tails to set stop distances and position size, so that the project's constraint of no month worse than −10% holds at a chosen confidence. This is a risk tool, not alpha.
  - **Copulas for oil-CNQ (background):** estimate time-varying lower and upper tail dependence between CNQ and USO/XLE returns, and enter dip-buys only when CNQ's drop is "excess" relative to the conditional copula quantile given oil's move. This is materially different from the tested linear Kalman beta because it targets asymmetry in the tails.
  - **Time-varying cointegration (background):** a rolling or Kalman-estimated cointegrating vector between CNQ and a basket (SU, CVE, IMO, XLE), trading the residual. This partially overlaps the tested "Kalman time-varying beta vs oil and sector". It is materially different only if it uses a multi-asset basket with formal cointegration testing and residual half-life gating.
- **Fit with the project's goals.** A 1% average per trade on a 5-minute intraday stock requires capturing roughly multi-hour swings. Optimal-stopping results (Leung & Li) say that costs and stops narrow the profitable entry band. That cuts trade count and makes the "8 of 12 months" consistency target harder.

### Gaps
- I found no out-of-sample, cost-inclusive evidence for copula-conditioned or tail-dependence entry rules in oil equities. The literature located was descriptive; not deeply searched.
- No empirical out-of-sample trading results for Leung & Li-type optimal OU stopping on real equities were located.
- I found no true out-of-sample hit-rate or false-alarm statistics for LPPLS on single stocks. The Sornette group's own "Financial Crisis Observatory" claims were not verified in this session.
- No sources were fetched for Heston or particle-filter trading, ARFIMA trading, EVT stop-setting or time-varying cointegration with numbers. The descriptions above are background only.

---

## 3. Information theory and complexity: sample/approximate entropy, Lempel-Ziv, mutual information, causal discovery (PCMCI, nonlinear Granger, CCM), RMT filtering, minimum spanning trees

### Takeaway
With 26 instruments, random matrix theory (designed for N in the hundreds) has little noise to remove. MST and correlation networks are descriptive. Entropy measures overlap the permutation entropy and transfer entropy already tested. Causal-discovery tools (PCMCI, CCM) are mainly a more rigorous way to find lead-lag structure that transfer entropy already probes. None has credible intraday single-stock trading evidence.

### Cited Findings
- **RMT filtering is aimed at large-N portfolio covariance.** "Random matrix theory filters in portfolio optimisation: a stability and risk assessment" (Daly, Crane & Ruskin, Physica A) evaluates RMT eigenvalue filtering for covariance estimation in portfolio construction. It is about risk estimation, not timing signals. — [DORAS DCU](https://doras.dcu.ie/14853/1/Physica_A_paper_JustinDaly.pdf)
- **Mesoscopic correlation structure.** Mesoscopic (community) structure of the stock market for portfolio optimisation is another large-universe portfolio application. — [arXiv 2112.06544](https://arxiv.org/pdf/2112.06544)
- **Graph clustering of correlation structure** (US equities, 2024) is used for multi-pair statistical arbitrage. This again requires a large universe. — [arXiv 2406.10695](https://arxiv.org/pdf/2406.10695)
- **Recurrence-network and mutual-information early warnings are in-sample.** Song & Li (EPJ Data Science 2024) used 5-minute returns of 56 SSE and 44 S&P 500 stocks. They detected changepoints in multiplex recurrence-network average mutual information to warn of extreme index moves.
  - China's warnings came about one month before events. Two Chinese and five US extreme events were missed.
  - The authors describe their test as "more like the result of an in-sample test". No AUC or false-alarm rate is reported. — [EPJ Data Science s13688-024-00457-2](https://link.springer.com/article/10.1140/epjds/s13688-024-00457-2)

### Inferences
- **Signal mechanics:**
  - **Sample entropy, approximate entropy and Lempel-Ziv complexity:** compute a rolling measure on 5-minute returns and trade mean reversion when complexity is high (noise) and trend when it is low. These are near-substitutes for the permutation entropy already tested, so the expected incremental information is low.
  - **Mutual information:** a nonlinear lead-lag test between oil/XLE and CNQ, a near-substitute for transfer entropy (tested).
  - **PCMCI/CCM:** run on the 26-symbol panel to identify which instruments causally lead CNQ at 5-30 minute lags, then use only those as features. This is a feature-selection step, not a strategy. CCM assumes deterministic coupled dynamics, which is a poor fit for noisy returns.
  - **RMT/MST:** with N=26 and about 78 five-minute bars a day, a rolling window of a few days gives T/N of about 10-20. The leading eigenvalue (market mode) and an "absorption ratio" could serve as a risk-on/off or contagion filter, avoiding dip-buys when the first eigenvalue's share spikes (correlation-1 days). This is a cheap regime feature, not alpha.

### Gaps
- No out-of-sample trading evidence was found for sample entropy, Lempel-Ziv, PCMCI or CCM applied to single-stock intraday trading. These were not searched individually because of the budget.
- No study was located that applies RMT or MST to a small (about 25-asset) cross-asset universe for timing a single stock.

---

## 4. Control and optimisation: optimal stopping, stochastic optimal control (Avellaneda-Stoikov, Merton), dynamic programming exits, robust control, Kelly as control, sliding-mode/PID position control

### Takeaway
Optimal stopping and stochastic control give principled exits and sizing for a given signal model, but they cannot create edge. The project has already tested first-passage targets, optimal dip timing and model-predictive control exits. Avellaneda-Stoikov is a market-making (liquidity-providing, quote-setting) model and does not fit a bar-based directional strategy. Kelly or fractional-Kelly sizing affects monthly sums and drawdowns, not the per-trade average or win rate. PID and sliding-mode "position control" have no credible finance evidence.

### Cited Findings
- **Optimal OU entry/exit with costs and stop-loss** is the analytical benchmark for mean-reversion entry and exit thresholds (Leung & Li). The stop-loss level shifts the optimal take-profit lower, and entry is optimal only inside a bounded band. — [arXiv 1411.5062](https://arxiv.org/pdf/1411.5062.pdf)
- **Singular stochastic control with proportional costs** gives optimal trading bands for a mean-reverting spread. — [arXiv 1911.10450](https://arxiv.org/pdf/1911.10450)
- **Overfitting-robust objective functions.** The GT-Score is proposed as an objective function to reduce overfitting in data-driven strategy optimisation. It is relevant to any dynamic-programming or parameter-optimised exit. — [arXiv 2602.00080](https://arxiv.org/pdf/2602.00080)

### Inferences
- **Optimal stopping and dynamic programming exits:** already covered by the project's first-passage, optimal-entry and model-predictive control tests. A Leung & Li double-stopping test on an OU fit is materially the same as the tested OU spring plus first-passage exits. It is not a gap.
- **Avellaneda-Stoikov:** not applicable. It models inventory risk for a market maker quoting bid and ask under Poisson fills; 5-minute OHLCV bars cannot support fill modelling.
- **Merton portfolio and Kelly (background):** with an estimated edge μ and variance σ² per trade, fractional Kelly f = c·μ/σ² sizes positions. This changes the distribution of monthly totals and could help meet "8 months at least 5%" and "no month below −10%". It does not raise the average trade above 1%. Estimation error in μ makes full Kelly dangerous, so half Kelly or less is the usual practice.
- **Robust control (background):** optimise exits against worst-case drift within an uncertainty set. In practice this behaves like tighter stops and more conservative targets.
- **PID and sliding-mode position control:** in effect, position = gain × (price − filtered reference). That is a relabelled trend-following or mean-reversion rule; there is no distinct evidence, and this is mostly hype.

### Gaps
- No empirical out-of-sample study was found showing that stochastic-control exits beat simple ATR-based exits on intraday equities after costs.
- No credible academic evidence was found for PID or sliding-mode trading controllers. They exist mostly as blog or retail content; not searched in depth.

---

## 5. Physics analogies, topology and chaos: market temperature/entropy, momentum/energy analogies, agent-based and kinetic models, statistical mechanics of order flow, TDA (persistent homology), Lyapunov exponents, RQA

### Takeaway
Topological data analysis (Gidea & Katz) and recurrence analysis show suggestive pre-crash patterns in index data, but the flagship studies are in-sample. They do no false-alarm analysis and no trading test, and they target rare index-level crashes over horizons of months. That is far from a 5-minute single-stock day-trading signal. Agent-based, kinetic and "temperature" analogies are explanatory frameworks, not tradable signals. For this project these are mostly hype.

### Cited Findings
- **Gidea & Katz TDA.** "Topological Data Analysis of Financial Time Series: Landscapes of Crashes" builds 4D point clouds from daily log-returns of the S&P 500, DJIA, NASDAQ and Russell 2000 in sliding windows. It computes 1-dimensional persistent homology and tracks the L¹/L² norms of persistence landscapes.
  - The norms' average low-frequency spectral density shows a "strong rising trend" for about 250 trading days before the March 2000 dot-com peak and the September 2008 Lehman collapse.
  - There is no out-of-sample trading test and no false-alarm analysis. — [arXiv 1703.04385](https://ar5iv.arxiv.org/html/1703.04385)
- **Follow-up TDA work** exists, for example [arXiv 1809.00695](https://arxiv.org/pdf/1809.00695.pdf) and a University of Barcelona thesis ([diposit.ub.edu](https://diposit.ub.edu/dspace/bitstream/2445/163638/2/163638.pdf)). Contents were not fetched.
- **Recurrence networks with 5-minute data.** Song & Li used 5-minute stock returns and recurrence-network mutual information to issue early warnings about one month ahead, missing 2 Chinese and 5 US events. The authors say the evaluation is effectively in-sample. — [EPJ Data Science 2024](https://link.springer.com/article/10.1140/epjds/s13688-024-00457-2)
- **RQA of crashes.** "Recurrence Quantification Analysis of Financial Market Crashes and Crises" applies RQA measures to identify crash periods (found, not fetched). — [arXiv 1107.5420](https://arxiv.org/pdf/1107.5420)
- **Recurrence-interval analysis** has been used for early warning of large volatilities in Chinese stocks (found, not fetched). — [arXiv 1508.07505](https://arxiv.org/pdf/1508.07505)

### Inferences
- **Signal mechanics:**
  - **TDA:** build a point cloud from a rolling multi-asset window (CNQ, SU, CVE, XLE, USO) and track the landscape norm, reducing exposure when it trends up. The natural horizon is months, so at most it would be a portfolio-level de-risking switch.
  - **RQA/Lyapunov:** rolling determinism or laminarity, or the largest Lyapunov exponent, used as a predictability regime filter. Lyapunov estimates on short, noisy financial windows are notoriously unstable (background).
  - **Market temperature and entropy:** usually just a volatility or dispersion proxy relabelled.
  - **Momentum and energy analogies:** a relabelled price-velocity or volume-weighted momentum.
  - **Agent-based and kinetic models:** calibrated to stylised facts; they do not output a tradable forecast for CNQ.
  - **Statistical mechanics of order flow (Bouchaud and colleagues, background):** needs tick or order-book data, which this project does not have. Not applicable with OHLCV.
- **Fit with the project.** Crash detectors fire rarely. The project's goals are about per-trade averages and month-by-month consistency in 2024-2026, so a rare de-risking switch cannot materially move these metrics. It also cannot be validated in a single 2-3 year test window, which is likely to contain zero to two qualifying events.

### Gaps
- No out-of-sample, cost-inclusive trading evaluation of TDA or RQA signals was found.
- No reliable source was fetched on Lyapunov-exponent trading. This is background only.

---

## 6. Which methods have credible out-of-sample evidence, and which are mostly unsupported? Ranked gap list (methods NOT already tested)

### Takeaway
None of the physics- or engineering-inspired methods found has credible, cost-inclusive, out-of-sample evidence of producing large per-trade edges on single-stock intraday data. The strongest documented finding in this space is negative: decomposition-based forecasting gains largely come from look-ahead leakage. The realistic role for untested methods in this project is as causal regime filters, risk tools or conditioners on existing CNQ setups, not as new alpha engines.

### Cited Findings
- Decomposition gains (EMD, SSA, DWT) largely vanish under causal evaluation. — [arXiv 2405.06986](https://arxiv.org/pdf/2405.06986v1.pdf)
- Generic technical and moving-average rules show in-sample Sharpe ratios above 1 but negative out-of-sample excess Sharpe at 50 bp across 41 markets. Predictability faded after the early 2000s in developed markets. — [Springer FMPM 2023](https://link.springer.com/10.1007/s11408-023-00433-2)
- LPPL fitting validation on simulated data reports no hit or false-alarm rates, and transfer to real crashes is uncertain. — [arXiv 2106.05116](https://ar5iv.labs.arxiv.org/html/2106.05116)
- TDA crash landscapes: in-sample, two events, no false-alarm analysis. — [arXiv 1703.04385](https://ar5iv.arxiv.org/html/1703.04385)
- Recurrence-network early warning: self-described as in-sample. — [EPJ Data Science 2024](https://link.springer.com/article/10.1140/epjds/s13688-024-00457-2)
- MF-DFA portfolio work: no out-of-sample split, no costs, expected rather than realised returns. — [arXiv 2411.15712](https://www.arxiv.org/pdf/2411.15712)

### Inferences
**Ranked list of gaps (not in the project's tested list), by expected promise for CNQ 5-minute bars and the project's targets:**

| Rank | Method (gap) | How it would be used | Overlap with tested work | Evidence quality | Verdict |
|---|---|---|---|---|---|
| 1 | Copula / tail-dependence conditioning on oil (CNQ vs USO, XLE, peers) | Enter dip-buys only when CNQ's drop exceeds the conditional-copula quantile given oil and sector moves (idiosyncratic overshoot), with asymmetric tail treatment | Partial (Kalman beta is linear and Gaussian) | Descriptive literature; no out-of-sample trading evidence found | Worth one test; plausible link to "excess dip" setups |
| 2 | Multi-asset time-varying cointegration residual (CNQ vs SU/CVE/IMO/XLE basket), half-life gated | Trade the residual when it is beyond k·σ and the estimated half-life is below the holding window | Partial (single-factor Kalman beta and OU tested) | Standard stat-arb; costs and parameter drift are key risks | Worth testing only if it is basket-based with formal cointegration checks |
| 3 | Causal (rolling) SSA / CEEMDAN trend-cycle filter | Use the trend-component slope as a regime or direction gate for existing entries; never decompose the full series | Moderate (Haar à-trous tested) | Headline results inflated by leakage; causal results weak | Low to moderate; test only as a filter, strictly causal |
| 4 | EVT tail modelling for stops and sizing | GPD-fitted loss quantiles set stop width and size, aiming at the "no month below −10%" and "at most 2 losing months" constraints | None | Well established as risk methodology; not alpha | Useful for the monthly-constraint goals, not for the 1% average trade |
| 5 | Fractional-Kelly / Merton sizing as control | Size each trade by estimated edge over variance, capped | None | Theory solid; estimation error is the risk | Helps monthly-sum targets; neutral for per-trade targets |
| 6 | Ehlers Hilbert dominant cycle / MAMA / Super Smoother; KAMA | Adaptive lookbacks; low-lag trend filters | Low | Practitioner-only; generic rules decay out-of-sample | Cheap to try; expect little |
| 7 | Market-mode eigenvalue / absorption ratio from the 26-symbol correlation matrix (an RMT-lite idea) | Avoid dip-buys on correlation spikes (risk-off contagion days) | Low | Large-N portfolio literature only | Cheap regime feature; modest |
| 8 | Regime-switching OU | OU parameters per HMM regime | High (OU and HMM both tested) | — | Low novelty |
| 9 | Particle filter / Heston stochastic-volatility filtering | Filtered volatility for stop scaling | High (realised volatility and Kalman tested) | — | Low incremental value |
| 10 | MF-DFA spectrum width; sample/approximate entropy; Lempel-Ziv | Complexity regime filters | High (Hurst and permutation entropy tested) | In-sample, cost-free papers | Low |
| 11 | PCMCI / CCM / nonlinear Granger / mutual information | Feature selection of leaders for CNQ | High (transfer entropy tested) | None for trading | Low; CCM ill-suited to noisy returns |
| 12 | VMD; wavelet coherence with oil | Decomposition or co-movement filters | High (wavelets and transfer entropy tested) | Leakage risk; descriptive | Low |
| 13 | ARFIMA/fBm long memory; Lévy/jump-diffusion | Long-memory drift; jump-based fades | High (Hurst and jumps tested) | — | Low |
| 14 | LPPLS bubble/crash detection | Slow macro de-risk filter on daily CNQ/XLE | None | Contested; weak validation; horizon mismatch | Mostly hype for 5-minute day trading |
| 15 | TDA persistent homology | Multi-asset crash early warning | None | In-sample, 2 events, no false alarms | Mostly hype for this project |
| 16 | RQA / Lyapunov / chaos indicators | Predictability regime filter | None | In-sample; unstable estimators | Mostly hype |
| 17 | Avellaneda-Stoikov market making | — | — | Requires order-book or quote fills | Not applicable |
| 18 | PID / sliding-mode position control; "market temperature"; energy/momentum analogies; agent-based and kinetic models | Relabelled trend or volatility rules, or descriptive models | — | No credible trading evidence | Hype |

**Honest overall view:**
- The physics and engineering toolbox mainly offers (a) better-behaved filters and regime features and (b) principled exit and sizing rules. Both are second-order relative to having a real directional edge.
- The project has already tested most of the higher-value items: Kalman, OU, HMM, change-points, Hawkes, wavelets, transfer entropy and model-predictive control exits.
- The remaining gaps most likely to matter are:
  - tail-aware oil conditioning (copulas) and basket cointegration, for entry quality;
  - EVT and fractional Kelly, for the monthly-loss constraints.
- Crash detectors (LPPLS, TDA, RQA) cannot be meaningfully validated in a 2024-2026 single test window.
- Any decomposition method must be strictly causal, or results will be spuriously good.

### Gaps
- Because of the tool-call budget, I did not retrieve primary sources with numbers for copula trading, time-varying cointegration on oil equities, EVT stop-setting, PCMCI/CCM in finance, Heston or particle-filter trading, ARFIMA trading, or Bouchaud & Potters' order-flow results. Their rankings rest on reasoning about overlap and data fit, not on cited out-of-sample numbers.
- I found no study of any method in this catalogue that meets the project's own bar: a 1% average trade with at least 50% wins, out-of-sample, after costs, on a single stock's 5-minute bars.
