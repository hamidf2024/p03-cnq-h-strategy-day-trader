# Dynamical systems, contagion, early warning, extremes and large deviations: mathematical methods for CNQ trading decisions

Search date: 2026-12-03 (web searches and fetches run that day). Scope: methods that could support new decision models for the CNQ monthly "model Z" strategy (two $1,000 stakes, +3% target, 10-15% stop, 60 sessions), especially for spotting or surviving rare sector slides (July 2021, May/July 2024, Jan 2025).

Verification tags used below:
- **[V]** = the source was fetched, or seen in search results with matching metadata, during this session.
- **[K]** = a standard reference cited from prior knowledge. Its URL is the DOI or arXiv link. The content was not re-fetched today, so the report writer should treat its exact figures as unverified.
- **"Own suggestion"** marks ideas that are mine, not published results.

Facts the user gave as project context (failed methods, the July 2021 prices, goals) are not cited. They are restated only where needed.

---

## 1. Early-warning signals (EWS) of critical transitions: critical slowing down (CSD), flickering, cross-sectional and network EWS, and bifurcation- vs noise-induced transitions. Do they work in markets and at intraday-to-daily scales?

### Takeaway
EWS theory is rigorous only for **bifurcation-induced (B-) tipping** under slow forcing. Under those conditions the restoring rate shrinks, so lag-1 autocorrelation (AR1) and variance rise. Financial crashes mostly behave like **noise-induced (N-) transitions**. Guttal et al. (2016) found no rising AR1 before major crashes, only rising variance. Diks-Hommes-Wang (2019) found the AR1 rise significant only before 1987. So a plain CSD gate on CNQ returns is very unlikely to separate July 2021 from good dips. The parts most likely to transfer are:
- **cross-sectional and network** indicators, especially dynamical network biomarkers;
- **rate-induced** tipping ideas;
- the newer **skill-assessment** framework (ROC, Brier score, cost-benefit), applied to state variables other than raw returns.

