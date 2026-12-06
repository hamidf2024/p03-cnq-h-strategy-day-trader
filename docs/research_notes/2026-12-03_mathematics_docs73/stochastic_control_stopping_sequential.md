# Stochastic control, optimal stopping and sequential analysis for CNQ trading decisions

Search date: 2026-12-03 (web searches plus arXiv and publisher pages fetched that day). Notation for the whole file: "[V]" means the page was opened or the listing was seen in this session. "[K]" means the reference comes from the researcher's background knowledge and its bibliographic details were NOT re-checked on 2026-12-03. Treat [K] items as "very likely correct, but check before quoting". The "Inferences" sub-sections hold the researcher's own suggestions and calculations, not published results.

Facts from the brief used throughout. Model Z: +3% target, 10-15% stop, 60-session limit, two $1,000 stakes on the same signal (close of day 1, then open of day 2), win rate about 90%. Losses come from sector "staircase" slides, for example July 2021, when both stakes are stopped and the month ends at -20 to -30%. GM goal: at most two losing months per year, each no worse than -10%. Methods already tried and rejected: BOCPD, 2-state HMM, Kalman, Hawkes, Lee-Mykland, ADP stopping, CPPI, Saute/constrained RL, shields, conformal risk control, EVT, triple-barrier.

---

## Q1. Optimal stopping and impulse control with path constraints (drawdown, monthly budget, goal-reaching)

### Takeaway
There are well-developed tools for stopping problems whose state includes the running maximum or drawdown. Some have explicit solutions for spectrally negative Lévy log-prices (scale functions), and some solve regime-switching selling problems with target and stop thresholds. Expectation-constrained and probability-constrained stopping now has a rigorous dynamic programming principle, obtained by adding the "remaining budget" as a state. Nobody has published a stopping or impulse problem where the constraint is a calendar-month P&L floor shared by overlapping positions. That is a genuine gap.

