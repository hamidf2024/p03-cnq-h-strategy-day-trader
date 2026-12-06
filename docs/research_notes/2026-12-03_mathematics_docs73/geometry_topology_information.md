# Geometry, Topology, Graph Theory, Information Theory and Statistical Mechanics for New CNQ Trading-Decision Models

Search date: 2026-12-03 (WebSearch/WebFetch, about 20 calls). Scope: methods that could tell a sector-wide slide (July 2021 4-day staircase; the 2024-25 held-out cases) apart from an ordinary dip, and other uses for model Z's entry, second stake, stop and exit.

Source-tagging convention:
- **[V]**: page fetched or seen in search results in this session; the details come from that page.
- **[K]**: a standard reference from prior knowledge, with a traceable URL/DOI, not re-fetched in this session. The report writer should treat [K] bibliographic details (volume, pages) as likely correct but unverified.
- **Inferences** sections hold my own suggestions, not published results.

Recurring relevance constraint, which applies to every section:
- The development set has about 34 signal months and essentially **one** sector-slide event (July 2021). May/July 2024 and Jan 2025 are held out.
- A supervised "slide vs dip" classifier therefore cannot be trained. The useful methods are those that give (a) a calibrated *null-referenced* score, like a two-sample test against a library of "good dip" paths, or (b) a physically motivated statistic with a sign fixed a priori.
- Each 5-minute session has about 78 bars, so sessions 1-2 give about 156 bars of a 26-dimensional path.

---

## 1. Topological data analysis (persistent homology, landscapes, zigzag, Mapper)

### Takeaway
TDA has a rigorous stability theory, but its finance evidence is thin. The flagship Gidea-Katz crash-precursor result is in-sample, rests on two crashes, and is now explained heuristically by bubble (LPPLS) dynamics and rising variance. For CNQ, the most defensible TDA use is H0/H1 persistence of the 26-asset correlation point cloud, or zigzag persistence across sessions 1-2, as one feature among several. It is not a stand-alone crash signal.