### Cited Findings
**How and why EWS developed; the governing equations**
- **Origin and core claim.** Generic EWS were built in ecology and climate science around one idea. Near a fold or other local bifurcation, the dominant eigenvalue λ of the linearised dynamics approaches 0. Recovery from small perturbations then slows down ("critical slowing down"). This shows up as rising AR1, rising variance and sometimes rising skewness and flickering. Scheffer et al. (2009), "Early-warning signals for critical transitions", *Nature* 461:53-59 — [K] [doi:10.1038/nature08227](https://doi.org/10.1038/nature08227)
- **The linearised model.** Near equilibrium, dx = λx dt + σ dW is an Ornstein-Uhlenbeck process with λ<0. Sampled at interval Δt, it gives:
  - AR1 = e^{λΔt}, which tends to 1 as λ tends to 0;
  - Var = σ²/(2|λ|), which diverges.

  This is the textbook derivation used in Scheffer 2009 and Dakos et al. (2012), "Methods for detecting early warnings of critical transitions in time series illustrated using simulated ecological data", *PLoS ONE* 7:e41010 — [K] [doi:10.1371/journal.pone.0041010](https://doi.org/10.1371/journal.pone.0041010)
- **Standard estimation procedure** (Dakos 2012):
  1. Detrend with a Gaussian kernel or a moving window.
  2. Compute rolling AR1, SD, skewness and kurtosis, or detrended fluctuation analysis (DFA) and spectral indicators.
  3. Measure the trend with Kendall's τ.
  4. Test significance against surrogates (AR(1) or phase-randomised).

  Results are sensitive to the window and bandwidth choices — [K] [doi:10.1371/journal.pone.0041010](https://doi.org/10.1371/journal.pone.0041010)
- **Mathematical framework.** Kuehn (2011), "A mathematical framework for critical transitions: bifurcations, fast-slow systems and stochastic dynamics", *Physica D* 240:1020-1035, gives the fast-slow (singular perturbation) formalism. It also gives scaling laws for variance as the slow parameter approaches the bifurcation, Var ~ 1/√(distance) for the fold. Validity requires time-scale separation and small noise — [K] [doi:10.1016/j.physd.2011.02.012](https://doi.org/10.1016/j.physd.2011.02.012) / [arXiv:1101.2899](https://arxiv.org/abs/1101.2899)
- **Classes of tipping.** Ashwin, Wieczorek, Vitolo and Cox (2012), "Tipping points in open systems: bifurcation, noise-induced and rate-dependent examples in the climate system", *Phil. Trans. R. Soc. A* 370:1166, define three classes:
  - B-tipping (bifurcation);
  - N-tipping (noise kicks the state over a barrier that is not shrinking);
  - R-tipping (the forcing moves faster than the system can track its moving equilibrium).

  — [K] [doi:10.1098/rsta.2011.0306](https://doi.org/10.1098/rsta.2011.0306)
- **Noise-induced transitions give no warning.** Ditlevsen and Johnsen (2010), "Tipping points: early warning and wishful thinking", *GRL* 37:L19703, show that for noise-induced transitions, and for rising variance and AR1 to count as a warning at all, the indicators must rise together. Many apparent "warnings" are artefacts of short records — [K] [doi:10.1029/2010GL044486](https://doi.org/10.1029/2010GL044486)
- **Detection limits.** Boettiger and Hastings (2012), "Quantifying limits to detection of early warning for critical transitions", *Proc. R. Soc. B* 279:4734, recast EWS as a likelihood-ratio test between a model with a drifting λ and a model with constant λ. On realistic series lengths, ROC curves are often close to chance. They also warn of the "prosecutor's fallacy": choosing series because a transition happened inflates apparent skill — [K] [doi:10.1098/rspb.2012.2085](https://doi.org/10.1098/rspb.2012.2085)
- **Fitting the normal form directly.** Ditlevsen and Ditlevsen (2023), *Nature Communications* 14:4254, fit the fold normal form dX = −(A(X−m)² + λ(t)) dt + σ dW to AMOC fingerprint data, with λ(t) ramping linearly. They estimate the tipping time by maximum likelihood with confidence intervals. This is an example of parametric "tipping time" estimation rather than a trend test — [K] [doi:10.1038/s41467-023-39810-w](https://doi.org/10.1038/s41467-023-39810-w)
- **Deep-learning EWS.** Bury et al. (2021), "Deep learning for early warning signals of tipping points", *PNAS* 118:e2106140118, trained a CNN-LSTM classifier on simulated normal forms (fold, Hopf, transcritical). On empirical systems it beat AR1 and variance and also predicted the bifurcation type — [V] [PMC8488604](https://pmc.ncbi.nlm.nih.gov/articles/PMC8488604)
- **Recent extensions (2024-2025)** include deep-learning prediction of whether a tipping point occurs at all, and detection of flickering — [V] [arXiv:2407.18693](https://arxiv.org/html/2407.18693v2); [V] [arXiv:2409.07590](https://arxiv.org/html/2409.07590v1); [V] [arXiv:2509.04683, "Echoes Before Collapse: Deep Learning Detection of Flickering in Complex Systems"](https://arxiv.org/html/2509.04683v1)
- **2026 perspective on EWS skill.** Du Plessis, Volodina, Boulton, Fadera, Kachhara, Lenton, Ritchie and Ashwin (Exeter), "From trends to optimized forecasts: Quantifying the skill and advancing the utility of dynamics-based early warnings for tipping events", arXiv:2610.01677 (Oct 2026). Main points:
  - CSD depends on assumptions (H1-H4) that are often unstated. Violating them gives false negatives and false positives.
  - Observation noise can mask CSD.
  - Skill is only meaningful over a finite horizon.
  - They recommend ROC/AUC and informedness, but note that AUC misleads under class imbalance. They also recommend proper scoring rules such as the Brier score.
  - Warnings should be judged by the net benefit of acting on them.
  - Testing only systems that did tip inflates skill.
  - Deep-learning classifiers may give longer lead times but produce false positives outside their training data.

  — [V] [arXiv:2610.01677](https://arxiv.org/pdf/2610.01677)

**Flickering, cross-sectional and network EWS**
- **Flickering.** Near a bistable region, noise makes the system switch back and forth between basins before the final shift. The signature is bimodality and rising variance and skewness. Wang et al. (2012), *Nature* 492:419, "Flickering gives early warning signals of a critical transition to a eutrophic lake state" — [K] [doi:10.1038/nature11655](https://doi.org/10.1038/nature11655)
- **Spatial correlation.** Dakos, van Nes, Donangelo, Fort and Scheffer (2010), "Spatial correlation as leading indicator of catastrophic shifts", *Theoretical Ecology* 3:163-174. Coupled cells approaching a fold show rising spatial (lag-0 cross-unit) correlation, often earlier than temporal AR1 — [V] [doi:10.1007/s12080-009-0060-6](https://link.springer.com/article/10.1007/s12080-009-0060-6)
- **Spatial methods review.** Kéfi et al. (2014), "Early warning signals of ecological transitions: methods for spatial patterns", *PLoS ONE* 9:e92097. Covers spatial variance, spatial skewness, Moran's I correlation, the spatial spectrum and patch-size distributions — [V] [PMC3962379](https://pmc.ncbi.nlm.nih.gov/articles/PMC3962379)
- **Network CSD.** Dakos and Bascompte (2014), *PNAS* 111:17546, studied CSD in mutualistic networks. The most-connected species do not always give the best signal, so indicator nodes must be chosen — [K] [doi:10.1073/pnas.1406326111](https://doi.org/10.1073/pnas.1406326111)
- **Dynamical network biomarkers (DNB).** Chen, Liu, Liu and Aihara (2012), *Sci. Rep.* 2:342, "Detecting early-warning signals for sudden deterioration of complex diseases by dynamical network biomarkers". Near a bifurcation, a dominant group of variables shows three things at once:
  1. rising within-group standard deviation;
  2. rising within-group correlation;
  3. falling correlation between the group and everything else.

  The composite score is I = SD_in · PCC_in / PCC_out — [K] [doi:10.1038/srep00342](https://doi.org/10.1038/srep00342)
- **Applications outside finance:**
  - Power grids: Cotilla-Sanchez, Hines and Danforth (2012), "Predicting critical transitions from time series synchrophasor data", *IEEE Trans. Smart Grid* 3:1832. Rising AR1 and variance of bus voltage and phase angle preceded voltage collapse in simulation — [K] [doi:10.1109/TSG.2012.2213848](https://doi.org/10.1109/TSG.2012.2213848)
  - Epidemiology: O'Regan and Drake (2013), *Theor. Ecol.* 6:333, show that as R0 approaches 1, case-count variance and autocorrelation rise. This is a transcritical bifurcation — [K] [doi:10.1007/s12080-013-0185-5](https://doi.org/10.1007/s12080-013-0185-5)
  - Laboratory populations: Dai, Vorselen, Korolev and Gore (2012), *Science* 336:1175. Yeast populations under rising dilution stress showed CSD before collapse — [K] [doi:10.1126/science.1219805](https://doi.org/10.1126/science.1219805)

**Evidence in financial markets**
- **Guttal, Raghavendra, Goel and Hoarau (2016)**, "Lack of critical slowing down suggests that financial meltdowns are not critical transitions, yet rising variability could signal systemic risk", *PLoS ONE* 11:e0144198. Data: DJI crashes of 1929, 1987, 2000 and 2008, plus the S&P 500, NASDAQ, DAX and FTSE. Findings:
  - AR1 showed no or weak trends, comparable to surrogates.
  - Variance rose strongly before all DJI crashes, with weaker support for the S&P 500 and NASDAQ.
  - They interpret crashes as stochastic transitions driven by gradually rising noise. In their model, a sudden shock gives no warning signal.
  - The DJI produced 7 false alarms over 115 years.

  — [V] [PMC4711996](https://pmc.ncbi.nlm.nih.gov/articles/PMC4711996)
- **Diks, Hommes and Wang (2019)**, "Critical slowing down as an early warning signal for financial crises?", *Empirical Economics* (Springer). Indicators were AR1, lag-1 mutual information and SD, tested on 1987, the Asian crisis, the dot-com bubble and 2008 (S&P 500, TED spread, VIX). Findings:
  - The only result significant at 5% was rising AR1 before Black Monday 1987 (bootstrap p = 4.5%).
  - Before 2008, AR1, mutual information and SD on the S&P 500 all trended down.
  - The TED-spread mutual-information "signal" was spurious. It disappeared after the marginals were Gaussianised: τ went from 0.769 to −0.143.

  — [V] [Springer, doi:10.1007/s00181-018-1527-3](https://link.springer.com/article/10.1007/s00181-018-1527-3); working paper [CeNDEF](https://cendef.uva.nl/binaries/content/assets/subsites/amsterdam-school-of-economics/amsterdam-school-of-economics-research-institute/cendef/working-papers-2015/tipping.pdf)
- **Information dissipation before Lehman.** Quax, Kandhai and Sloot (2013), *Sci. Rep.* 3:1898. Information dissipation length across interest-rate swap tenors peaked about 1.5 years before the Lehman collapse. This is a cross-sectional, network-type EWS — [K] [doi:10.1038/srep01898](https://doi.org/10.1038/srep01898)
- **Phase-transition framing (2024).** arXiv:2408.06433, "Endogenous Crashes as Phase Transitions", frames crashes as phase transitions in an agent model. The authors and results were not verified in this session — [V-title only] [arXiv:2408.06433](https://arxiv.org/pdf/2408.06433)

### Inferences
- **Why CSD on raw returns fails here.** CSD needs a slowly drifting control parameter and a state variable with a restoring force. CNQ 5-minute or daily *returns* have AR1 near 0 and no restoring force, so CSD on returns is ill-posed. That matches the null results above. Better candidate state variables, all mean-reverting (own suggestion):
  - (a) the cointegration residual of CNQ against a peer basket (SU, CVE, IMO, XLE);
  - (b) CNQ's deviation from its own 20-day mean;
  - (c) realised-volatility level;
  - (d) the CNQ-to-WTI-proxy (USO/BNO) spread.

  A rising AR1 of the residual means peer mean reversion is weakening, which is the precondition for a stake not recovering.
- **Which tipping class July 2021 resembles.** The slide (four consecutive declines of −2.7, −1.9, −4.2 and −5.3%) looks like **R-tipping or N-tipping driven by an exogenous oil shock** (sector-wide), not B-tipping. EWS theory therefore predicts no generic warning. This is consistent with the user's dip audit. A useful gate would have to measure the *rate* of forcing, such as the speed of the oil, USD or sector move, relative to CNQ's relaxation time (own suggestion: an "R-tipping gate").
- **DNB maps naturally onto the 25-series universe** (own suggestion). The dominant group is energy: CNQ, SU, CVE, IMO, XOM, CVX, XLE, XOP, OIH, USO, BNO. The "rest" is SPY, TLT, GLD, UUP and FXC. The DNB score rises when energy names become more volatile and more internally correlated while decoupling from the market. That pattern fits a sector-specific slide (oil-led) better than a market crash. It differs from the absorption ratio already tried, because DNB adds the *falling out-of-group correlation* term and a variance term.
- **How to evaluate any EWS gate.** Use the Du Plessis et al. (2026) protocol: ROC plus the Brier score, scored on all dips (dips that tipped *and* dips that did not), with a cost-weighted threshold. This avoids the prosecutor's fallacy that Boettiger and Hastings warn about. It matters with only ~34 development months and perhaps 1-3 slide events.

### Gaps
- I found no published test of CSD or DNB indicators on sector-level (energy) equity crashes at intraday resolution. All market evidence found was on broad indices at daily resolution.
- I found no study of R-tipping indicators in financial data.
- The authors and content of arXiv:2408.06433 were not verified.

---

## 2. Multivariate and marked Hawkes processes and contagion: mutually exciting sector jumps, intraday order flow, nonlinear and inhibitory kernels, exogenous drivers, branching ratio and criticality, and estimation on small samples

### Takeaway
Multivariate Hawkes processes describe **cross-excitation**: one asset's jump raises the jump intensity of others. Aït-Sahalia, Cacho-Diaz and Laeven (2015) showed this structure in equity indices. The univariate failure for CNQ (α≈0) does not rule out cross-excitation in the energy sector. Nor does it rule out self-excitation of *threshold exceedances* or of *price trends* (quadratic Hawkes), as opposed to jumps.

Branching-ratio ("endogeneity") estimates are fragile. They are biased toward criticality by non-stationary baselines and by kernel misspecification. On 34 months of daily data, any multivariate Hawkes fit needs strong regularisation or Bayesian pooling.

### Cited Findings
**Model and equations**
- **The linear Hawkes process** (Hawkes 1971) has intensity λ(t) = μ + Σ_{t_i<t} φ(t − t_i). With the branching ratio n = ∫φ < 1, the process is stationary, and n is the fraction of events that are endogenous ("children"). The standard finance review is Bacry, Mastromatteo and Muzy (2015), "Hawkes processes in finance", *Market Microstructure and Liquidity*. It covers intraday order-flow models, price models built from two mutually exciting up/down jump processes, and non-parametric kernel estimation — [V] [arXiv:1502.04592](https://arxiv.org/pdf/1502.04592)
- **Aït-Sahalia, Cacho-Diaz and Laeven (2015)**, "Modeling financial contagion using mutually exciting jump processes", *J. Financial Economics* 117:585-606. Each of m markets follows a jump-diffusion whose jump intensity is λ_i(t) = λ_{i,∞} + Σ_j Σ_{t_{j,k}<t} β_{ij} e^{−α_i(t−t_{j,k})}. Self-excitation is β_ii and cross-excitation is β_ij. They estimate by GMM on daily returns of US, UK, Latin American and Asian indices. The finding is significant self- and cross-excitation, with asymmetric transmission (the US sends shocks more than it receives) — [V] [NBER w15850](https://www.nber.org/papers/w15850); [K] [doi:10.1016/j.jfineco.2015.03.002](https://doi.org/10.1016/j.jfineco.2015.03.002)
- **Multivariate Hawkes on index declines.** Embrechts, Liniger and Lin (2011), "Multivariate Hawkes processes: an application to financial data", *J. Appl. Prob.* 48A:367. They fit marked multivariate Hawkes processes to extreme daily declines of indices, with marks equal to loss sizes that raise future intensity — [K] [doi:10.1239/jap/1318940477](https://doi.org/10.1239/jap/1318940477)
- **Self-exciting peaks-over-threshold (POT).** Chavez-Demoulin, Davison and McNeil (2005), "Estimating value-at-risk: a point process approach", *Quantitative Finance* 5:227. The arrival rate of exceedances above a high threshold is modelled as a Hawkes process, with GPD marks whose scale can depend on recent exceedances. This joins EVT and clustering in one likelihood — [K] [doi:10.1080/14697680500039613](https://doi.org/10.1080/14697680500039613)
- **Endogeneity and reflexivity estimates:**
  - Filimonov and Sornette (2012), "Quantifying reflexivity in financial markets: towards a prediction of flash crashes", *Phys. Rev. E* 85:056108. They estimate n on mid-price changes of E-mini futures and report n rising from about 0.3 (1998) to about 0.7-0.8 (2010) — [V] [arXiv:1201.3572](https://www.arxiv.org/pdf/1201.3572)
  - Hardiman, Bercot and Bouchaud (2013), "Critical reflexivity in financial markets: a Hawkes process analysis", *EPJ B* 86:442. With non-parametric power-law kernels, n is about 1 (near-critical) and stable over time — [V] [arXiv:1302.1405](https://arxiv.org/abs/1302.1405)
  - Filimonov and Sornette (2015), "Apparent criticality and calibration issues in the Hawkes self-excited point process model: application to high-frequency financial data", *Quantitative Finance* 15:1293. Long-memory kernels, outliers and non-stationary baselines μ(t) bias n̂ toward 1, so apparent criticality can be an artefact — [V] [arXiv:1308.6756](https://arxiv.org/abs/1308.6756)
- **Nonlinear and inhibitory Hawkes.** λ(t) = Φ(μ + Σ h(t − t_i)) with Φ ≥ 0 (for example ReLU or exp). This allows negative kernels, i.e. inhibition. Stability conditions (Lipschitz Φ with ‖h‖₁·Lip(Φ) < 1) come from Brémaud and Massoulié (1996), *Annals of Probability* 24:1563 — [K] [doi:10.1214/aop/1065725193](https://doi.org/10.1214/aop/1065725193). Yang (Dec 2025), "Analysis of contagion in China's stock market: a Hawkes process perspective", arXiv:2512.08000, applies self-exciting and inhibitory Hawkes processes to Chinese index and sector daily data. It reports that trends persist in high-activity periods and sectors rotate in low-activity periods. The study is qualitative, and no branching ratio is reported in the abstract — [V] [arXiv:2512.08000](https://arxiv.org/abs/2512.08000v1)
- **Quadratic Hawkes (QHawkes).** Blanc, Donier and Bouchaud (2017), "Quadratic Hawkes processes for financial prices", *Quantitative Finance* 17:171. Intensity depends quadratically on past *returns*: λ(t) = λ₀ + ∫∫ K(t−s, t−u) dP_s dP_u. *Trends*, not just jumps, therefore feed back into volatility. This reproduces the Zumbach effect (past trends predict future volatility, not the reverse) — [K] [arXiv:1509.07710](https://arxiv.org/abs/1509.07710)
- **Hawkes with exogenous drivers.** Rambaldi, Pennesi and Lillo (2015), "Modeling FX market activity around macroeconomic news: a Hawkes process approach", *Phys. Rev. E* 91:012819. Scheduled news enters as an exogenous kernel added to self-excitation, and the two parts can be separated — [K] [arXiv:1405.6047](https://arxiv.org/abs/1405.6047)
- **Seismology (ETAS).** The epidemic-type aftershock sequence model of Ogata (1988), *JASA* 83:9, is a marked Hawkes process: λ(t) = μ + Σ K e^{α(M_i−M_0)} (t − t_i + c)^{−p}. Here M is magnitude, the Omori-Utsu decay is (t+c)^{−p}, and the productivity term is e^{αM}. This is the template for marks in which "bigger shocks have more children" — [K] [doi:10.1080/01621459.1988.10478560](https://doi.org/10.1080/01621459.1988.10478560)
- **Other recent contagion applications:**
  - Self-exciting point-process contagion applied to stock trend dynamics: "Detection of Mutual Exciting Structure in Stock Price Trend Dynamics", *Entropy* 23:1411 (2021) — [V] [PMC8625259](https://pmc.ncbi.nlm.nih.gov/articles/PMC8625259)
  - A 2026 system-dynamics conference paper frames contagion as a self-exciting process — [V] [proceedings.systemdynamics.org P1265](https://proceedings.systemdynamics.org/2026/papers/P1265.pdf)

**Estimation**
- **Maximum likelihood.** The log-likelihood is ℓ = Σ_i log λ(t_i) − ∫₀ᵀ λ(t) dt. With exponential kernels it can be computed recursively in O(N). Alternatives are EM on the branching structure and non-parametric estimation via Wiener-Hopf / the second-order (conditional-intensity) method. All are covered in the Bacry et al. review — [V] [arXiv:1502.04592](https://arxiv.org/pdf/1502.04592)
- **Bias and goodness of fit.** Filimonov and Sornette (2015) recommend testing goodness of fit with the time-rescaling theorem: the compensator increments should be i.i.d. Exp(1). They also show that ignoring intraday seasonality or regime-varying μ biases n̂ upward — [V] [arXiv:1308.6756](https://arxiv.org/abs/1308.6756)

### Inferences
- **Why α≈0 on daily jumps is not decisive** (own suggestion). Daily CNQ "jumps" are rare, maybe 10-30 in the development window, so α̂ has huge variance. Better event definitions:
  - (a) 5-minute exceedances of a sector-wide negative return threshold;
  - (b) 30-minute bars where at least 3 of {CNQ, SU, CVE, XLE, XOP} fall more than k·σ together ("co-exceedance events").

  A **bivariate Hawkes process (sector to CNQ, oil to sector) with an exogenous oil-return covariate** in μ(t) then tests whether sector sell-off events cluster over days. The July 2021 staircase had four consecutive down sessions, which looks like clustering of sector events rather than single-name jumps.
- **QHawkes is the closest model to a "staircase"** (own suggestion). The July 2021 pattern was a sequence of medium-size declines (−2 to −5%) with growing magnitude, not one jump. That is a trend-driven volatility feedback, the Zumbach effect. A QHawkes or GARCH-with-trend-feedback model would give rising conditional intensity of further declines as the staircase forms. That could feed an *exit* or *second-stake veto* rule (session-2 decision), not just an entry gate.
- **Inhibitory Hawkes for dip classification** (own suggestion). Good dips should be followed by *inhibition* of further down-events (mean reversion). Bad slides should show self-excitation. A signed-kernel Hawkes estimated per regime, with Bayesian pooling across the 11 energy names to fight small samples, could give a per-dip posterior probability that the dip is in an "exciting" regime.
- **Branching ratio as a criticality monitor.** Treat it with caution: published values range from 0.3-0.8 (Filimonov-Sornette) to about 1 (Hardiman et al.) on the same kind of data, depending on kernel choice. Use n̂ only *relatively*, as a rolling change within one fixed specification, never as an absolute "critical" threshold.

### Gaps
- I found no published multivariate Hawkes study on Canadian or US oil-sands and energy equities with oil as an exogenous driver.
- I found no small-sample guidance specific to 30-50 events per series. Bayesian or hierarchical Hawkes literature exists but was not reviewed here.
- Whether sector co-exceedances cluster around CNQ's bad months (July 2021, May/July 2024, Jan 2025) is an empirical question for the project's own data.

---

## 3. Log-periodic power law singularity (LPPL/LPPLS) bubble and crash-hazard models: their record and criticism

### Takeaway
LPPLS models a bubble as a faster-than-exponential rise with log-periodic oscillations, ending in a critical time t_c at which the crash *hazard* peaks. The theory (the Johansen-Ledoit-Sornette rational-expectations framework) is elegant, and calibration has been stabilised (Filimonov-Sornette 2013). But out-of-sample tests are mixed: confidence regions for t_c are wide and false positives are frequent. CNQ's losses come *after dips during sector slides*, not at bubble peaks. So LPPLS addresses the wrong failure mode, except possibly as a "post-bubble regime" flag for oil (USO/XLE).

### Cited Findings
- **The JLS model.** Johansen, Ledoit and Sornette (2000), "Crashes as critical points", *Int. J. Theor. Appl. Finance* 3:219. Rational investors require compensation for the crash hazard h(t). If h(t) follows a critical form, h ~ (t_c − t)^{−α} with log-periodic corrections, then under no-arbitrage the expected log-price is

  ln p(t) = A + B(t_c − t)^m + C(t_c − t)^m cos(ω ln(t_c − t) − φ), with 0 < m < 1 and B < 0.

  — [K] [arXiv:cond-mat/9903321](https://arxiv.org/abs/cond-mat/9903321)
- **Stable calibration.** Filimonov and Sornette (2013), "A stable and robust calibration scheme of the log-periodic power law model", *Physica A* 392:3698. Rewriting the cosine term linearly (C₁, C₂) reduces the problem to 3 nonlinear parameters (t_c, m, ω), with 4 linear ones solved by OLS. This removes most of the multimodality of the cost function — [K] [arXiv:1108.0099](https://arxiv.org/abs/1108.0099)
- **Out-of-sample tests:**
  - Bree and Joseph (2013), "Testing for financial crashes using the log periodic power law model", *International Review of Financial Analysis*, tested LPPL on Hang Seng episodes. Fitted parameters were often unstable, and the claimed oscillations could arise from noise. Their conclusions on predictive power are cautious — [V] [arXiv:1002.1010](https://arxiv.org/abs/1002.1010v2)
  - A verification-and-validation study of LPPL models (arXiv:2106.05116) addresses calibration reliability. The authors were not verified here — [V-title] [ar5iv 2106.05116](https://ar5iv.labs.arxiv.org/html/2106.05116)
  - University of Pretoria working paper 2022-28 applies LPPLS bubble indicators in an econometric forecasting setting — [V-title] [UP WP 2022-28](https://www.up.ac.za/media/shared/61/WP/wp_2022_28.zp220424.pdf)
- **Early criticism.** Feigenbaum (2001), "A statistical analysis of log-periodic precursors to financial crashes", *Quantitative Finance* 1:346, found that log-periodicity is not robustly significant once residual correlation is accounted for — [K] [doi:10.1088/1469-7688/1/3/306](https://doi.org/10.1088/1469-7688/1/3/306)
- **Dragon-kings.** Sornette (2009), "Dragon-kings, black swans and the prediction of crises", *Int. J. Terraspace Sci. Eng.* 2:1. It argues that the largest events are generated by distinct amplifying mechanisms (outliers to the power law), and so may be predictable — [K] [arXiv:0907.4290](https://arxiv.org/abs/0907.4290)

### Inferences
- **Wrong failure mode** (own suggestion). Model Z's losses come from *continuation of declines after entry on a dip*, not from bubble bursts. The LPPLS "negative bubble" variant (accelerating declines with log-periodicity) is the conceptually relevant one. But the 4-day horizon of July 2021 is far shorter than typical LPPLS windows (60-750 trading days).
- **Low-cost alternative use.** A DS-LPPLS-style "bubble confidence" indicator on USO/XLE (fraction of windows with qualified LPPLS fits) could flag post-peak oil regimes in which sector slides are more likely. As one feature among several, the cost is low, but its added value is unproven.

### Gaps
- I found no reliable published hit rate or false-alarm statistics for LPPLS on single energy equities or oil ETFs at daily horizon. The ETH Financial Crisis Observatory publishes indicators, but I did not retrieve a validated skill report.

---

## 4. Staircase and persistent declines: drawdown and run-length statistics, ε-drawdowns, drawdown/drawup race formulas, semi-Markov durations, rough volatility and persistence

### Takeaway
Runs of consecutive losses ("pure drawdowns") and ε-drawdowns have heavy-tailed size distributions with "dragon-king" outliers (Johansen-Sornette; Filimonov-Sornette 2015). This means the largest staircases are not just strings of independent bad days: their constituent returns are positively dependent. Classic drawdown/drawup probability formulas for diffusions give **closed-form, barrier-race probabilities** that map directly onto the +3% target versus 10-15% stop design. Rough-volatility persistence supports volatility clustering, not price-direction persistence.

### Cited Findings
- **Pure drawdowns are outliers.** Johansen and Sornette (2001/2002), "Large stock market price drawdowns are outliers", *J. Risk* 4(2):69. A drawdown is defined as the cumulative loss over consecutive down days. The bulk of the distribution follows a stretched exponential, but the largest drawdowns (for example 1987) lie far above the fit. The interpretation is that during extreme drawdowns, daily returns become correlated (bursts of dependence) — [K] [arXiv:cond-mat/0010050](https://arxiv.org/abs/cond-mat/0010050)
- **ε-drawdowns.** Filimonov and Sornette (2015), "Power law scaling and 'Dragon-Kings' in distributions of intraday financial drawdowns", *Chaos, Solitons & Fractals* 74:27-45. An ε-drawdown is a decline that continues until the price rebounds by more than ε from the running minimum. ε is chosen as a multiple of local volatility (ε = ε₀·σ), so it ignores small counter-moves. Findings on intraday data of futures and stocks:
  - the size distributions follow a power law;
  - dragon-kings (outliers) appear at the extreme tail;
  - they provide statistical tests to distinguish dragon-kings from the power-law body.

  — [V] [arXiv:1407.5037](https://arxiv.org/abs/1407.5037v1); [V] [Chaos Solitons Fractals RePEc](https://ideas.repec.org/a/eee/chsofr/v74y2015icp27-45.html)
- **Exit-probability formula.** For Brownian motion with drift μ and volatility σ starting at 0, with upper barrier +a and lower barrier −b:

  P(hit +a before −b) = (1 − e^{2μb/σ²}) / (e^{−2μa/σ²} − e^{2μb/σ²}).

  When μ = 0 this reduces to b/(a+b). This is the standard scale-function result for diffusions — [K] e.g. Karlin and Taylor, *A Second Course in Stochastic Processes* (1981); [Wikipedia: scale function / gambler's ruin](https://en.wikipedia.org/wiki/Gambler%27s_ruin)
- **Drawdown/drawup race formulas:**
  - Taylor (1975), "A stopped Brownian motion formula", *Ann. Probab.* 3:234, and Lehoczky (1977), "Formulas for stopped diffusion processes with stopping times based on the maximum", *Ann. Probab.* 5:601, give the joint law of the drawdown time and the running maximum for drifted Brownian motion — [K] [doi:10.1214/aop/1176996402](https://doi.org/10.1214/aop/1176996402); [K] [doi:10.1214/aop/1176995770](https://doi.org/10.1214/aop/1176995770)
  - Hadjiliadis and Večeř (2006), "Drawdowns preceding rallies in the Brownian motion model", *Quantitative Finance* 6:403, give the probability that a drawdown of size b occurs before a drawup of size a — [K] [doi:10.1080/14697680600787969](https://doi.org/10.1080/14697680600787969)
- **Semi-Markov durations.** Bulla and Bulla (2006), "Stylized facts of financial time series and hidden semi-Markov models", *Computational Statistics & Data Analysis* 51:2192. A hidden semi-Markov model with explicit (for example negative-binomial) state durations reproduces the slow decay of the squared-return ACF better than an HMM, whose state durations are geometric — [K] [doi:10.1016/j.csda.2006.07.021](https://doi.org/10.1016/j.csda.2006.07.021)
- **Rough volatility:**
  - Gatheral, Jaisson and Rosenbaum (2018), "Volatility is rough", *Quantitative Finance* 18:933. Log realised volatility behaves like fractional Brownian motion with H ≈ 0.1 (rough). This explains both short-term volatility clustering and the shape of the term structure. It is a statement about volatility, not about the direction of returns — [K] [arXiv:1410.3394](https://arxiv.org/abs/1410.3394)
  - Bennedsen, Lunde and Pakkanen (2022), *J. Financial Econometrics*, "Decoupling the short- and long-term behavior of stochastic volatility". Volatility is rough at short scales and persistent (long memory) at long scales — [K] [arXiv:1610.00332](https://arxiv.org/abs/1610.00332)

### Inferences (own suggestions and derived numbers)
- **A barrier-race calibration of model Z.** With a = 3% and b = 12%, zero drift gives P(target first) = 12/15 = **80%**. The observed ~90% win rate implies a positive conditional drift or mean reversion after the forecast trigger. Under the drifted-Brownian-motion formula with daily σ ≈ 2%, μ/σ² must satisfy P = 0.9. The implied drift is the *edge*, and a staircase slide is a regime in which μ flips sign.
  - Rough worked example (own arithmetic, illustrative): with σ²_daily = 4e−4 and per-unit-time drift μ, a 90% win rate needs 2μ/σ² ≈ 10 per unit return. That gives μ ≈ 0.2% per day.
  - A slide month is one in which the realised drift is −3 to −5% per day (July 2021). The binary loss outcome is almost certain once μ < 0 persists for more than 3 sessions.
- **Stop width matters.** The same formula shows that widening the stop from 10% to 15% only helps when the drift stays positive. In negative-drift regimes it raises the loss per failure almost one-for-one. That is consistent with the observed −20 to −30% months.
- **ε-drawdown monitor** (own suggestion). Track the *current* intraday ε-drawdown of CNQ and of the sector basket (ε = 0.5-1·σ_5min·√k) in real time. Compare it with the fitted power-law body from 2020-2023. A staircase that exceeds the body's p-th quantile, or fails the dragon-king test, is then flagged *during* the trade (sessions 2-4), not at entry. This differs from 2-day z-scores, because ε-drawdowns integrate across sessions and ignore small counter-moves.
- **Semi-Markov regime with an explicit duration law** (own suggestion). Model a "slide" state whose duration law is heavy-tailed. Given that the slide has already lasted d sessions, the posterior probability that it continues (the hazard of exit) differs from what an HMM implies. A slide that has lasted 2 sessions then has a *rising*, not constant, probability of continuing. This may explain why the user's HMM failed (geometric durations).
- **Drawdown-before-drawup formulas for a stake schedule** (own suggestion). Use them to *optimise the stake timing*. Instead of stake 2 the next morning, place stake 2 conditional on "drawdown of size b₁ occurs before drawup of a₁". The analytic probabilities allow the expected profit per trade to be computed under regime-dependent (μ, σ).

### Gaps
- I found no published "drawdown of drawdowns" concept under that name. The closest literature is on drawdowns preceding rallies and on drawdown duration.
- I found no study of ε-drawdown dragon-kings in single oil equities.
- The exact parameters behind the Johansen-Sornette J. Risk results were not re-verified today.

---

## 5. Extreme value theory beyond the univariate GPD: multivariate EVT, tail dependence, extremal index (clustering), conditional EVT (McNeil-Frey), small-sample Hill estimation, and sector tail dependence as a contagion indicator

### Takeaway
A univariate GPD stop failed because the problem is not the *size* of one loss but the **clustering in time** (extremal index θ < 1) and the **joint occurrence across the sector** (tail dependence χ, or asymptotic independence with η). These quantities can be estimated with moderate data. Conditional EVT (GARCH filtering, then POT on residuals) and the self-exciting POT model handle time-varying risk. Multivariate tools (Ledford-Tawn η, Heffernan-Tawn conditional extremes, extremal graphical models) can measure whether an energy-sector stress *propagates* to CNQ.

### Cited Findings
- **Conditional EVT.** McNeil and Frey (2000), "Estimation of tail-related risk measures for heteroscedastic financial time series: an extreme value approach", *J. Empirical Finance* 7:271. Procedure:
  1. Fit AR-GARCH by quasi-maximum likelihood.
  2. Fit a GPD to the standardised residuals above a threshold u.
  3. Compute VaR_t = μ_t + σ_t·VaR_Z.

  Backtests showed better VaR coverage than unconditional EVT or normal GARCH — [K] [doi:10.1016/S0927-5398(00)00012-8](https://doi.org/10.1016/S0927-5398(00)00012-8)
- **Extremal index.** For a stationary series, P(max of n ≤ u_n) ≈ F(u_n)^{nθ}, where θ ∈ (0,1]. 1/θ is roughly the mean cluster size of exceedances. Ferro and Segers (2003), "Inference for clusters of extreme values", *JRSS B* 65:545, give the "intervals estimator", which uses inter-exceedance times. It needs no cluster-run parameter, which matters for small samples, and it gives automatic declustering — [K] [doi:10.1111/1467-9868.00401](https://doi.org/10.1111/1467-9868.00401)
- **Tail dependence:**
  - The upper tail-dependence coefficient is χ = lim_{u→1} P(F₂(X₂) > u | F₁(X₁) > u).
  - Ledford and Tawn (1996), *Biometrika* 83:169, define the coefficient η of tail dependence, with P(both > u) ~ L(u)·u^{1/η}. This distinguishes asymptotic dependence (η = 1) from asymptotic independence with residual dependence (η < 1).

  — [K] [doi:10.1093/biomet/83.1.169](https://doi.org/10.1093/biomet/83.1.169)
- **Asymptotic independence in markets.** Poon, Rockinger and Tawn (2004), "Extreme value dependence in financial markets: diagnostics, models, and financial implications", *Review of Financial Studies* 17:581. Many equity-index pairs show asymptotic *independence* (η < 1). Assuming asymptotic dependence overstates joint tail risk, and GARCH filtering lowers measured tail dependence — [K] [doi:10.1093/rfs/hhg058](https://doi.org/10.1093/rfs/hhg058)
- **Conditional extremes.** Heffernan and Tawn (2004), "A conditional approach for multivariate extreme values", *JRSS B* 66:497. Given X₁ > u, the model is X₂ = αX₁ + X₁^β Z. It handles both dependence classes and is semi-parametric — [K] [doi:10.1111/j.1467-9868.2004.02050.x](https://doi.org/10.1111/j.1467-9868.2004.02050.x)
- **Recent geometric and graphical approaches:**
  - Modelling *non-stationary* extremal dependence through a geometric approach (limit sets of scaled sample clouds) — [V] [arXiv:2509.22501](https://arxiv.org/pdf/2509.22501)
  - Comparing and quantifying tail dependence — [V] [arXiv:2208.10319](https://arxiv.org/pdf/2208.10319)
  - Extremal graphical models (Engelke and Hitz 2020, *JRSS B*) applied to EU carbon futures in 2026 — [V] [arXiv:2606.17723](https://arxiv.org/pdf/2606.17723); [K] Engelke and Hitz [arXiv:1812.01734](https://arxiv.org/abs/1812.01734)
- **Oil-market contagion across crises.** A study of contagion in oil markets across eight crisis episodes (*Energy Strategy Reviews*, May 2025) — [V-title] [DOAJ](https://doaj.org/article/241617830e094e2b84c34b53fe29bc45). Energy Economics papers on energy tail dependence also appeared in searches — [V-title] [Energy Econ 110 (2022)](https://ideas.repec.org/a/eee/eneeco/v110y2022ics0140988322002213.html); [V-title] [Energy Econ 129 (2024)](https://ideas.repec.org/a/eee/eneeco/v129y2024ics0140988323007594.html)
- **Hill estimator and small samples.** The estimator is ξ̂ = (1/k) Σ_{i≤k} log(X_(i)/X_(k+1)). Its bias-variance trade-off depends on k. Danielsson, de Haan, Peng and de Vries (2001), *J. Multivariate Analysis* 76:226, choose k by sub-sample bootstrap minimising AMSE. With fewer than about 100 exceedances, the confidence intervals for ξ are wide (typically ±0.2) — [K] [doi:10.1006/jmva.2000.1903](https://doi.org/10.1006/jmva.2000.1903)
- **Self-exciting POT** joins Hawkes clustering and GPD marks in one likelihood (Chavez-Demoulin et al. 2005; see section 2) — [K] [doi:10.1080/14697680500039613](https://doi.org/10.1080/14697680500039613)

### Inferences (own suggestions)
- **Clustered sector extremes indicator.** Estimate θ (intervals estimator) for daily *sector-basket* exceedances (equal-weighted SU, CVE, IMO, XLE, XOP, below the 5th percentile), and separately for CNQ. If θ_sector < θ_CNQ, sector extremes cluster more than CNQ's own. A sector exceedance at session 1 then raises the probability of further exceedances at sessions 2-4 by roughly (1−θ). This is the conditional probability the model Z stake schedule needs.
- **Dynamic tail-dependence monitor.** Rolling 250-day estimates of η or χ between CNQ and {XLE, USO, SU, CVE}, after GARCH filtering per Poon et al. Hypothesis: slide months occur when η approaches 1 (asymptotic dependence, contagion) rather than < 1. This differs from the joint-tail Monte Carlo gate already tried, which presumably used a fixed copula.
- **Heffernan-Tawn conditional quantiles for the second stake.** Given that the sector basket fell by a large amount on day 1, predict the conditional distribution of CNQ's day-2-to-day-4 cumulative return. Use it to set the second stake's size, or to veto it.

### Gaps
- I found no published extremal-index estimates for oil equities or oil ETFs at daily or 5-minute horizons.
- Small-sample performance of Heffernan-Tawn models with fewer than 50 joint exceedances has not been reviewed.
- Search snippets for the 2025 *Energy Strategy Reviews* contagion paper gave no methodological detail.

---

## 6. Large deviations theory (LDT) and rare-event simulation for rare monthly losses: Cramér, Varadhan, importance sampling, splitting, cross-entropy, and the probability that both stakes stop

### Takeaway
LDT gives exponential rates for rare averages: P(S_n/n ≥ x) ≈ e^{−n I(x)}. Importance sampling (IS), splitting and cross-entropy (CE) make simulating rare events efficient. For model Z the key point is structural. The two stakes are entered one session apart and share the same barriers, so their stop events are **almost perfectly dependent**. P(both stop) ≈ P(one stops), not p². LDT on independent stakes is therefore the wrong model. Rare-event tools are most valuable for **estimating the monthly loss tail of a strategy under a fitted regime-switching or Hawkes simulator**, and for *designing* stake schedules that actually decorrelate.

### Cited Findings
- **Cramér and Varadhan.** For i.i.d. X_i with cumulant generating function Λ(θ) = log E e^{θX}, Cramér's theorem gives a rate function I(x) = sup_θ(θx − Λ(θ)). Varadhan's lemma gives the asymptotics of E e^{nF(S_n/n)}. The standard text is Dembo and Zeitouni (1998), *Large Deviations Techniques and Applications*, Springer — [K] [doi:10.1007/978-1-4612-5320-4](https://doi.org/10.1007/978-1-4612-5320-4)
- **Importance sampling with exponential tilting.** Sample from the tilted density f_θ(x) = e^{θx − Λ(θ)} f(x) with θ chosen so that Λ'(θ) = x*. This is asymptotically efficient (logarithmically efficient) for i.i.d. sums.
  - Glasserman, Heidelberger and Shahabuddin (2000), "Variance reduction techniques for estimating value-at-risk", *Management Science* 46:1349: delta-gamma IS for portfolio VaR — [K] [doi:10.1287/mnsc.46.10.1349.12274](https://doi.org/10.1287/mnsc.46.10.1349.12274)
  - Glasserman and Li (2005), "Importance sampling for portfolio credit risk", *Management Science* 51:1643: two-step IS, tilting the common factor and then the conditional default probabilities. This is directly analogous to "a sector factor drives both stakes" — [K] [doi:10.1287/mnsc.1050.0415](https://doi.org/10.1287/mnsc.1050.0415)
- **Cross-entropy method.** Rubinstein (1997), *EJOR* 99:89; tutorial by de Boer, Kroese, Mannor and Rubinstein (2005), *Annals of OR* 134:19. The IS density parameters are adapted iteratively by minimising the KL divergence to the zero-variance density, using elite samples — [K] [doi:10.1007/s10479-005-5724-z](https://doi.org/10.1007/s10479-005-5724-z)
- **Splitting.** Multilevel and adaptive splitting (Cérou and Guyader 2007, *Stochastic Analysis and Applications* 25:417) clones trajectories that cross intermediate levels of a score function. It is well suited to path-dependent events such as "a drawdown of 15% before a gain of 3%" — [K] [doi:10.1080/07362990601139628](https://doi.org/10.1080/07362990601139628)
- **Climate application of LDT algorithms.** Ragone, Wouters and Bouchet (2018), "Computation of extreme heat waves in climate models using a large deviation algorithm", *PNAS* 115:24. A genealogical (cloning) algorithm estimated return times of extreme heat waves with orders of magnitude less computation — [K] [doi:10.1073/pnas.1712645115](https://doi.org/10.1073/pnas.1712645115)

### Inferences (own suggestions)
- **The two stakes are one bet.** With stakes one session apart and barriers 3%/12% wide, the correlation of their outcomes is close to 1. A slide that stops stake 1 almost surely stops stake 2. So the −20 to −30% month is a single binary event with probability p_slide ≈ (losing months)/(signal months). The binding goal constraint is "at most two losing months per year, each no worse than −10%". It requires either:
  - lowering the per-month loss (stake sizing, earlier exit on slide detection), or
  - genuine decorrelation, i.e. staggering stakes by at least the decorrelation time of sector extremes, estimated from the extremal-index cluster length 1/θ in section 5.
- **Rare-event estimation of the goal probability.** Build a generative simulator: a regime-switching or semi-Markov model, or a multivariate Hawkes process plus GARCH residuals, fitted on 2020-2023. Then use CE or splitting to estimate P(year fails the GM constraint) under each candidate rule. Naive Monte Carlo would need very many paths, because failure years are rare under a good rule. IS with a tilted sector factor (Glasserman-Li style) is the natural first design.
- **LDT for the year-level constraint.** If monthly outcomes were i.i.d. Bernoulli(p) losses, P(≥3 losing months in 12) has an exact binomial form. Cramér/Chernoff gives the exponential rate I(3/12) for designing p: with p = 0.1, P(≥3) ≈ 0.11. That is a direct target. Lowering the slide rate p is worth more than raising the average gain.

### Gaps
- I found no paper applying rare-event simulation to *trading-rule* evaluation (as opposed to portfolio VaR or credit risk). Such work may exist but was not found within this search budget.

---

## 7. Koopman operator / dynamic mode decomposition (DMD) and attractor reconstruction (Takens embedding, empirical dynamic modelling, convergent cross mapping, reservoir computing) for forecasting states in short, noisy series

### Takeaway
DMD and Koopman methods give a *linear* representation of nonlinear dynamics via observables. Mann and Kutz (2016) applied DMD to trading. Empirical dynamic modelling (EDM: simplex, S-map, convergent cross mapping) gives model-free nonlinear forecasting and causality on short ecological series. Prediction skill (ρ) decaying with horizon, and nonlinearity tests (θ in S-map), give diagnostics of state dependence. These methods need low-dimensional deterministic structure, which equity returns largely lack. But **cross-sectional embeddings** (multivariate EDM using peers) and **local "nonlinearity" diagnostics** could be informative features for regimes.

### Cited Findings
- **DMD.** Schmid (2010), "Dynamic mode decomposition of numerical and experimental data", *J. Fluid Mech.* 656:5. Given snapshot matrices X and X' = AX, compute the SVD X = UΣV*, form the reduced operator Ã = U*X'VΣ^{−1}, and use its eigenvalues as modes (growth and frequency) — [K] [doi:10.1017/S0022112010001217](https://doi.org/10.1017/S0022112010001217)
- **Extended DMD.** Williams, Kevrekidis and Rowley (2015), *J. Nonlinear Science* 25:1307: EDMD approximates the Koopman operator on a dictionary of nonlinear observables — [K] [doi:10.1007/s00332-015-9258-5](https://doi.org/10.1007/s00332-015-9258-5)
- **DMD for trading.** Mann and Kutz (2016), "Dynamic mode decomposition for financial trading strategies", *Quantitative Finance* 16:1643. DMD was applied to a sliding window of a basket of stock prices, and modes with positive growth predicted near-term movements. Backtests on sector baskets showed positive returns before costs — [V] [arXiv:1508.04487](https://arxiv.org/pdf/1508.04487)
- **HAVOK.** Brunton et al. (2017), "Chaos as an intermittently forced linear system", *Nature Communications* 8:19. A Hankel (time-delay) DMD with a forcing term that is active only during *intermittent switching/bursting events*. The forcing variable's activity *precedes* lobe switching — [K] [doi:10.1038/s41467-017-00030-8](https://doi.org/10.1038/s41467-017-00030-8)
- **Recent Koopman time-series forecasting** includes learnable Koopman-enhanced transformers with spectral control — [V] [arXiv:2602.02592](https://arxiv.org/html/2602.02592v1)
- **Takens and EDM:**
  - Takens (1981): delay-coordinate embedding of a scalar series reconstructs a diffeomorphic copy of the attractor when the embedding dimension E > 2d.
  - Sugihara and May (1990), *Nature* 344:734: simplex projection distinguishes chaos from measurement error by how forecast skill decays with horizon.
  - Sugihara et al. (2012), "Detecting causality in complex ecosystems", *Science* 338:496: convergent cross mapping (CCM). X causes Y if Y's shadow manifold can estimate X, with skill that *converges* as library length grows.
  - Ye, Beamish, Glaser et al. (2015), *PNAS* 112:E1569: EDM forecasting of salmon recruitment beat parametric models.

  — [K] [Sugihara & May doi:10.1038/344734a0](https://doi.org/10.1038/344734a0); [K] [Sugihara 2012 doi:10.1126/science.1227079](https://doi.org/10.1126/science.1227079); [K] [Ye 2015 doi:10.1073/pnas.1417063112](https://doi.org/10.1073/pnas.1417063112); [V] [CCM overview](https://en.wikipedia.org/wiki/Convergent_cross_mapping)
- **Causality in financial markets.** "Linear and nonlinear causality in financial markets" (arXiv:2312.16185, 2023) compares linear Granger causality with nonlinear CCM-type methods on financial series. It reports that nonlinear dependence measures detect relationships that linear ones miss, with caveats about synchrony and noise. Details were not fully read — [V] [arXiv:2312.16185](https://arxiv.org/abs/2312.16185v1). A 2025 JRFM paper and a 2026 preprint also apply EDM/CCM to markets — [V-title] [JRFM 19:558](https://mdpi-res.com/d_attachment/jrfm/jrfm-19-00558/article_deploy/jrfm-19-00558.pdf); [V-title] [preprints 202606.1652](https://www.preprints.org/manuscript/202606.1652/v1)
- **Reservoir computing.** Pathak, Hunt, Girvan, Lu and Ott (2018), "Model-free prediction of large spatiotemporally chaotic systems from data: a reservoir computing approach", *PRL* 120:024102 — [K] [doi:10.1103/PhysRevLett.120.024102](https://doi.org/10.1103/PhysRevLett.120.024102)

### Inferences (own suggestions)
- **S-map nonlinearity θ as a regime feature.** In EDM, the S-map localisation parameter θ that maximises forecast skill indicates state dependence. When θ_opt rises in a rolling window, local dynamics become strongly state-dependent, which is typical of approaching transitions in ecology. Computing θ_opt on a multivariate embedding (CNQ residual, XLE, USO, UUP) gives a novel regime indicator. It is cheap to compute: O(N²) nearest-neighbour searches on about 500-1000 daily points.
- **HAVOK forcing as a burst precursor.** Apply Hankel DMD to the 5-minute sector basket. HAVOK's forcing-mode activity rises *before* intermittent bursts in chaotic systems. Its analogue here would flag the onset of a sector slide intraday on sessions 1-2. This is testable within the development period, but evidence that financial series admit low-rank Hankel structure is limited.
- **CCM for directed drivers.** Use CCM on daily data to test whether USO/BNO or UUP drive CNQ more strongly in slide months than in normal months. If oil causality strengthens before slides, that becomes a conditioning variable. The caution: CCM assumes deterministic coupling, and noisy stochastic series can give false convergence. Surrogate tests are mandatory.

### Gaps
- I found no evidence that DMD/Koopman or EDM methods produce out-of-sample, cost-adjusted edge on single equities after 2016. The Mann-Kutz results are pre-cost and in-sample style.
- arXiv:2312.16185 was not read in full, so its specific results are not reported.

---

## 8. Concrete research gaps that could become novel models for CNQ (synthesis; all items are own suggestions unless cited above)

### Takeaway
The most promising combination, given the failures already logged, is a **sector-level, clustering-aware, in-trade monitor**. It does not try to predict the slide at entry. Instead it uses sector co-exceedance clustering, ε-drawdowns and network early-warning scores to cut exposure on sessions 1-4. It is evaluated with proper scoring rules and rare-event simulation of the yearly goal constraint.

### Cited Findings
- The case for in-trade monitoring rather than entry gates rests on three published points:
  - EWS skill must be judged by cost-benefit and proper scoring rules, over a finite horizon — [V] [arXiv:2610.01677](https://arxiv.org/pdf/2610.01677)
  - Noise-induced transitions show no AR1 warning; rising variance may be the only signal — [V] [PMC4711996](https://pmc.ncbi.nlm.nih.gov/articles/PMC4711996)
  - Extreme drawdowns are dependent sequences (dragon-kings), not independent bad days — [V] [arXiv:1407.5037](https://arxiv.org/abs/1407.5037v1)
- Clustering of extremes is measurable through the extremal index (Ferro-Segers) and self-exciting POT (Chavez-Demoulin et al.) — [K] [doi:10.1111/1467-9868.00401](https://doi.org/10.1111/1467-9868.00401); [K] [doi:10.1080/14697680500039613](https://doi.org/10.1080/14697680500039613)

### Inferences (ranked candidate novel models; own suggestions)
1. **Sector co-exceedance Hawkes with an exogenous oil driver**, used as a second-stake and exit controller.
   - Events: 5-minute or 30-minute co-exceedances across energy names.
   - Intensity: λ(t) = μ₀ + γ·max(0, −r_USO(t)) + Σ φ(t − t_i), with ETAS-style marks.
   - Decision rule: if the intensity after stake 1 exceeds a calibrated threshold, skip stake 2 and/or tighten the stop.
   - Novelty: ETAS marks plus exogenous oil plus a trading decision. I found no such published model.
   - Data: fine. Cost: low. Risk: few slide events (1-3 in development), so evaluate with the Brier score on all dips and stress-test on 2024-2026 holdout only once.
2. **DNB / cross-sectional EWS score for the energy block versus the macro block** (SD_in · PCC_in / PCC_out). It is computed on GARCH-standardised daily returns over rolling 20-60-day windows and used as a monthly entry modifier.
   - Novelty: DNB comes from systems biology and has not been reported in finance in what I found.
   - It differs from the absorption ratio already tried by adding the out-of-group decoupling and variance terms.
3. **Real-time ε-drawdown dragon-king test** on CNQ and the sector basket, used during the 60-session hold to trigger an early exit before the full 10-15% stop is hit. Pair it with a semi-Markov (heavy-tailed duration) slide state, so the continuation probability rises with slide age.
4. **Extremal-index-based stake staggering.** Estimate the sector extreme-cluster length 1/θ and stagger the two stakes by at least that many sessions, or until the cluster has ended. This makes the two stakes closer to independent, so the monthly loss distribution splits. The benefit can be quantified with Glasserman-Li-style IS on a fitted factor simulator.
5. **R-tipping gate.** Measure the rate of change of the oil/USD forcing (USO, UUP or FXC momentum over 1-5 days) relative to CNQ's estimated relaxation rate (from the AR1 of the peer-residual OU process). Avoid entries, or reduce stakes, when the rate ratio exceeds a critical value. This is based on R-tipping theory (Ashwin et al. 2012) and is not tested in finance as far as I found.
6. **Goal-constraint rare-event evaluation.** Use cross-entropy or splitting on a fitted regime/Hawkes simulator to estimate P(a year violates "≤2 losing months, each ≥ −10%") for each candidate rule. This turns the GM goal into an optimisation target with confidence bounds rather than counts from about 3 years of data.

### Gaps
- None of the six models has published validation. All need testing on 2020-2023 development data with the 2024-2026 holdout untouched.
- The small number of slide events (about 1 in development: July 2021) means any slide classifier is badly underdetermined. Pooling across the 11 energy names, so that each name's slides count as events, is required for any reliable estimation.
- I could not verify within this search budget whether these ideas appear in the 2026 literature. A targeted search on "dynamical network biomarker finance" and "sector Hawkes oil exogenous" is recommended before claiming novelty.
