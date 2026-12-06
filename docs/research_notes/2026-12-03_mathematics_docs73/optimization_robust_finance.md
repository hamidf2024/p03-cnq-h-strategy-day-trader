# Optimization, Operations Research, Robust/DRO and Mathematical-Finance Methods for New CNQ Trading-Decision Models (with ML hybrids)

Search date: 2026-12-03. Searches were run on that date with WebSearch/WebFetch.

Source-status legend (so the report writer can judge how traceable each item is):
- **[V]** = verified this session (fetched an abstract/page or saw the exact bibliographic record in search results).
- **[K]** = standard reference from my prior knowledge, with a DOI/arXiv link I am confident of, but NOT re-fetched on 2026-12-03. Treat details (page numbers, exact theorem wording) as needing a quick check.
- **Own suggestion / own calculation** = my inference, not a published result. These items appear only in "Inferences" or are explicitly labelled.

Project facts used to judge relevance (from the assignment): one stake = $1,000; model Z = monthly entry on a gradient-boosting rank, two stakes (close + next open), +3% target, 10–15% stop, 60-session limit, ~90% win rate, rare sector slides stop both stakes (-20% to -30% month). Goals G (≥1% avg/trade), WR (≥50/65/75%), S (months/yr with avg/trade >1%), GM (months/yr with sum ≥+5%, and ≤2 losing months/yr, each ≥ -10%). Development data = about 34 signal months (2020–2023). Already failed: CPPI kill switch, common-stop risk budgeting, RCPO/Saute constrained RL, conformal risk control, CVaR joint-tail gate, contextual bandits, goal-probability Thompson sampling, DRO "adversary certificate", modeled-price options.

Two structural facts derived from the goals (own calculations, used throughout):
- With a +3% target, **one winning stake cannot make a +5% month**; GM needs at least two winning stakes in the month (2 × 3% = 6%). So GM is a *count/cardinality* goal over stakes, not a smooth return goal.
- With two stakes and a 10% stop, a month where both stops hit is -20% and **automatically breaks the "no losing month worse than -10%" rule** for the year. So the yearly feasibility rule is a joint-tail (both stakes stopped together) constraint. Any -10% floor needs either one stake per risk episode, a combined stop at about -5% per stake when two stakes are open, or a hedge that pays in sector slides.

---

## Q1. Distributionally robust optimization (Wasserstein DRO, DRO chance constraints, contextual/residual DRO, Bayesian DRO, tiny samples)

### Takeaway
Wasserstein DRO gives tractable convex (often LP/SOCP) reformulations and finite-sample guarantees, but those guarantees are distribution-free in a way that becomes very conservative at N≈34. For this project the useful DRO variants are: (i) DRO with a *structured* nominal distribution (Bayesian DRO, or residual-based contextual DRO that uses the 25 peer series to build many residual scenarios), and (ii) DRO chance constraints for "P(month < -10%) ≤ ε", which have exact MILP forms. A generic worst-case "adversary certificate" over raw monthly outcomes is expected to be infeasible, which matches the project's "No Solution Found".

### Cited Findings
**Core Wasserstein DRO**
- Mohajerin Esfahani & Kuhn (2018), "Data-driven distributionally robust optimization using the Wasserstein metric: performance guarantees and tractable reformulations", *Mathematical Programming* 171:115–166, arXiv:1505.05116. Ambiguity set = Wasserstein ball of radius ε around the empirical distribution of N samples. For piecewise-linear losses the worst-case expectation becomes a finite convex program (LP for polyhedral support). Finite-sample guarantee: if the radius is set from measure-concentration results (Fournier–Guillin), the true distribution is in the ball with probability ≥1-β, so the DRO optimal value is an upper confidence bound on out-of-sample cost. Also shows asymptotic consistency as ε_N→0. Weakness: the a-priori radius scales like N^{-1/d} (curse of dimensionality), so in practice the radius is picked by cross-validation or bootstrap, which loses the formal guarantee. [K] https://arxiv.org/abs/1505.05116
- Gao & Kleywegt (2023), "Distributionally robust stochastic optimization with Wasserstein distance", *Mathematics of Operations Research* 48(2), arXiv:1604.02199. Strong duality for general (non-convex, non-piecewise-linear) losses; the worst-case distribution is supported on at most N+1 points (a perturbation of the empirical points). That gives a constructive "stress scenario" interpretation. [K] https://arxiv.org/abs/1604.02199
- Gao (2023), "Finite-sample guarantees for Wasserstein distributionally robust optimization: breaking the curse of dimensionality", *Operations Research*, arXiv:2009.04382. Shows a radius of order N^{-1/2} (not N^{-1/d}) is enough for generalization bounds for smooth/Lipschitz losses, i.e., DRO acts as a variation (Lipschitz/gradient-norm) regularizer. [K] https://arxiv.org/abs/2009.04382
- Blanchet, Kang & Murthy (2019), "Robust Wasserstein profile inference and applications to machine learning", *J. Applied Probability*, arXiv:1610.05627. Chooses the radius as a quantile of a "robust Wasserstein profile" function, which gives radius ~N^{-1/2} with asymptotic coverage. [K] https://arxiv.org/abs/1610.05627
- Van Parys, Mohajerin Esfahani & Kuhn (2021), "From data to decisions: distributionally robust optimization is optimal", *Management Science* 67(6), arXiv:1704.04118. With a KL/relative-entropy ball, DRO is the least conservative data-driven decision whose out-of-sample disappointment decays at a given exponential rate. [K] https://arxiv.org/abs/1704.04118
- Survey: Kuhn, Shafiee & Wiesemann (2024), "Distributionally Robust Optimization", arXiv:2411.02549 (Acta Numerica). Covers ambiguity-set types, duality, guarantees, and computation. [K] https://arxiv.org/abs/2411.02549

**DRO chance constraints**
- Xie (2021), "On distributionally robust chance constrained programs with Wasserstein distance", *Mathematical Programming* 186, arXiv:1806.07418. A Wasserstein DR chance-constrained program is exactly a CVaR-constrained program; with bounded feasible region it becomes a MILP with big-M and **one binary per empirical sample**. For binary decisions a big-M-free submodular-knapsack form solvable by branch-and-cut exists. The CVaR inner approximation is exact when the risk level is ≤1/N. Radius chosen by cross-validation in experiments. [V] https://www.arxiv.org/pdf/1806.07418
- Chen, Kuhn & Wiesemann (2024), "Data-driven chance constrained programs over Wasserstein balls", *Operations Research* 72(1), arXiv:1809.00210. Exact MILP reformulation for individual and joint chance constraints with right-hand-side uncertainty; shows that the popular CVaR approximation can be very conservative. [K; arXiv id seen in search results] https://arxiv.org/abs/1809.00210
- Related exact/approximate forms: "Distributionally Robust Chance-Constrained Programs with Right-Hand Side Uncertainty under Wasserstein Ambiguity" (arXiv:2003.12685) and "On Approximations of Data-Driven Chance Constrained Programs over Wasserstein Balls" (arXiv:2206.00231). [V – titles seen in search results only] https://arxiv.org/abs/2003.12685 ; https://arxiv.org/abs/2206.00231