### Cited Findings
- **Drawdown-anxiety stopping (Rodosthenous and Zhang, "When to sell an asset amid anxiety about drawdowns", arXiv:2006.00282)** [V] — [arXiv](https://arxiv.org/pdf/2006.00282)
  - Model: the log price X is a *spectrally negative Lévy process*, so downward jumps are allowed. The state is (X, running max X̄). An "Omega clock" adds a penalty rate q for time spent in drawdown above a tolerance c.
  - Objective: V(x,s;c) = sup_τ E[e^{-R_τ} U(e^{X_τ})], with R_t = rt + q·∫1{X̄−X>c}dt and CRRA or log utility U.
  - Assumptions: r > ψ(1), so the discounted price is a supermartingale. The Lévy tail has a monotone density (stable, CGMY and hyper-exponential processes qualify).
  - Solution: explicit in terms of scale functions W^{(r)}, found by guess-and-verify plus a variational-inequality verification. The optimal rule depends on the anxiety regime:
    - mild anxiety: a pure take-profit rule;
    - severe anxiety with high tolerance: take-profit plus a stop-loss;
    - severe anxiety with low tolerance: a no-trade region, a take-profit level and a trailing stop a(s) given by a nonlinear ODE.
  - Key qualitative result: the stop-loss and trailing-stop parts come from the drawdown penalty, not from risk aversion alone.
- **Optimal trading with a trailing stop (Leung and Zhang, arXiv:1701.03960)** treats the trailing stop as a path-dependent exit inside an optimal stopping framework — [arXiv](https://arxiv.org/pdf/1701.03960) [V, listing only].
- **Bayesian stop-loss from drawdown distributions (arXiv:1609.00869)** chooses stop thresholds from a Bayesian analysis of drawdown distributions — [arXiv](https://arxiv.org/pdf/1609.00869) [V, listing only].
- **Regime-switching selling rule with target and stop (Q. Zhang, "Stock trading: an optimal selling rule", SIAM J. Control Optim. 40(1), 2001)** [V, listing]
  - Model: the price is a GBM whose drift and volatility switch with a 2-state Markov chain.
  - Result: the optimal sale is a two-threshold rule (a target and a stop-loss) found from a two-point boundary value problem.
  - Sources: [IAOR](https://iaorifors.com/paper/38299); [MaRDI](https://portal.mardi4nfdi.de/wiki/Publication:2719153).
  - Follow-ups: "Selling at the ultimate maximum in a regime switching model" ([arXiv:1508.06770](https://arxiv.org/pdf/1508.06770)) and a multi-state regime-switching free-boundary problem ([arXiv:2008.07082](https://arxiv.org/pdf/2008.07082)).
- **Selling under drift uncertainty (Ekström and Vaicenavicius, arXiv:1509.00686)** [V]
  - Model: the drift is unknown and has an arbitrary prior, updated by filtering.
  - Result: the optimal liquidation time is the first time the *posterior mean drift* falls below a monotone boundary. The boundary is the unique solution of a nonlinear integral equation.
  - Source: [arXiv](https://arxiv.org/abs/1509.00686).
  - Extension to regime-switching volatility: [arXiv:1701.08579](https://arxiv.org/pdf/1701.08579), published in Appl. Math. Optim. ([Springer](https://link.springer.com/article/10.1007/s00245-018-9518-5)).
- **Optimal stopping with expectation constraints (Bayraktar and Yao, arXiv:2011.04886)** [V]
  - Problem: maximize E[∫f + π(X_τ)] subject to E[∫g_i] ≤ y_i (inequality constraints) and E[∫h_i] = z_i (equality constraints). Coefficients may be path-dependent and non-Markovian.
  - Method: a weak formulation in which the joint law of (W, X, τ) on an enlarged canonical space is the control.
  - Results: the strong and weak values are equal (Thm 3.1). The value is upper semi-analytic (Thm 4.1). A DPP holds in which the *conditional expected constraint costs become extra state variables*. The authors say earlier works only postulated this DPP.
  - Sources: [arXiv](https://arxiv.org/abs/2011.04886v3); RePEc lists a related paper in Stoch. Proc. Appl. vol. 176 (2024) ([IDEAS](https://ideas.repec.org/a/eee/spapps/v176y2024ics0304414924001364.html)).
  - Why it matters here: a constraint such as "P(month loss < −10%) ≤ β", or an expected-shortfall bound, becomes an *expectation* constraint on an indicator or a hinge function, so this theory covers it.
- **Drawdown-constrained growth (Grossman and Zhou, Math. Finance 3(3):241-276, 1993)** [V, listing]
  - Constraint: W_t ≥ α·max_{s≤t} W_s.
  - Known result [K]: the optimal policy applies the Merton fraction to the cushion W_t − α·M_t.
  - Source: [IDEAS](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html).
  - Caveat: a note titled "The Grossman and Zhou investment strategy is not always optimal" (Stat. Prob. Letters 74(3), 2005) shows the result has limits ([Lund](https://lup.lub.lu.se/record/223851)).
  - Generalization to nonlinear drawdown constraints in semimartingale markets: Cherny and Obłój ([arXiv:1110.6289](https://ar5iv.arxiv.org/html/1110.6289)). Survey: "Drawdown: from practice to theory and back again" ([arXiv:1404.7493](https://arxiv.org/pdf/1404.7493)).
- **Goal-reaching control (Browne, "Reaching goals by a deadline: digital options and continuous-time active portfolio management", Adv. Appl. Probab. 31(2), 1999)** [V, listing]
  - Objective: maximize P(wealth reaches the goal by T).
  - Solution: the optimal terminal wealth replicates a digital option [K].
  - Source: [Cambridge](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A).
  - Companion [K]: Browne (1997, Math. Oper. Res.) "Survival and growth with a liability" maximizes the probability of reaching an upper level before a lower one.
  - Closely related [K]: Föllmer and Leukert (1999, Finance Stoch.) "Quantile hedging".
- **Mean-reversion entry and exit with a stop-loss exit (Leung and Li, arXiv:1411.5062)**
  - Problem: optimal double stopping (enter, then exit) for an OU spread, with transaction costs and a fixed stop-loss.
  - Finding: a *tighter* stop-loss shrinks the optimal entry region. In other words, the entry decision depends on the exit constraint.
  - Source: [arXiv](https://arxiv.org/pdf/1411.5062) [V, listing; result from K].
- **Time inconsistency [K].** Probability and mean-variance constraints in stopping are time-inconsistent. Pedersen and Peskir ("Optimal mean-variance selling strategies", Math. Financ. Econ. 2016) use dynamic or pre-committed formulations. Christensen and Lindensjö study equilibrium stopping times. A monthly-floor constraint will raise the same issue.

### Inferences
- **Most transferable published template:** the Rodosthenous-Zhang (X, X̄)-state solution with downward jumps. A "staircase" slide is a run of negative drift and moderate jumps, which is what a spectrally negative Lévy process with a drawdown clock models. Its trailing-stop result (low tolerance) matches the need to exit early in a slide. The researcher has not checked whether CNQ's 5-minute returns satisfy the monotone-tail-density assumption.
- **Main novelty gap (my suggestion): "month-budget-augmented stopping".** Add a state B_t = remaining monthly loss budget, shared by all open stakes. For example B starts at 10% and is reduced by realized and marked losses. Each stake's exit problem is then V(x, s, B, t_month), with a kill boundary where B reaches 0.
  - Bayraktar-Yao give the DPP machinery: conditional constraint costs become states.
  - Model Z adds a calendar-reset horizon at month end and a coupling between two stakes, which no paper covers.
  - A natural first version: a 2-state regime-switching model (Zhang 2001) plus a budget state, solved by finite differences on a 3-D grid (log price, regime posterior, budget).
- **Gap: a goal-reaching formulation of the S and GM goals.** "Month sum ≥ +5% with no month below −10%" is a Browne-type probability objective with a lower absorbing barrier. Browne's digital-option solution assumes continuous rebalancing. Model Z has discrete fixed-size stakes and a fixed target, so the control set is "which barriers, and whether to add a stake", not portfolio weights. The researcher found no published paper on probability-of-goal maximization over *barrier choices* (impulse control) under regime switching.

### Gaps
- No published closed form was found for drawdown-constrained stopping under *regime switching combined with jumps*. Regime-switching selling exists without the drawdown state, and Lévy drawdown stopping exists without regimes.
- Not verified whether Rodosthenous-Zhang has been published in a journal; only arXiv v1 (May 2020) was seen.
- Grossman-Zhou and Browne results are cited from listings and background knowledge; their theorems were not re-read.

---

## Q2. Quickest change detection and sequential testing: CUSUM, Shiryaev-Roberts, multi-stream Bayesian, e-processes, confidence sequences

### Takeaway
Classical quickest-detection theory gives sharp lower bounds on detection delay. Applied to CNQ (calculation below), those bounds say a 4-day staircase *cannot* be reliably separated from an ordinary dip within 1-2 sessions at an acceptable false-alarm rate. That agrees with the failed dip audit. The more promising use of the e-process / game-theoretic toolkit is *anytime-valid risk accounting*: Ville's inequality on a test supermartingale gives exact time-uniform bounds on the chance of breaching a monthly floor. E-detectors and multi-stream e-BH add nonparametric, dependence-robust alarm control across the 25 peer series.

### Cited Findings
- **Game-theoretic statistics and SAVI (Ramdas, Grünwald, Vovk and Shafer, Statistical Science 38(4), 2023)** [V]
  - Review of e-values, e-processes, test (super)martingales, testing by betting and anytime-valid confidence sequences.
  - The guarantee rests on **Ville's inequality**: for a nonnegative supermartingale M with M_0 = 1, P(∃t: M_t ≥ 1/α) ≤ α. It holds at arbitrary stopping times, so continuous monitoring and optional stopping are allowed.
  - Sources: [Project Euclid](https://projecteuclid.org/journals/statistical-science/volume-38/issue-4/Game-Theoretic-Statistics-and-Safe-Anytime-Valid-Inference/10.1214/23-STS894.full); [arXiv:2210.01948](https://arxiv.org/abs/2210.01948v2).
- **E-detectors (Shin, Ramdas and Rinaldo, arXiv:2203.03532, v3 Sept 2023)** [V]
  - Construction: sums of e-processes started at consecutive times, giving CUSUM-style and Shiryaev-Roberts-style e-detectors and mixtures of them.
  - Guarantees: "clean, nonasymptotic bounds on the average run length"; near-optimal delay in sub-Gaussian and sub-exponential cases.
  - Assumptions: composite, nonparametric pre- and post-change classes; i.i.d. data not required.
  - Source: [arXiv](https://arxiv.org/abs/2203.03532v3).
  - Related: Shekhar and Ramdas, "Reducing sequential change detection to sequential estimation" ([arXiv:2309.09111](https://arxiv.org/pdf/2309.09111)).
- **Multi-stream e-detectors (Dandapanthula and Ramdas, "Multiple testing in multi-stream sequential change detection", arXiv:2501.04130)** [V]
  - Negative result: any procedure with finite global-null ARL has worst-case FDR and FWER equal to 1 at data-dependent stopping times.
  - New error metric: *error over patience* (EOP).
  - Methods: e-d-BH (e-Benjamini-Hochberg on per-stream e-detectors) controls FDR-EOP at α and has global-null ARL ≥ 1/α; e-d-Bonferroni controls PFER-EOP.
  - Dependence: streams may be dependent; each e-detector only needs a stopped-expectation bound under the global filtration.
  - Optimality: first-order minimax delay ≈ 2·log(1/α)/μ² for independent Gaussian streams with known shift.
  - Source: [arXiv](https://arxiv.org/pdf/2501.04130). The fetched PDF was dated 19 Oct 2026, presumably a revision; the arXiv id indicates first submission in January 2025.
- **Multisource Bayesian quickest detection (Dayanik, Poor and Sezer, Ann. Appl. Probab. 2008)** [V, listing]
  - Setting: Bayesian detection of the change time when several independent sources (Wiener and Poisson) change at the same disorder time.
  - Solution: an optimal stopping problem for the posterior-odds process, solved by successive approximations.
  - Sources: [arXiv:0708.0224](https://arxiv.org/pdf/0708.0224); [Project Euclid](https://projecteuclid.org/euclid.aoap/1206018197).
  - Companion on multisource sequential binary hypothesis testing: [Bilkent](https://repository.bilkent.edu.tr/items/6d879f5a-c1fe-46ca-9bad-58ea6a4d2bdb).
- **Classical results [K]** (Tartakovsky, Nikiforov and Basseville, *Sequential Analysis: Hypothesis Testing and Changepoint Detection*, CRC 2014; Peskir and Shiryaev, *Optimal Stopping and Free-Boundary Problems*, Birkhäuser 2006)
  - CUSUM (Page 1954): W_n = max(0, W_{n−1} + log f₁/f₀(X_n)), alarm when W_n ≥ h. It is exactly optimal for Lorden's worst-case delay at a given ARL (Moustakides 1986).
  - Lorden/Lai lower bound: detection delay ≳ log(ARL)/I, where I is the KL divergence per observation (per unit time in continuous time).
  - Shiryaev-Roberts: R_n = (1 + R_{n−1})·Λ_n. Shiryaev's Bayesian rule (geometric or exponential prior) stops when the posterior P(change ≤ n | data) exceeds a threshold.
  - Brownian drift change δ with volatility σ: I = δ²/(2σ²) per unit time.
- **Confidence sequences (Howard, Ramdas, McAuliffe and Sekhon, Ann. Statist. 49(2), 2021)**
  - Time-uniform, nonparametric, nonasymptotic confidence sequences from nonnegative supermartingales, such as sub-Gaussian or sub-exponential mixtures and stitching.
  - Sources: [Project Euclid](https://projecteuclid.org/journals/annals-of-statistics/volume-49/issue-2/Time-uniform-nonparametric-nonasymptotic-confidence-sequences/10.1214/20-AOS1991.short) [V, listing]; [arXiv:1810.08240](https://arxiv.org/abs/1810.08240v3).
  - [K] Waudby-Smith and Ramdas, "Estimating means of bounded random variables by betting" (JRSS-B 2024) give betting confidence sequences for bounded returns. [K] Shafer, "Testing by betting" (JRSS-A 2021).

### Inferences
- **Detectability calculation (my own, from the Lorden bound).**
  - Assumptions: CNQ daily σ ≈ 2.5% (an assumption, not measured here) and a slide drift of δ ≈ −2%/day, roughly a 4-day staircase totaling −8%.
  - Then I = δ²/(2σ²) ≈ 0.32 nats/day. With ARL = 20 trading days (a false alarm about once a month while monitoring), the best possible worst-case delay is ≈ ln(20)/0.32 ≈ 9 days. With ARL = 5 days it is ≈ 5 days.
  - Sampling at 5 minutes does *not* help: for a drift change in Brownian motion, information grows with calendar time, not with the number of samples.
  - So on drift alone, the 4-day slide is information-theoretically undetectable by session 2. This is a theoretical explanation of the failed dip audit.
  - Detection can improve only if (a) the post-change distribution differs in something other than drift (volatility, peer cross-correlation, jump intensity, intraday path shape), which raises I, or (b) several *conditionally independent* streams carry the same change. The 25 peers are strongly correlated with CNQ, so the effective number of independent streams is much smaller than 25.
- **Gap 1 (novel): "volatility- or correlation-change e-detector".** Detect changes in realized intraday volatility and in the dispersion or correlation structure across peers, not in drift. Vol and correlation changes carry much more information per day (the KL information for a variance change grows with the number of intraday observations). Whether slides are preceded by such changes is an empirical question for 2020-2023; it is *not* established.
- **Gap 2 (novel): an e-process monthly risk ledger.** Define, per month, the test supermartingale L_t = Π(1 + f·r_i)^{−λ} over all closed and marked trades (see Q6). Ville's inequality bounds P(month wealth ever below 0.9) at every stopping time, even when trading continuously and stakes are added adaptively. An "e-ledger" that blocks new stakes once L_t is close to 1/β is a game-theoretic kill switch. Unlike CPPI, its error guarantee is time-uniform and does not depend on a model, only on the per-trade supermartingale condition, which must be estimated.
- **Gap 3:** multi-stream e-d-BH across the 25 series to flag a *sector-wide* change (many streams alarming together) as distinct from CNQ-idiosyncratic noise, with dependence-robust error control.
- **Closest prior work outside finance:**
  - public-health syndromic surveillance with CUSUM and Shiryaev-Roberts [K: Frisén's surveillance work];
  - industrial statistical process control;
  - clinical trial safety monitoring with alpha-spending [K: Lan and DeMets 1983, Biometrika].
  - A Lan-DeMets-style "loss-spending function" across the month is a direct analog for the GM floor.

### Gaps
- The exact ARL bound in Shin-Ramdas-Rinaldo was not visible in the abstract.
- No published application of e-detectors to equity regime breaks or trading stops was found. That gap is promising but unvalidated.
- The researcher did not measure CNQ σ; the 9-day figure is illustrative.

---

## Q3. Optimal decisions under model ambiguity: robust stopping, multiple priors, g-expectations

### Takeaway
Riedel's multiple-priors optimal stopping and the g-expectation / BSDE stopping theory give exactly solvable "worst-case drift" exit rules. A 2024-25 preprint proves viscosity and smooth-fit results for robust stopping with regime switching. Under κ-ignorance, robust stopping for a monotone payoff reduces to classical stopping under the worst-drift measure, so the method mostly acts as a principled drift haircut. That haircut is useful for sizing the stop and target, but it does not by itself detect slides.

### Cited Findings
- **Riedel, "Optimal stopping with multiple priors", Econometrica 77(3):857-908, 2009** [V, listing]
  - Value: ess sup_τ ess inf_{P∈𝒫} E^P[X_τ].
  - Under *time-consistent (rectangular)* priors, a minimax theorem and a backward-induction/Snell-envelope characterization hold. For monotone problems the worst-case prior can be identified explicitly [K].
  - Sources: [EconPapers](https://econpapers.repec.org/RePEc:ecm:emetrp:v:77:y:2009:i:3:p:857-908); [Econometric Society](https://econometricsociety.org/publications/econometrica/2009/05/01/optimal-stopping-multiple-priors).
- **Continuous-time versions [K]**
  - Cheng and Riedel (2013), "Optimal stopping under ambiguity in continuous time", Math. Financ. Econ.
  - κ-ignorance comes from Chen and Epstein (2002, Econometrica).
  - g-expectations (Peng 1997): E^g[ξ|F_t] = Y_t, where −dY_t = g(t, Z_t)dt − Z_t dW_t and Y_T = ξ. With g = −κ|z| this is the worst case over drifts in [−κ, κ].
  - Optimal stopping under g-expectation is a reflected BSDE (El Karoui et al. 1997).
- **Robust optimal stopping with regime switching (Lv, Wu, Xiong and Zhang, arXiv:2411.06522, v3 Sept 2025)** [V]
  - Max-min formulation with a Markov-chain regime.
  - Results: the value is the unique viscosity solution of the HJB variational inequality; smooth fit; a verification theorem; asymptotically optimal solutions for large two-time-scale chains via singular perturbation.
  - Applied to choosing when to sell a stock. No closed form claimed.
  - Source: [arXiv](https://arxiv.org/abs/2411.06522).
- **Model-independent stopping values.** Bayraktar-Yao show the expectation-constrained value is independent of the probability setup and "carries over to robust (multi-model) settings" — [arXiv:2011.04886](https://arxiv.org/abs/2011.04886v3) [V].

### Inferences
- **Practical role:** use κ-ignorance to set the stop and target so that the *worst-case-drift* win probability (Q4 formula) still meets WR and G, and so that the worst-case month loss stays under 10%. This is a cheap, interpretable robustness layer. The ambiguity set can be calibrated to the 34 development months, for example κ set to the 5th-percentile drift of the fitted per-signal drift.
- **Gap (novel): regime-dependent ambiguity.** The ambiguity set widens in a "slide-possible" regime, for example when peer dispersion is high, and stays narrow otherwise. This is "regime-switching κ-ignorance" combined with a budget state. Lv et al. give the viscosity framework, but the researcher found no paper with regime-dependent ambiguity *and* a path (budget) constraint.
- **Non-finance analog:** robust sequential decisions in reliability engineering, such as maintenance under an uncertain degradation rate. No specific citation was verified this session.

### Gaps
- Riedel's theorems were cited from the listing; the paper was not re-read.
- No empirical study was found comparing robust-stopping exits against standard stops on equities.

---

## Q4. First-passage theory: P(hit +3% before −s) for diffusions, OU, regime-switching and Lévy processes; Bertram thresholds; martingale bounds

### Takeaway
Two-sided exit probabilities are explicit in several cases:
- Brownian motion with drift: closed form;
- spectrally negative Lévy processes: W(x)/W(a), via scale functions;
- double-exponential (Kou) jump diffusions: tractable Laplace transforms, because the overshoot is memoryless;
- OU: semi-closed form, via Volterra integral equations (Lipton and López de Prado) or Bertram's expected-time formulas.

These formulas let the target/stop/stake design be optimized analytically against the WR, G and GM goals. A simple calibration (below) shows the model Z stop cannot be tightened enough to satisfy GM with two same-signal stakes without violating G. So the structural lever is the *second-stake rule*, not the stop alone.

### Cited Findings
- **Bertram (2010), "Analytic solutions for optimal statistical arbitrage trading", Physica A 389(11):2234-2243** [V, listing]
  - Method: OU spread; derives the expected trade length and its variance from first-passage times; chooses entry and exit levels to maximize expected return per unit time, or a Sharpe-like ratio, net of costs.
  - Sources: [EconPapers](https://econpapers.repec.org/RePEc:eee:phsmap:v:389:y:2010:i:11:p:2234-2243); implementation notes in [ArbitrageLab docs](https://hudson-and-thames-arbitragelab.readthedocs-hosted.com/en/latest/time_series_approach/ou_optimal_threshold_bertram.html).
- **Lipton and López de Prado (arXiv:2003.10502, 2020)** [V]
  - Problem: Sharpe-optimal profit-take and stop-loss for an OU trade with a *finite* horizon T.
  - Method: heat potentials, reducing the problem to Volterra equations of the second kind, solved by the trapezoidal rule. It is semi-analytic, despite the "closed-form" title.
  - Findings: with strong mispricing, hold to expiry with no stop. With weak or no mispricing, stops are not Sharpe-optimal, but early profit-taking can be. The authors still recommend stops because of model risk.
  - Source: [arXiv](https://arxiv.org/pdf/2003.10502.pdf).
- **Kou and Wang, "First passage times of a jump diffusion process", Adv. Appl. Probab. 35, 2003** [V, listing]
  - Result: closed-form Laplace transforms of first-passage times for double-exponential jump diffusions. They exploit the memoryless overshoot; numerical inversion gives probabilities.
  - Sources: [Cambridge](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D); [PDF](https://www.dam.brown.edu/people/huiwang/research/kou_wang_jump.pdf).
  - Efficient computation: [arXiv:1604.06028](https://www.arxiv.org/abs/1604.06028).
- **Spectrally negative Lévy processes [K]** (Kyprianou, *Fluctuations of Lévy Processes*, Springer).
  - P_x(τ_a⁺ < τ_0⁻) = W(x)/W(a), where W is the 0-scale function. Discounted versions use W^{(q)}.
  - Rodosthenous-Zhang use exactly this machinery — [arXiv:2006.00282](https://arxiv.org/pdf/2006.00282) [V].
- **Regime-switching first passage [K].** Matrix Wiener-Hopf factorization and regime-switching scale matrices, for example Jiang and Pistorius (2008, Finance Stoch.) on first passage in regime-switching models with jumps. Zhang (2001) solves a 2-regime selling problem with target and stop thresholds — [IAOR](https://iaorifors.com/paper/38299) [V, listing].
- **Brownian motion with drift [K, standard].** For X = μt + σW, barriers +a and −b, and γ = 2μ/σ²:
  - P(hit +a first) = (e^{γb} − 1)/(e^{γb} − e^{−γa}).
  - The driftless limit is b/(a+b). By optional stopping, a driftless price martingale has zero expected P&L whatever the barriers, so a high win rate alone says nothing about edge.
- **Martingale bounds for staircases [K].**
  - Doob/Ville maximal inequality for nonnegative supermartingales.
  - Azuma-Hoeffding and Freedman inequalities for bounded-increment martingales bound P(cumulative decline over k sessions ≥ x).
  - Lundberg-type bounds P(ruin) ≤ e^{−R·u} (R = adjustment coefficient) are the actuarial counterpart.

### Inferences
- **Calibration (my own computation; assumes log-price BM with drift, ignores the 60-session limit, gaps through the stop and costs).**
  - Barriers: a = ln(1.03), b = −ln(1 − stop).
  - Driftless win probabilities: 78% at a 10% stop, 81% at 12%, 85% at 15%. Model Z's ~90% therefore implies a real but modest drift.
  - Fitting γ to 90% at a 12% stop gives γ ≈ 8.7. Implied win probability and EV per trade at other stops:

    | Stop | P(win) | EV/trade |
    |---|---|---|
    | 3% | 57% | +0.43% |
    | 5% | 71% | +0.70% |
    | 8% | 83% | +1.07% |
    | 10% | 87% | +1.29% |
    | 12% | 90% | +1.50% |

  - G (≥1% per trade) needs a stop of about ≥8% in this model.
  - GM (no month worse than −10%) with *two stakes on the same signal* that both stop needs a stop ≤5%, which gives about 0.7% per trade (fails G).
  - **So the two goals are incompatible under the current two-stake structure**, unless the second stake is conditional (Q7), the stakes are not perfectly correlated, or one month can hold several independent signals to offset a loss.
- **Gap (novel): goal-constrained barrier design.** Choose (target, stop, time limit, second-stake trigger) to maximize P(GM-year success) subject to WR and G. Use regime-switching Kou/Lévy first-passage formulas instead of backtest search. This gives a smooth objective with few parameters and less overfitting than grid-searching 34 months.
- **Staircase model:** a staircase (−2% steps over 4 days) is better modeled as a *regime with negative drift and raised volatility* than as isolated jumps. That explains why the Hawkes and Lee-Mykland jump tests failed. Regime-switching first passage, with an unobserved regime, is the right object.

### Gaps
- No closed form was located for two-sided exit of a *regime-switching double-exponential jump diffusion with an unobserved regime*; this probably needs numerical PDE or matrix methods.
- CNQ-specific parameters were not estimated in this research.

---

## Q5. Filtering: Wonham, Zakai, particle filters for hidden regimes with jumps; SMC for staircase versus jump

### Takeaway
The Wonham filter (finite-state hidden Markov drift) and its Zakai/SMC generalizations are the standard inputs to filter-based trading rules. Dai-Zhang-Zhu prove that the optimal buy/sell rule under a 2-state hidden regime is a *threshold rule in the posterior probability*. Ekström-Vaicenavicius prove the analogous result for the posterior mean drift. Because the 2-state HMM was already tried, the new contribution would be the *control layer on top of the filter* (posterior-threshold exits with a budget state) and richer observation models (multi-asset, volatility and jump channels). Re-fitting HMMs would not be new.

### Cited Findings
- **Dai, Zhang and Zhu, "Trend following trading under a regime switching model", SIAM J. Financial Math. 2010** [V, listing]
  - Model: the drift switches between bull and bear (2-state Markov chain), observed only through prices. The Wonham filter gives p_t = P(bull | F_t).
  - Result: under certain conditions, the optimal strategy buys when p_t crosses an upper threshold and sells when it crosses a lower one. The thresholds come from a variational inequality system.
  - Sources: [ScholarWorks](https://scholarworks.wmich.edu/math_pubs/38); [SIAM PDF](https://epubs.siam.org/doi/pdf/10.1137/090770552).
  - Follow-up: "Optimal trend following trading rules" (Math. Oper. Res.) ([INFORMS](https://pubsonline.informs.org/doi/fpi/10.1287/moor.2015.0743)).
- **Ekström and Vaicenavicius:** the stopping boundary is in the posterior mean of an unknown drift with an arbitrary prior — [arXiv:1509.00686](https://arxiv.org/abs/1509.00686) [V]. With regime-switching volatility: [arXiv:1701.08579](https://arxiv.org/pdf/1701.08579).
- **Classical filter equations [K]**
  - Wonham (1964, SIAM J. Control), 2 states, drift μ_i, volatility σ, switching rates λ₁₂ and λ₂₁: dp_t = [λ₂₁(1−p_t) − λ₁₂p_t]dt + p_t(1−p_t)((μ₁−μ₂)/σ)dŴ_t, where Ŵ is the innovation Brownian motion.
  - Zakai (1969): an unnormalized conditional density solving dρ = L*ρ dt + ρ·h dY, for general hidden diffusions or jump states.
  - For jump-diffusion observations the filter adds a counting-process innovation term.
  - SMC: Rao-Blackwellized particle filters for jump-Markov linear systems, and Fearnhead and Liu (2007, JRSS-B) online changepoint SMC. Fearnhead-Liu is close to BOCPD, which already failed.
- **Multisource filtering and detection:** Dayanik-Poor-Sezer handle joint Wiener and Poisson observation channels that change together — [arXiv:0708.0224](https://arxiv.org/pdf/0708.0224) [V, listing].

### Inferences
- **Why the earlier 2-state HMM likely failed (consistent with Q2):** the drift-only observation channel is too weak over 1-2 sessions. A Wonham filter cannot beat the Lorden bound.
- **Gap 1 (novel): a multi-channel Wonham/Zakai filter.** Observations would include CNQ intraday returns, realized volatility, peer cross-sectional dispersion and the USO-XLE basis, all driven by the same hidden "sector slide" state. Each channel adds KL information. Combined with a Dai-Zhang-Zhu posterior-threshold exit and a budget state, this gives a *provably threshold-type* exit rule.
- **Gap 2:** use particle filters to tell apart "staircase" (a drift regime) and "jump" (a compound Poisson) explanations of a dip by their marginal likelihoods. That is a Bayes-factor e-value: a likelihood ratio is an e-value under the null. Exits would trigger only on the staircase posterior.
- **Stability:**
  - Wonham SDE discretization at 5-minute steps needs projection onto [0,1] or a log-odds parameterization.
  - Switching rates estimated from 34 months will be very uncertain, because there are few slide events. A Bayesian prior on the rates, or robust κ-sets (Q3), is advisable.

### Gaps
- No published work found that applies multi-channel regime filtering to *energy-sector slides* specifically.
- The conditions in Dai-Zhang-Zhu for the threshold structure were not re-read.

---

## Q6. Stochastic control of overlapping positions with a monthly floor: risk-constrained Kelly, drawdown-constrained growth, chance constraints

### Takeaway
Risk-Constrained Kelly (RCK) by Busseti, Ryu and Boyd turns P(min wealth < α) < β into the convex constraint E[(rᵀb)^{−λ}] ≤ 1, with λ = log β / log α. The proof is in effect Ville's inequality applied to W^{−λ}, a supermartingale. That links Kelly sizing directly to the e-process toolkit (Q2) and gives a computable sizing rule for a −10% monthly floor. An illustrative calibration says model Z's two same-signal stakes are several times larger than what a 1-in-6 monthly breach rate allows at a 12% stop.

### Cited Findings
- **Busseti, Ryu and Boyd, "Risk-Constrained Kelly Gambling" (arXiv:1603.06183, 2016)** [V]
  - Problem: maximize E log(rᵀb) subject to 1ᵀb = 1, b ≥ 0, and E[(rᵀb)^{−λ}] ≤ 1 with λ = log β / log α.
  - Guarantee: any feasible b satisfies Prob(W_min < α) < β, and more generally Prob(W_min < α') < α'^λ for every α'.
  - The problem is convex:
    - finite outcomes: a log-sum-exp form, solvable with CVXPY/ECOS;
    - general returns: primal-dual stochastic gradient, which needs bounds ε and M;
    - two outcomes: fractional Kelly.
  - Limitations:
    - the bound is conservative (Monte Carlo drawdown risk about 30% below the bound);
    - it is a restriction of the true chance-constrained problem;
    - it assumes i.i.d. returns and a risk-free asset.
  - Sources: [arXiv](https://arxiv.org/pdf/1603.06183); [Stanford](https://web.stanford.edu/~boyd/papers/kelly.html).
  - Recent extension (2026): "Risk-constrained Kelly for mutually exclusive outcomes: CRRA support invariance and logarithmic one-dimensional calibration" ([arXiv:2604.11577](https://arxiv.org/pdf/2604.11577)) [V, listing only].
- **Drawdown-constrained growth:**
  - Grossman-Zhou (1993) ([IDEAS](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html)) and Cherny-Obłój nonlinear constraints ([arXiv:1110.6289](https://ar5iv.arxiv.org/html/1110.6289)).
  - [K] Cvitanić and Karatzas (1995), "On portfolio optimization under drawdown constraints" (IMA volumes).
  - [K] Elie and Touzi (2008, Finance Stoch.), drawdown-constrained consumption and investment.
  - [K] Chekhlov, Uryasev and Zabarankin (2005), Conditional Drawdown-at-Risk (CDaR) as an LP-tractable drawdown measure.
- **Chance constraints in continuous time:** quantile hedging (Föllmer-Leukert [K]), goal-reaching (Browne, [Cambridge](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)), and expectation-constrained DPP (Bayraktar-Yao, [arXiv:2011.04886](https://arxiv.org/abs/2011.04886v3)).

### Inferences
- **RCK as a monthly floor (my computation; crude i.i.d. two-outcome model).**
  - Floor: α = 0.9 (month wealth must not fall below −10%).
  - Breach rate: β = 1/6 (about two bad months per 12), giving λ = 17.0; β = 1/12 gives λ = 23.6.
  - Per-trade outcomes: +3% with probability 0.90, −12% with probability 0.10.
  - The largest stake multiple f satisfying E[(1 + fR)^{−λ}] ≤ 1 is f ≈ 0.55 for β = 1/6, and f ≈ 0.40 for β = 1/12. Here f is measured in units of the reference capital that the −10% floor refers to.
  - Two stakes on the same signal behave roughly like f ≈ 2 on one bet. The structure is therefore about 3.6× (β = 1/6) to 5× (β = 1/12) too aggressive for the GM floor under this model.
  - Caveats: the GM metric sums per-trade percentages, not compounded wealth, and outcomes are not i.i.d.
- **Ville link:** the RCK constraint says (W_t)^{−λ} is a nonnegative supermartingale, and Ville's inequality then gives P(min W ≤ α) ≤ α^λ. This *time-uniform* guarantee survives optional stopping and adaptive stake addition within a month, as long as each new trade satisfies the conditional constraint E_t[(1 + f_t R)^{−λ}] ≤ 1. This "conditional RCK" defines an adaptive sizing and kill rule with a provable monthly breach bound under the model. As far as the researcher found, it has not been published as a monthly-reset trading rule. **This is a candidate novel contribution.**
- **Gap:** the conditional expectation E_t[(1 + f R)^{−λ}] depends on the *conditional* stop probability. Its estimate can come from a forecast model (GBM rank), the first-passage formulas (Q4) or a filter (Q5). The guarantee then holds only up to model error. A robust version uses the sup over a κ-ambiguity set (Q3); a conformal version was already tried and failed.
- **Overlapping positions:** RCK's multi-asset form handles correlated simultaneous bets through the joint outcome distribution. The two stakes can be modeled as one bet with a joint outcome table (both win, one wins, both stop), and the problem stays convex.

### Gaps
- RCK's journal venue was not confirmed (seen as arXiv and Stanford page).
- No published continuous-time "calendar-reset drawdown" (monthly floor that resets) result was found. Grossman-Zhou-type constraints use the running maximum over all time.

---

## Q7. Two-stake / scale-in decisions: when to add the second unit

### Takeaway
Direct mathematical literature on "when to add a second unit to a winning or losing position" is thin. The closest frameworks are:
- optimal double and multiple stopping (enter then exit, or swing-option-style multiple exercise);
- sequential-deadline mean-reversion trading;
- partial liquidation under prospect theory;
- entropy-regularized RL for entry/exit stopping.

None addresses scale-in under a shared loss budget. The Q4 and Q6 calculations suggest scale-in is the key structural lever for the GM goal.

### Cited Findings
- **Optimal multiple stopping [K].** Carmona and Touzi (2008, Math. Finance), "Optimal multiple stopping and valuation of swing options": n exercise rights with a refraction period, solved by a recursive sequence of Snell envelopes.
- **Sequential trading under OU:**
  - optimal multiple trading times under exponential OU with transaction costs ([arXiv:1504.04682](https://arxiv.org/pdf/1504.04682)) [V, listing];
  - mean-reversion trading with sequential deadlines ([arXiv:1707.03498](https://arxiv.org/pdf/1707.03498)) [V, listing];
  - Leung-Li entry and exit with a stop-loss ([arXiv:1411.5062](https://arxiv.org/pdf/1411.5062)).
- **Partial liquidation and speculative trading:**
  - Henderson and co-authors on partial liquidation under prospect theory ([Warwick PDF](https://warwick.ac.uk/fac/sci/statistics/staff/academic-research/henderson/publications/ptpartialliquidation-jm-191017.pdf)) [V, listing];
  - "Speculative trading, prospect theory and transaction costs" ([arXiv:1911.10106](https://arxiv.org/pdf/1911.10106)) [V, listing].
- **Zhao, Tse and Zheng, "Reinforcement learning for speculative trading under exploratory framework" (arXiv:2604.02035, 2026)** [V]
  - Formulation: a single round trip (entry τ, exit ν) with stopping times relaxed to Cox-process jump times capped at intensity M; entropy regularization η; a stage-indexed HJB system with Gibbs-form optimal intensities.
  - Error bound: 0 ≤ V_orig − V_ent ≤ C(M²|η ln η| + M^{−κ/2}).
  - Implementation: an offline policy-iteration RL that matches finite differences under OU.
  - It explicitly does *not* handle multiple entries or position scaling.
  - Source: [arXiv](https://arxiv.org/pdf/2604.02035).

### Inferences
- **Structural insight (my own).** Under model Z the second stake is unconditional (next morning's open), so a slide stops both stakes and the month loses −2s. Suppose the second stake is added *only if* a condition holds by session 2: for example, the first stake is not below entry by more than x%, or a filter posterior (Q5) stays above a threshold. Then the slide month loses at most −s − (small), and GM's −10% floor allows s up to about 9-10%. That stop keeps EV ≈ 1.2-1.3% per trade by the Q4 calibration (meets G). The cost is fewer second-stake trades and worse entry prices on confirmations.
- **Gap (novel), the "budget-coupled double stopping" model:**
  - Stake 1 is entered at τ₁ (the signal).
  - Stake 2 is an optional second stopping time τ₂ ∈ [τ₁, τ₁ + 1 session], or "never".
  - Exits ν₁ and ν₂ are barrier exits.
  - The objective is P(month goal) or E[P&L] subject to a monthly loss-budget state B.
  - This is a 2-exercise Carmona-Touzi problem with a path constraint, solvable by DP on (log price, regime posterior, B, stakes held).
  - It nests model Z (τ₂ = next open) as a feasible policy, so the improvement over Z can be measured cleanly. **The researcher found no published paper solving this.**
- **Closest non-finance analogs:**
  - clinical *two-stage adaptive designs*, which commit the second-stage sample only if interim results pass a futility bound [K: Simon's two-stage design, 1989];
  - *dose escalation* (add exposure only after a safe first cohort);
  - in reliability, staged deployment and burn-in.
  - The futility-bound logic (stop for futility, continue for promise) maps directly onto "add stake 2 only if stake 1's path is not futile".

### Gaps
- No peer-reviewed paper found on optimal scale-in timing for a single-asset position under a loss budget. This should be stated in the report as a confirmed literature gap, with the caveat that the search had limited depth (about 20 queries).

---

## Q8. Synthesis: which research gaps could become a novel CNQ model (ranked; all are the researcher's suggestions)

### Takeaway
The most defensible new models combine published pieces (Busseti-Ryu-Boyd RCK, Ville and e-process theory, Bayraktar-Yao expectation-constrained DPP, Dai-Zhang-Zhu filter-threshold exits, Carmona-Touzi multiple stopping) into a *monthly-budget-coupled* decision rule. They work on the structural failure (correlated double loss) rather than trying to predict slides, which the Lorden-bound argument suggests is not feasible from drift by session 2.

### Cited Findings
- Components and their published guarantees:
  - RCK convex drawdown bound — [arXiv:1603.06183](https://arxiv.org/pdf/1603.06183);
  - Ville / anytime-valid inference — [Stat. Sci. 2023](https://projecteuclid.org/journals/statistical-science/volume-38/issue-4/Game-Theoretic-Statistics-and-Safe-Anytime-Valid-Inference/10.1214/23-STS894.full);
  - e-detectors — [arXiv:2203.03532](https://arxiv.org/abs/2203.03532v3);
  - multi-stream e-d-BH — [arXiv:2501.04130](https://arxiv.org/pdf/2501.04130);
  - expectation-constrained stopping DPP — [arXiv:2011.04886](https://arxiv.org/abs/2011.04886v3);
  - posterior-threshold optimal trading — [SIAM 2010](https://epubs.siam.org/doi/pdf/10.1137/090770552);
  - drawdown-penalized Lévy stopping — [arXiv:2006.00282](https://arxiv.org/pdf/2006.00282);
  - robust regime-switching stopping — [arXiv:2411.06522](https://arxiv.org/abs/2411.06522);
  - finite-horizon OU barrier optimization — [arXiv:2003.10502](https://arxiv.org/pdf/2003.10502.pdf);
  - Kou first passage — [Cambridge](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D).

### Inferences
1. **Conditional-RCK e-ledger with scale-in (highest priority).** Each month, keep L_t = Π_i (1 + r_i)^{−λ}, with λ set from α = 0.9 and β ≈ 1/6.
   - Add stake 2, or open a new signal, only if the conditional constraint E_t[(1 + R)^{−λ}] · L_t ≤ 1 holds under a robust (κ-haircut) estimate of the stop probability.
   - Guarantee: Ville gives P(month breaches −10%) ≤ β up to model error.
   - Testable on 2020-2023 with only a few parameters (λ, κ, stop, target).
   - Data needs: the per-signal conditional stop probability, from first-passage formulas or the existing GBM forecast.
   - Numerically trivial.
2. **Budget-coupled double stopping (DP).** States: (log price, regime posterior p_t, budget B, stakes held). Actions: add stake 2 / exit / hold. The regime posterior comes from a multi-channel Wonham filter. Solve by finite differences or value iteration; a 4-D grid is feasible at daily or 5-minute resolution.
   - Nests model Z.
   - Guarantees: threshold structure in p (by analogy to Dai-Zhang-Zhu; to be proved).
   - Risk: few slide events (about 3-4 in development) make switching-rate estimates fragile. Robust κ-sets help.
3. **Goal-constrained barrier design via first passage.** Choose (target, stop, time limit, scale-in trigger) by maximizing a model-based P(GM-year) with regime-switching Kou first-passage probabilities. This replaces backtest grid search, reducing overfitting.
4. **Volatility/dispersion e-detector (exploratory).** Detect changes in intraday realized volatility and peer dispersion, not drift, where the per-day information is far higher, with e-d-BH across streams.
   - Value depends on an *untested* empirical premise: slides change vol or dispersion early. It must be checked with the dip-audit data before investing in it.

Out-of-finance analogs to cite in the report:
- clinical alpha-spending → monthly loss-spending;
- Simon's two-stage design → conditional second stake;
- syndromic surveillance (CUSUM/SR) → sector-slide alarms;
- reliability: degradation-threshold first passage and condition-based maintenance → staircase decline exits.

### Gaps
- No method above has been validated on equity data with a calendar-month floor; all gains are hypothetical.
- The brief's 4-day staircase and σ figures were taken as given or assumed; the detectability and RCK numbers should be recomputed with measured CNQ statistics from 2020-2023.
- Several classical references ([K]) need bibliographic checks before the final report quotes them: Page, Lorden, Moustakides, Pollak, Shiryaev, Wonham, Zakai, Peng, Chen-Epstein, Cheng-Riedel, Cvitanić-Karatzas, Elie-Touzi, Carmona-Touzi, Föllmer-Leukert, Lan-DeMets, Simon, Kyprianou, Jiang-Pistorius, Fearnhead-Liu, Waudby-Smith-Ramdas, Shafer.
