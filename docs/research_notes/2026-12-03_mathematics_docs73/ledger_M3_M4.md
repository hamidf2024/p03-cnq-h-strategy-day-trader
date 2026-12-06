# Verified literature ledger and novelty search for M3 (Signature Dip Typicality) and M4 (Energy-Block Geometry)

Search date recorded: **2026-12-03**. The ledger has 41 entries: 40 marked **[V]** and 1 marked **[V-record]**. For each one I opened the arXiv abstract page, a PubMed Central/publisher/repository page, or a Crossref/conference record in this session. The [V-record] entry (Laxhammar–Falkman) is the one where I saw only the bibliographic record and no abstract. Entries are numbered 1–42 and number 6 is not counted. No entry comes from memory alone. Where the caller's brief named a venue that the fetched page did not show, I say so. In every entry, "Paper states" is what the source says, and "Commentary" is my own reading of how it relates to M3 or M4.

Access notes: the arXiv search pages and the arXiv/export API are blocked by robots.txt, and curl to arXiv, Semantic Scholar and Crossref was refused by the proxy (403). I therefore verified papers one at a time through arXiv /abs/ and /html/ pages, PMC, MDPI, Crossref (via WebFetch) and conference pages. I did not search Google Scholar or SSRN, which limits the novelty search (see the last section).

---

## Q1. Rough paths, signatures, signature kernels and signature MMD (M3 building blocks)

### Takeaway
M3's mathematical machinery is mature and well documented. Signatures are faithful summaries of a path, the signature kernel can be computed with a PDE solver, and signature-moment MMD gives a metric and a two-sample test on laws of paths. None of these foundation papers deal with trade management.

### Cited Findings