**DRO with side information / contextual DRO**
- Bertsimas & Kallus (2020), "From predictive to prescriptive analytics", *Management Science* 66(3):1025–1044, arXiv:1402.5481. "Predictive prescriptions": solve min_z Σ_i w_i(x) c(z; y_i), where weights w_i(x) come from kNN, kernel regression, CART or random forests on covariates x. They prove asymptotic optimality (consistency) under regularity conditions; there is no finite-sample guarantee in the base method. [K] https://arxiv.org/abs/1402.5481
- Kannan, Bayraksan & Luedtke, "Residuals-based distributionally robust optimization with covariate information" (arXiv:2012.01088; *Mathematical Programming*, 2024 per OSTI record). Fit any regression model ŷ = f(x), add the N empirical residuals to the current prediction f(x_new) to get N scenarios, then put a Wasserstein, sample-robust or φ-divergence ball around that residual distribution. Asymptotic and finite-sample properties are studied; cross-validation sizes the ball; experiments show gains in the limited-data regime even with a misspecified model. [V] https://arxiv.org/abs/2012.01088 ; https://www.osti.gov/biblio/2377330
- Esteban-Pérez & Morales (2022), "Distributionally robust stochastic programs with side information based on trimmings", *Mathematical Programming* 195. Builds a conditional ambiguity set by trimming the empirical distribution around the current covariate (a kNN-type DRO). [K] https://doi.org/10.1007/s10107-021-01724-0
- Sim, Tang, Zhou & Zhu (2025), "The Analytics of Robust Satisficing: Predict, Optimize, Satisfice, Then Fortify", *Operations Research* 73(5):2708–2728. Uses regression residuals to build an estimated empirical distribution, solves a robust-satisficing model, then an "estimation-fortified" model that limits the effect of estimation error. Includes a portfolio case (wine investment). Largest gains appear when data are limited. [V] https://econpapers.repec.org/RePEc:inm:oropre:v:73:y:2025:i:5:p:2708-2728

**Bayesian DRO and small samples**
- Shapiro, Zhou & Lin (2023), "Bayesian Distributionally Robust Optimization", *SIAM J. Optimization* 33(3), arXiv:2112.08625. Parametric family f(·|θ) with a prior gives a posterior; for each θ there is a KL (φ-divergence) ball around f(·|θ); the objective is min_x E_posterior[ sup_{Q in ball(θ)} E_Q G(x,ξ) ]. For KL the inner sup has the closed form inf_λ{λε + λ ln E[e^{G/λ}]}, which reduces to a two-stage SAA problem. For small ε it is about posterior mean + κ·posterior std of cost. Posterior consistency holds even under misspecification (it concentrates on the KL-closest parameter), and the optimal value and solutions converge a.s. [V] https://arxiv.org/pdf/2112.08625 ; dblp: https://dblp.uni-trier.de/rec/journals/siamjo/ShapiroZL23.html
- Follow-up: "Posterior and Likelihood Sensitivity in Bayesian Distributionally Robust Optimization" (arXiv:2605.31306, 2026). [V – title seen in search results only; content not checked] https://arxiv.org/pdf/2605.31306
- Smith & Winkler (2006), "The optimizer's curse: skepticism and postdecision surprise in decision analysis", *Management Science* 52(3). Optimizing over noisy estimates gives systematic over-optimism out of sample. This is the core reason DRO/satisficing helps at N≈34. [K] https://doi.org/10.1287/mnsc.1050.0451

### Inferences
- (Own) With 34 monthly observations and a non-smooth monthly P&L (+3% or -10/-15% per stake), the a-priori Wasserstein radius from concentration inequalities is so large that the worst case is "both stakes stopped every month". That explains the earlier "No Solution Found". The DRO that can work here **changes the sample unit** (stake-level or daily residual paths, ~1,600 trading days × 26 series) and then aggregates to months, or uses a structured (Bayesian/parametric) nominal model.
- (Own) Residual-based DRO (Kannan et al.) fits this project naturally: the GBM 20-day forecast is f(x); its residuals from the whole 2020–2023 daily panel (not only the 34 signal days) give hundreds of residual scenarios to put a Wasserstein ball around. That gives a principled way to turn the existing ML model into a robust stake/stop decision.
- (Own) A Wasserstein DR chance constraint "P(month sum < -10%) ≤ ε" over residual scenarios becomes, by Xie (2021) / Chen–Kuhn–Wiesemann (2024), a MILP with one binary per scenario. With a few hundred scenarios and a handful of decisions (stakes 0/1/2, ladder depth, stop level from a grid) it is solvable in seconds.

### Gaps
- **Research gap 1 (novel model):** "Sector-factor Wasserstein DRO": a Wasserstein ball whose transport cost charges movement along a low-dimensional oil-sector factor (built from XLE/XOP/USO/BNO/SU/CVE/IMO) more cheaply than idiosyncratic movement. The adversary is then concentrated on sector slides, the actual failure mode of model Z. I found no paper on factor-weighted transport costs for trading-stop decisions. Anisotropic/Mahalanobis transport costs do exist in DRO portfolio work, but I did not verify a specific citation.
- **Research gap 2:** Finite-sample guarantees for DRO when the decision is a *path-dependent stopping rule* (bracket exits) rather than a static portfolio weight. The published guarantees assume a loss that is a fixed function of a random vector. A bracket order's P&L is a fixed function of the path, so the theory applies in principle if the scenario is a whole path, but I found no paper that does it for barrier exits.
- **Research gap 3:** Bayesian DRO with a regime-switching or jump prior (sector-slide jump intensity estimated from peer funds) for monthly stake decisions. Shapiro–Zhou–Lin assume a fixed parametric family; I found no application to stop-loss trading.
- I could not verify the exact final publication venue/volume for Kannan–Bayraksan–Luedtke (the OSTI record suggests Mathematical Programming 2024). Treat it as needing a check.

---

## Q2. Chance-constrained and scenario optimization (Campi–Garatti, sample-and-discard, wait-and-judge, risk-and-complexity)

### Takeaway
The scenario approach gives *distribution-free, finite-sample* guarantees on the violation probability of a data-driven decision, based only on N and the number of support constraints (complexity). With N=34 i.i.d. months, the best certifiable monthly violation level at 95% confidence is about 8.4% for a 1-parameter design and about 13% for a 2-parameter design. That is roughly one -10% month per year, which is exactly the GM tolerance. So the approach is usable but tight. Larger, valid N (trade-level or synthetic paths) makes it much stronger.