### Cited Findings
**Origin and definitions**
- Gidea & Katz embed the daily log returns of four US indices (S&P 500, DJIA, NASDAQ, Russell 2000) as a 4-D point cloud in sliding windows with a one-day step. They build Vietoris-Rips filtrations, compute H1 persistence, convert it to persistence landscapes, and track the L1/L2 norms of the landscapes. [V] [arXiv:1703.04385](https://ar5iv.labs.arxiv.org/html/1703.04385); published in *Physica A* (2018) [V] [ResearchGate record](https://www.researchgate.net/publication/320369674_Topological_data_analysis_of_financial_time_series_Landscapes_of_crashes)

**Evidence in finance**
- **Gidea-Katz result.** The landscape norms grow before the dot-com crash (2000-03-10) and the Lehman bankruptcy (2008-09-15). The average low-frequency spectral density of the norms shows a "strong rising trend for 250 trading days prior to either" crash. The evidence rests on two episodes, with no out-of-sample or false-positive analysis. [V] [arXiv:1703.04385](https://ar5iv.labs.arxiv.org/html/1703.04385)
- **Follow-up on cryptocurrencies.** Gidea, Goldsmith, Katz, Roldan & Shmalo apply TDA (with k-means on landscapes) to recognise critical transitions in cryptocurrency time series. [V] [arXiv:1809.00695](https://arxiv.org/pdf/1809.00695)
- **Explanation, not replication.** Akingbade, Gidea, Manzi & Nateghi (2023) give a *heuristic* argument: when a Log-Periodic Power Law Singularity (LPPLS) bubble model fits the data, TDA produces early warning signals. The illustration uses Bitcoin only, and the paper is an arXiv preprint. [V] [arXiv:2304.06877](https://arxiv.org/abs/2304.06877)
  - Implication: TDA norms respond to accelerating, oscillating trends and to rising variance. They do not respond to some uniquely topological feature.
- **Recent applied papers (titles seen only, contents not verified).**
  - "Topological Machine Learning for Financial Crisis Detection: Early Warning Signals from Persistent Homology" (*Computers*, 2025). [V-title] [doi:10.3390/computers14100408](https://doi.org/10.3390/computers14100408)
  - "Geometric and Topological Analysis of Financial Market Structure: Evidence from Turkish Markets and the 2022-2023 Structural Break" (*Axioms*, 2026). [V-title] [doi:10.3390/axioms15010034](https://doi.org/10.3390/axioms15010034)
  - "Mild explosivity, persistent homology and cryptocurrency bubbles" (Arvanitis & Detsis, AUEB working paper 2023), which links TDA to explosive-root tests. [V-title] [AUEB WP](https://www.dept.aueb.gr/sites/default/files/allwp-16-2023-Arvanitis-Detsis-22-9-2023-Mild-Exploc-Persist-Homology-CryptoCurren-Bubbles.pdf)
- **Persistence of correlation networks.** Gidea (2017), "Topological data analysis of critical transitions in financial networks", applies persistence to time-varying correlation networks of DJIA stocks before 2008. [K] [arXiv:1701.06081](https://arxiv.org/abs/1701.06081)

**Guarantees and theory**
- **Stability theorem.** Cohen-Steiner, Edelsbrunner & Harer (2007), "Stability of persistence diagrams", *Discrete Comput. Geom.* 37:103-120. For tame functions f, g, the bottleneck distance satisfies d_B(Dgm f, Dgm g) ≤ ||f − g||_∞. For point clouds X, Y, the Rips/Čech diagrams satisfy d_B ≤ 2·d_GH(X,Y), the Gromov-Hausdorff distance. [K] [doi:10.1007/s00454-006-1276-5](https://doi.org/10.1007/s00454-006-1276-5)
- **Persistence landscapes.** Bubenik (2015), "Statistical topological data analysis using persistence landscapes", *JMLR* 16:77-102. The landscapes λ_k(t) form a Banach-space-valued summary, with a strong law of large numbers and a CLT for the mean landscape, and they are 1-Lipschitz stable in the sup-norm. [K] [arXiv:1207.6437](https://arxiv.org/abs/1207.6437)
- **Sliding-window (delay) embeddings.** Perea & Harer (2015), "Sliding windows and persistence", *Found. Comput. Math.* Maximum H1 persistence of the delay embedding SW_{d,τ} f quantifies periodicity of f, with explicit dependence on window length and Fourier truncation. [K] [arXiv:1307.6188](https://arxiv.org/abs/1307.6188)
- **Zigzag persistence.** Carlsson & de Silva (2010), "Zigzag persistence", *Found. Comput. Math.*, tracks features through sequences X_1 ⊇ X_1∩X_2 ⊆ X_2 … (time-varying complexes). [K] [arXiv:0812.0197](https://arxiv.org/abs/0812.0197)
  - Applied to temporal networks by Myers, Munch & Khasawneh (2023, *EPJ Data Science*). [K] [arXiv:2205.11338](https://arxiv.org/abs/2205.11338)
- **Mapper.** Singh, Mémoli & Carlsson (2007, Eurographics Symp. Point-Based Graphics), "Topological methods for the analysis of high dimensional data sets and 3D object recognition". The result is a lens-dependent graph summary with no general stability guarantee in its original form. [K] (URL not verified in this session; search the title.)

**Assumptions, cost and data needs**
- Stability holds in sup/GH norms. It does **not** protect against heavy-tailed outliers: a single extreme point can create or destroy features. Practical work uses distance-to-measure or density-filtered Rips.
- Cost: Rips persistence on n points is roughly O(n³) worst case for H1 (Ripser is fast for n ≤ a few thousand). For the 26-asset cloud the cost is trivial.
- Persistence landscapes cannot generally be inverted back to persistence diagrams. [V] [arXiv:1703.04385](https://ar5iv.labs.arxiv.org/html/1703.04385)

### Inferences
- **Known equivalence.** For a point cloud of *assets* under correlation distance d_ij = √(2(1−ρ_ij)), H0 persistence of the Rips filtration equals the edge lengths of the single-linkage dendrogram, i.e. the minimum spanning tree (MST).
  - So "H0 total persistence" is essentially *MST length* (Onnela et al., §2). Only H1 and higher add anything new.
  - Anyone building a TDA feature should check its incremental value over MST length and mean correlation. The absorption ratio already failed for this project, so a TDA proxy for "correlation concentration" will probably fail too.
- **Gap/novel model T1: zigzag persistence of the energy sub-cloud across sessions 1-2.**
  - Hypothesis: in a sector slide the energy names (CNQ, SU, CVE, IMO, XOM, CVX, XLE, XOP, OIH) *collapse into one H0 component early and stay collapsed*, while macro assets (SPY, TLT, UUP) stay separate.
  - In a CNQ-only or market-wide dip the pattern differs: CNQ separates from peers, or everything merges.
  - Zigzag barcodes over half-session correlation windows (e.g., 39-bar windows, cleaned) would encode *birth/death timing* of the merge, not just levels.
  - This is a shape-of-path feature, not a z-score. No published financial zigzag application at intraday scale was found.
- **Gap T2: sliding-window H1 of the intraday CNQ-minus-sector spread path.**
  - The "staircase" (lower each day, intraday partial rebounds) is quasi-periodic at a daily period. The Perea-Harer max H1 persistence of the delay embedding of the 5-minute path, with a window of about one session, measures this periodicity directly.
  - This is speculative and needs at least 2 sessions of data, so it is only useful for the second stake or an early exit, not for entry.
- **Gap T3 (validation).** No published study tests the false-positive rate of landscape-norm signals over many ordinary corrections. A replication on 2020-2023 sector-ETF data, with block-bootstrap nulls, would itself be informative before any use in model Z.

### Gaps
- I found no independent, out-of-sample replication of Gidea-Katz that reports false-positive rates. The 2025-26 MDPI papers were not read in full.
- I found no intraday (5-minute) TDA study on equities that uses peer sets of about 26 series.

---

## 2. Network geometry: Ricci curvature, curvature flow, effective resistance, spectral gap, MST, network entropy

### Takeaway
Discrete Ricci curvature (Ollivier, Forman) of correlation networks tracks market-wide stress and is computationally cheap (Forman). But published evidence is coincident and in-sample, and it is largely redundant with mean correlation and volatility. For CNQ the promising use is *local* curvature of edges incident to CNQ and to the energy community over the first 1-2 sessions, which a single global eigenvalue measure such as the absorption ratio cannot see.

### Cited Findings
**Curvature studies**
- **Sandhu, Georgiou & Tannenbaum (2016).** "Ricci curvature: An economic indicator for market fragility and systemic risk", *Science Advances* 2(5):e1501495.
  - Mean Ollivier-Ricci curvature of correlation-weighted stock networks rises with fragility.
  - The authors link it via a curvature-entropy relation (ΔRic · ΔH ≥ 0), so higher curvature means lower robustness.
  - [K] [doi:10.1126/sciadv.1501495](https://doi.org/10.1126/sciadv.1501495)
- **Samal, Pharasi, Ramaia, Kannan, Saucan, Jost & Chakraborti (2021).** "Network geometry and market instability", *Royal Society Open Science* 8:201734. [V] [arXiv:2009.12335](https://arxiv.org/pdf/2009.12335); [RSOS](https://royalsocietypublishing.org/rsos/article/8/2/201734/95949/Network-geometry-and-market-instabilityNetwork)
  - *Data:* S&P-500 (194 stocks, 8,068 days) and Nikkei-225 (165 stocks), 1985-2016.
  - *Network:* 22-day windows shifted by 5 days; D = √(2(1−C)); MST plus edges with C ≥ 0.75.
  - *Measures:* four edge curvatures (Ollivier-Ricci, Forman-Ricci, Menger, Haantjes).
  - *Results:* crises make networks "more homogeneous, more connected, less modular". Forman-Ricci curvature (FRE) correlated most strongly with traditional risk indicators (index return, mean correlation, GARCH vol, minimum-variance portfolio risk). Results are robust across thresholds 0.55-0.85 and to noise and shuffles.
  - *Limitations:* no out-of-sample forecasting test; unexplained peaks asserted not to be false positives without validation; Ollivier-Ricci curvature is "computationally intensive", Forman depends only on immediate neighbours.
- A related paper studies global indices: "Network-centric indicators for fragility in global financial indices". [V-title] [arXiv:2102.00070](https://arxiv.org/html/2102.00070.pdf)
- **Graph Ricci flow on markets (2025-26).** Srinivasan, "Intrinsic Geometry of the Stock Market from Graph Ricci Flow" (arXiv:2510.15942, v3 dated 2026-11-20). [V] [arXiv:2510.15942](https://arxiv.org/abs/2510.15942)
  - The method (ARCUS: adaptive Ricci-curvature surgery) applies Ollivier-Ricci flow plus neckpinch surgery to the NASDAQ-100 correlation graph and yields an 8-cluster hierarchy.
  - It is used for structure (clustering), with **no** crisis or predictive test.

**Definitions**
- **Ollivier-Ricci curvature.** Ollivier (2009), "Ricci curvature of Markov chains on metric spaces", *J. Funct. Anal.*:
  κ(x,y) = 1 − W1(m_x, m_y)/d(x,y),
  where m_x is a lazy random-walk measure on the neighbours of x and W1 is the optimal-transport distance. [K] [arXiv:math/0701886](https://arxiv.org/abs/math/0701886)
- **Forman-Ricci curvature.** Forman (2003, *Discrete Comput. Geom.*): for an unweighted edge, F(e) = 4 − deg(u) − deg(v) (plus a triangle term in the "augmented" version). The cost is O(|E|). [K] Forman, "Bochner's method for cell complexes and combinatorial Ricci curvature", [doi:10.1007/s00454-002-0743-x](https://doi.org/10.1007/s00454-002-0743-x)
- **Ricci flow for community detection.** Ni, Lin, Luo & Gao (2019, *Sci. Rep.*), "Community detection on networks with Ricci flow". [K] [arXiv:1907.03993](https://arxiv.org/abs/1907.03993)
- **Effective-resistance curvature.** Devriendt & Lambiotte (2022, *J. Phys. Complexity*), "Discrete curvature on graphs from the effective resistance", define node curvature from the resistance matrix Ω_ij = (e_i − e_j)ᵀ L⁺ (e_i − e_j), where L⁺ is the graph-Laplacian pseudoinverse. The Kirchhoff index Σ Ω_ij = n·tr(L⁺) is a global robustness measure. [K] [arXiv:2201.06385](https://arxiv.org/abs/2201.06385)

**MST and hierarchical structure**
- Mantegna (1999, *EPJ B*), "Hierarchical structure in financial markets", introduced the correlation-distance MST. [K] [arXiv:cond-mat/9802256](https://arxiv.org/abs/cond-mat/9802256)
- Onnela, Chakraborti, Kaski, Kertész & Kanto (2003, *Phys. Rev. E* 68:056110), "Dynamics of market correlations: taxonomy and portfolio analysis", showed that normalized MST length *shrinks* in crashes (e.g., Black Monday 1987). [K] [arXiv:cond-mat/0302546](https://arxiv.org/abs/cond-mat/0302546)

**Strengths, weaknesses and cost**
- *Strengths:* edge- and node-local, so they localise *where* fragility sits. Forman is O(|E|). Ollivier on a 26-node graph is negligible (26² small LPs) using GraphRicciCurvature-style code.
- *Weaknesses:*
  - Threshold choice changes the graph.
  - Raw correlation from 78-156 bars on 26 series is noisy: q = N/T ≈ 0.17-0.33, well inside the Marchenko-Pastur regime, so cleaning is needed (see §6).
  - The spectral gap / Fiedler value λ2(L) of a dense correlation graph is mostly a monotone function of mean correlation.

### Inferences
- **Gap/novel model N1: "energy-community curvature contrast".**
  - On each half-session (39 bars), build a cleaned correlation graph of the 26 series. Compute mean Ollivier/Forman curvature of (i) edges inside the energy block, (ii) edges bridging energy to {SPY, TLT, HYG, FXC, UUP, GLD}, and (iii) edges incident to CNQ.
  - Hypothesis to test, a priori sign:
    - *Sector slide:* intra-energy curvature becomes strongly positive (block tightens), bridges stay negative, and the oil legs (USO/BNO/USL) join the block.
    - *Market-wide dip:* curvature rises everywhere.
    - *CNQ-idiosyncratic dip:* CNQ's incident edges become negative (CNQ decouples).
  - Use the *trajectory* of the contrast over the four half-sessions, not its level.
  - This differs from the failed absorption ratio, which is global and eigenvalue-only.
- **Gap N2: effective-resistance distance from CNQ to the oil commodity nodes over sessions 1-2.** If the dip transmits from crude (USO/BNO), resistance CNQ↔USO falls. I found no intraday resistance-based study.
- **Gap N3 (validation).** All curvature papers are coincident. An honest test would be a pre-registered sign rule evaluated on every 2020-2023 energy-ETF drawdown of 4% or more (not only signal days), to get more than one slide event.

### Gaps
- I found no intraday (5-minute) curvature study and no study on small (about 26-node) heterogeneous asset/ETF networks. The Sandhu 2016 details are from memory ([K]).

---

## 3. Information geometry (Fisher-Rao, natural gradient, KL/Rényi change measures)

### Takeaway
Information geometry gives principled distances between *fitted* distributions, closed-form for Gaussians and some univariate families. For CNQ its practical form is the affine-invariant (Fisher-Rao) distance between cleaned covariance matrices of sessions 1-2 and a reference covariance. Direct finance evidence is sparse, mostly clustering of return distributions.

### Cited Findings
- **Fisher-Rao in finance.** Taylor (2019), "Clustering Financial Return Distributions Using the Fisher Information Metric", *Entropy* 21(2):110. [V] [mdpi.com/1099-4300/21/2/110](https://mdpi.com/1099-4300/21/2/110)
  - Uses the Fisher-Rao geodesic distance between fitted GEV and generalized Pareto distributions of yearly worst-day losses.
  - Gives a closed form (up to quadrature) for one-parameter models and Hamiltonian Fast Marching for multi-parameter models.
  - Applies it to nearest-neighbour search and hierarchical clustering of equities.
- **Closed forms.** "On Closed-Form Expressions for the Fisher-Rao Distance" (arXiv:2304.14885) surveys known closed forms (univariate normal, multivariate normal with fixed mean, etc.) and the open cases. [V-title] [arXiv:2304.14885](https://arxiv.org/html/2304.14885v3)
- **Phase transitions.** Information geometry and phase transitions (the curvature of the Fisher metric diverges at critical points) is the theoretical link to "critical slowing down". [V-title] [arXiv:cond-mat/0401092](https://arxiv.org/pdf/cond-mat/0401092)
- **Foundations.** Amari & Nagaoka (2000), *Methods of Information Geometry* (AMS). [K]
  - Fisher metric g_ij(θ) = E[∂_i log p · ∂_j log p].
  - KL is the canonical divergence of the dually flat exponential family, and D_KL(p_θ || p_{θ+dθ}) ≈ ½ dθᵀ g dθ.
  - Natural gradient: Amari (1998), "Natural gradient works efficiently in learning", *Neural Computation* 10(2):251-276. [K] [doi:10.1162/089976698300017746](https://doi.org/10.1162/089976698300017746)
  - Tutorial: Nielsen, "An elementary introduction to information geometry", *Entropy* 2020. [K] [arXiv:1808.08271](https://arxiv.org/abs/1808.08271)
- **Gaussian with fixed mean.** The Fisher-Rao distance between N(μ,Σ1) and N(μ,Σ2) is d = sqrt(½ Σ_i log² λ_i(Σ1^{-1}Σ2)), i.e. (up to the factor 1/√2) the affine-invariant Riemannian metric ||log(Σ1^{-1/2} Σ2 Σ1^{-1/2})||_F on SPD matrices. [K] Pennec, Fillard & Ayache (2006), "A Riemannian framework for tensor computing", *IJCV* 66:41-66, [doi:10.1007/s11263-005-3222-z](https://doi.org/10.1007/s11263-005-3222-z)
  - This metric is invariant to rescaling each series, so it is unaffected by units or vol levels if correlation matrices are used.
- **Guarantees.** Fisher-Rao is the unique (up to scale) Riemannian metric invariant under sufficient statistics (Čencov's theorem). [K] (Amari & Nagaoka 2000)
  - Plug-in estimates inherit the consistency of the parameter estimates, but are biased in small samples, especially for SPD log-eigenvalues when T/N is small.

### Inferences
- **Gap/novel model I1: SPD-manifold trajectory test.**
  - Represent each half-session by a shrinkage-cleaned 26×26 correlation matrix (or a 6×6 factor block: CNQ, Canadian peers, US majors, crude ETFs, SPY, FX).
  - Compute the affine-invariant geodesic distance and the *direction* (tangent vector at the reference, via the log map) relative to the Fréchet mean of historical "good-dip" sessions.
  - Sector slides should move along a specific tangent direction (energy-block correlation up, energy-to-macro correlation down). Projecting onto that direction gives a one-number score with an a-priori sign.
  - Unlike z-scores of returns, this uses second-order co-movement *shape*. Its relation to the failed absorption ratio: it uses the full tangent vector, not just λ_max/Σλ.
- **Gap I2: natural-gradient online updates** of the 20-day gradient-boosting forecaster's calibration layer. This is low priority: it improves optimisation, not separability.

### Gaps
- I found no finance paper doing Fisher-Rao *change detection* on intraday multivariate data. The search returned mainly clustering and tutorials.

---

## 4. Optimal transport (Wasserstein, barycentres, Sinkhorn, OT two-sample tests)

### Takeaway
Wasserstein k-means (Horvath, Issa & Muguruza 2021) is the established OT regime method. It clusters *marginal return distributions*, works well in 1-D, struggles in high dimension, and ignores time order, which is why the same group moved to signature-MMD (§7). For CNQ, OT is most useful as a calibrated two-sample distance between the joint 26-D return cloud of sessions 1-2 and a reference library, via Sinkhorn or sliced Wasserstein.

### Cited Findings
- **Wasserstein k-means.** Horvath, Issa & Muguruza (2021), "Clustering Market Regimes using the Wasserstein Distance", arXiv:2110.11848, published in *Journal of Computational Finance* (Risk.net). [V] [arXiv:2110.11848](https://arxiv.org/abs/2110.11848v1); [RePEc](https://ideas.repec.org/a/rsk/journ0/7959937.html)
  - WK-means clusters segments viewed as probability measures with finite p-th moments under W_p. Centroids are Wasserstein barycentres, which in 1-D are averages of quantile functions.
  - The authors evaluate with between- and within-cluster MMD and report that WK-means "substantially outperforms" classical clustering on synthetic and real data.
  - Independent open-source reproductions on SPY exist. [V] [GitHub mirkovicdev](https://github.com/mirkovicdev/CLUSTERING-MARKET-REGIMES); [GitHub mehul532](https://github.com/mehul532/wasserstein-market-regime-clustering)
  - Macrosynergy discusses regime classification and practical issues. [V-title] [macrosynergy.com](https://macrosynergy.com/research/classifying-market-regimes/)
- **Limitation acknowledged by the same authors.** Their follow-up states that the Wasserstein approach (HIM21) "struggled in higher dimensions" and lacks path dependence, which motivated sig-MMD. [V] [arXiv:2306.15835](https://arxiv.org/pdf/2306.15835)
- **Definitions.**
  - W_p(μ,ν) = (inf_{π∈Π(μ,ν)} ∫|x−y|^p dπ)^{1/p}.
  - In 1-D: W_p^p = ∫_0^1 |F^{-1}(u) − G^{-1}(u)|^p du.
  - Entropic OT (Sinkhorn): Cuturi (2013), "Sinkhorn distances: lightspeed computation of optimal transport", NeurIPS. Cost is about O(n²/ε) per iteration. [K] [arXiv:1306.0895](https://arxiv.org/abs/1306.0895)
- **OT two-sample testing.** Ramdas, García Trillos & Cuturi (2017), "On Wasserstein two-sample testing and related families of nonparametric tests", *Entropy* 19(2):47. Links W1 tests, energy distance and kernel MMD. [K] [arXiv:1509.02237](https://arxiv.org/abs/1509.02237)
- **Guarantees and conditions.** Empirical W_p converges at rate n^{-1/d} in dimension d (the curse of dimensionality). For d = 26 and n = 156, raw W is uninformative. Entropic/Sinkhorn divergences and sliced Wasserstein recover n^{-1/2} rates. [K] (Fournier & Guillin 2015, *PTRF*; Genevay et al. 2019, AISTATS, [arXiv:1810.02733](https://arxiv.org/abs/1810.02733))

### Inferences
- **Gap/novel model O1: WK-means regime gate.**
  - Replace the failed absorption-ratio regime switch with WK-means on *daily* distributions of 5-minute returns of an energy factor (first PC of the 9 energy names), plus CNQ-minus-factor. Use 1-D W2 on each, so the method is in its comfortable dimension.
  - Gate entries if the current day's cluster is the "slide" cluster.
  - Caveat: the dev set has only one slide, so cluster labelling must be done unsupervised (high vol, negative skew), never fitted to July 2021.
- **Gap O2: "sliced-Wasserstein dip typicality".**
  - For each candidate entry, compute the sliced W2 between the 26-D 5-minute return cloud of sessions 1-2 and each historical successful entry. Use a k-NN conformal score: the fraction of historical *good* entries closer than the k-th neighbour.
  - The score is calibrated with a distribution-free false-alarm rate: a conformal p-value (see Vovk et al.) [K].
  - Weakness: it is permutation-invariant in time, so it cannot see the staircase *order*. Combine it with §7.

### Gaps
- I found no published OT-based detector at intraday frequency on a 20+ asset panel with a reported out-of-sample hit/false-alarm rate.

---

## 5. Information theory (entropy rate, permutation entropy, LZ complexity, MI networks, PID/O-information, MDL, Kelly)

### Takeaway
Ordinal/entropy measures are cheap and robust but mostly measure (in)efficiency and volatility structure. The newer, more promising tool is higher-order information: O-information, i.e. redundancy versus synergy. Redundancy-dominated co-movement is the information-theoretic signature of a common sector factor driving everything, which is exactly what a sector slide is. A closed-form Gaussian O-information estimator makes it feasible on 156 bars for small groups.

### Cited Findings
- **O-information.** Rosas, Mediano, Gastpar & Jensen (2019), "Quantifying high-order interdependencies via multivariate extensions of the mutual information", *Phys. Rev. E* 100:032305. [V-title] [arXiv:1902.11239](https://arxiv.org/pdf/1902.11239)
  - Ω(X) = TC(X) − DTC(X), where TC is total correlation and DTC is dual total correlation.
  - Ω > 0 means redundancy-dominated; Ω < 0 means synergy-dominated.
  - For Gaussians, all terms are log-determinants of covariance submatrices, so the estimate is closed-form. [K] (same paper)
- **O-information in finance.** Scagliarini, Pappalardo, Biondo, Pluchino, Rapisarda & Stramaglia (2022), "Pairwise and high-order dependencies in the cryptocurrency trading network", *Scientific Reports* 12:18483. [V] [Nature PDF](https://www.nature.com/articles/s41598-022-21192-6.pdf); [arXiv:2207.04004](https://arxiv.org/pdf/2207.04004)
  - Redundancy dominated in 2020; in H1 2021, redundancy fell and synergy rose, linked to high volumes.
  - Stablecoins sit in the most synergistic multiplets despite being marginal pairwise.
  - "Pairwise and high-order descriptions … provide complementary information."
- **Synergy is hard to estimate.** "Statistical Dark Matter: Synergy is everywhere but is hard to capture" (arXiv:2610.03764) warns about estimation difficulty. [V-title] [arXiv:2610.03764](https://arxiv.org/pdf/2610.03764)
- **Partial information decomposition (PID).** Williams & Beer (2010), "Nonnegative decomposition of multivariate information", splits I(S1,S2;T) into redundant, unique and synergistic parts. There is no consensus redundancy measure, a known weakness. [K] [arXiv:1004.2515](https://arxiv.org/abs/1004.2515)
- **Permutation entropy.** Bandt & Pompe (2002), "Permutation entropy: a natural complexity measure for time series", *Phys. Rev. Lett.* 88:174102. Shannon entropy of ordinal patterns of length m (m! patterns). It is robust to monotone transforms and noise. Data need is roughly T ≫ m!, so m ≤ 4 for 156 bars. [K] [doi:10.1103/PhysRevLett.88.174102](https://doi.org/10.1103/PhysRevLett.88.174102)
  - Applied to stock-market inefficiency via forbidden patterns by Zunino et al. (2009, *Physica A*). [K]
- **Mutual-information-rate networks.** Fiedor (2014), "Networks in financial markets based on the mutual information rate", *Phys. Rev. E* 89:052801. [K] [doi:10.1103/PhysRevE.89.052801](https://doi.org/10.1103/PhysRevE.89.052801)
- **Lempel-Ziv complexity and MDL.**
  - LZ76 (Lempel & Ziv 1976, *IEEE Trans. Inf. Theory*) estimates entropy rate from binarised/ordinal sequences. It converges to the entropy rate for stationary ergodic sources, but the convergence is slow. [K]
  - MDL (Rissanen 1978; Grünwald 2007, *The MDL Principle*, MIT Press) selects models and change points by code length. [K]
- **Kelly.** Kelly (1956), "A new interpretation of information rate", *Bell Syst. Tech. J.* 35:917-926. The optimal log-growth rate equals the mutual information between the side information and the outcome (horse-race setting). [K] [doi:10.1002/j.1538-7305.1956.tb03809.x](https://doi.org/10.1002/j.1538-7305.1956.tb03809.x)
- **Transfer entropy** was already tried in this project and was small.

### Inferences
- **Gap/novel model IT1: "redundancy surge" score.**
  - Over half-session windows, compute Gaussian O-information Ω of a 5-7 variable set: CNQ, the SU/CVE/IMO average, the XOM/CVX average, USO/BNO, XLE/XOP, SPY, and optionally FXC.
  - Hypothesis, a priori sign: sector slide gives Ω strongly positive and rising (one shared driver), CNQ-idiosyncratic dip gives Ω near 0, and macro shock gives redundancy that includes SPY/HYG.
  - Use the gradient of Ω with respect to adding/removing SPY or USO (the "O-information gradient" idea from the same group) to attribute the source of redundancy: sector or market.
  - Cheap, interpretable, and not equivalent to mean correlation for more than 3 variables.
- **Gap IT2: Kelly-consistent stake sizing for the second $1,000.**
  - Treat the session-1 information as side information Y and choose the second stake fraction to maximise E[log wealth | Y].
  - With the current p ≈ 0.9, +3%/−12%, the edge is positive (EV ≈ +1.5% per trade). The gain comes from cutting the second stake when the conditional p drops.
  - Information-theoretically, the second stake is worth placing only if I(Y; outcome) is large enough to justify it. That can be estimated even with few slides via a Bayesian Beta model.
- **Gap IT3: ordinal-pattern entropy of the cross-section** (the rank order of the 26 returns per 5-minute bar) as a "herding" measure: low entropy means everyone moves in the same order. This is a cross-sectional permutation entropy; I found no published version. Cheap, 78 obs per session.

### Gaps
- I found no published O-information study on equity/commodity panels at intraday frequency (only crypto, weekly).
- Estimator bias of Gaussian O-information at T = 78-156 for 6 variables is unquantified in the sources I found and needs a bootstrap.

---

## 6. Statistical mechanics (maximum-entropy/Ising, herding, irreversibility/entropy production, RMT eigenvectors)

### Takeaway
Pairwise maximum-entropy (Ising) models reproduce ordered/disordered market states. Fitting couplings once on 2020-2023 and estimating only *time-varying fields* per session gives a tractable "sector field" signal. Time-irreversibility (visibility graphs, ordinal patterns) is a complementary, volatility-independent stress measure. Random matrix theory eigenvector diagnostics (inverse participation ratio, sector eigenvector loadings) go beyond the failed absorption ratio by asking *which* assets the top modes localise on.

### Cited Findings
**Maximum-entropy (Ising) models**
- Bury (2013), "Market structure explained by pairwise interactions", *Physica A* 392 (DOI 10.1016/j.physa.2012.10.046). [V] [arXiv:1210.8380](https://arxiv.org/abs/1210.8380)
  - A pairwise maximum-entropy (auto-logistic/Ising) model of binarised returns captures switches between ordered (strongly correlated) and disordered states.
  - The influence matrix serves as a dissimilarity measure, with scale-free topology, shorter path lengths during crashes, and meaningful clusters.
- Bury, "Statistical pairwise interaction model of stock market", *EPJ B* (2013). [V-title] [Springer](https://link.springer.com/article/10.1140/epjb/e2013-30598-1)
- Bury, PhD thesis "Collective behaviours in the stock market - a maximum entropy approach". [V-title] [arXiv:1403.5179](https://arxiv.org/pdf/1403.5179)
- "Predicting trend reversals using market instantaneous state" (arXiv:1310.8169) uses the Ising state for reversal prediction. [V-title] [arXiv:1310.8169](https://arxiv.org/html/1310.8169v2)
- Borysov, Roudi & Balatsky (2015), "U.S. stock market interaction network as learned by the Boltzmann Machine", *EPJ B* 88:321. Inverse Ising fit via mean-field/pseudo-likelihood. [K] [arXiv:1504.02280](https://arxiv.org/abs/1504.02280)

**Model and estimation**
- Model: P(s) ∝ exp(Σ_i h_i s_i + Σ_{i<j} J_ij s_i s_j), with s_i = sign(r_i).
- Magnetisation m = ⟨Σ s_i⟩/N is a herding order parameter. Susceptibility χ = N·Var(m) peaks near criticality, by the fluctuation-dissipation relation χ = ∂m/∂h.
- Estimation:
  - Exact likelihood for N ≤ about 20.
  - Pseudo-likelihood (consistent as T → ∞) or mean-field (J ≈ −C⁻¹) for larger N.
  - With 26 spins there are 325 couplings plus 26 fields, so it needs thousands of 5-minute bars, which is fine if fitted on all of 2020-2023 (about 80,000 bars). [K]

**Time irreversibility**
- Lacasa & Flanagan, "Irreversibility of financial time series: a graph-theoretical approach" (arXiv:1601.01980; *Phys. Lett. A* 2016). [V] [arXiv:1601.01980](https://arxiv.org/abs/1601.01980); [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0375960116002401)
  - Visibility-graph irreversibility on 35 indices (1998-2012) is *complementary to volatility*.
  - It classifies stress periods and ranks companies, and PCA on irreversibility features separates stress from stable years.
- Zanin, Rodríguez-González, Menasalvas Ruiz & Papo (2018), "Assessing time series reversibility through permutation patterns", *Entropy* 20(9):665. Ordinal-pattern irreversibility tests. [V-title] [PDF](https://pdfs.semanticscholar.org/f5ca/43fc6daba0996eb14144fa3496eb605fef54.pdf)
- Lacasa et al., "Time reversibility from visibility graphs of nonstationary processes" (arXiv:1510.01318). [V-title] [arXiv:1510.01318](https://arxiv.org/pdf/1510.01318)
- Original definition: Lacasa, Nuñez, Roldán, Parrondo & Luque (2012), *EPJ B*. The KL divergence between out- and in-degree distributions of the horizontal visibility graph lower-bounds entropy production. [K] [arXiv:1108.1691](https://arxiv.org/abs/1108.1691)
- Related physics: Roldán & Parrondo (2010) showed that KL divergence between forward and time-reversed path statistics bounds dissipation. [K]

**Random matrix theory beyond the absorption ratio**
- Plerou, Gopikrishnan, Rosenow, Amaral, Guhr & Stanley (2002), "Random matrix approach to cross correlations in financial data", *Phys. Rev. E* 65:066126. [K] [arXiv:cond-mat/0108023](https://arxiv.org/abs/cond-mat/0108023)
  - Eigenvalues outside the Marchenko-Pastur bulk λ± = (1 ± √(N/T))² carry information.
  - The inverse participation ratio IPR_k = Σ_i (u_k,i)⁴ shows localisation of eigenvectors.
  - Deviating eigenvectors map onto industry sectors; the largest is the market mode.
- Allez & Bouchaud (2012), "Eigenvector dynamics: general theory and some applications", *Phys. Rev. E* (stability of top eigenvectors). [K] [arXiv:1203.6228](https://arxiv.org/abs/1203.6228)
- Bun, Bouchaud & Potters (2017), "Cleaning large correlation matrices: tools from random matrix theory", *Physics Reports* 666:1-109. Rotationally invariant estimators, needed for N/T ≈ 0.2-0.3. [K] [arXiv:1610.08104](https://arxiv.org/abs/1610.08104)

**Data needs and stability**
- Ising couplings are stable only with T ≫ N²/something.
- Irreversibility statistics need about 100+ points per window, which is borderline at 78 bars per session.
- The RMT bulk edge at N = 26, T = 78 is λ+ ≈ (1 + 0.58)² ≈ 2.5, so only about 2-3 modes are distinguishable per session.

### Inferences
- **Gap/novel model SM1: "frozen-J, moving-h" Ising sector field.**
  - Fit J on all 2020-2023 5-minute bars, excluding signal windows to avoid leakage. Per half-session, estimate fields h by pseudo-likelihood with J fixed (26 parameters from 39-78 bars is feasible), plus a sector field h_E shared by the 9 energy spins.
  - Sector slide: h_E strongly negative and *persistent* across consecutive half-sessions, while h_SPY ≈ 0.
  - Also track the sector susceptibility χ_E: high χ means the energy block sits near an ordered transition, so a small push cascades. This is a herding precursor.
- **Gap SM2: cross-asset irreversibility asymmetry.** Compute ordinal-pattern irreversibility on CNQ and on the energy factor over sessions 1-2. A staircase slide of steady sell programs with brief rallies should be more time-asymmetric than a noise dip. This is volatility-independent per Lacasa-Flanagan. Cheap.
- **Gap SM3: eigenvector-localisation features.**
  - Track the IPR and the CNQ loading of the 2nd/3rd eigenvectors of the cleaned 26×26 matrix over sessions 1-2.
  - A sector slide should make the 2nd mode localise on energy and oil names (high IPR within that block). An ordinary dip leaves eigenvectors near baseline, measured by eigenvector overlap |⟨u_k(t), u_k(ref)⟩| (Allez-Bouchaud).
  - This is distinct from the absorption ratio, which uses eigenvalues only.

### Gaps
- I did not verify Ising-model forecasting performance out of sample. Bury's abstract claims are descriptive.
- I found no intraday Ising study on mixed stock/ETF/FX panels.

---

## 7. Path signatures (rough paths): features, signature kernels/MMD, signature optimal stopping

### Takeaway
Signatures are the most directly relevant method for "use the shape of the whole multivariate path over sessions 1-2". They have universality and characteristic-ness theorems, a published regime-detection pipeline for multidimensional market paths (sig-MMD; Horvath & Issa 2023), and a published optimal-stopping theory (Bayer et al.) that could replace model Z's fixed stop and time limit with a path-dependent stopping rule. The main risks are dimension blow-up (26 series) and the tiny number of slide events, so dimension reduction and null-calibrated tests are mandatory.

### Cited Findings
**Definitions and theory**
- Definitions: for a path X: [0,T] → ℝ^d, the signature is the sequence of iterated integrals S(X) = (1, ∫dX, ∫∫dX⊗dX, …).
  - Level-2 antisymmetric terms are Lévy areas, which measure lead-lag and order between pairs of series.
  - The log-signature is a compressed equivalent.
  - Standard primer: Chevyrev & Kormilitzin (2016), "A primer on the signature method in machine learning". [K] [arXiv:1603.03788](https://arxiv.org/abs/1603.03788)
  - Lyons (2014), "Rough paths, signatures and the modelling of functions on streams", ICM. [K] [arXiv:1405.4537](https://arxiv.org/abs/1405.4537)
- **Guarantees.**
  - With a time augmentation, the signature determines the path uniquely up to tree-like equivalence.
  - Linear functionals of the signature are dense in continuous path functionals on compact sets (universality, via Stone-Weierstrass).
  - The normalised expected signature characterises the law of the process: Chevyrev & Oberhauser (2022), "Signature moments to characterize laws of stochastic processes", *JMLR* 23. This makes signature-kernel MMD a *characteristic* two-sample test. [K] [arXiv:1810.10971](https://arxiv.org/abs/1810.10971)
- **Signature kernel.** Salvi, Cass, Foster, Lyons & Yang (2021), "The signature kernel is the solution of a Goursat PDE", *SIAM J. Math. Data Sci.* Computes ⟨S(X),S(Y)⟩ without truncation, with cost O(L_X·L_Y·d). [K] [arXiv:2006.14794](https://arxiv.org/abs/2006.14794)

**Regime detection on market paths (sig-MMD)**
- Horvath & Issa (2023), "Non-parametric online market regime detection and regime clustering for multidimensional and path-dependent data structures", arXiv:2306.15835. [V] [arXiv:2306.15835](https://arxiv.org/pdf/2306.15835); code [GitHub issaz/signature-regime-detection](https://github.com/issaz/signature-regime-detection)
  - *Method:* a sig-MMD two-sample test between sub-path ensembles from a sliding window and either fixed "beliefs" or the path's own recent history. It uses a rank-2 (filtration-aware) signature kernel via the PDE.
  - *Thresholds:* bootstrap or a Gamma approximation to the null.
  - *Other tools:* a single-path signature-kernel scoring rule, and agglomerative clustering on pairwise rank-r MMD.
  - *Claims:* cost linear in path dimension. On equity baskets, detected periods match dot-com and COVID-19, and MMD scores track the VIX. On crypto, detection tracks known instability. Better than WK-means and a truncated-signature baseline in high dimensions on synthetic data.
  - *Limitations stated:* tuned for reactivity, so it accepts more false positives. Heuristic choice of σ and window sizes. Small samples weaken the tests. Rank-2 is much slower.
  - Status: preprint (no peer-reviewed venue on the arXiv page).

**Signature optimal stopping**
- Bayer, Hager, Riedel & Schoenmakers, "Optimal stopping with signatures", arXiv:2105.00778; published in *Annals of Applied Probability* 33(1) (2023) [K for venue]. [V] [arXiv:2105.00778](https://arxiv.org/pdf/2105.00778)
  - *Main theorem:* for a continuous geometric random rough path X and an adapted continuous reward Y with E||Y||_∞ < ∞, sup_τ E[Y_τ] equals the supremum over "signature stopping times" τ_l = inf{t: ⟨l, X̂_{0,t}^{<∞}⟩ ≥ 1}. Randomised versions with an independent Exp(1) clock regularise the problem. No Markov or semimartingale assumption is needed.
  - *Algorithm:* Monte Carlo estimation of expected truncated signatures, then deterministic optimisation over l. A deep variant feeds the log-signature into a neural network.
  - *Tested on:* fractional Brownian motion and an electricity price model.
  - *Limitations:* the expected signature must exist (this excludes Heston-type models). Deep truncation levels may be needed. Non-polynomial payoffs need augmentation.
- Follow-up: Bayer, Pelizzari & Schoenmakers, "Primal and dual optimal stopping with signatures", *Finance and Stochastics* (2025). Gives lower *and upper* (dual) bounds, so the optimality gap of a stopping rule is certified. [V-title] [Springer PDF](https://link.springer.com/content/pdf/10.1007/s00780-025-00570-8.pdf); [RePEc arXiv:2312.03444](https://ideas.repec.org/p/arx/papers/2312.03444.html)

**Other finance uses**
- Kalsi, Lyons & Perez Arribas (2020), "Optimal execution with rough path signatures", *SIAM J. Financial Math.* [K] [arXiv:1905.00728](https://arxiv.org/abs/1905.00728)
- Futter, Horvath & Wiese (2023), "Signature trading: a path-dependent extension of the mean-variance framework with exogenous signals". [K] [arXiv:2308.15135](https://arxiv.org/abs/2308.15135)
- A 2026 student journal paper applies signatures to crypto regime detection. Low evidentiary weight. [V-title] [NHSJS](https://nhsjs.com/2026/path-signatures-for-regime-detection-in-cryptocurrency-markets-a-rough-path-framework-using-spot-perpetual-basis-and-funding-rates/)

**Data needs and cost**
- Truncated signature dimension is Σ_{k≤N} d^k. For d = 26: about 702 terms at level 2 and about 18,000 at level 3, which is infeasible with roughly 34 monthly entries.
- For d = 6 factors, the log-signature has 6 + 15 = 21 terms at level 2 and 91 at level 3, which is feasible.
- The PDE signature kernel avoids truncation but still needs a scale σ and path normalisation.

### Inferences
- **Gap/novel model S1 (highest priority): "dip-typicality sig-MMD / signature-kernel score".**
  - For each model-Z entry, take the joint path over sessions 1-2 (156 bars).
  - Use 6-8 factor channels, each a cumulative log price normalised by trailing 20-day vol: CNQ, Canadian peers (SU/CVE/IMO), US majors (XOM/CVX), oil (USO/BNO/USL), energy ETFs (XLE/XOP/OIH), SPY, plus FXC/UUP and possibly HYG.
  - Add time and lead-lag augmentation and a basepoint.
  - Score the path with the signature-kernel scoring rule or k-NN MMD against the library of historical entries that hit +3%. Calibrate a conformal p-value, i.e. a guaranteed false-alarm rate under exchangeability. Act only if p < α: skip or cut the second stake, or exit early.
  - Why it can succeed where 2-day z-scores failed:
    - Lévy areas encode *who led whom*: oil leading CNQ means sector-driven, CNQ leading peers means idiosyncratic.
    - Level-3 terms encode *staircase convexity and ordering*, not just endpoints.
  - Novelty: the published sig-MMD work is regime detection on broad baskets. A one-class, conformal, entry-conditional application on a sector-peer path is not published.
- **Gap S2: signature stopping rule for exits.**
  - Replace the 10-15% stop and 60-session limit with τ_l = inf{t: ⟨l, log-sig(X)_{0,t}⟩ ≥ 1}, where l is fitted by maximising realised P&L.
  - Fit on simulated paths: block-bootstrap or regime-switching resamples of 2020-2023 joint 5-minute data. A handful of real trades is not enough.
  - Use the dual bound of Bayer-Pelizzari-Schoenmakers to check that the learned rule is near-optimal on the simulator.
  - Risk: simulator misspecification. Keep truncation at level 2-3 with about 6 channels.
- **Gap S3: signature regression for the 20-day forecaster.** Add level-2 log-signature features (inter-asset Lévy areas over the past 5 sessions) to the gradient-boosting model. This is cheap and may sharpen entry rank.

### Gaps
- The Horvath-Issa real-data results are qualitative (alignment with known crises). I found no hit-rate or false-alarm statistics.
- I found no published signature-kernel study with fewer than 100 labelled events that reports calibration. Applicability at this sample size is unproven.

---

## 8. Cross-cutting: which methods could separate a sector slide from an ordinary dip using the joint 26-series path over sessions 1-2

### Takeaway
The methods that use *joint path shape or co-movement structure*, rather than marginal z-scores, are the best candidates: signatures (lead-lag and ordering), O-information (redundancy), local curvature or eigenvector localisation (where co-movement concentrates), and a frozen-coupling Ising field. All must be evaluated as *null-calibrated, sign-pre-registered* scores on an expanded event set, because the dev period contains one slide.

### Cited Findings
- **Signatures.** The theory guarantees that signatures characterise path laws [K] [arXiv:1810.10971](https://arxiv.org/abs/1810.10971). Sig-MMD was shown to handle multidimensional, non-Markovian market paths better than Wasserstein k-means [V] [arXiv:2306.15835](https://arxiv.org/pdf/2306.15835).
- **Higher-order information.** Higher-order (O-information) structure carries information that pairwise networks miss [V] [Scagliarini et al. 2022](https://www.nature.com/articles/s41598-022-21192-6.pdf).
- **Network geometry.** Curvature measures detect more homogeneous, connected, less modular structure in crises [V] [Samal et al. 2021](https://arxiv.org/pdf/2009.12335). Those results are coincident and in-sample.
- **Irreversibility.** It adds information beyond volatility [V] [Lacasa & Flanagan](https://arxiv.org/abs/1601.01980).
- **TDA.** Crash signals are explained heuristically by bubble dynamics and lack false-positive analysis [V] [arXiv:2304.06877](https://arxiv.org/abs/2304.06877), [V] [arXiv:1703.04385](https://arxiv.org/abs/1703.04385).

### Inferences
**Ranked candidate models (my suggestions, not published results)**
1. **S1, signature-kernel dip-typicality with conformal calibration** (§7). Best theoretical fit to "shape of the whole multivariate path".
2. **IT1, Gaussian O-information redundancy surge with SPY/USO attribution** (§5). Cheap, interpretable, sign fixed a priori.
3. **SM1, frozen-J Ising sector field and susceptibility** (§6), plus **SM3, eigenvector localisation and overlap** (RMT, distinct from the absorption ratio).
4. **N1, energy-community curvature contrast trajectory** (§2), and **I1, SPD-manifold tangent-direction score** (§3).
5. **T1, zigzag persistence of the energy sub-cloud** (§1). Novel but weakest evidence base. Check against MST length first.

**Evaluation design to make any of these credible**
- **Expand the event set inside 2020-2023.** Define "sector slide" mechanically, on all days and not only signal days: e.g., the XLE/XOP equal-weight falls on 4 consecutive sessions, totalling at least 6%. Define "ordinary dip" as a 2-session decline of at least 3% followed by recovery within 10 sessions. This gives tens of events rather than one.
- **Pre-register** the sign and threshold of each score. Report ROC/AUC at session 1 and session 2.
- **Keep 2024-2026 untouched** until a single final test. May/July 2024 and Jan 2025 are the real out-of-sample slides.
- **Action space.** Act through model Z's levers (skip the second stake, tighten the stop, early exit) rather than a new entry model. That preserves the about-90% win rate while targeting the GM constraint (at most 2 losing months, each no worse than −10%).
- **Multiple-testing control.** With about 8 candidate scores × 2 sessions, use a hold-back within 2020-2023 (e.g., 2020-2021 vs 2022-2023) or Bonferroni/Holm before promotion.

**Dimension and data budget**
- Reduce 26 series to 6-8 factor channels before signatures, Ising fields per block, or O-information.
- Clean correlations with RMT shrinkage (Bun-Bouchaud-Potters [K]) at N/T ≈ 0.2-0.3.

### Gaps
- None of the reviewed literature tests separability of *sector-specific* slides versus idiosyncratic dips. All finance evidence is for market-wide crises or regimes, so transfer to the CNQ setting is untested.
- I found no out-of-sample, intraday, small-panel evidence for any of the seven method families. Every proposed model here is a research hypothesis.