**[V] 1. Lyons, T. (2014). "Rough paths, Signatures and the modelling of functions on streams." arXiv:1405.4537 (survey; the page shows no journal ref).** — [arXiv](https://arxiv.org/abs/1405.4537)
- Paper states: rough path theory describes how highly oscillatory paths interact with nonlinear systems. The signature maps a path to grouplike elements of the tensor algebra, and Hambly–Lyons showed that this map is faithful for bounded-variation paths up to null modifications. Coordinate iterated integrals are proposed as a linear basis for functions on streams in machine learning, and handwriting recognition is one of the applications listed.
- Assumptions: vector-valued paths that are smooth but possibly highly oscillatory, building on Young integration and Chen's iterated-integral algebra.
- Relation to M3: **Foundation (component).** It justifies treating a 1–2 session multichannel path as fully described, up to tree-like equivalence, by its signature.

**[V] 2. Chevyrev, I. & Kormilitzin, A. (2016; v2 2025). "A Primer on the Signature Method in Machine Learning." arXiv:1603.03788; DOI 10.1007/978-3-031-97239-3_1 (Springer book chapter).** — [arXiv](https://arxiv.org/abs/1603.03788)
- Paper states: it defines the signature and its core properties using only classical analysis. It describes a non-parametric ML pipeline in which data are embedded as multidimensional paths whose signatures become features, and it ends with a handwritten-digit classification example.
- Assumptions: paths of bounded variation and an embedding choice (e.g. lead-lag, time augmentation).
- Relation to M3: **Component / practitioner reference** for the embedding choices (time channel, lead-lag, basepoint) and for log-signature truncation.

**[V] 3. Király, F. J. & Oberhauser, H. (2016). "Kernels for sequentially ordered data." arXiv:1601.08169.** The brief says JMLR (2019); the arXiv page showed no journal ref, so I did not verify the venue. — [arXiv](https://arxiv.org/abs/1601.08169)
- Paper states: signature features act as order-aware sample moments and turn any static kernel into a sequence kernel. The kernels can be computed efficiently for discrete sequences and approximate a continuous moment-based form. The paper recovers string kernels and corrects alignment kernels to be positive definite.
- Assumptions: a static base kernel on the state space and discretely sampled sequences.
- Relation to M3: **Component (kernel).** This is the original signature kernel that M3 would use to measure distance from the winners' library.

**[V] 4. Salvi, C., Cass, T., Foster, J., Lyons, T., Yang, W. (2020; v9 2021). "The Signature Kernel is the solution of a Goursat PDE." arXiv:2006.14794; DOI 10.1137/20M1366794.** The 10.1137 DOI prefix points to a SIAM journal, but the page did not name it. — [arXiv](https://arxiv.org/abs/2006.14794)
- Paper states: for continuously differentiable paths, the signature kernel solves a hyperbolic Goursat PDE that depends only on the path increments, so signatures never need to be computed explicitly and GPU solvers can be used. The result extends to geometric rough paths. The `sigkernel` library is released with the paper.
- Assumptions: C¹ paths (or geometric rough paths for the extension) and a static base kernel.
- Relation to M3: **Component (computation).** It makes an untruncated kernel, and therefore MMD, feasible for 6–8 channels × 78–156 bars.

**[V] 5. Chevyrev, I. & Oberhauser, H. (2018; v2 2022). "Signature moments to characterize laws of stochastic processes." arXiv:1810.10971.** The brief cites JMLR 2022; the arXiv page showed no journal ref, so the venue is unverified. — [arXiv](https://arxiv.org/abs/1810.10971)
- Paper states: robust (normalized) signature moments characterize the laws of stochastic processes and yield an MMD-type metric on path laws. The paper studies the topology this metric induces. The metric is computed through the signature kernel and used for a nonparametric two-sample test on stochastic processes.
- Assumptions: random paths, with normalization (robustification) of the signature so that moments determine the law.
- Relation to M3: **Closest theoretical component** to M3's "MMD in signature space." The difference is that M3 scores one new path against a library (one-sample novelty), whereas this paper compares two samples.

**[V] 6. Lee, D. & Oberhauser, H. author page listing (seen record).** I saw it only as a list, so it is **not counted** as a ledger paper. It confirmed related works such as Toth–Oberhauser–Szabó "Random Fourier Signature Features" (arXiv:2311.12214) and Bonnier–Oberhauser "Proper Scoring Rules … for Paths and Time Series" (arXiv:2111.06314). — [arXiv author page](https://arxiv.org/a/oberhauser_h_1)

### Inferences
- (Commentary) Dimension check, my own arithmetic: with d = 8 channels, the truncated signature at level 3 has 8 + 64 + 512 = 584 coordinates, and the level-3 log-signature has 8 + 28 + 168 = 204. A plain Mahalanobis distance in signature space would therefore be singular when the library holds only about 30 winning entries (34 signal months). This is exactly the singular-covariance setting that the variance norm (entry 9) and the kernel approaches (entries 3–5) are built for.
- (Commentary) Normalized/robust signatures (entry 5) matter because the 2020 paths have far larger amplitude than the 2022–2023 paths. Without normalization, typicality scores would mostly measure volatility level.

### Gaps
- I could not check the JMLR venues for entries 3 and 5 on the fetched pages.
- I did not open the original Hambly–Lyons uniqueness paper (Annals of Math. 2010). It is cited only through entry 1.

---

## Q2. Signature-based anomaly/novelty detection, regime detection and signature trading (closest prior work for M3)

### Takeaway
The pieces of M3 exist separately: online signature-MMD regime detection on market baskets, signature plus Mahalanobis (variance norm) anomaly scoring, signature one-class SVM with false-positive bounds, signature optimal stopping for entry/exit, and signature mean-variance trading. I found **no paper** that scores a live trade path against a library of past *successful* trade paths and turns the score into a conformal p-value to veto or exit a position.

### Cited Findings

**[V] 7. Issa, Z. & Horvath, B. (2023). "Non-parametric online market regime detection and regime clustering for multidimensional and path-dependent data structures." arXiv:2306.15835.** — [arXiv](https://arxiv.org/abs/2306.15835)
- Paper states: it builds an online, non-parametric regime-change detector from a path-wise two-sample test based on MMD, with rough-path signatures as the feature map. The metric is tuned for small incoming batches so that it reacts faster, and the paper adds path-wise regime clustering. It is tested on synthetic data, equity baskets and crypto, where it flags periods of turmoil. The abstract describes the tools as "ex-ante market analysis tools" and mentions no trading rules or backtests.
- Assumptions: windows within a regime are samples from a common path law, and a reference window or batch is available.
- Relation to M3: **Closest prior work in finance.** It already does "signature MMD on short multivariate market paths, online," but the reference set is the *recent past regime*, not *past winning trades*, and nothing feeds a position decision.

**[V] 8. Horvath, B., Issa, Z., Muguruza, A. (2021). "Clustering Market Regimes using the Wasserstein Distance." arXiv:2110.11848.** — [arXiv](https://arxiv.org/abs/2110.11848)
- Paper states: Wasserstein k-means clusters segments of a financial time series, each treated as an empirical distribution with finite p-th moment, into regimes. It claims no modelling assumptions on the series and reports clear gains over traditional clustering, measured by within- and between-cluster MMD.
- Assumptions: finite p-th moments. Segments are treated as distributions of returns, so order within a segment is ignored.
- Relation to M3: **Contrast / predecessor.** It is distribution-based rather than path-based. Because it ignores ordering inside a segment, it could not tell a 4-day staircase from the same returns in shuffled order, which is the very property M3 relies on.

**[V] 9. Shao, Z., Chan, R. S.-Y., Cochrane, T., Foster, P., Lyons, T. (2020; v2 2023). "Dimensionless Anomaly Detection on Multivariate Streams with Variance Norm and Path Signature." arXiv:2006.03487.** — [arXiv](https://arxiv.org/abs/2006.03487)
- Paper states: it introduces the "variance norm," a generalization of the Mahalanobis distance to infinite-dimensional feature spaces and singular empirical covariances, and combines it with signatures in SigMahaKNN. The score does not depend on the units of each channel and is invariant to reparametrization and concatenation. It beats isolation forest and LOF on language, **handwriting**, ship-movement and univariate time-series data, and its power depends on the truncation level.
- Assumptions: a corpus of "normal" streams and a fixed truncation level.
- Relation to M3: **Closest methodological prior work (outside finance).** It is essentially M3's "Mahalanobis in signature space" scorer, including the singular-covariance issue noted under Q1. M3 adds the trade-specific reference library, conformal calibration and the decision rule.

**[V] 10. Zozoulenko, N., Cass, T., Gonon, L. (2024). "Infinite-dimensional Mahalanobis Distance with Applications to Kernelized Novelty Detection." arXiv:2407.11873.** The fetched PDF showed no venue. — [arXiv PDF](https://arxiv.org/pdf/2407.11873)
- Paper states: the Mahalanobis distance is extended to separable Banach spaces as a Cameron–Martin norm, giving a basis-independent "variance norm" with consistency and convergence results in Hilbert spaces. It introduces a kernelized nearest-neighbour Mahalanobis distance that beats the standard kernelized Mahalanobis distance on 12 multivariate time-series novelty-detection datasets, using signature, global-alignment and Volterra reservoir kernels.
- Assumptions: separable Banach/Hilbert space and an estimable covariance operator. Non-injective covariances are allowed.
- Relation to M3: **Component / closest theory** for the Mahalanobis branch of M3 with a signature kernel.

**[V] 11. Gasteratos, I., Jacquier, A., Lemercier, M., Lyons, T., Salvi, C. (2025). "Novelty detection on path space." arXiv:2512.03243.** — [arXiv HTML](https://arxiv.org/html/2512.03243v1)
- Paper states: trajectory novelty detection is framed as a hypothesis test with signature-based statistics. Transportation-cost inequalities bound the false-positive rate, beyond Gaussian reference measures, for laws of RDE solutions with smooth bounded vector fields. Expected signatures give smooth CVaR surrogates, which lead to new one-class SVMs, and the paper gives lower bounds on type-II error. Experiments use synthetic anomalous diffusion and RNA sequencing data. The finance mentions concern only risk measures; there is no trading.
- Assumptions: the reference law is the law of an RDE solution with smooth, bounded vector fields.
- Relation to M3: **Closest prior work on false-alarm control for path novelty.** It controls false positives through concentration inequalities under model assumptions. M3 proposes distribution-free conformal calibration instead.

**[V] 12. Cochrane, T., Foster, P., Chhabra, V., Lemercier, M., Salvi, C., Lyons, T. (2021). "SK-Tree: a systematic malware detection algorithm on streaming trees via the signature kernel." arXiv:2102.07904.** — [arXiv](https://arxiv.org/abs/2102.07904)
- Paper states: it defines "streaming trees" for nested, time-ordered security logs and uses the signature kernel for supervised malware detection that copes with uneven sampling and high dimension. It reaches an AUROC of 98% on part of DARPA OpTC.
- Assumptions: supervised labels; event logs modelled as continuous-time processes.
- Relation to M3: **Analogy outside finance.** It shows signature-kernel detection working on irregular, high-dimensional streams, but it is supervised and has no false-alarm calibration.

**[V] 13. Akyildirim, E., Gambara, M., Teichmann, J., Zhou, S. (2022). "Applications of Signature Methods to Market Anomaly Detection." arXiv:2201.02441.** — [arXiv](https://arxiv.org/abs/2201.02441)
- Paper states: it performs unsupervised anomaly detection with signatures and randomized signatures as features. It separates real from fake synthetic stock paths and detects crypto pump-and-dumps with F1 up to 88%, close to supervised state of the art.
- Assumptions: anomalies are rare relative to a normal reference corpus.
- Relation to M3: **Closest finance precedent for signature anomaly scoring.** The anomalies here are market manipulation, not adverse trade paths, and there is no conformal calibration or position rule.

**[V] 14. Campi, M., Staerman, G., Peters, G. W., Matsui, T. (2024; v4 2025). "Signature Isolation Forest." arXiv:2403.04405.** — [arXiv](https://arxiv.org/abs/2403.04405)
- Paper states: it replaces Functional Isolation Forest's linear inner product and hand-picked dictionary with the signature transform, and shows numerical experiments including a real-world benchmark.
- Assumptions: functional data and isolation-based anomaly scoring.
- Relation to M3: **Alternative scorer** (a non-kernel anomaly score) that could replace MMD/Mahalanobis as M3's nonconformity measure.

**[V] 15. Rahimzadeh Arashloo, S. (2025?). "Signature-Kernel One-Class Learning with Manifold Regularisation for Multivariate Time Series Anomaly Detection." arXiv:2507.23449.** The fetched PDF showed no date. — [arXiv PDF](https://arxiv.org/pdf/2507.23449)
- Paper states: it builds a manifold-regularized ℓp support vector data description on signature-kernel (Goursat PDE) windows, with a graph-Laplacian penalty and a Rademacher bound. It is benchmarked on MSL, SMAP, SMD, SWaT and WADI. It does not discuss threshold or false-alarm calibration and does not touch finance.
- Assumptions: windows of normal data form a smooth manifold.
- Relation to M3: **Component / alternative one-class scorer.** It contains no conformal step.

**[V] 16. Morrill, J. & Kormilitzin, A. "The Signature-based Model for Early Detection of Sepsis from Electronic Health Records." Computing in Cardiology (CinC) 2019 challenge.** I inferred the venue and year from the cinc.org/2019 URL and from dblp key conf/cinc/MorrillKNSHL19. That dblp key implies a longer author list for the full paper; the abstract page lists only Morrill and Kormilitzin. — [CinC 2019 abstract](https://www.cinc.org/2019/Program/accepted/14.html)
- Paper states: log-signatures of 6 h of ICU vitals (HR, O2Sat, SBP, DBP, Resp, Temp) plus per-time-bin probabilities feed a gradient boosting machine that predicts sepsis in the next hour. It reports AUC 0.81 and utility 0.41 with 3-fold cross-validation.
- Assumptions: supervised labels and fixed 6-hour lookback windows.
- Relation to M3: **Medical analogue** of "early warning from a short multichannel path." It supports M3's 1–2 session lookback idea but is a supervised classifier, not typicality scoring.

**[V] 17. Bayer, C., Hager, P., Riedel, S., Schoenmakers, J. (2021). "Optimal stopping with signatures." arXiv:2105.00778.** — [arXiv](https://arxiv.org/abs/2105.00778)
- Paper states: stopping rules are linear or nonlinear functionals of the signature, and optimizing over them solves the original problem. This becomes a deterministic optimization over the truncated expected signature, with a deep network for the nonlinear functionals. The only assumption is that the process is a continuous geometric random rough path, which covers fBm (neither a semimartingale nor Markov).
- Assumptions: continuous geometric rough path, and enough simulated or historical paths.
- Relation to M3: **Contrast / alternative framing.** M3's early exit is a stopping decision. Bayer et al. would *learn* a reward-optimal stopping rule, whereas M3 uses a *typicality test* with a fixed false-alarm budget. With about 34 trades, a learned stopping functional would very likely overfit.

**[V] 18. Ning, B., Chakraborty, P., Lee, K. (2023; v4 2024). "Optimal Entry and Exit with Signature in Statistical Arbitrage." arXiv:2309.16008.** — [arXiv](https://arxiv.org/abs/2309.16008)
- Paper states: entry and exit on mean-reverting spreads with transaction costs are set up as sequential optimal stopping and solved with a refined signature-based optimal stopping method, with no assumed spread dynamics. It reports beating conventional mean-reversion rules numerically. The abstract names no dataset.
- Assumptions: a mean-reverting spread and enough training paths.
- Relation to M3: **Closest trading application of signatures to entry/exit decisions.** It is reward-optimizing stopping, not anomaly-vetoing, and is applied to pairs, not to dip-buys.

**[V] 19. Futter, O., Horvath, B., Wiese, M. (2023). "Signature Trading: A Path-Dependent Extension of the Mean-Variance Framework with Exogenous Signals." arXiv:2308.15135.** — [arXiv](https://arxiv.org/abs/2308.15135)
- Paper states: strategies are linear functionals of the signature of the joint signal-and-asset path. It gives a closed-form dynamic mean-variance solution with drawdown control and a "Signature Efficient Frontier," with examples (exogenous signals, momentum, pairs) on synthetic and market data.
- Assumptions: linear-in-signature positions and a mean-variance objective.
- Relation to M3: **Contrast.** It sizes positions continuously from path features. M3 makes a binary veto from typicality. Its drawdown control is a natural benchmark for M3's stop-avoidance goal.

**[V] 20. Futter, O., Muça Cirone, N., Horvath, B. (2025). "Kernel Learning for Mean-Variance Trading Strategies." arXiv:2507.10701.** — [arXiv HTML](https://arxiv.org/html/2507.10701v1)
- Paper states: positions are RKHS functions of the past path, giving non-Markovian mean-variance strategies with closed-form solutions. Both this and the signature method beat Markovian strategies when dynamics have temporal dependence. The signature kernel is a special case. The body uses **5-minute MSFT bars, 2020 to March 2025**, with synthetic signals.
- Assumptions: mean-variance objective and a choice of feature embedding.
- Relation to M3: **Nearest data-frequency match** (5-minute equity bars) for kernel-on-path trading. It does sizing, not typicality-based vetoes.

**[V] 21. Guo, Z., Jin, H., Kuang, J., Qian, Z., Wang, J. (2025). "Signature Decomposition Method Applying to Pair Trading." arXiv:2505.05332.** — [arXiv](https://arxiv.org/abs/2505.05332)
- Paper states: it splits the signature into a "segmented signature" (interactivity) and "covariation of increments" (directional co-movement), which act as two filters on pair-trade decisions. On minute-level futures data it reports better return, maximum drawdown and Sharpe than traditional pair trading.
- Assumptions: pairs with stable co-movement, and filter thresholds set in-sample.
- Relation to M3: **Closest example of signature terms used as interpretable trade *filters*.** It is conceptually near M3's veto, but uses fixed thresholds on specific signature terms, not typicality against a library, and has no false-alarm calibration.

### Inferences
- (Commentary) In this ledger, the combination is new: signature typicality *relative to past winning entries of one strategy*, plus conformal p-value calibration with a fixed false-alarm rate on good dips, plus a stake veto or early exit. Entries 7, 9, 10, 11 and 13 each supply one ingredient.
- (Commentary) The reference library contains only winners, so M3 is a one-class novelty test. It does not check whether July-2021-type paths are *atypical*, only that they are not typical of winners. If winners are heterogeneous (2020 rebounds vs 2022 trends), the conformal p-value for a bad path can stay high. The dip audit's failure with 2-day z-scores is a warning sign. Signatures add order and lead-lag information (e.g. whether peers fell *before* CNQ), which z-scores lack, but that is a hypothesis, not a finding of any paper above.

### Gaps
- I found no paper that applies signature anomaly scores to **trade outcomes** or to **energy/commodity equities**.
- I did not find or verify a specific "signature + conformal p-value" paper. Entry 11 uses concentration bounds, not conformal calibration.

---

## Q3. Discrete Ricci curvature (Ollivier, Forman) in markets, brain and biology networks (M4a)

### Takeaway
Curvature as a market-fragility indicator is established: Sandhu et al. 2016 (*Science Advances*, not *Sci Rep* as the brief says), Samal et al. 2021, and later critiques and extensions. Almost all of this work uses **daily** data and **whole-market** curvature. I found none on intraday, sector-block-vs-macro contrast.

### Cited Findings

**[V] 22. Ollivier, Y. (2007; published 2009). "Ricci curvature of Markov chains on metric spaces." arXiv:math/0701886.** The fetched page showed no journal ref; the 2009 J. Funct. Anal. venue is from memory and unverified. — [arXiv](https://arxiv.org/abs/math/0701886)
- Paper states: Ricci curvature is defined through the local Wasserstein contraction of random-walk measures. The definition agrees with Riemannian Ricci curvature for Brownian motion and with Bakry–Émery curvature with drift. Positive curvature implies a spectral gap, Gaussian concentration and a modified log-Sobolev inequality.
- Assumptions: a Markov chain on a metric space with W1 transport.
- Relation to M4: **Foundation** of Ollivier-Ricci curvature (ORC) on correlation-distance graphs.

**[V] 23. Sreejith, R. P., Mohanraj, K., Jost, J., Saucan, E., Samal, A. (2016). "Forman curvature for complex networks." arXiv:1603.00386; DOI 10.1088/1742-5468/2016/06/063206.** The DOI prefix indicates J. Stat. Mech.; the page did not state it. — [arXiv](https://arxiv.org/abs/1603.00386)
- Paper states: it extends Forman's discrete Ricci curvature to weighted and unweighted undirected networks. Most edges are negatively curved. Curvature correlates negatively with degree and centrality and is largely uncorrelated with clustering. Networks are fragile to targeted removal of strongly negative-curvature nodes.
- Assumptions: an undirected graph; edge and node weights must be chosen.
- Relation to M4: **Component.** Forman curvature is cheap to compute, so it can be recomputed every bar for 26 nodes.

**[V] 24. Sandhu, R. S., Georgiou, T. T., Tannenbaum, A. R. (2016). "Ricci curvature: An economic indicator for market fragility and systemic risk." *Science Advances* 2(5): e1501495; DOI 10.1126/sciadv.1501495.** Correction to the brief: this appeared in *Science Advances*, not *Scientific Reports*. An earlier arXiv version is "Market Fragility, Systemic Risk, and Ricci Curvature," arXiv:1505.05182 (seen in search results only). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4928924)
- Paper states: fragility is a system-level trait, and crashes are preceded by system-level changes in robustness. Using 15 years of daily S&P 500 returns, changes in Ricci curvature act as a "crash hallmark." The body uses ORC on networks built from minimum spanning trees and correlation thresholds.
- Assumptions: daily correlation networks and threshold/MST construction.
- Relation to M4: **Closest prior work (market-wide).** M4's "energy-block vs macro-link contrast" is a localized, sectoral version of this idea at intraday frequency.

**[V] 25. Samal, A., Pharasi, H. K., Ramaia, S. J., Kannan, H., Saucan, E., Jost, J., Chakraborti, A. (2021). "Network geometry and market instability." *Royal Society Open Science* 8(2): 201734; DOI 10.1098/rsos.201734.** Also on arXiv as 2009.12335; not double-counted. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8074692/), [arXiv](https://arxiv.org/pdf/2009.12335v2)
- Paper states: Ollivier-, Forman-, Menger- and Haantjes-Ricci curvatures are computed on networks from Pearson correlations of **daily** returns in **22-day rolling windows**, built as MST plus edges with correlation ≥ 0.75. Data: S&P-500 (194 stocks) and Nikkei-225 (165), 1985–2016. The curvatures separate normal periods from crashes and bubbles, and Forman–Ricci correlates most strongly with volatility and risk indicators.
- Assumptions: short-window Pearson correlations and a hard threshold.
- Relation to M4: **Closest prior work and a direct template** for the curvature computations. It is whole-market rather than block contrast and uses no RMT cleaning.

**[V] 26. Sánchez García, J. & Gherghe, S. (2024). "On the Ollivier-Ricci curvature as fragility indicator of the stock markets." arXiv:2405.07134.** — [arXiv](https://arxiv.org/abs/2405.07134)
- Paper states: it studies the analytical and empirical properties of the ORC fragility indicator, including sensitivity to parameters and heuristics for setting them. It identifies when the indicator does and does not describe crises and proposes an alternative computed on a specific sub-graph.
- Assumptions: none given in the abstract about data or network construction.
- Relation to M4: **Critical contrast.** The finding that the indicator is parameter-sensitive argues for fixing M4's thresholds and parameters in advance. The sub-graph idea is close to M4's block focus.

**[V] 27. Akgüller, Ö., Balcı, M. A., Batrancea, L. M., Gaban, L. (2025). "Network Geometry of Borsa Istanbul: Analyzing Sectoral Dynamics with Forman–Ricci Curvature." *Entropy* 27(3): 271; DOI 10.3390/e27030271.** — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC11941537/)
- Paper states: node-level Forman–Ricci curvature is computed on mutual-information networks filtered with TMFG, using daily 2022–2024 data for five sectors. Sectors respond differently to macro shocks (inflation, rates, currency). Services acts as an intermediary, and electricity links are stable.
- Assumptions: daily data and mutual information with TMFG filtering.
- Relation to M4: **Closest sector-level curvature study.** It is descriptive, daily and from an emerging market, with no trade decisions.

**[V] 28. Srinivasan, B. (2025; v2 2026). "Intrinsic Geometry of the Stock Market from Graph Ricci Flow." arXiv:2510.15942.** — [arXiv](https://arxiv.org/abs/2510.15942v2)
- Paper states: ORC Ricci flow on the NASDAQ-100 correlation graph produces a neckpinch singularity that splits the curvature distribution. A recursive procedure ("ARCUS") gives an 8-cluster hierarchy that matches known market structure and is checked against Mantegna's 1999 ten-stock benchmark.
- Assumptions: a correlation graph with all-positive initial curvature. The abstract does not give the data frequency.
- Relation to M4: **Component (block detection).** Ricci-flow clustering could check whether the "energy block" is in fact one cluster in each window.

**[V] 29. Ni, C.-C., Lin, Y.-Y., Luo, F., Gao, J. (2019). "Community Detection on Networks with Ricci Flow." *Scientific Reports*; DOI 10.1038/s41598-019-46380-9.** The journal is inferred from the DOI prefix. — [PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6620345/)
- Paper states: networks are treated as geometric objects, communities are found by discrete Ricci flow, and the method works on networks with ground-truth communities.
- Assumptions: community structure exists; ORC-based flow.
- Relation to M4: **Component.** Inter-community edges carry strongly negative curvature, which is the mechanism behind M4's idea that energy-to-macro links become negatively curved when the sector decouples.

**[V] 30. Farooq, H., Chen, Y., Georgiou, T. T., Tannenbaum, A., Lenglet, C. (2019). "Network curvature as a hallmark of brain structural connectivity." DOI 10.1038/s41467-019-12915-x.** The DOI prefix indicates *Nature Communications*; the page did not name the journal. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC6821808)
- Paper states: ORC on diffusion-MRI structural brain networks scores each region's contribution to robustness, flags robust and fragile regions, and detects connectivity changes with aging and autism spectrum disorder that agree with prior MRI studies.
- Assumptions: structural connectomes with fixed weights.
- Relation to M4: **Cross-domain analogue.** It uses region-level curvature as a robustness map, the same logic as "energy block robustness."

### Inferences
- (Commentary) No verified paper computes curvature on **intraday (5-minute)** correlation networks, on a **26-node mixed asset/ETF/FX** graph, or as a **contrast between a sector block and its links to macro assets**. That part of M4 appears new as of 2026-12-03.
- (Commentary) Samal et al. use 22-day daily windows (T = 22 for N in the hundreds), which is very noisy. M4's 2-session window of 5-minute bars has T ≈ 156 for N = 26 (q = N/T ≈ 0.17; my arithmetic, assuming 78 bars per 6.5-hour session). That window is statistically better conditioned than the published setups, but intraday autocorrelation and the open/close effects violate Marchenko–Pastur's i.i.d. assumptions.
- (Commentary) With only 26 nodes, much of the energy block's curvature (SU, CVE, IMO, XOM, CVX, XLE, XOP, OIH, USO, BNO, USL) comes from near-duplicate ETFs (USO/BNO/USL; XLE/XOP). Pre-registering the block membership and merging near-duplicates may matter more than the choice of curvature.

### Gaps
- I did not open the original Forman (2003) paper. Forman curvature is cited through entry 23 only.
- I found no verified paper on spectral or effective-resistance fragility of financial networks. A search for it was not run within the budget.
- I found no verified paper on Ricci curvature for energy or oil equities specifically.

---

## Q4. O-information and higher-order interactions (M4b)

### Takeaway
O-information (Rosas et al. 2019) is established in neuroscience and has a few finance uses: crypto networks (Scagliarini et al. 2022) and gradients on US macro data. The neuroscience convention is Ω > 0 for redundancy-dominated and Ω < 0 for synergy-dominated systems. I found no application to an equity **sector block intraday** or as a trading-state variable.

### Cited Findings

**[V] 31. Rosas, F., Mediano, P. A. M., Gastpar, M., Jensen, H. J. (2019). "Quantifying High-order Interdependencies via Multivariate Extensions of the Mutual Information." arXiv:1902.11239; DOI 10.1103/PhysRevE.100.032305 (*Phys. Rev. E* 100, 032305).** — [arXiv](https://arxiv.org/abs/1902.11239)
- Paper states: it gives a model-agnostic framework for statistical synergy based on multivariate extensions of mutual information. It introduces the O-information as a metric of whether a system is synergy-dominated or redundancy-dominated and studies its properties and its relation to other high-order measures.
- Assumptions: none stated in the abstract. The sign convention is confirmed in entry 33.
- Relation to M4: **Foundation (component).**

**[V] 32. Scagliarini, T., Nuzzi, D., Antonacci, Y., Faes, L., Rosas, F. E., Marinazzo, D., Stramaglia, S. (2022). "Gradients of O-information: low-order descriptors of high-order dependencies." arXiv:2207.03581.** A search hit pointed to *Phys. Rev. Research* 5, 013025 (ricerca.uniba.it PDF), but I did not open that record, so the venue is unverified. — [arXiv](https://arxiv.org/abs/2207.03581)
- Paper states: gradients of O-information localize where redundancy or synergy sits in a system. They are applied to frustrated Ising models and to **US macroeconomic data** to identify variables in high-order "informational circuits."
- Assumptions: the abstract does not state the estimator.
- Relation to M4: **Component.** The gradient for CNQ or for macro nodes would show *which* series drive a change in redundancy, which is useful for diagnosing July-2021-type episodes.

**[V] 33. Gatica, M., Cofré, R., Mediano, P. A. M., Rosas, F. E., Orio, P., Diez, I., Swinnen, S. P., Cortes, J. M. (2021). "High-Order Interdependencies in the Aging Brain." *Brain Connectivity* 11(9): 734–744; DOI 10.1089/brain.2020.0982.** — [Tecnalia record](https://scienceportal.tecnalia.com/en/publications/high-order-interdependencies-in-the-aging-brain/), [bioRxiv full text](https://www.biorxiv.org/content/10.1101/2020.03.17.995886v1.full.pdf)
- Paper states: O-information is computed on resting-state fMRI from 164 subjects aged 10–80, with 20 regions. Older subjects show more redundancy-dominated interdependencies at all orders, and there is a frontal/motor "redundancy core." Synergy differences did not survive correction. The full text states **Ω > 0 means redundancy-dominated and Ω < 0 means synergy-dominated**.
- Assumptions: the estimator is in an appendix I could not see.
- Relation to M4: **Neuroscience analogue** and source for the sign convention. "Herding" in M4 corresponds to Ω increasing (more redundancy).

**[V] 34. Scagliarini, T., Pappalardo, G., Biondo, A. E., Pluchino, A., Rapisarda, A., Stramaglia, S. (2022). "Pairwise and high-order dependencies in the cryptocurrency trading network." arXiv:2207.04004.** A search hit links it to *Scientific Reports* (DOI 10.1038/s41598-022-21192-6); the fetched page did not confirm this. — [ar5iv](https://ar5iv.arxiv.org/html/2207.04004)
- Paper states: it uses Granger-causality networks and O-information on crypto prices aggregated to **1-minute** bars and split into 104 weekly windows for 2020–2021. Pairwise causality peaks around Covid turbulence and sudden rises. Stablecoins are marginal in the pairwise network but sit in the most synergistic circuits. Pairwise and high-order measures are complementary.
- Assumptions: linear-Gaussian Granger causality. The O-information estimator was not stated in the fetched text.
- Relation to M4: **Closest finance prior work for O-information** on high-frequency market data. It uses weekly windows, not 1–2 sessions, across a whole market rather than a block, and makes no trading decisions.

**[V] 35. Scagliarini, T., Faes, L., Marinazzo, D., Stramaglia, S., Mantegna, R. N. (2020). "Synergistic Information Transfer in the Global System of Financial Markets." *Entropy* 22(9): 1000; DOI 10.3390/e22091000.** — [MDPI](https://www.mdpi.com/1099-4300/22/9/1000)
- Paper states: partial information decomposition on triplets of daily stock indices (2000–2019), with two drivers from the Americas or Europe predicting overnight moves of an Asian index. The most synergistic triplets pair one European and one American index, so synergy adds information beyond pairwise Granger causality.
- Assumptions: daily data and a linear/Gaussian information decomposition.
- Relation to M4: **Contrast.** It uses PID synergy on directed triplets, not O-information on an undirected block, but it supports the premise that higher-order measures carry information beyond pairwise ones.

**[V] 36. Ince, R. A. A., Giordano, B. L., Kayser, C., Rousselet, G. A., Gross, J., Schyns, P. G. (2016/2017). "A statistical framework for neuroimaging data analysis based on mutual information estimated via a gaussian copula." *Human Brain Mapping* 38(3): 1541–1573; DOI 10.1002/hbm.23471.** — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC5324576)
- Paper states: the Gaussian Copula MI estimator (GCMI) is rank-based and combines copulas with closed-form Gaussian entropy. It makes no assumptions about marginals and gives a **lower bound** on the true MI because it assumes a Gaussian copula. It is validated as a permutation test on MEG and EEG.
- Assumptions: Gaussian copula dependence.
- Relation to M4: **Component (estimator).** Applying a copula transform to 5-minute returns before Gaussian O-information is the standard way to cope with fat tails. Under a Gaussian copula, O-information reduces to log-determinants of correlation sub-matrices (my statement, from Gaussian entropy formulas).

**[V] 37. Rocchi, J., Tsui, E. Y. L., Saad, D. (2016). "Emerging interdependence between stock values during financial crashes." arXiv:1611.02549.** The fetched page showed no venue. — [arXiv HTML](https://arxiv.org/html/1611.02549)
- Paper states: generalized symbolic transfer entropy, validated against spectrum-preserving surrogates, is applied to daily closes of 97 FTSE-100 stocks (2000–2015) in roughly 500-day windows. Information flow is weak most of the time but becomes strong and persistent around 2008 and the Eurozone crisis, which the authors compare to criticality.
- Assumptions: stationarity within long windows.
- Relation to M4: **Contrast / early-warning precedent.** It uses pairwise directed information and very long windows, while M4 uses higher-order undirected measures on 1–2 sessions.

### Inferences
- (Commentary) Gaussian O-information for a block of k ≈ 8–11 energy series from a 156-bar window is cheap to compute, but it inherits all the noise of the correlation sub-matrix. That is the reason to RMT-clean first (Q5). After cleaning, however, the block's high-order structure may be partly an artefact of the cleaning, which should be tested against surrogate data.
- (Commentary) The sign conventions M4 would pre-register follow from entries 31 and 33: "herding" = Ω_block rising (more redundancy); "decoupling" = energy–macro edges turning negatively curved together with Ω_block rising. This mapping is my design suggestion and is not stated in any paper.

### Gaps
- I did not verify a paper that applies O-information to **equity** markets directly. The query "O-information stock market" (see the novelty log) returned only irrelevant pages.
- I did not verify a dedicated "Gaussian O-information estimator bias / finite-sample" paper.

---

## Q5. RMT cleaning of correlation matrices (M4 preprocessing)

### Takeaway
Marchenko–Pastur filtering (Laloux et al. 1999) and rotationally invariant estimators (Bun–Bouchaud–Potters 2017) are the standard tools. Neither paper addresses intraday 5-minute windows of mixed assets directly.

### Cited Findings

**[V] 38. Laloux, L., Cizeau, P., Bouchaud, J.-P., Potters, M. (1998/1999). "Noise Dressing of Financial Correlation Matrices." arXiv:cond-mat/9810255; DOI 10.1103/PhysRevLett.83.1467 (*Phys. Rev. Lett.* 83, 1467).** — [arXiv](https://arxiv.org/abs/cond-mat/9810255)
- Paper states: eigenvalue densities predicted for random correlations closely match empirical S&P 500 and other markets, so using empirical correlation matrices uncritically for risk management is questionable.
- Assumptions: an i.i.d. null with known N/T.
- Relation to M4: **Component.** This is Marchenko–Pastur clipping. For N = 26 and T ≈ 156, the upper MP edge is about (1+√0.17)² ≈ 1.98 (my arithmetic), so only a few market/sector modes would survive.

**[V] 39. Bun, J., Bouchaud, J.-P., Potters, M. (2016/2017). "Cleaning large correlation matrices: tools from random matrix theory." arXiv:1610.08104; DOI 10.1016/j.physrep.2016.10.005 (*Physics Reports*).** — [arXiv](https://arxiv.org/abs/1610.08104)
- Paper states: it reviews the replica and free-probability methods, the Marchenko–Pastur equation and eigenvector statistics, and builds rotationally invariant estimators (RIEs) with no prior on structure. RIEs beat earlier methods in financial applications.
- Assumptions: no structural prior (rotational invariance) and the large-N, large-T limit.
- Relation to M4: **Component.** RIE shrinkage is preferable to hard MP clipping for curvature, because hard clipping can create artificial ties in edge weights.

### Inferences
- (Commentary) Curvature and O-information are both sensitive to small correlations (edge weights, sub-determinants), so whether M4 uses clipping or RIE is a design decision that must be pre-registered. Both papers assume stationarity within the window, which a 4-day staircase violates by construction.

### Gaps
- I did not verify a paper on RMT for short intraday windows with microstructure noise or asynchronous trading (FX/ETF vs stocks).

---

## Q6. Conformal anomaly detection with false-alarm control (M3 calibration)

### Takeaway
Conformal p-values give finite-sample, distribution-free false-alarm control under exchangeability (Bates et al. 2023). Inductive conformal anomaly detection on trajectories goes back to Laxhammar & Falkman. I found no conformal-calibrated **signature** scorer in finance.

### Cited Findings

**[V] 40. Bates, S., Candès, E., Lei, L., Romano, Y., Sesia, M. (2021; published 2023). "Testing for Outliers with Conformal p-values." *Annals of Statistics* 51(1): 149–178; arXiv:2104.08279; DOI 10.1214/22-AOS2244.** — [arXiv](https://arxiv.org/abs/2104.08279)
- Paper states: outlier detection is posed as multiple testing against a reference sample. Conformal p-values are marginally valid but mutually dependent, and positive dependence gives exact (marginal) FDR control. Calibration-conditional p-values give stronger type-I guarantees.
- Assumptions: the reference and inlier test points are i.i.d. or exchangeable (implied by the setup; not stated in the abstract).
- Relation to M3: **Component (calibration).** M3's "fixed false-alarm budget on good dips" is exactly a marginal type-I error guarantee for a conformal p-value. Because M3 uses one calibration set across many months, the calibration-conditional version is the relevant one.

**[V-record] 41. Laxhammar, R. & Falkman, G. (2015; online 2013). "Inductive conformal anomaly detection for sequential detection of anomalous sub-trajectories." *Annals of Mathematics and Artificial Intelligence* 74(1–2): 67–94; DOI 10.1007/s10472-013-9381-7.** I saw the Crossref record only; it carried no abstract. — [Crossref record](https://api.crossref.org/works/10.1007%2FS10472-013-9381-7)
- Record states: the title, authors, venue and pages above. I am not summarizing content beyond the title, which describes inductive conformal anomaly detection applied *sequentially* to sub-trajectories.
- Relation to M3: **Closest prior work for the sequential, conformal, trajectory-based design** (from maritime surveillance, outside finance). It is the direct precedent for "update the p-value bar by bar during sessions 1–2."

**[V] 42. Adams, J., Berman, B., Michalenko, J., Tucker, J. D. (2025). "Conformal Anomaly Detection for Functional Data with Elastic Distance Metrics." arXiv:2504.01172.** — [arXiv PDF](https://arxiv.org/pdf/2504.01172)
- Paper states: inductive conformal anomaly detection with elastic functional distances detects both magnitude and shape outliers in simulations and two real datasets. The body treats α as the false-positive rate and notes that no multiple-testing correction was applied.
- Assumptions: exchangeable reference curves.
- Relation to M3: **Closest analogue** (conformal scoring plus a path-shape distance). Swapping the elastic distance for a signature-kernel distance gives M3's calibration layer.

### Inferences
- (Commentary) Conformal arithmetic, a direct consequence of the rank-based p-value definition: with n ≈ 30 winning-entry calibration paths, the smallest achievable p-value is 1/(n+1) ≈ 0.032. Any false-alarm budget α below about 3% is therefore impossible, and α = 10% vetoes about 3 good dips out of 30. Using the same winners as both the reference library and the calibration set breaks validity; a split or a cross-conformal / jackknife+ variant is needed, which shrinks n further.
- (Commentary) Exchangeability across 2020–2023 is doubtful (the Covid rebound vs the 2022 energy rally). Bates et al.'s guarantee holds only under exchangeability, so M3's nominal false-alarm rate is optimistic unless calibration is restricted or weighted by regime.

### Gaps
- Entry 41's content beyond its title is unverified, because no abstract was retrieved.
- I did not verify Vovk-style conformal martingales for sequential monitoring, which would suit a bar-by-bar veto.

---

## Q7. Novelty search log (dated 2026-12-03)

### Takeaway
As of 2026-12-03, in sources reachable by web search and arXiv abstract pages, **no verified paper does what M3 proposes** (signature typicality relative to a library of past successful entries, conformal-calibrated, used to veto a second stake or exit). **No verified paper does what M4 proposes** either (intraday RMT-cleaned curvature contrast between a sector block and macro links, plus block O-information, as a 2D state for trade management). For each, the closest work covers the components, not the combination.

### Cited Findings
Query log (all run 2026-12-03 through the WebSearch tool; top hits listed):
1. **"signature kernel trading entry typicality"** returned Futter–Muça Cirone–Horvath "Kernel Learning for Mean-Variance Trading Strategies" (2507.10701), the Springer chapter "Signature trading strategies," Issa–Horvath (2306.15835), the Springer chapter "The signature kernel," and arXiv 2501.09683. Verdict: nothing on entry typicality. The closest are the 5-minute kernel trading paper and online signature-MMD regime detection. — [2507.10701](https://arxiv.org/html/2507.10701v1), [2306.15835](https://arxiv.org/abs/2306.15835)
2. **"path signature conformal anomaly detection finance"** returned Gasteratos et al. "Novelty detection on path space" (2512.03243), Shao et al. (2006.03487), Signature Isolation Forest (2403.04405), Akyildirim et al. (2201.02441) and Issa–Horvath. Verdict: signature novelty detection exists and Gasteratos et al. bound false positives, but none combines conformal calibration with trading. — [2512.03243](https://arxiv.org/html/2512.03243v1)
3. **"signature MMD regime detection trading decision"** returned Issa–Horvath (2306.15835), TradingView scripts (non-academic, ignored) and an Imperial MSc thesis (McIndoe, not opened). Verdict: regime detection yes, decision rule no. — [2306.15835](https://arxiv.org/abs/2306.15835)
4. **"Ricci curvature sector decoupling intraday"** returned Akgüller et al. (Borsa Istanbul, Entropy 2025), Sánchez García–Gherghe (2405.07134), Srinivasan (2510.15942), Samal et al. (RSOS 2021) and an MPG press release on bubbles. Verdict: no intraday sector-decoupling curvature work. All the market curvature work found is daily or of unstated frequency. — [PMC11941537](https://pmc.ncbi.nlm.nih.gov/articles/PMC11941537/), [2405.07134](https://arxiv.org/abs/2405.07134)
5. **"O-information stock market"** returned only irrelevant pages (Wikipedia "stock market," quote pages for ticker "O"). Verdict: no hits. The follow-up query **"O-information financial markets redundancy synergy stocks crisis"** (extended mode) returned Scagliarini et al. 2020 (Entropy, PID synergy), arXiv 2505.09625, Rocchi et al. (1611.02549) and a 2026 phys.org item ("Chaos makes sense of market movements in a crisis," not opened). Verdict: no equity-sector O-information work verified. — [Entropy 2020](https://www.mdpi.com/1099-4300/22/9/1000), [1611.02549](https://arxiv.org/html/1611.02549)
6. **"higher-order interactions financial crash early warning"** returned a Springer *Computational Economics* article (s10614-025-11287-3, not opened), "Topology as a Language for Emergent Organization…" (arXiv 2603.25760, not opened), a CEUR paper, a Frontiers in Physics 2025 paper, and balance-theory and higher-order-potential papers (not opened). Verdict: there is higher-order and topological early-warning literature (mostly TDA/balance theory), but nothing found combining curvature with O-information. Hits that were not opened are not counted as verified.
7. **"Ollivier-Ricci curvature high-frequency intraday correlation network stocks"** returned only daily-data curvature papers (Samal et al., Sandhu et al., Sánchez García–Gherghe, Srinivasan). Verdict: no intraday curvature paper surfaced.
8. **"signature kernel conformal prediction time series anomaly"** returned Signature Isolation Forest, Rahimzadeh Arashloo (2507.23449), Zozoulenko–Cass–Gonon (2407.11873), Gasteratos et al. and Shao et al. Verdict: signature one-class and Mahalanobis scorers exist, but none found uses conformal calibration. — [2407.11873](https://arxiv.org/pdf/2407.11873)
9. **"path signature trade exit stop-loss decision intraday"** returned Ning–Chakraborty–Lee (2309.16008), Futter et al. (2308.15135), Oxford theses (not opened) and Guo et al. (2505.05332). Verdict: signature entry/exit exists as reward-optimal stopping (pairs/stat-arb) and as signature filters (pair trading), not as typicality vetoes. — [2309.16008](https://arxiv.org/abs/2309.16008), [2505.05332](https://arxiv.org/abs/2505.05332)
10. **"energy sector network curvature oil stocks correlation crash"** returned *Energy Journal* papers by Shahzad et al. (spillover/connectedness, not opened), "Dynamics in two networks based on stocks of the US stock market" (1408.1728, not opened) and Sánchez García–Gherghe. Verdict: no energy-sector curvature paper found.
11. Supporting lookups (not novelty queries): Sandhu Science Advances; Scagliarini crypto; Laxhammar–Falkman; Farooq brain curvature; Gatica aging brain; Laloux noise dressing; Ince GCMI; Morrill–Kormilitzin sepsis; Ni et al. Ricci flow.

### Inferences
- (Commentary) **M3 novelty:** the closest single works are Issa–Horvath 2023 (finance, signature MMD, online, no decisions), Shao et al. 2020/2023 (signature plus variance-norm Mahalanobis anomaly scores) and Gasteratos et al. 2025 (path novelty with false-positive bounds). In the trading literature, Ning et al. 2023 and Guo et al. 2025 use signatures for entry and exit filters. The new elements of M3 are (i) the reference set being *winning trades of the strategy itself*, (ii) conformal calibration on good dips, and (iii) the veto of the second stake. This is a moderate, combinational novelty, not a new method.
- (Commentary) **M4 novelty:** curvature-as-fragility (Sandhu, Samal) and O-information-in-markets (Scagliarini crypto) are each published. The new elements of M4 are intraday frequency, block-vs-macro contrast, pairing curvature with O-information, and use for trade management. Also combinational. The published critique (Sánchez García–Gherghe) of parameter sensitivity is the main empirical caution.
- (Commentary) Neither model gets empirical support for its specific use case from the literature. With about 34 signal months and few slide events (e.g. July 2021), any out-of-sample claim will rest on 1–3 adverse events, whatever the method.

### Gaps
- I did not search Google Scholar, SSRN, NeurIPS/ICML proceedings pages or the Semantic Scholar API (blocked or unreachable), so practitioner or working-paper prior art may be missed.
- Several hits were seen only as search results and are **not** in the ledger: arXiv 1505.05182 (Sandhu arXiv version), 2603.25760, 2505.09625, s10614-025-11287-3, 1408.1728, 2501.09683, the McIndoe thesis and the Oxford theses.
- Topics in the brief that I did not reach: spectral/effective-resistance fragility; the original Forman 2003 paper; dynamic O-information (Stramaglia et al.); Lyons–Ni–Oberhauser's high-frequency tick-data feature set; and Kritzman's absorption ratio (useful as a documented contrast, since it was already tried and failed).

---

### Ledger index (41 verified entries; entry 6 is not counted)
1 Lyons 2014 · 2 Chevyrev–Kormilitzin 2016 · 3 Király–Oberhauser 2016 · 4 Salvi et al. 2020 · 5 Chevyrev–Oberhauser 2018/22 · 7 Issa–Horvath 2023 · 8 Horvath–Issa–Muguruza 2021 · 9 Shao et al. 2020 · 10 Zozoulenko–Cass–Gonon 2024 · 11 Gasteratos et al. 2025 · 12 Cochrane et al. 2021 · 13 Akyildirim et al. 2022 · 14 Campi et al. 2024 · 15 Rahimzadeh Arashloo 2025 · 16 Morrill–Kormilitzin 2019 · 17 Bayer et al. 2021 · 18 Ning et al. 2023 · 19 Futter–Horvath–Wiese 2023 · 20 Futter–Muça Cirone–Horvath 2025 · 21 Guo et al. 2025 · 22 Ollivier 2007/09 · 23 Sreejith et al. 2016 · 24 Sandhu et al. 2016 · 25 Samal et al. 2021 · 26 Sánchez García–Gherghe 2024 · 27 Akgüller et al. 2025 · 28 Srinivasan 2025 · 29 Ni et al. 2019 · 30 Farooq et al. 2019 · 31 Rosas et al. 2019 · 32 Scagliarini et al. 2022 (gradients) · 33 Gatica et al. 2021 · 34 Scagliarini et al. 2022 (crypto) · 35 Scagliarini et al. 2020 (Entropy) · 36 Ince et al. 2017 · 37 Rocchi et al. 2016 · 38 Laloux et al. 1999 · 39 Bun–Bouchaud–Potters 2017 · 40 Bates et al. 2023 · 41 Laxhammar–Falkman 2015 [V-record] · 42 Adams et al. 2025