### Cited Findings
- Calafiore & Campi (2006), "The scenario approach to robust control design", *IEEE TAC* 51(5); Campi & Garatti (2008), "The exact feasibility of randomized solutions of uncertain convex programs", *SIAM J. Optimization* 19(3):1211–1230. For a convex program with d decision variables solved with N i.i.d. constraint samples, P^N{ V(x*_N) > ε } ≤ Σ_{i=0}^{d-1} C(N,i) ε^i (1-ε)^{N-i}, and this bound is tight for "fully-supported" problems. Here V is the violation probability (the chance a new scenario violates the constraint). [K] https://doi.org/10.1137/07069821X
- Campi & Garatti (2011), "A sampling-and-discarding approach to chance-constrained optimization: feasibility and optimality", *J. Optimization Theory and Applications* 148:257–280. If k sampled constraints are removed (by any rule), the guarantee becomes C(k+d-1,k) Σ_{i=0}^{k+d-1} C(N,i) ε^i(1-ε)^{N-i} ≤ β. This trades lower cost for higher violation. [K] https://doi.org/10.1007/s10957-010-9754-6
- Campi & Garatti (2018), "Wait-and-judge scenario optimization", *Mathematical Programming* 167:155–189. The risk is evaluated *a posteriori* from the observed number of support constraints s*; ε(s*) is obtained by solving a polynomial equation. [V – PDF listed in search] https://marco-campi.unibs.it/pdf-pszip/Wait-and-judge.PDF
- Garatti & Campi (2022), "Risk and complexity in scenario optimization", *Mathematical Programming* 191:243–279 (DOI 10.1007/s10107-019-01446-4). Gives two-sided (upper and lower) bounds on the risk as a function of the observed complexity, which is the size of the smallest subsample that reproduces the decision. Applies to non-convex decisions. [V – DOI in search results] https://www.doi.org/10.1007/s10107-019-01446-4
- Later Math. Programming article (DOI 10.1007/s10107-024-02074-3; by the same group per its text). Its Theorems 3–4 bound P{V(z*_N) > ε(s*_N)} ≤ β for any decision map with a "consistency property", **without the non-degeneracy assumption**, including non-convex robust scenario problems. [V – content fetched, title/authors not shown in the fetched excerpt] https://link.springer.com/article/10.1007/s10107-024-02074-3
- Campi & Garatti, "Complexity is an effective observable to tune early stopping in scenario optimization" (IEEE TAC 2023) uses complexity to decide when to stop collecting scenarios. [V – PDF listed in search] https://marco-campi.unibs.it/pdf-pszip/2023-TAC-tune%20N%20.pdf
- Overview of the approach and its theorems: https://Www.Wikipedia.org/wiki/Scenario_approach [V – listed]
- Classical chance-constrained alternatives: Nemirovski & Shapiro (2006), "Convex approximations of chance constrained programs", *SIAM J. Optim.* 17(4) (the CVaR/Bernstein safe approximations) [K] https://doi.org/10.1137/050622328 ; Luedtke & Ahmed (2008), "A sample approximation approach for optimization with probabilistic constraints", *SIAM J. Optim.* 19(2), which gives a MILP SAA with binaries per sample and finite-sample feasibility bounds [K] https://doi.org/10.1137/070702928

**Own calculation (scenario approach, β = 0.05, convex case, no discarding; solving Σ_{i<d} C(N,i)ε^i(1-ε)^{N-i} = 0.05):**

| N (i.i.d. scenarios) | d=1 | d=2 | d=3 | d=5 |
|---|---|---|---|---|
| 34 (signal months) | 0.084 | 0.132 | 0.174 | 0.249 |
| 68 (≈ stakes) | 0.043 | 0.068 | 0.090 | 0.130 |
| 150 | 0.020 | 0.031 | 0.041 | 0.060 |

