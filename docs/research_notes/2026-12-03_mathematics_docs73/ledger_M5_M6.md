# Verified paper ledger and novelty search for M5 (Fair-Win-Rate Certificate) and M6 (Sector Co-Exceedance Hawkes + Extremal Clustering)

Search date: **2026-12-03** (UTC). All searches and page fetches below were run on this date.
Method: WebSearch (standard and "extended" modes) to find records, then WebFetch on a publisher, RePEc/IDEAS/EconPapers, arXiv, institutional repository or indexing page to read each paper's metadata and abstract. Direct scholarly APIs (Crossref, Semantic Scholar, OpenAlex, arXiv API) were **blocked by the session's egress proxy (HTTP 403)**, so Google Scholar and Semantic Scholar could not be queried directly.

Tags: **[V]** = record and abstract (or record only, stated where so) opened in this session. Only [V] entries count toward the ledger: **40 verified papers**. Papers seen only second-hand are listed separately under Gaps and are NOT counted.
Each entry separates **Paper states** (what the paper or its record says) from **Relation (our commentary)**, which is our own analysis for the CNQ project.

Short project recap used in the commentary: base stock CNQ, 5-minute bars, 25 peer/fund series (XLE, XOP, USO, BNO, SU, CVE, IMO, XOM, CVX, SPY, VIXY, ...), development period 2020-2023 (~34 signal months). Model Z buys two $1,000 stakes (one at the close, one the next morning), with a +3% target, a 10-15% stop and a 60-session limit. It wins about 90% of the time from a gradient-boosting forecast, but rare sector slides stop out both stakes. CNQ's own daily jumps showed alpha ~0 (no self-excitation).

---

## Q1. First-passage / barrier probabilities and optimal take-profit / stop-loss rules (core of M5)

### Takeaway
Exact first-passage results exist for the double-exponential jump diffusion (Kou-Wang 2003, made faster by Belkaid-Utzet 2016) and for regime-switching Lévy models with phase-type jumps (Jiang-Pistorius 2008). However, the verified results are **one-sided** first passage or perpetual problems, not the **two-sided exit with a 60-session time limit** that M5 needs. The optimal take-profit/stop-loss literature (Bertram 2010; Leung-Li 2015; Baviera-Santagostino Baldi 2017; Lipton-López de Prado 2020) is built on Ornstein-Uhlenbeck mean reversion and contains no ML component. A 2026 paper (Huang-Kudryavtsev) trains neural networks to *approximate* Kou-model barrier-crossing probabilities. That makes the ML a fast solver, not a competing forecaster.

### Cited Findings (ledger)

**1. [V] Kou, S. G. & Wang, H. (2003). "First passage times of a jump diffusion process." *Advances in Applied Probability* 35(2), 504-531. DOI 10.1239/aap/1051201658.** — [Cambridge Core](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D)
- Paper states: studies first passage times to flat boundaries for a double-exponential jump diffusion (Brownian motion plus double-exponentially distributed jumps). It derives explicit Laplace transforms of the first-passage-time distribution and of the joint distribution of the process and its running maximum. It notes that overshoot normally rules out analytic solutions and that the double-exponential case is an exception. Applications include barrier and lookback options.
- Assumptions: time-homogeneous Lévy dynamics, i.i.d. double-exponential jump sizes, constant jump intensity, a single flat barrier.
- Relation (our commentary): **component** of M5. It gives the single-regime "fair" probability of reaching one barrier. M5 needs P(hit +3% before the stop, within 60 sessions). That is a two-sided, finite-horizon problem, and the record we saw does not give it. Regime switching and peer-driven intensities also break the closed form, so in practice this is a benchmark or test case for a Monte Carlo/PIDE engine.