### Inferences
- (Own) "P(month < -10%) ≤ ε" can be written as a scenario program: choose a design θ (for example, the second stake's stop level, a combined stop for two open stakes, or a hedge ratio) such that the month's P&L ≥ -10% in every one of the N scenario months, minimizing a cost (lost expected profit). With d=1–2 free parameters and N=34, the certificate is ε ≈ 8–13% per month at 95% confidence. That is about 1–1.6 bad months per year, so it fits GM's "≤2 losing months". Discarding even one month (for example, July 2021) raises ε a lot. This shows quantitatively why "forcing out" the sector-slide month is so costly in guarantee terms.
- (Own) Wait-and-judge is the right tool for comparing candidate designs. A design whose month-floor constraint is supported by only 1 scenario (one binding bad month) gets a better certificate than one supported by 3, *after* fitting. This gives a principled, sample-size-aware model-selection criterion that differs from back-test P&L.
- (Own) The i.i.d. assumption is the weak point: months are serially dependent (oil regimes). A block/regime-stratified version (scenarios = independent regimes) would be more honest.

### Gaps
- **Research gap 1 (novel model):** "Scenario-certified bracket design": scenario optimization over the bracket parameters (target, per-stake stop, combined stop, ladder spacing) using *whole intraday paths* as scenarios, with the wait-and-judge certificate reported per design. This needs a decision map with the consistency property (Garatti–Campi 2024/25 allows non-convex maps). I found no published trading application of wait-and-judge.
- **Research gap 2:** Scenario guarantees under dependent (mixing) data are much less developed than i.i.d. results; I did not find a ready-to-use bound for β-mixing monthly returns.
- **Research gap 3:** Using a generative model (for example, peer-factor simulation) to enlarge N breaks the guarantee unless the generator is exact. Combining scenario theory with a DRO ball around the generator is an open hybrid.

---

## Q3. Multi-stage stochastic programming, decision rules, robust DP, and satisficing / target-oriented optimization

### Takeaway
Stake timing inside a month (enter now, add on dip, cut both on sector break) is a small multi-stage problem. Linear/piecewise-linear decision rules give tractable LP/SOCP approximations with computable optimality gaps. *Robust satisficing* (Long–Sim–Zhou 2023; Sim et al. 2025) is the closest published framework to the project's goals. It maximizes robustness subject to reaching a target, rather than maximizing expected profit, and it has tractable Wasserstein-based reformulations.

### Cited Findings
**Decision rules / multistage**
- Ben-Tal, Goryashko, Guslitzer & Nemirovski (2004), "Adjustable robust solutions of uncertain linear programs", *Mathematical Programming* 99. Introduces affine (linear) decision rules for multi-stage robust LP. [K] https://doi.org/10.1007/s10107-003-0454-y
- Kuhn, Wiesemann & Georghiou (2011), "Primal and dual linear decision rules in stochastic and robust optimization", *Mathematical Programming* 130:177–209. Primal LDRs give an upper bound and dual LDRs a lower bound, so the optimality gap of the restricted policy is computable by two tractable conic programs. [K] https://doi.org/10.1007/s10107-009-0331-4
- Georghiou, Wiesemann & Kuhn (2015), "Generalized decision rule approximations for stochastic programming via liftings", *Mathematical Programming* 152. Piecewise-linear rules via lifted uncertainty, with a tractable conic form. [K] https://doi.org/10.1007/s10107-014-0789-6
- Bertsimas, Shtern & Sturt (2023), "A data-driven approach to multistage stochastic linear optimization", *Management Science* 69(1), arXiv:1907.07307 (title as I recall). Sample robust optimization: an uncertainty set around each historical sample path; asymptotic optimality guarantees; solved with decision rules. [K] https://arxiv.org/abs/1907.07307
- Iyengar (2005), "Robust dynamic programming", *Math. of Operations Research* 30(2); Nilim & El Ghaoui (2005), "Robust control of Markov decision processes with uncertain transition matrices", *Operations Research* 53(5). Rectangular ambiguity in transition probabilities keeps a Bellman recursion. [K] https://doi.org/10.1287/moor.1040.0129 ; https://doi.org/10.1287/opre.1050.0216

**Satisficing / aspiration / target-oriented**
- Brown & Sim (2009), "Satisficing measures for analysis of risky positions", *Management Science* 55(1):71–84. Axiomatizes "satisficing measures" (how well a position meets a target); CVaR-based satisficing measures are tractable and quasi-concave. [K] https://doi.org/10.1287/mnsc.1080.0929
- Chen & Sim (2009), "Goal-driven optimization", *Operations Research* 57(2). Maximize the probability (or a tractable surrogate) of achieving a goal. [K] https://doi.org/10.1287/opre.1080.0570
- Brown, De Giorgi & Sim (2012), "Aspirational preferences and their representation by risk measures", *Management Science* 58(11). [K] https://doi.org/10.1287/mnsc.1120.1537
- Jaillet, Qi & Sim (2016), "Routing optimization under uncertainty", *Operations Research* 64(1). The "requirements violation (RV) index" for meeting deadlines (targets) under ambiguity, solvable by sequential convex programs. It is a direct template for "meet a monthly profit target". [K] https://doi.org/10.1287/opre.2015.1434
- Hall, Long, Qi & Sim (2015), "Managing underperformance risk in project portfolio selection", *Operations Research* 63(3). A target-oriented, "underperformance riskiness index" with a MILP solution for selecting a portfolio of discrete projects. This is a direct analogue of choosing which months get 1 vs 2 stakes. [K] https://doi.org/10.1287/opre.2015.1363
- Long, Sim & Zhou (2023), "Robust Satisficing", *Operations Research* 71(1):61–82 (DOI 10.1287/opre.2021.2238). The decision maker sets a target as a tolerable loss of optimality relative to the empirical model. The model then minimizes a *fragility* measure k subject to E_P[f(x,ξ)] ≥ τ − k·Δ(P, P̂) for all P (Δ = Wasserstein distance). Fragility is axiomatized with a representation theorem. Tractable for risk-based LP, combinatorial problems and LP with recourse. Out-of-sample gains in portfolio and lot-sizing experiments "alleviate the optimizer's curse". [V] https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html (preprint: https://iora.nus.edu.sg/wp-content/uploads/2022/02/SSRN-id3478930.pdf)
- Sim, Tang, Zhou & Zhu (2025), "The Analytics of Robust Satisficing: Predict, Optimize, Satisfice, Then Fortify", *Operations Research* 73(5). A prescriptive pipeline: residual-based robust satisficing plus an estimation-fortified step, with tractable forms for saddle functions, two-stage LPs and decision-dependent predictions. It beats predict-then-optimize, especially in small data. [V] https://econpapers.repec.org/RePEc:inm:oropre:v:73:y:2025:i:5:p:2708-2728

### Inferences
- (Own) Robust satisficing matches GM directly. Target τ = "+5% month" (or "average per trade > 1%"). The decision x = (number of stakes, entry offsets, stop rule, hedge ratio). The model minimizes the fragility k such that the expected (or CVaR-adjusted) monthly outcome falls short of τ by at most k × (Wasserstein distance from the empirical/residual distribution). Unlike the failed "adversary certificate", satisficing never returns "no solution": if the target is unattainable even nominally, it reports that directly, and otherwise it returns the least fragile design.
- (Own) Intra-month stake timing as a 3–4 stage problem: stage 0 = signal day (stake 1 at close), stage 1 = next open (stake 2 or not), stage 2 = dip events (ladder stakes at -3%, -6%), stage 3 = sector-break event (cut or keep). Piecewise-linear decision rules in observed peer returns (XLE, USO, SPY moves since entry) give a tractable policy class. Kuhn–Wiesemann–Georghiou primal/dual bounds would show how much is lost by restricting to such rules.
- (Own) The earlier "common stop for both stakes" corresponds to a *non-adaptive* rule. A decision rule that tightens the combined stop only when the peer-sector factor confirms the break (stake 2 cut if XLE falls x% after entry) is a natural adaptive generalization that has not been tested.

### Gaps
- **Research gap 1 (novel model):** "Robust-satisficing monthly allocation": a Long–Sim–Zhou fragility model whose target is the GM goal (≥ +5% month) and whose uncertainty is the residual distribution of the GBM forecast (Sim et al. 2025 pipeline), with discrete stake decisions (MILP). There are no published trading applications at 5-minute/daily horizon with stop-loss exits that I could find.
- **Research gap 2:** Decision rules for *stopping/exit* decisions (not just quantities) inside DRO/satisficing remain largely unstudied. Exits are binary and path-dependent, which breaks the linear-rule structure.
- **Research gap 3:** A yearly-level satisficing target ("≥8 good months and ≤2 bad months") is a target on a count of monthly events. A multi-period satisficing formulation with cardinality targets was not found in the literature.

---

## Q4. Goal-based / target-oriented portfolio theory and stochastic dominance

### Takeaway
There is a long line of theory for "maximize the probability of reaching a target by a deadline": Browne's digital-option result in continuous time, Roy's safety-first, mental accounts, and Föllmer–Leukert quantile hedging (Q7). Their common lesson is that probability-of-target optimal policies take *all-or-nothing, digital-option-like* risk, which is exactly what makes model Z fragile. Second-order stochastic dominance (SSD) constraints against a benchmark are the LP-tractable way to stop such policies from creating fat left tails.

### Cited Findings
- Roy (1952), "Safety first and the holding of assets", *Econometrica* 20(3):431–449. Minimize P(return < disaster level); with mean/variance only this becomes maximizing (μ − d)/σ. [K] https://doi.org/10.2307/1907413
- Browne (1999), "Reaching goals by a deadline: digital options and continuous-time active portfolio management", *Advances in Applied Probability* 31(2):551–577. The policy maximizing P(wealth ≥ target at T) replicates a digital option; leverage explodes as time runs out with wealth below target. [K] https://doi.org/10.1239/aap/1029955147
- Browne (1999), "Beating a moving target: optimal portfolio strategies for outperforming a stochastic benchmark", *Finance and Stochastics* 3:275–294. [K] https://doi.org/10.1007/s007800050063
- Das, Markowitz, Scheid & Statman (2010), "Portfolio optimization with mental accounts", *J. Financial and Quantitative Analysis* 45(2):311–334. Each goal is an account with a threshold and a maximum allowed probability of falling below it; this maps to mean-variance with an implied risk aversion. [K] https://doi.org/10.1017/S0022109010000141
- Dentcheva & Ruszczyński (2003), "Optimization with stochastic dominance constraints", *SIAM J. Optimization* 14(2):548–566; (2006) "Portfolio optimization with stochastic dominance constraints", *J. Banking & Finance* 30(2):433–451. SSD constraint X ⪰_(2) Y ⇔ E[(η − X)_+] ≤ E[(η − Y)_+] for all η. With finite scenarios this is an LP. The Lagrange multipliers are a concave utility function, which gives a "rational investor" interpretation. [K] https://doi.org/10.1137/S1052623402420528 ; https://doi.org/10.1016/j.jbankfin.2005.04.024
- Luedtke (2008), "New formulations for optimization under stochastic dominance constraints", *SIAM J. Optimization* 19(3). Compact LP for SSD and MILP for first-order dominance (FSD). [K] https://doi.org/10.1137/070711591
- Mei, Liu & Chen (arXiv:2101.00838, 2021), "Distributionally robust second-order stochastic dominance constrained optimization with Wasserstein ball". The SSD must hold for all distributions in a Wasserstein ball. An LP sample approximation gives a lower bound and a split-and-dual decomposition gives an upper bound (non-convex, solved by sequential convex approximation), with quantitative convergence under constraint qualifications. Tested on portfolio selection. [V] https://arxiv.org/abs/2101.00838v2
- A 2025 *OR Spectrum* article on (distributionally robust) stochastic-dominance portfolio optimization (DOI 10.1007/s00291-025-00814-1) appeared in search; I did not read it. [V – record only] https://link.springer.com/article/10.1007/s00291-025-00814-1

### Inferences
- (Own) Model Z's +3%/−10–15% bracket with ~90% win rate is a "sell a digital put" profile. Browne/quantile-hedging theory says this is what probability-maximizing policies look like, so model Z is near-optimal for WR, and its tail is a *feature of the objective*, not a bug in the ML.
- (Own) An SSD constraint of the monthly-P&L distribution against a simple benchmark (for example, "one stake per month with a 5% stop", or buy-and-hold XLE scaled to the same exposure) is an LP over scenarios. It caps the expected shortfall below every threshold η, which is the "no -20% month" requirement in convex form. It is stronger and more interpretable than the single-CVaR gate that already failed, because it controls the *whole* lower tail, not one quantile.
- (Own) FSD at threshold -10% (Luedtke MILP) is exactly the "≤2 months/year below -10%" rule, if the benchmark is a constructed distribution with ≤2/12 mass below -10%.

### Gaps
- **Research gap 1 (novel model):** "SSD-constrained goal maximization": maximize the empirical frequency of +5% months (a MILP over scenario months) subject to DR-SSD against a safe benchmark (Mei–Liu–Chen LP lower bound). This makes the digital-payoff incentive and the tail floor explicit in one program. I found no application to stop-loss strategies.
- **Research gap 2:** Browne-type deadline results assume continuous rebalancing and no barrier exits. A discrete "k stakes per month, fixed bracket" version of probability-of-target maximization, with a closed form or DP, seems open.

---

## Q5. Mathematical finance of stop-loss / take-profit, barrier replication, Kelly with drawdown, momentum crashes

### Takeaway
Optimal stopping theory (Zhang 2001; Zhang–Zhang 2008; Leung–Li 2015; Ekström et al. 2011) gives closed-form or variational-inequality rules for target/stop levels under mean reversion or regime switching. It shows that a higher stop level implies a lower optimal take-profit. A simple martingale calculation shows that a +3%/−10% bracket has a "fair" (zero-edge) win rate of about 77%, and +3%/−15% about 83%. So model Z's ~90% is a genuine but thin edge, and its losses come from the stop. Risk-constrained Kelly (Busseti–Ryu–Boyd 2016) offers a convex drawdown-probability constraint. The momentum-crash literature supports volatility/market-state scaling of exposure.

### Cited Findings
- Zhang (2001), "Stock trading: an optimal selling rule", *SIAM J. Control and Optimization* 40(1):64–87. Regime-switching GBM; optimal target/stop thresholds via two-point boundary value problems. [K] https://doi.org/10.1137/S0363012999356325
- Zhang & Zhang (2008), "Trading a mean-reverting asset: buy low and sell high", *Automatica* 44(6):1511–1518. OU-type process; optimal buy/sell thresholds by solving associated HJB variational inequalities. [K] https://doi.org/10.1016/j.automatica.2007.11.001
- Leung & Li (2015), "Optimal mean reversion trading with transaction costs and stop-loss exit", *International J. Theoretical and Applied Finance* 18(3):1550020, arXiv:1411.5062. Optimal double stopping (entry then exit) for an OU spread with costs. The optimal entry region is a bounded interval strictly above the stop level, and **"higher stop-loss level always implies a lower optimal take-profit level."** [V] https://arxiv.org/abs/1411.5062 ; https://ideas.repec.org/a/wsi/ijtafx/v18y2015i03ns021902491550020x.html
- Ekström, Lindberg & Tysk (2011), "Optimal liquidation of a pairs trade", in *Advanced Mathematical Methods for Finance* (Springer). OU spread with a stop-loss; analyzes optimal take-profit under stop-loss. [K] https://doi.org/10.1007/978-3-642-18412-3_9
- Imkeller & Rogers (2014), "Trading to stops", *SIAM J. Financial Mathematics* 5(1):753–781. Optimal placement of stop/target levels when the trader has a view (drift). [K] https://doi.org/10.1137/130950021
- Kaminski & Lo (2014), "When do stop-loss rules stop losses?", *J. Financial Markets* 18:234–254. Stop-losses add value only when returns are serially dependent (momentum/regime). Under a random walk they reduce expected return. [K] https://doi.org/10.1016/j.finmar.2013.07.001
- Rubinstein & Reiner (1991), "Breaking down the barriers", *Risk* 4(8). Closed forms for barrier options; a double-barrier "hit upper before lower" claim is the bracket order's payoff. [K] (no stable URL)
- Busseti, Ryu & Boyd (2016), "Risk-constrained Kelly gambling", *J. of Investing* 25(3):118–134, arXiv:1603.06183. Maximize expected log growth subject to P(wealth falls to α) ≤ β. They replace this with a bound that gives a convex (exponential-cone) constraint which *guarantees* the drawdown limit. [V] https://web.stanford.edu/~boyd/papers/kelly.html ; https://arxiv.org/abs/1603.06183
- Grossman & Zhou (1993), "Optimal investment strategies for controlling drawdowns", *Mathematical Finance* 3(3):241–276. A max-drawdown floor (wealth ≥ α × running max) yields CPPI-like optimal policies. [K] https://doi.org/10.1111/j.1467-9965.1993.tb00044.x
- A 2026 arXiv note, "Risk-Constrained Kelly for Mutually Exclusive Outcomes: CRRA Support Invariance and Logarithmic One-Dimensional Calibration" (arXiv:2604.11577). [V – title only] https://arxiv.org/abs/2604.11577
- Daniel & Moskowitz (2016), "Momentum crashes", *J. Financial Economics* 122(2):221–247. Momentum crashes occur in panic states after market declines with high volatility and are partly forecastable. A dynamic, volatility- and state-scaled strategy roughly doubles the Sharpe ratio. [K] https://doi.org/10.1016/j.jfineco.2015.12.002
- Barroso & Santa-Clara (2015), "Momentum has its moments", *J. Financial Economics* 116(1); Moreira & Muir (2017), "Volatility-managed portfolios", *J. Finance* 72(4). Scaling by realized variance reduces crash risk. [K] https://doi.org/10.1016/j.jfineco.2014.11.010 ; https://doi.org/10.1111/jofi.12513

**Own calculation – "fair win rate" of the bracket (no drift, no time limit):**
- Price is a martingale, so optional stopping gives p·(1+tp) + (1−p)·(1−sl) = 1 ⇒ p = sl/(tp+sl). Log-price driftless BM gives p = |ln(1−sl)| / (ln(1+tp) + |ln(1−sl)|).
- +3%/−10%: p ≈ 0.769 (martingale) / 0.781 (log-BM). +3%/−12%: 0.800 / 0.812. +3%/−15%: 0.833 / 0.846.
- With 1¢/share costs (≈0.05% round-trip on a $1,000 stake at CNQ's price, an approximate own estimate), the break-even win rate for +3%/−10% is ≈10.05/13 ≈ 0.773.
- So the 90% observed win rate equals an edge of about 7–13 percentage points over fair. Expected profit per trade at 90% with +3%/−10% ≈ 0.9·3 − 0.1·10 = +1.7%. At 85% it is +0.05%. At 80% it is −0.6%. The G goal is very sensitive to a few extra stops.

### Inferences
- (Own) The barrier replication shows the bracket is *short a down-and-in digital*: its value is mainly determined by the probability of a 10–15% drawdown within 60 sessions. That probability is driven by the jump/sector-crash intensity, not by diffusion volatility. This argues for a **jump-diffusion or regime-switching first-passage model** (with jump intensity conditioned on peer-sector signals) to price the "fair win rate" each month. A trade would be taken only if the ML-forecast win probability exceeds the model's fair rate plus a margin. This is a mathematically grounded entry filter.
- (Own) Leung–Li's comparative static ("higher stop → lower optimal target") suggests jointly optimizing (target, stop) per month from a fitted OU/regime model rather than fixing +3%. A tighter stop for the second stake should come with a lower target for that stake.
- (Own) Kaminski–Lo's condition implies the stop has value only in momentum states. A regime model can decide *when the stop should be wide versus tight*, which differs from the common-stop variant already tried.
- (Own) Risk-constrained Kelly with discrete outcomes {+3%, −10%, time-out} gives a convex program for the *number* of stakes per month that bounds P(yearly wealth hits −X%). Stakes are fixed at $1,000, so "fraction" becomes "number of stakes"; an integer rounding is needed.

### Gaps
- **Research gap 1 (novel model):** A "first-passage fair-win-rate filter": a Hawkes/regime-switching jump model for CNQ whose jump intensity is driven by peer funds (XOP, USO, BNO, VIXY, HYG). It computes P(hit −sl before +tp within 60 sessions) for each signal and compares it with the GBM forecast. I found no published paper combining ML signal probabilities with model-implied barrier-hit probabilities as a trade filter.
- **Research gap 2:** Optimal target/stop for *two staggered stakes* (close + next open) with a correlated exit (a 2-dimensional optimal stopping problem) appears unstudied. The existing results are for one position.
- **Research gap 3:** Real option quotes are unavailable (noted in project). The barrier analysis can still use physical-measure first-passage probabilities without option prices, so it avoids the earlier failure.

---

## Q6. Decision-focused learning / smart predict-then-optimize / differentiable optimization layers

### Takeaway
Decision-focused learning (DFL) trains the forecasting model on the *decision loss* of a downstream optimization (SPO+ for linear objectives; differentiable convex layers for QP/conic problems). It helps most when the model is misspecified and data are limited, which applies here. With very small data, however, there is evidence that integrated training can be worse than estimate-then-optimize when the model is well specified.

### Cited Findings
- Elmachtoub & Grigas (2022), "Smart 'Predict, then Optimize'", *Management Science* 68(1):9–26, arXiv:1710.08005. Defines the SPO loss (regret of the decision induced by a predicted cost vector) and the convex surrogate SPO+, which is Fisher-consistent under conditions. [K] https://arxiv.org/abs/1710.08005
- Liu & Grigas (2021), "Risk bounds and calibration for a smart predict-then-optimize method", *NeurIPS*. Generalization/calibration bounds for SPO+. [K] https://arxiv.org/abs/2108.08887
- Donti, Amos & Kolter (2017), "Task-based end-to-end model learning in stochastic optimization", *NeurIPS*, arXiv:1703.04529. [K] https://arxiv.org/abs/1703.04529
- Amos & Kolter (2017), "OptNet: differentiable optimization as a layer in neural networks", *ICML*, arXiv:1703.00443; Agrawal, Amos, Barratt, Boyd, Diamond & Kolter (2019), "Differentiable convex optimization layers" (cvxpylayers), *NeurIPS*, arXiv:1910.12430. Implicit differentiation of KKT conditions for convex programs. [K] https://arxiv.org/abs/1703.00443 ; https://arxiv.org/abs/1910.12430
- Mandi, Kotary, Berden, Mulamba, Bucarey, Guns & Fioretto (2024), "Decision-Focused Learning: Foundations, State of the Art, Benchmark and Future Opportunities", *JAIR*, arXiv:2307.13565. Taxonomy (analytic differentiation, perturbation/smoothing, surrogate losses, solver-free methods) and a benchmark across 7 problems. [V – record] https://arxiv.org/abs/2307.13565 ; https://mlanthology.org/jair/2024/mandi2024jair-decisionfocused
- Costa & Iyengar (2023), "Distributionally robust end-to-end portfolio construction", *Quantitative Finance* 23(10), arXiv:2206.05134. End-to-end prediction → DRO portfolio layer (cvxpylayers), where the robustness radius is learned. [K] https://arxiv.org/abs/2206.05134
- Butler & Kwon (2023), "Integrating prediction in mean-variance portfolio optimization", *Quantitative Finance* 23(3). [K] https://doi.org/10.1080/14697688.2022.2162432
- Elmachtoub, Lam, Zhang & Zhao (2023), "Estimate-then-optimize versus integrated-estimation-optimization: a stochastic dominance perspective", arXiv:2304.06833. In well-specified settings, estimate-then-optimize can asymptotically dominate integrated approaches; integrated approaches win under misspecification. [K] https://arxiv.org/abs/2304.06833
- Hu, Kallus & Mao (2022), "Fast rates for contextual linear optimization", *Management Science* 68(6). Plug-in (estimate-then-optimize) can have faster regret rates than end-to-end. [K] https://arxiv.org/abs/2011.03030

### Inferences
- (Own) For CNQ, a natural DFL layer is a small LP/MILP relaxation: "allocate k ∈ {0,1,2,3} stakes and choose the stop from a grid to maximize expected monthly utility subject to an SSD/CVaR month-floor", with the GBM model predicting the scenario outcome probabilities (target hit, stop hit, time-out). Training the GBM (or a small neural net) with an SPO+ or perturbed-optimizer loss through this layer aligns the ranking with *goal attainment* rather than 20-day return.
- (Own) Given only 34 signal months, DFL should be trained at the daily/stake level (thousands of candidate entry days with simulated bracket outcomes), then evaluated on signal months. Hu–Kallus–Mao and Elmachtoub et al. warn that DFL is not automatically better. A plug-in baseline is mandatory.

### Gaps
- **Research gap 1 (novel model):** "Goal-focused learning": a DFL loss equal to the (smoothed) *GM indicator* (month ≥ +5% and not ≤ −10%) through a stake-allocation MILP, using perturbed optimizers (Berthet et al. 2020, "Learning with differentiable perturbed optimizers", NeurIPS, arXiv:2002.08676 [K] https://arxiv.org/abs/2002.08676). I found no DFL work with indicator-type monthly goals or barrier-exit trades.
- **Research gap 2:** Combining DFL with a DRO layer (Costa–Iyengar) for *discrete* stake decisions is open, because cvxpylayers needs convex problems. Relaxations or perturbation-based gradients would be required.

---

## Q7. Optimal hedging of sector risk with a fund; quantile hedging

### Takeaway
Quantile hedging (Föllmer–Leukert 1999) maximizes the *probability* of a successful hedge for a limited capital budget. Its solution is a Neyman–Pearson-type "success set", which is mathematically the same as "maximize P(month ≥ target)". Efficient hedging (2000) replaces probability with expected shortfall under a loss function. For CNQ, a short in a sector ETF (XLE/XOP) used only as a tail overlay in the regime where both stakes are at risk is a practical analogue. Minimum-variance hedges reduce typical volatility but reduce wins too; tail hedges are cheaper in profit terms when the trigger is good.

### Cited Findings
- Föllmer & Leukert (1999), "Quantile hedging", *Finance and Stochastics* 3(3):251–273. With initial capital below the superhedging price, maximize P(hedge succeeds). The optimal strategy superhedges the modified claim H·1_A, where the success set A = {dP/dQ > c·H} comes from Neyman–Pearson. [V – record] https://link.springer.com/doi/10.1007/s007800050062 ; https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html
- Föllmer & Leukert (2000), "Efficient hedging: cost versus shortfall risk", *Finance and Stochastics* 4:117–146. Minimize E[ℓ((H − V_T)^+)] for a convex loss function ℓ. [K] https://doi.org/10.1007/s007800050008
- Spivak & Cvitanić (1999), "Maximizing the probability of a perfect hedge", *Annals of Applied Probability* 9(4). [K] https://doi.org/10.1214/aoap/1029962864
- "Outperformance portfolio optimization via the equivalence of pure and randomized hypothesis testing" (arXiv:1109.5316) links probability-of-outperformance to hypothesis testing. [V – title in search] https://arxiv.org/abs/1109.5316
- Minimum-variance hedge ratio = Cov(r_CNQ, r_hedge)/Var(r_hedge) (standard; Ederington 1979, "The hedging performance of the new futures markets", *J. Finance* 34(1)). [K] https://doi.org/10.1111/j.1540-6261.1979.tb02068.x

### Inferences
- (Own) Neyman–Pearson structure gives a concrete new rule. The "success set" for the month is where the likelihood ratio (ML-estimated P(win | state) relative to the sector-crash scenario likelihood) is high. On the complement (high sector-crash likelihood), capital should go to the hedge or to fewer stakes. This is a *mathematically derived* gating rule rather than a heuristic CVaR gate.
- (Own) A conditional tail hedge (short XLE or XOP sized so that a −15% XLE move offsets one stake's stop, activated only when CNQ is X% below entry and peer momentum is negative) can be optimized as a small scenario LP or SOCP, minimizing E[cost] s.t. month ≥ −10% in all scenarios (scenario approach, Q2). This targets the joint-stop failure directly. Whether hedging trades count as "trades" under the goal definitions must be decided by the project owner.
- (Own) CNQ–XLE/XOP correlation in slides is likely high, but basis risk in idiosyncratic CNQ moves remains. The 2024–2025 slides should be checked out-of-sample.

### Gaps
- **Research gap 1 (novel model):** "Discrete quantile hedging with bracket trades": Föllmer–Leukert in a discrete scenario setting where the claim is "month ≥ +5%" and the hedge instrument is a sector ETF with its own stop. This is solvable as a MILP (binary success indicator per scenario). I found no paper applying quantile hedging to active-trading monthly targets.
- **Research gap 2:** Quantile hedging under model ambiguity (robust quantile hedging) exists in theory papers, but I did not verify a citation in this session.

---

## Q8. Mixed-integer / combinatorial formulations (which months get 1 vs 2 stakes, cardinality limits on losing months) and online versions

### Takeaway
The yearly rule "≤2 losing months, each ≥ −10%" plus "≥8/10/12 months ≥ +5%" is a cardinality (counting) constraint. In scenario form it is a MILP with one binary per scenario-month, like chance-constrained SAA (Luedtke–Ahmed) and target-oriented project portfolios (Hall–Long–Qi–Sim). The online version, deciding stakes month by month without knowing future signals, fits online knapsack / multi-secretary problems with resource budgets ("losing-month budget"). Dual-price (threshold) policies there have regret guarantees.

### Cited Findings
- Luedtke & Ahmed (2008), SAA MILP for chance constraints with a binary per scenario and a knapsack constraint Σ z_i ≤ ⌊εN⌋. [K] https://doi.org/10.1137/070702928
- Hall, Long, Qi & Sim (2015), target-oriented project portfolio selection (MILP with underperformance riskiness). [K] https://doi.org/10.1287/opre.2015.1363
- Xie (2021): a Wasserstein-DR chance constraint with binary decisions becomes a submodular knapsack, solved by branch-and-cut. [V] https://www.arxiv.org/pdf/1806.07418
- Online knapsack with a threshold policy: Zhou, Chakrabarty & Lukose (2008), "Budget constrained bidding in keyword auctions and online knapsack problems", *WINE* (competitive ratio ln(U/L)+1). [K] https://doi.org/10.1007/978-3-540-92185-1_63
- Babaioff, Immorlica, Kempe & Kleinberg (2007), "A knapsack secretary problem with applications", *APPROX-RANDOM*. [K] https://doi.org/10.1007/978-3-540-74208-1_2
- Arlotto & Gurvich (2019), "Uniformly bounded regret in the multisecretary problem", *Stochastic Systems* 9(3). A budget-ratio re-solving policy has bounded regret. [K] https://doi.org/10.1287/stsy.2018.0028
- Balseiro, Lu & Mirrokni (2023), "The best of many worlds: dual mirror descent for online allocation problems", *Operations Research* 71(1), arXiv:2011.10124. Dual-price policies for online resource allocation with O(√T) regret under stochastic inputs and competitive guarantees under adversarial inputs. [K] https://arxiv.org/abs/2011.10124

**Own formulation (sketch, not published):**
For scenario-year s (from block-bootstrap or regime simulation) and month m, decision y_m ∈ {0,1,2,3} stakes (or a policy index). Monthly P&L R_{s,m}(y_m). Binaries g_{s,m} (good month: R ≥ 5%), b_{s,m} (losing month), u_{s,m} (month < −10%).
- Maximize (1/S) Σ_s 1[Σ_m g_{s,m} ≥ 8] (or Σ_s Σ_m g_{s,m}) 
- s.t. Σ_m b_{s,m} ≤ 2 + M·v_s; Σ_m u_{s,m} ≤ M·v_s; Σ_s v_s ≤ εS (scenario years allowed to fail);
- linking: R_{s,m}(y) ≥ 5% − M(1 − g_{s,m}); R_{s,m}(y) ≥ −10% − M·u_{s,m}; R_{s,m}(y) ≥ 0 − M·b_{s,m}.
- Because y has few values, R_{s,m}(y) is a lookup table (precomputed from path simulation), so the MILP is small.
- Online version: each month the signal's conditional outcome distribution is predicted (ML), and the "losing-month budget" (2 per year) is a resource consumed with some probability. A dual-price threshold λ_t (Balseiro et al.) decides whether to take 2 stakes (more GM chance, more budget use) or 1 or 0.

### Inferences
- (Own) This MILP makes the structural fact explicit. A +5% month needs ≥2 winning stakes, and 2 stakes with 10% stops can make a −20% month. The optimizer will therefore choose 2 stakes only in states where joint stop probability is low and 1 (or a tighter combined stop) elsewhere. The online dual price is a principled, budget-aware version of the "settled regime" filter.
- (Own) The online version is attractive because the guarantee (regret vs. hindsight-optimal allocation) does not need many i.i.d. months. Its weakness is that 12 decisions per year is a very short horizon, so asymptotic regret rates mean little. A finite-horizon DP over (months left, losing months used, good months so far) with ML-estimated transition probabilities is tractable (12 × 3 × 13 states) and probably better.

### Gaps
- **Research gap 1 (novel model):** "Budgeted goal DP": a finite-horizon DP whose state is (month index, losing-month budget remaining, good-month count) and whose action is (stakes, stop rule, hedge on/off). Monthly outcome probabilities come from the ML model, and a robust (rectangular-ambiguity) Bellman operator (Iyengar 2005) protects against miscalibration. This differs from the failed constrained RL because the model is small and exact, and robustness is explicit. I found no paper doing this for trading goals with yearly count constraints.
- **Research gap 2:** Online knapsack/secretary results with *stochastic, correlated* resource consumption (losing months cluster in sector slides) are less developed; most results assume independent arrivals.

---

## Q9. Cross-cutting: which hybrids (mathematics central, ML as an input) look most promising as novel CNQ models?

### Takeaway
The strongest candidates combine (a) a small, exact decision model whose constraints encode the goals (MILP/DP/scenario program), (b) an ML forecaster that supplies conditional outcome probabilities or residual scenarios, and (c) a robustness layer sized for tiny samples (robust satisficing, residual-DRO, wait-and-judge certificates). All are own proposals assembled from the published building blocks cited above.

### Cited Findings
- Building blocks: residual-based DRO [V] https://arxiv.org/abs/2012.01088 ; robust satisficing [V] https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html ; predict–optimize–satisfice–fortify [V] https://econpapers.repec.org/RePEc:inm:oropre:v:73:y:2025:i:5:p:2708-2728 ; wait-and-judge / risk-complexity [V] https://www.doi.org/10.1007/s10107-019-01446-4 ; exact DR chance-constraint MILP [V] https://www.arxiv.org/pdf/1806.07418 ; DR-SSD [V] https://arxiv.org/abs/2101.00838v2 ; stop-loss optimal stopping [V] https://arxiv.org/abs/1411.5062 ; risk-constrained Kelly [V] https://web.stanford.edu/~boyd/papers/kelly.html ; quantile hedging [V] https://link.springer.com/doi/10.1007/s007800050062 ; Bayesian DRO [V] https://arxiv.org/pdf/2112.08625 ; DFL survey [V] https://arxiv.org/abs/2307.13565

### Inferences (all own suggestions, ranked by expected relevance to the stated failure mode)
1. **Residual-DRO robust-satisficing stake allocator (Q1+Q3+Q8).** The GBM forecast plus daily-panel residuals form the scenario set. A MILP chooses stakes (0–3), ladder depth and a combined-stop rule. The objective is the least fragility subject to target E[month] ≥ +5% (or P(good month)), with an exact DR chance constraint on P(month < −10%). Data: the full daily panel, not just signal months. Cost: seconds per month (MILP with a few hundred binaries).
2. **First-passage "fair win rate" filter + Neyman–Pearson gate (Q5+Q7).** A peer-driven jump/regime model gives P(stop before target in 60 sessions). Trade (or add stake 2) only when the ML win-probability exceeds the model-fair rate (≈0.77 for −10%, ≈0.83 for −15% stops) by a margin. Stake 2 goes to the Neyman–Pearson "success set". This attacks the joint-stop events directly and is interpretable.
3. **Budgeted goal DP with robust Bellman operator (Q8).** A 12-month DP over (losing-month budget, good-month count), with ML-estimated, ambiguity-protected transition probabilities. This optimizes the GM year rule exactly, which the earlier constrained RL approximated poorly.
4. **SSD-constrained goal maximization (Q4).** Maximize the count of +5% months s.t. SSD against a safe benchmark. LP/MILP, cheap, and it controls the entire lower tail rather than one CVaR level.
5. **Scenario-certified bracket design with wait-and-judge reporting (Q2).** Any of the above can be reported with a distribution-free certificate ε(s*) for "P(month < −10%)". With N=34, ε is about 0.08–0.17 for 1–3 support constraints at 95% confidence. This is honest about what 34 months can prove.
6. **Goal-focused learning (Q6)** as a second stage: retrain the GBM ranker through model 1's MILP using perturbed-optimizer gradients, always compared against the plug-in baseline.

### Gaps
- No published paper found that combines barrier-exit (bracket) trades with DRO, scenario certificates, or satisficing. All combinations above are novel proposals and need testing on 2020–2023, then the 2024–2026 hold-out (which contains the May/July 2024 and Jan 2025 slides, a natural stress test).
- I did not find empirical evidence on how often sector-slide months can be predicted from peer funds ex ante; this is the key empirical unknown for proposals 1–3.
- Not covered in depth (time/tool budget): robust MDPs with non-rectangular ambiguity, Wasserstein DRO for Markov chains, and recent (2024–2026) "contextual robust satisficing" follow-ups beyond Sim et al. (2025).