**2. [V] Belkaid, A. & Utzet, F. (2016). "Efficient computation of first passage times in Kou's jump-diffusion model." arXiv:1604.06028 [math.PR] (v3, 29 Nov 2016).** — [arXiv](https://www.arxiv.org/abs/1604.06028)
- Paper states: revisits the Kou-Wang Laplace transforms, derives a simpler joint transform and extends the transforms to the complex plane. This allows Fourier-series inversion, which the authors report is considerably faster and more accurate.
- Assumptions: same as Kou-Wang.
- Relation (our commentary): **computational component** for a fast, exact single-regime check of the GPU Monte Carlo in M5.

**3. [V] Jiang, Z. & Pistorius, M. (2008). "On perpetual American put valuation and first-passage in a regime-switching model with jumps." *Finance and Stochastics* 12(3), 331-355. DOI 10.1007/s00780-008-0065-9; arXiv:0803.2302.** — [IDEAS record](https://ideas.repec.org/a/spr/finsto/v12y2008i3p331-355.html); [ar5iv full text](https://ar5iv.labs.arxiv.org/html/0803.2302)
- Paper states: an exponential regime-switching Lévy model in which a finite-state Markov chain modulates drift, volatility and jump rates, with compound-Poisson double phase-type jumps. It computes first-passage expectations below a regime-dependent level using a fluid embedding and a new matrix Wiener-Hopf factorization, and applies them to the perpetual American put.
- Assumptions: exogenous finite-state Markov regime, phase-type jumps, one-sided crossing, infinite horizon.
- Relation (our commentary): **closest structural prior for M5's regime-switching jump diffusion.** M5 differs in three ways: (i) regime and jump intensities depend on *peer-fund state*, not an autonomous Markov chain; (ii) M5 needs a two-sided exit; (iii) M5 has a 60-session horizon. Each of these pushes M5 toward Monte Carlo or a PIDE solver.

**4. [V] Lipton, A. & López de Prado, M. (2020). "A closed-form solution for optimal mean-reverting trading strategies." arXiv:2003.10502 (q-fin.TR); IDEAS lists it in *Int. J. Theoretical and Applied Finance* 23(08).** — [arXiv](https://arxiv.org/abs/2003.10502v1); [IDEAS](https://ideas.repec.org/a/wsi/ijtafx/v23y2020i08ns0219024920500569.html)
- Paper states: models prices as an Ornstein-Uhlenbeck process and derives optimal profit-taking and stop-loss levels analytically with the method of heat potentials. Previously these levels were found by Monte Carlo maximization of the Sharpe ratio.
- Assumptions: OU (mean-reverting) dynamics, no jumps, no regime switching.
- Relation (our commentary): **closest prior for M5's by-product, the "fair, model-consistent target/stop pair."** It contrasts with M5 in two ways: it has no jumps or regimes, and it uses no ML probability. Whether CNQ shows OU-like mean reversion over a 60-session horizon is untested.

**5. [V] Bertram, W. K. (2010). "Analytic solutions for optimal statistical arbitrage trading." *Physica A* 389(11), 2234-2243. DOI 10.1016/j.physa.2010.01.045.** — [EconPapers](https://econpapers.repec.org/RePEc:eee:phsmap:v:389:y:2010:i:11:p:2234-2243)
- Paper states: models the price as an OU process and uses first-passage-time analysis to derive the mean and variance of trade length and return. It compares strategies that maximize expected return with strategies that maximize the Sharpe ratio, and gives an exact solution for the expected-return case.
- Assumptions: OU, entry and exit bands, no stop-loss in the base model.
- Relation (our commentary): **background**. A first-passage-based expected return per unit time is the right objective for M5's choice of target and stop.

**6. [V] Leung, T. & Li, X. (2015). "Optimal mean reversion trading with transaction costs and stop-loss exit." arXiv:1411.5062 (Columbia IEOR).** — [arXiv PDF](https://arxiv.org/pdf/1411.5062.pdf)
- Paper states: entry and exit on an OU spread with transaction costs, framed as an optimal double stopping problem. With a stop-loss L, the entry region lies strictly above L, and the optimal take-profit level strictly *decreases* as the stop-loss level rises (Prop. 5.3). If L reaches a critical level, immediate liquidation is optimal.
- Assumptions: OU, fixed transaction costs, infinite horizon.
- Relation (our commentary): **component and contrast.** Its result that a tighter stop implies a lower optimal take-profit is directly relevant to choosing model Z's 10-15% stop and +3% target as a pair. It has no jumps and no ML.

**7. [V] Baviera, R. & Santagostino Baldi, T. (2017). "Stop-loss and leverage in optimal statistical arbitrage with an application to energy market." arXiv:1706.07021 [q-fin.PM].** — [arXiv PDF](https://arxiv.org/pdf/1706.07021)
- Paper states: extends Bertram's framework with a stop-loss and leverage. For an OU log-price it derives closed-form expected first-exit times and a long-run return that is an elementary function of the stop-loss. The application is a heating-oil (NYMEX) vs gas-oil (ICE) futures spread on half-hourly data, with the stop set at -1.96 stationary standard deviations.
- Assumptions: OU, no jumps, fixed stop level, proportional costs.
- Relation (our commentary): an **energy-market example** of choosing a stop by first-exit analysis. It shows how M5's fair target/stop could be optimized. The energy-futures spread is not a single equity.

**8. [V] Huang, G. & Kudryavtsev, O. (2026). "Barrier crossing probability prediction using spiking neural networks under the Kou jump-diffusion model." *Journal of Mathematical Sciences* (Springer), DOI 10.1007/s10958-026-08653-3, online 9 Oct 2026.** — [Springer](https://link.springer.com/article/10.1007/s10958-026-08653-3)
- Paper states: trains spiking neural networks on high-precision Fourier-method values of barrier-crossing (survival) probabilities, which solve PIDEs, under the Kou model. It reports a mean absolute error of 0.0018 and a relative error of 0.81%, 0.16 ms inference per sample, and a tail relative error of 1.05% vs 10.7% for a comparable ANN. Only the abstract was visible (paywall).
- Assumptions: Kou dynamics, a single regime, a neural net used as a surrogate solver.
- Relation (our commentary): **component (fast solver) and contrast.** It is the most recent work joining ML and barrier probabilities, but the ML *approximates* the structural probability. M5 instead *compares* an independent data-driven ML forecast against the structural probability. This paper does not anticipate M5's "edge certificate."

### Inferences
- (Ours) No verified source gives a closed form for the M5 quantity P(τ₊ < τ₋ ∧ 60 sessions) under regime switching driven by peer covariates. Monte Carlo (GPU) or a PIDE solver is the realistic route, with Kou-Wang/Belkaid-Utzet as a single-regime accuracy check.
- (Ours) The OU take-profit/stop literature (items 4-7) gives the *structure* of the "fair target/stop pair" output. Leung-Li's result that a tighter stop means a lower optimal target suggests M5 should optimize the stop and target jointly rather than fixing +3%.
- (Ours) M5's "fair" probability depends entirely on the specification. If the jump-diffusion leaves out the peer-driven slide mechanism that actually stops out model Z, its fair probability will be too high and the certificate will wrongly reject good trades, or the reverse. Model risk is the main threat to M5.

### Gaps
- No verified paper gives a two-sided, finite-horizon exit probability for a regime-switching double-exponential jump diffusion. Guo's regime-switching papers were not located in this session.
- Monte Carlo barrier-crossing corrections such as the Brownian-bridge correction for jump diffusions (e.g., Metwally-Atiya) were not verified this session.
- Whether CNQ follows OU-like dynamics over 60 sessions is not established. It is an empirical question for the project.

---

## Q2. Calibrated ML probabilities vs structural / "fair" probabilities (M5 certificate logic)

### Takeaway
Calibration of classifier probabilities is well established. Boosted trees produce sigmoid-distorted probabilities that Platt scaling or isotonic regression can fix (Niculescu-Mizil-Caruana 2005), and Venn-Abers predictors return a calibrated probability *interval* (Vovk-Petej 2014). "Fair" probabilities from option prices come from Breeden-Litzenberger (1978), but those are risk-neutral probabilities. No verified paper compares a calibrated ML win probability against a structural first-passage probability to gate trades.

### Cited Findings (ledger)

**9. [V] Niculescu-Mizil, A. & Caruana, R. (2005). "Predicting good probabilities with supervised learning." *Proc. ICML 2005*, 625-632. DOI 10.1145/1102351.1102430.** — [ML Anthology record](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting)
- Paper states: maximum-margin methods such as boosted trees and boosted stumps push predicted probabilities away from 0 and 1, a sigmoid distortion. Naive Bayes pushes toward 0 and 1, while neural nets and bagged trees are well calibrated. After Platt scaling or isotonic regression, boosted trees, random forests and SVMs give the best probabilities.
- Assumptions: i.i.d. benchmark datasets and a held-out calibration set.
- Relation (our commentary): **essential component.** Model Z is gradient-boosted, so its raw scores should not be compared with a structural probability until they are calibrated. With only ~34 signal months, isotonic regression will overfit, so Platt scaling (two parameters) or a beta calibration is safer.

**10. [V] Vovk, V. & Petej, I. (2014). "Venn-Abers predictors." *Proc. UAI 2014* (PMLR R12, 539-548); arXiv:1211.0025.** — [ar5iv](https://ar5iv.arxiv.org/html/1211.0025); [PMLR record](https://proceedings.mlr.press/r12/holloway14a.html). The PMLR page's abstract text did not match the title; the arXiv version was used.
- Paper states: Venn-Abers predictors are Venn predictors built on isotonic regression and can wrap any scoring classifier. Under i.i.d. data the output is a pair of probabilities (p₀, p₁), at least one of which is perfectly calibrated. On nine UCI datasets they usually improved on Zadrozny-Elkan isotonic calibration.
- Assumptions: exchangeable (i.i.d.) observations.
- Relation (our commentary): **natural certificate component.** A conservative edge certificate is "lower Venn-Abers probability p₀ > fair probability + margin," and the width p₁ − p₀ would show how thin the 34-month sample is. The exchangeability assumption is questionable for monthly signals that cluster in regimes.

**11. [V] Breeden, D. T. & Litzenberger, R. H. (1978). "Prices of state-contingent claims implicit in option prices." *Journal of Business* 51(4), 621-651. DOI 10.1086/296025.** — [EconPapers record](https://econpapers.repec.org/RePEc:ucp:jnlbus:v:51:y:1978:i:4:p:621-51) (record only; no abstract on page)
- Paper states (from the record): infers state-contingent claim prices from observed option prices.
- Assumptions: a continuum of strikes (in practice, interpolation).
- Relation (our commentary): **alternative "fair" benchmark.** Option-implied (risk-neutral) barrier probabilities for CNQ could replace or cross-check the jump-diffusion fair probability. Risk-neutral probabilities include risk premia (crash insurance), so they are expected to *understate* the physical probability of reaching +3%. A certificate built on them would be biased toward trading.

### Inferences
- (Ours) The M5 certificate amounts to a hypothesis test: H₀ is that the ML edge over a structural model is zero. With ~34 signals and a ~90% base rate, a 5-point edge cannot be statistically distinguished. The certificate should be judged on whether it removes the losing months, not on calibration error alone.
- (Ours) The closest practitioner idea is López de Prado's meta-labeling, a secondary classifier that filters primary signals. It has no structural benchmark (see Gaps; seen only second-hand).

### Gaps
- Platt (1999), Zadrozny & Elkan (2001/2002), Joubert (2022) "Meta-labeling: theory and framework" (*J. Financial Data Science* 4(3)) and Meyer-Barziy-Joubert (2023) "Meta-labeling: calibration and position sizing" were seen only in Wikipedia's reference list ([Wikipedia: Meta-Labeling](https://en.wikipedia.org/wiki/Meta-Labeling)). They are NOT counted. López de Prado (2018) *Advances in Financial Machine Learning* (triple-barrier labelling) was likewise seen only second-hand.
- No verified paper compares ML probabilities with option-implied barrier probabilities for single stocks.

---

## Q3. Multivariate / marked Hawkes, ETAS, exogenous drivers, estimation and bias (core of M6)

### Takeaway
The building blocks of M6 are well developed: mutually exciting jumps across markets (Aït-Sahalia et al. 2015), marked multivariate Hawkes models (Embrechts et al. 2011), ETAS with magnitude-dependent productivity (Ogata and co-authors), EM / stochastic declustering (Veen-Schoenberg 2008; Mohler et al. 2011), exogenous Hawkes components (Rambaldi et al. 2015), inhibition (Bonnet et al. 2021) and peaks-over-threshold Hawkes for extremes (Chavez-Demoulin et al. 2005; Grothe et al. 2014; Tomlinson et al. 2022). Energy-specific evidence also exists: energy-ETF jump contagion driven by crude-oil and S&P jumps (Yang et al. 2022), self-exciting oil jumps (Gonzato-Sgarra 2021) and oil-equity Hawkes linkage (Wang et al. 2022). Two warnings bear directly on M6. Bormetti et al. (2015) find that a plain multivariate Hawkes model *cannot* reproduce cross-asset cojump synchronization and that a one-factor Hawkes model is needed. Filimonov-Sornette (2015) show that nonstationarity biases branching ratios upward.

### Cited Findings (ledger)

**12. [V] Aït-Sahalia, Y., Cacho-Diaz, J. & Laeven, R. J. A. (2015). "Modeling financial contagion using mutually exciting jump processes." *Journal of Financial Economics* 117(3), 585-606 (NBER WP 15850, 2010).** — [NBER](https://www.nber.org/papers/w15850)
- Paper states: returns with drift, volatility and Hawkes mutually exciting jumps, where a jump in one region or segment raises jump intensity locally and abroad. Intensities mean-revert between jumps. The authors find self-excitation in the US and other markets, with US jumps spreading quickly abroad and weaker evidence in the reverse direction.
- Assumptions: parametric exponential kernels and a few large aggregate markets (indices).
- Relation (our commentary): **foundational prior for M6.** M6 swaps market-level jumps for *sector co-exceedance events* on 30-minute bars and adds oil as an exogenous driver.

**13. [V] Bacry, E., Mastromatteo, I. & Muzy, J.-F. (2015). "Hawkes processes in finance." arXiv:1502.04592; *Market Microstructure and Liquidity* 1(1) (World Scientific DOI 10.1142/S2382626615500057).** — [arXiv](https://arxiv.org/abs/1502.04592)
- Paper states: a review of Hawkes processes in high-frequency finance covering definitions and properties, and applications to volatility estimation, market stability, systemic-risk contagion, optimal execution and order-book dynamics.
- Relation (our commentary): **reference survey** for M6's estimation choices.

**14. [V] Embrechts, P., Liniger, T. & Lin, L. (2011). "Multivariate Hawkes processes: an application to financial data." *Journal of Applied Probability* 48(A), 367-378. DOI 10.1239/jap/1318940477.** — [Cambridge Core](https://www.cambridge.org/core/journals/journal-of-applied-probability/article/multivariate-hawkes-processes-an-application-to-financial-data/6B92AF7568A19E9DD7528EEF6745BB07)
- Paper states: maximum likelihood estimation for multivariate Hawkes processes with possibly dependent marks, mostly graphical goodness-of-fit tools, and two financial datasets.
- Relation (our commentary): **component.** It provides marked multivariate Hawkes likelihood and diagnostics. The mark in M6 would be the number of names exceeding, or the size of the excess.

**15. [V] Ogata, Y., Katsura, K. & Tanemura, M. (c. 2001, ISM manuscript). "Modeling of spatio-temporal seismic activity and its residual analysis." Institute of Statistical Mathematics, Tokyo.** — [ISM PDF](https://www.ism.ac.jp/~ogata/RM779/as_it_is/main_double.pdf)
- Paper states: defines ETAS as λ(t) = µ + Σ K₀·exp(α(Mᵢ−M₀)) / (t−tᵢ+c)^p, with background µ, modified-Omori decay and magnitude-dependent productivity, estimated by MLE. It credits Ogata (1988, *JASA* 83(401), 9-27) with introducing the model and extends it to space-time.
- Relation (our commentary): **component.** It gives the "ETAS-like" form for M6. The co-exceedance "magnitude" (breadth of the slide across names, or its size) plays the role of Mᵢ, and α measures whether broader slides trigger more slides.

**16. [V] Veen, A. & Schoenberg, F. P. (2008). "Estimation of space-time branching process models in seismology using an EM-type algorithm." *JASA* 103, 614-624.** — [EconPapers record](https://econpapers.repec.org/RePEc:bes:jnlasa:v:103:y:2008:m:june:p:614-624); [eScholarship preprint PDF](https://escholarship.org/content/qt7zm0v7tg/qt7zm0v7tg.pdf)
- Paper states: treats the branching structure (whether each event is background or was triggered by event j) as missing data. In simulations EM converged near the true values from 8 of 8 starting points, against 2 of 8 for direct MLE, and was considerably less biased for most parameters except the background rate µ. The log-likelihood is often very flat. EM can still reach local maxima.
- Relation (our commentary): **the estimation method M6 names.** It is especially useful because sector-slide events in 2020-2023 will be few and the likelihood flat.

**17. [V] Mohler, G. O., Short, M. B., Brantingham, P. J., Schoenberg, F. P. & Tita, G. E. (2011). "Self-exciting point process modeling of crime." *JASA* 106(493).** — [author PDF](https://mshort9.math.gatech.edu/papers/crime3.pdf)
- Paper states: adapts seismological self-exciting models to burglary (Los Angeles, 2004-2005), with a background rate varying in space and time plus a nonparametric triggering kernel. It is estimated by stochastic declustering with variable-bandwidth kernel density estimation (EM-like) and beat prospective hotspot maps in forecasting.
- Relation (our commentary): an **outside-finance precedent** for nonparametric ETAS. Its time-varying background, analogous to an intraday-seasonal and oil-driven baseline, is the pattern M6 needs.

**18. [V] Filimonov, V. & Sornette, D. (2012). "Quantifying reflexivity in financial markets: towards a prediction of flash crashes." *Physical Review E* 85, 056108; arXiv:1201.3572.** — [arXiv](https://arxiv.org/abs/1201.3572)
- Paper states: fits a Hawkes model to E-mini S&P 500 futures (1998-2010) to measure endogeneity. The share of price changes attributed to exogenous information fell from about 70% (1998) to under 30% (2007 onward).
- Relation (our commentary): **component.** The branching ratio (endogeneity) of the sector co-exceedance process is a natural "slide-regime" state variable for M6.

**19. [V] Filimonov, V. & Sornette, D. (2015). "Apparent criticality and calibration issues in the Hawkes self-excited point process model: application to high-frequency financial data." *Quantitative Finance* 15(8), 1293-1314.** — [IDEAS](https://ideas.repec.org/a/taf/quantf/v15y2015i8p1293-1314.html)
- Paper states: outliers, power-law kernel regularization and edge effects bias the branching ratio upward. Regime shifts and mixtures of Poisson processes produce *spurious* apparent criticality. Results are sensitive to overnight gaps, intraday seasonality and detrending, and the likelihood surface requires exhaustive search.
- Relation (our commentary): **critical caution for M6.** 2020-2023 includes the COVID crash and the 2022 energy regime change. Without a time-varying background these will masquerade as self-excitation. Intraday seasonality on 30-minute bars must be removed first.

**20. [V] Rambaldi, M., Pennesi, P. & Lillo, F. (2015). "Modeling FX market activity around macroeconomic news: a Hawkes process approach." *Physical Review E* 91, 012819; arXiv:1405.6047.** — [arXiv](https://www.arxiv.org/abs/1405.6047)
- Paper states: the Hawkes intensity is the sum of a self-exciting part and an exogenous component generated by pre-announced macro news, with an extension to pre-announcement (non-causal) effects.
- Relation (our commentary): **template for M6's exogenous oil driver.** Oil moves are not pre-scheduled, so the exogenous term must be a covariate or a second point process (USO/BNO exceedances) rather than a fixed schedule.

**21. [V] Bonnet, A., Martinez Herrera, M. & Sangnier, M. (2021). "Maximum likelihood estimation for Hawkes processes with self-excitation or inhibition." arXiv:2103.05299.** — [arXiv](https://arxiv.org/abs/2103.05299)
- Paper states: an MLE method for univariate Hawkes processes that also allows self-inhibition (exponential kernel), more accurate than alternatives in the inhibition setting.
- Relation (our commentary): **component.** A rally in oil, or a recovery bar, could *inhibit* slide intensity. Allowing negative cross-effects avoids forcing every interaction to be excitatory.

**22. [V] Chavez-Demoulin, V., Davison, A. C. & McNeil, A. J. (2005). "Estimating value-at-risk: a point process approach." *Quantitative Finance* 5(2), 227-234. DOI 10.1080/14697680500039613.** — [IDEAS](https://ideas.repec.org/a/taf/quantf/v5y2005i2p227-234.html)
- Paper states: a self-exciting (Hawkes-type) marked point process for exceedances over a high threshold, giving VaR estimates that are backtested.
- Relation (our commentary): **closest univariate prior** for "Hawkes on threshold exceedances." M6 makes the events cross-sectional co-exceedances.

**23. [V] Grothe, O., Korniichuk, V. & Manner, H. (2014). "Modeling multivariate extreme events using self-exciting point processes." *Journal of Econometrics* 182(2), 269-289. DOI 10.1016/j.jeconom.2014.03.011.** — [EconPapers](https://econpapers.repec.org/RePEc:eee:econom:v:182:y:2014:i:2:p:269-289)
- Paper states: a multivariate peaks-over-threshold model with self-exciting Poisson intensity that captures clustering in both the magnitudes and the arrival times of extremes and time-varying dependence. It covers estimation and goodness-of-fit and is applied to two stock markets.
- Relation (our commentary): **closest methodological prior for M6's marked exceedance Hawkes.** It is applied to two markets with daily data. M6 targets about 25 series on 30-minute bars, reduces them to a sector co-exceedance count and adds an oil covariate.

**24. [V] Bormetti, G., Calcagnile, L. M., Treccani, M., Corsi, F., Marmi, S. & Lillo, F. (2015). "Modelling systemic price cojumps with Hawkes factor models." arXiv:1301.6141; *Quantitative Finance* 15(7), 1137-1156 (per the RePEc handle in search results).** — [arXiv](https://arxiv.org/abs/1301.6141)
- Paper states: 20 large-cap Italian stocks at high frequency show many cojumps. *Neither multivariate Poisson nor multivariate Hawkes* models describe the jump dynamics. A one-factor Hawkes model captures both time clustering and strong cross-asset synchronization.
- Relation (our commentary): **the closest finance prior to M6 and a design guide.** It supports M6's choice to model a *common* co-exceedance event process, a factor, rather than a 25-dimensional mutually exciting Hawkes model. That also helps with sample size.

**25. [V] Tomlinson, M. F., Greenwood, D. & Mucha-Kruczyński, M. (2022). "2T-POT Hawkes model for left- and right-tail conditional quantile forecasts of financial log-returns: out-of-sample comparison of conditional EVT models." arXiv:2202.01043.** — [arXiv HTML](https://arxiv.org/html/2202.01043)
- Paper states: left- and right-tail exceedances share one conditional intensity with self- and cross-excitation, exponential kernels and marks. Exceedance sizes follow a conditional GPD whose scale depends on the intensity. Applied to six indices (1975-2022), it beats GARCH-EVT at the 5% level and below. **No exogenous covariates.**
- Relation (our commentary): **component.** Cross-excitation from up-tail to down-tail events could let oil rallies or panics feed slides. Its explicit lack of exogenous drivers is the gap M6 targets.

**26. [V] Giesecke, K., Spiliopoulos, K. & Sowers, R. B. (2013). "Default clustering in large portfolios: typical events." *Annals of Applied Probability* 23(1), 348-385. DOI 10.1214/12-AAP845; arXiv:1104.1773.** — [arXiv PDF](https://arxiv.org/pdf/1104.1773v3)
- Paper states: each firm's default intensity depends on idiosyncratic risk, a shared systematic factor and *past defaults* (contagion). The authors prove a law of large numbers for the pool default rate.
- Relation (our commentary): an **outside-equity (credit contagion) analogue.** The structure "systematic factor + self-exciting contagion" maps onto M6's "oil (exogenous) + sector co-exceedance (self-exciting)."

**27. [V] Gresnigt, F., Kole, E. & Franses, P. H. (2015). "Interpreting financial market crashes as earthquakes: A new early warning system for medium term crashes." *Journal of Banking & Finance* 56, 123-139. DOI 10.1016/j.jbankfin.2015.03.003.** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378426615000643)
- Paper states: ETAS fitted to *extreme negative* daily S&P 500 returns (1957-2008, out-of-sample 2008-2013) gives probabilities of crash days within a 5-day window. Larger events trigger more events, and the model beats GARCH- and ACD-based early warning systems on hit rate and Hanssen-Kuiper skill score.
- Relation (our commentary): **closest prior to M6's "slide hazard used as a veto."** The differences are that it is univariate (index), daily and has no exogenous oil driver, and it is used for warning rather than for gating a second stake.

**28. [V] Adelfio, G., Agosto, A., Chiodi, M. & Giudici, P. (2020). "Financial contagion through space-time point processes." *Statistical Methods & Applications*, DOI 10.1007/s10260-020-00538-2.** — [DNB PDF](https://d-nb.info/1217191690/34)
- Paper states: a space-time ETAS for daily CDS shocks (above the 99th percentile; 1,084 events) of about 54 European financials (2008-2015). "Space" is a 2-D multidimensional-scaling embedding of CDS co-movement, and the model beats a Poisson autoregression for forecasting clusters.
- Relation (our commentary): **closest prior for "ETAS across many names."** Embedding the 25 CNQ peers in a similarity space and using a space-time ETAS is an alternative to collapsing them into one co-exceedance count.

**29. [V] Yang, S. Y., Liu, Y., Yu, Y. & Mo, S. Y. K. (2022). "Energy ETF return jump contagion: a multivariate Hawkes process approach." *European Journal of Finance* 28(7), 761-783. DOI 10.1080/1351847X.2021.1903962.** — [Stevens record](https://researchwith.stevens.edu/en/publications/energy-etf-return-jump-contagion-a-multivariate-hawkes-process-ap/)
- Paper states: intraday jumps in energy ETFs modeled with a multivariate Hawkes process. Negative jumps self-excite more strongly. Negative jumps in the S&P 500 and in crude-oil futures (CLC1) affect ETFs more than positive jumps, and the oil effect is shorter-lived than the S&P effect.
- Relation (our commentary): **closest energy-sector prior to M6** (energy funds, oil and the equity index as drivers, intraday). It models per-asset jump events rather than cross-sectional co-exceedances, and it does not use the intensity for trade gating. Its finding that the S&P effect outlasts the oil effect suggests M6 should include SPY or VIXY as a second exogenous driver, not only oil.

**30. [V] Gonzato, L. & Sgarra, C. (2021). "Self-exciting jumps in the oil market: Bayesian estimation and dynamic hedging." *Energy Economics* 99, 105279.** — [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0140988321001845)
- Paper states: a WTI jump-diffusion with Hawkes-type, path-dependent jump intensity, stochastic volatility with co-jumps and a convenience yield, estimated by sequential Monte Carlo (2008-2018). It finds self-excitation and better futures forecasts than constant-intensity models.
- Relation (our commentary): **component.** It supports treating oil jumps as self-exciting. Its Hawkes-jump-diffusion is also a candidate specification for M5's structural model, with CNQ's jump intensity driven by oil.

**31. [V] Wang, D.-H., Yao, Y.-W. & Wang, N. (2022). "Research on linkage effect of large fluctuations between international crude oil market and Chinese stock market based on Hawkes process." *Chinese Journal of Management Science* 30(8), 36-43.** — [journal page](https://www.zgglkx.com/EN/10.16381/j.cnki.issn1003-207x.2019.1889)
- Paper states: a bivariate *marked* Hawkes model of large Brent and CSI300 moves (2007-2019). Self-excitation in both is strong. Mutual excitation is statistically significant but weaker than self-excitation.
- Relation (our commentary): **component and evidence.** Oil-to-equity cross-excitation is real but modest, so the oil driver in M6 may add little beyond the sector's own clustering. This should be tested.

### Inferences
- (Ours) The absence of self-excitation in CNQ alone (alpha ~0) does not rule out M6. Bormetti et al. found that synchronization across names, not single-name self-excitation, is the dominant structure, and Yang et al. found strong negative-jump self-contagion at the energy-*group* level.
- (Ours) Given ~4 years of data and rare slides, a low-dimensional factor/ETAS model (one co-exceedance process with marks, exponential kernel, a baseline driven by oil and SPY, and EM estimation) is more defensible than a 25-dimensional Hawkes model. Filimonov-Sornette (2015) imply that a time-varying baseline is mandatory to avoid spurious self-excitation.

### Gaps
- Hawkes (1971, *Biometrika*) and Ogata (1988, *JASA*) were seen only as search hits and in-text citations (the record page was empty or blocked). They are NOT counted.
- Nonparametric Hawkes estimation in finance (e.g., Bacry-Muzy kernel estimation) and small-sample bias studies beyond Filimonov-Sornette were not verified.
- "Extreme jump risk contagion across oil and stock markets: evidence from a Hawkes process" (*Applied Economics*, 2025, DOI 10.1080/00036846.2025.2608363) appeared in search but could not be fetched (site error). It is NOT counted and should be checked; it may be close to M6.
- "Analysis of contagion in China's stock market: a Hawkes process perspective" (arXiv:2512.08000) appeared in search but was not opened.

---

## Q4. Extremal index, clustering of extremes, tail dependence, co-exceedances and systemic risk (M6 spacing and veto)

### Takeaway
Extremal-index estimators (Smith-Weissman 1994; Ferro-Segers 2003 intervals estimator with automatic declustering; Süveges 2007 likelihood estimator) give θ, with mean cluster size about 1/θ. Ledford-Tawn (1996), Heffernan-Tawn (2004) and Poon et al. (2004) show that whether variables are asymptotically dependent or independent determines how joint extremes behave. Bae-Karolyi-Stulz (2003) introduced counting simultaneous extreme returns across markets (co-exceedances) as a contagion measure. CoVaR and MES are standard systemic tail measures. No verified paper uses 1/θ to space trade entries.

### Cited Findings (ledger)

**32. [V] Ferro, C. A. T. & Segers, J. (2003). "Inference for clusters of extreme values." *JRSS B* 65(2), 545-556. DOI 10.1111/1467-9868.00401.** — [IDEAS](https://ideas.repec.org/a/bla/jorssb/v65y2003i2p545-556.html)
- Paper states: the choice of declustering scheme strongly affects cluster estimates. The authors propose automatic declustering based on the asymptotic distribution of times between exceedances, using an extremal-index estimate obtained *before* declustering, plus a bootstrap for variability.
- Relation (our commentary): **component (θ and the cluster-separation run length) for M6's stake spacing.** The intervals estimator works directly on inter-exceedance times of the co-exceedance series.

**33. [V] Smith, R. L. & Weissman, I. (1994). "Estimating the extremal index." *JRSS B* 56(3), 515-528. DOI 10.1111/j.2517-6161.1994.tb01997.x.** — [BibBase record](https://bibbase.org/network/publication/smith-weissman-estimatingtheextremalindex-1994); [Scilit record](https://scilit.com/publications/a85fb37ae1aa75681fb8e6a3a1a62d14)
- Paper states: reviews extremal-index estimators, proposes an optimality criterion balancing bias and variance and develops theory for a doubly stochastic process.
- Relation (our commentary): **component** (blocks and runs estimators, and the bias-variance choice of block or run length).

**34. [V] Süveges, M. (2007). "Likelihood estimation of the extremal index." *Extremes* 10, 41-55. DOI 10.1007/s10687-007-0034-2.** — [Springer](https://link.springer.com/doi/10.1007/s10687-007-0034-2)
- Paper states: extends Ferro-Segers with a likelihood based on the point-process behavior of exceedances, giving MLE and iterative least-squares estimators and a diagnostic for the D⁽²⁾(uₙ) condition under which the MLE is valid.
- Relation (our commentary): **component.** It is the likelihood-based θ estimator to use, with the D⁽²⁾ diagnostic as a check before trusting 1/θ.

**35. [V] Ledford, A. W. & Tawn, J. A. (1996). "Statistics for near independence in multivariate extreme values." *Biometrika* 83(1), 169-187. DOI 10.1093/biomet/83.1.169.** — [Scilit](https://scilit.com/publications/85d3b29c0e6aaf168fce1a3d821a3a4b)
- Paper states: a threshold model for joint tails under near independence, tests for independence of extremes and a new coefficient characterizing joint tail dependence.
- Relation (our commentary): **diagnostic.** The coefficient (η) indicates whether CNQ and sector slides are asymptotically dependent. If they are, no time spacing makes the two stakes' stop-outs independent.

**36. [V] Heffernan, J. E. & Tawn, J. A. (2004). "A conditional approach for multivariate extreme values (with discussion)." *JRSS B* 66(3), 497-546.** — [IDEAS](https://ideas.repec.org/a/bla/jorssb/v66y2004i3p497-546.html)
- Paper states: a semiparametric model of the joint distribution conditional on one component being extreme. It works in any dimension and handles cases where only a subset of variables is extreme.
- Relation (our commentary): **alternative or component.** It models "CNQ path | sector co-exceedance is extreme," which is the conditional quantity behind a veto.

**37. [V] Poon, S.-H., Rockinger, M. & Tawn, J. (2004). "Extreme value dependence in financial markets: diagnostics, models, and financial implications." *Review of Financial Studies* 17(2), 581-610.** — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:17:y:2004:i:2:p:581-610). Note: the EconPapers page as parsed listed only Poon as author. The standard citation, and the CEPR DP2762 version in the search results, list Poon, Rockinger & Tawn.
- Paper states: a multivariate EVT framework for joint tails, applied to five major stock indices, showing that traditional dependence measures can misstate portfolio risk.
- Relation (our commentary): **diagnostic background** for testing tail dependence between CNQ and its peers.

**38. [V] Bae, K.-H., Karolyi, G. A. & Stulz, R. M. (2003). "A new approach to measuring financial contagion." *Review of Financial Studies* 16(3), 717-763 (NBER WP 7913).** — [IDEAS](https://ideas.repec.org/a/oup/rfinst/v16y2003i3p717-763.html)
- Paper states: measures contagion as the coincidence of extreme return shocks across countries, modeled with multinomial logistic regression. Contagion is predictable from regional interest rates, exchange-rate changes and conditional volatility. Evidence that negative extremes are more contagious than positive ones is mixed.
- Relation (our commentary): **direct ancestor of M6's co-exceedance event definition.** It is static (logit with covariates) rather than self-exciting. M6's novelty would be a Hawkes/ETAS dynamic on BKS-style co-exceedance counts at intraday frequency with oil as a covariate.

**39. [V] Adrian, T. & Brunnermeier, M. K. (2016). "CoVaR." *American Economic Review* 106(7), 1705-1741. DOI 10.1257/aer.20120555.** — [EconPapers](https://econpapers.repec.org/RePEc:aea:aecrev:v:106:y:2016:i:7:p:1705-41)
- Paper states: CoVaR is the system VaR conditional on an institution being in distress, relative to its median state. Leverage, size, maturity mismatch and booms predict it, and forecasts in 2006:IV predicted more than a third of the CoVaR realized in 2007-2009.
- Relation (our commentary): a **contrast or benchmark.** A "CNQ CoVaR given an XLE/XOP slide" is a simpler static alternative to the M6 hazard.

**40. [V] Acharya, V., Pedersen, L., Philippon, T. & Richardson, M. (2017). "Measuring systemic risk." *Review of Financial Studies* 30(1), 2-47.** — [EconPapers](https://econpapers.repec.org/RePEc:oup:rfinst:v:30:y:2017:i:1:p:2-47.)
- Paper states: systemic expected shortfall rises with leverage and marginal expected shortfall (MES), defined as an institution's losses in the tail of the system's loss distribution, and helped predict systemic risk in 2007-2009.
- Relation (our commentary): **benchmark.** CNQ's MES against the energy basket is a cheap baseline that the M6 veto should beat.

### Inferences
- (Ours) **The extremal-index spacing idea has a conceptual flaw as stated.** 1/θ is the mean *number of exceedances per cluster* (and, through inter-exceedance times, a cluster duration of hours to days on 30-minute bars). Model Z's two stakes are held for up to 60 sessions with the same stop logic. Spacing the *entries* by a cluster length does not make the stop-out *outcomes* independent, because both positions are exposed to the same later slides over overlapping 60-session windows. Spacing helps only if the danger is concentrated in the first hours after entry, i.e., the first stake enters inside an active cluster. The M6 hazard veto addresses that case more directly.
- (Ours) BKS-style co-exceedance counts plus the Bormetti factor finding suggest defining the M6 event as "≥ k of N energy names in their lower q-tail in the same 30-minute bar," with the mark equal to the count or the sum of excesses.

### Gaps
- No verified paper uses the extremal index or cluster length to time position entries or to diversify across stakes.
- Extremal-index estimation on intraday, seasonally adjusted data with only 2020-2023 history (very few sector-slide clusters) has not been studied in any verified source. Small-sample θ estimates will be highly uncertain.

---

## Q5. Novelty search (dated 2026-12-03): does published work already do M5 or M6?

### Takeaway
Within the limits of this search (general web search engine; Scholar and Semantic Scholar APIs blocked), **no published work was found that does M5** (a structural first-passage "fair" win probability used as a benchmark that a calibrated ML probability must beat before a trade or second stake is allowed), and **none was found that does M6 as a whole** (a Hawkes/ETAS model on intraday sector co-exceedance events with an oil driver, used as a veto on a second stake, plus extremal-index stake spacing). Close components exist for both, especially for M6 (Yang et al. 2022; Bormetti et al. 2015; Grothe et al. 2014; Gresnigt et al. 2015; Bae-Karolyi-Stulz 2003).

### Cited Findings (query log)

| # | Query (2026-12-03) | Mode | Top hits (as returned) | Verdict |
|---|---|---|---|---|
| N1 | "fair win probability barrier jump diffusion machine learning edge" | extended | Huang-Kudryavtsev 2026 SNN barrier-crossing under Kou ([Springer](https://link.springer.com/article/10.1007/s10958-026-08653-3)); exact simulation of jump diffusions (arXiv 1302.6964); "Toward Black-Scholes for prediction markets" (arXiv 2510.15205); blog "Hitting probabilities for diffusion processes" | ML used to *approximate* barrier probabilities, not to beat them. **M5 not found.** |
| N2 | "first passage probability versus classifier probability trading filter" | extended | First-passage textbook chapter (Redner, Ch. 1); MQL5 / TradingView / LuxAlgo practitioner pages | Practitioner material only, no academic match. **M5 not found.** |
| N3 | "co-exceedance Hawkes oil exogenous" | extended | Tomlinson 2T-POT Hawkes ([arXiv](https://arxiv.org/html/2202.01043)); Wang-Yao-Wang 2022 oil-CSI300 Hawkes ([journal](https://www.zgglkx.com/EN/10.16381/j.cnki.issn1003-207x.2019.1889)); Gonzato-Sgarra 2021 ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0140988321001845)); "Can uncertainty affect extreme events in the oil market? A MIDAS touch to dynamic POT models" (ResearchGate, not opened); "Hawkes flocking model" crude/gasoline (aggregator, not opened) | Components only (POT-Hawkes, oil-equity Hawkes). No co-exceedance-count Hawkes with an oil driver. |
| N4 | "Hawkes sector contagion energy stocks" | extended | Yang et al. 2022 energy-ETF jump contagion ([Stevens](https://researchwith.stevens.edu/en/publications/energy-etf-return-jump-contagion-a-multivariate-hawkes-process-ap/)); *Applied Economics* 2025 oil-stock extreme jump contagion (fetch failed); China contagion Hawkes (arXiv 2512.08000, not opened); Aït-Sahalia et al. 2015 | **Closest to M6** (energy, intraday, oil and S&P drivers), but per-asset jumps, no co-exceedance events, no trade gating. |
| N5 | "extremal index position spacing trading cluster length independent bets" | extended | arXiv 2108.00754 (stat.ME); "An overview of the extremal index" (ResearchGate); Ferro thesis Ch. 4 (declustering); scaling/resampling θ estimator (arXiv 1005.4358); metricgate calculators | Only estimation methodology. **Spacing idea not found.** |
| N6 | "ETAS financial contagion intraday" | extended | Gresnigt-Kole-Franses 2015 ETAS crash early warning ([ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0378426615000643)); Adelfio et al. 2020 space-time ETAS for CDS ([DNB](https://d-nb.info/1217191690/34)); Tinbergen DP 2014-067 (likely the Gresnigt working paper); "Testing and modeling jump contagion across international stock markets: a nonparametric intraday approach" (*J. Financial Markets* 2015, IDEAS, not opened) | ETAS in finance exists (daily index crashes; daily CDS). **Intraday sector co-exceedance ETAS with a veto not found.** |
| N7 | "meta-labeling secondary model compared with structural model-implied probability of hitting take-profit barrier" | extended | Substack, MQL5, quant-lesson blogs on triple-barrier and meta-labeling; [Wikipedia: Meta-Labeling](https://en.wikipedia.org/wiki/Meta-Labeling) | Meta-labeling is a secondary ML filter with no structural benchmark. **M5 not found.** |
| N8 | "Hawkes intensity as trading filter avoid entries during extreme event clustering stop-loss" | extended | "Hawkes processes in high-frequency trading" (arXiv 2503.14814, power-law vs exponential kernels); GitHub "MRJD-and-Hawkes-for-Pairs-Trading" (code repo); DEV/MQL5 tutorials | Hobby code or tutorials only. **No peer-reviewed Hawkes-veto paper found.** |

### Inferences
- (Ours) **M5 novelty:** the parts are known: first-passage probabilities (Kou-Wang; Jiang-Pistorius), optimal take-profit/stop (Lipton-López de Prado; Leung-Li), calibration (Niculescu-Mizil-Caruana; Vovk-Petej) and secondary-classifier filtering (meta-labeling, second-hand). The *combination*, an "edge certificate" requiring calibrated ML probability > structural fair probability + margin, appears unpublished. The idea most likely to be called prior art is meta-labeling with calibration (Meyer-Barziy-Joubert 2023, not verified here), which reviewers would raise.
- (Ours) **M6 novelty:** a Hawkes/ETAS model on BKS-style co-exceedance events is a modest but genuine step beyond Grothe et al. 2014 (multivariate POT-Hawkes), Bormetti et al. 2015 (factor Hawkes cojumps) and Yang et al. 2022 (energy ETF jump contagion). The new elements are the cross-sectional count event, the oil (and S&P) exogenous baseline, and using the intensity as a trade veto. The extremal-index stake spacing appears unpublished, but it has the conceptual weakness noted in Q4.
- (Ours) The practical risk is greater than the novelty risk. With 2020-2023 data, the number of sector-slide clusters may be in single digits, so any Hawkes/ETAS estimate is weakly identified (Filimonov-Sornette 2015; Veen-Schoenberg's flat likelihood).

### Gaps
- Google Scholar, Semantic Scholar, Crossref and OpenAlex could not be queried (proxy 403). The novelty verdicts rest on a general web search engine plus publisher and RePEc pages, so absence of evidence is weaker than a full database search.
- Unverified items to check next: *Applied Economics* (2025) "Extreme jump risk contagion across oil and stock markets: evidence from a Hawkes process"; Meyer-Barziy-Joubert (2023) "Meta-labeling: calibration and position sizing"; Joubert (2022); Platt (1999); Zadrozny-Elkan (2001/2002); Hawkes (1971); Ogata (1988); Guo's regime-switching first-passage work; Metwally-Atiya Brownian-bridge jump-diffusion barrier simulation; *J. Financial Markets* (2015) nonparametric intraday jump contagion.
