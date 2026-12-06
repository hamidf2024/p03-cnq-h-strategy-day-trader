# Verified Paper Ledger for M7 (Robust-Satisficing Stake Allocator with Scenario Certificate) and for Small-Sample Evaluation Methodology

**Search date recorded: 2026-12-03 (UTC).** All searches and page fetches below were run in this one session on that date.

**How to read this file**
- Every ledger entry is marked **[V]**. That means a record, abstract page, publisher page, repository page or PDF for the paper was opened (WebFetch) or its bibliographic record was seen in search results in this session. Papers that were not verified are listed only under "Gaps".
- Each entry gives: citation, URL, summary (**what the source says**), assumptions (**as stated by the source**, or marked "not stated on page"), and relationship to M7 or to evaluation. The relationship line is **my commentary**. It is labelled "Commentary" to keep it separate from what the paper says.
- Some volume or page details were not shown on the page I visited. I mark those "(detail not shown on visited page)" rather than filling them in from memory without flagging it.
- Ledger count: **46 verified papers** (numbered V1–V46 below).

---

## Q1. Robust satisficing and target-oriented optimization (the core of M7)

### Takeaway
Robust satisficing is an established framework from Sim's group (OR 2023 core paper, OR 2025 predict-then-satisfice, plus conic, MDP, benchmark and pricing extensions). It already has portfolio applications, and it already has a residual-based version for decisions informed by a forecast (Sim, Tang, Zhou & Zhu 2025). So the satisficing part of M7 is not new. What would be new is applying it to a monthly discrete stake menu on one stock with a monthly return target.

### Cited Findings (ledger entries)

**V1 [V] Long, D. Z., Sim, M., & Zhou, M. (2023). "Robust Satisficing." *Operations Research* 71(1), 61–82. DOI 10.1287/opre.2021.2238.**
URL: https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html (preprint: https://iora.nus.edu.sg/wp-content/uploads/2022/02/SSRN-id3478930.pdf)
- Summary (source): Proposes a general robust satisficing framework. It favours solutions whose risk-aware objective best reaches an acceptable target even when the true distribution differs from the empirical one. The decision maker sets the target, or equivalently a tolerated loss of optimality relative to the empirical model, in exchange for robustness. The decision criterion, the "fragility measure", is axiomatized with a representation theorem. Tractable Wasserstein-based models are given for risk-based linear optimization, combinatorial optimization and linear optimization with recourse. Portfolio and network lot-sizing experiments show better out-of-sample performance, which the authors say helps alleviate the "optimizer's curse". — [IDEAS](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html)
- Assumptions (source): The target is set relative to the empirical (sample) model. Wasserstein distance is used for tractable versions. An approximation is given for problems without relatively complete recourse.
- Commentary (M7): This is the primary source for M7's objective, "reach a +5% month with least fragility". It covers combinatorial decisions, so a discrete menu such as none / one / two / ladder with stop and trigger choices is in scope. My inference: unlike a Wasserstein-DRO certificate, the robust satisficing problem stays feasible whenever the target is attainable under the empirical distribution. If the +5% target is not reached even in-sample by any configuration, it is infeasible too. That makes it a diagnostic, not a fix, for the DRO infeasibility already seen.

**V2 [V] Sim, M., Tang, Q., Zhou, M., & Zhu, T. (2025). "The Analytics of Robust Satisficing: Predict, Optimize, Satisfice, Then Fortify." *Operations Research* 73(5), 2708–2728. DOI 10.1287/opre.2023.0199.**
URL: https://ideas.repec.org/a/inm/oropre/v73y2025i5p2708-2728.html (preprint: https://optimization-online.org/wp-content/uploads/2022/06/The_Analytics_of_Robust_Satisficing-1.pdf)
- Summary (source): A prescriptive-analytics approach for when the distribution is ambiguous and regression coefficients are estimated with error. Uncertain parameters are predicted from side information. The method first solves a **residual-based robust satisficing model**, with the target set relative to the predict-then-optimize objective value. It then solves an "estimation-fortified" model that limits the effect of estimation error while keeping similar fragility under a less ambitious target. Statistical justification and tractable models are given for saddle functions, two-stage linear problems and decision-dependent predictions. Wine-portfolio and multiproduct-pricing case studies show higher expected reward and lower risk than predict-then-optimize, especially with limited data. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v73y2025i5p2708-2728.html)
- Assumptions (source): A regression or prediction model of uncertain parameters on covariates, with residuals used to build the empirical distribution. Regression coefficients are subject to estimation error. Tractability is shown for the listed structural classes.
- Commentary (M7): **This is the closest methodological precedent to M7.** "Residual scenarios from the ML forecast plus a satisficing target" is essentially this paper's step 1. Its "fortify" step addresses estimation error in the forecast, which M7 as described does not yet do. M7 adds the discrete stake menu and a scenario-approach certificate. Recommendation (mine): adopt the "fortified" second stage, because with about 34 signal months the regression-coefficient error will dominate.

**V3 [V] Brown, D. B., & Sim, M. (2009). "Satisficing Measures for Analysis of Risky Positions." *Management Science* 55(1), 71–84. DOI 10.1287/mnsc.1080.0929.**
URL: https://ideas.repec.org/a/inm/ormnsc/v55y2009i1p71-84.html
- Summary (source): Introduces satisficing measures, which evaluate financial positions by how well they meet aspiration levels (after Herbert Simon). These measures are dual to classes of risk measures. Aspiration levels such as benchmarks or fixed targets are argued to be easier to specify than risk-tolerance parameters. A class that rewards diversification is proposed, and optimizing it is computationally tractable. It can be read as a robust performance guarantee when the true distribution deviates from the reference. Demonstrated on a portfolio problem against a benchmark. — [IDEAS](https://ideas.repec.org/a/inm/ormnsc/v55y2009i1p71-84.html)
- Assumptions (source): A reference distribution and a fixed target or benchmark. Specific axioms are not listed on the page.
- Commentary (M7): This is the theoretical root of "target first, then minimize fragility". It justifies phrasing the user's +5% monthly goal as an aspiration level rather than a utility.

**V4 [V] Chen, W., & Sim, M. (2009). "Goal-Driven Optimization." *Operations Research* 57(2), 342–357. DOI 10.1287/opre.1080.0570.**
URL: https://ideas.repec.org/a/inm/oropre/v57y2009i2p342-357.html
- Summary (source): A stochastic optimization model for reaching an aspiration level or target with a random objective. It maximizes a "shortfall-aware" criterion that balances the probability of meeting the aspiration level against the expected size of any shortfall. Solved via a small set of CVaR-based stochastic linear problems. A robust-optimization deterministic approximation via SOCPs is also given. Tested on a multiproduct newsvendor. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v57y2009i2p342-357.html)
- Assumptions (source): Random linear objective. Tractability comes from CVaR or SOCP approximations.
- Commentary (M7): An alternative M7 objective that explicitly trades off P(month ≥ +5%) against expected shortfall. It may suit the user's "≥ +5% month" goal more directly than pure fragility.

**V5 [V] Jaillet, P., Qi, J., & Sim, M. (2016). "Routing Optimization Under Uncertainty." *Operations Research* 64(1), 186–200. DOI 10.1287/opre.2015.1462.**
URL: https://ideas.repec.org/a/inm/oropre/v64y2016i1p186-200.html
- Summary (source): All decisions are made before uncertainty is revealed, with the aim of meeting requirements as well as possible. Introduces the Requirements Violation (RV) Index, which captures both how often and how severely requirements are violated. Works with known distributions or partial information such as moments. Exact Benders-decomposition algorithms minimize the RV Index. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v64y2016i1p186-200.html)
- Assumptions (source): Here-and-now decisions, and a requirements (target) structure.
- Commentary (M7): A precedent for minimizing a target-violation index over **discrete or combinatorial** decisions with Benders decomposition. It maps closely to choosing a discrete stake configuration before the month unfolds.

**V6 [V] Ramachandra, A., Rujeerapaiboon, N., & Sim, M. "Robust Conic Satisficing." arXiv:2107.06714 (v4, 27 Jan 2025).**
URL: https://arxiv.org/abs/2107.06714
- Summary (source): Extends robust satisficing (Long et al.) to conic problems with recourse. Gives an exact SDP for a biconvex quadratic evaluation function with quadratic penalty and ellipsoidal support, safe approximations for polyhedral support and penalties, and a "perspective casting" technique for the recourse assumption. In a data-driven portfolio study, robust satisficing solutions significantly outperformed stochastic-optimization models including Markowitz. — [arXiv](https://arxiv.org/abs/2107.06714)
- Assumptions (source): Complete and bounded recourse, which the paper critiques and then removes via perspective casting.
- Commentary (M7): Further portfolio evidence for robust satisficing. Its recourse handling is relevant if M7's second-stake trigger is modelled as recourse.

**V7 [V] Ruan, H., Zhou, S., Chen, Z., & Ho, C. P. (2023). "Robust Satisficing MDPs." *Proc. 40th ICML*, PMLR 202.**
URL: https://proceedings.mlr.press/v202/ruan23a/ruan23a.pdf
- Summary (source): Robust MDPs are argued to be too conservative. Robust satisficing MDPs softly constrain each policy's expected return to meet a user target under transition-kernel ambiguity. Gives a conic reformulation and a first-order primal-dual method. In experiments RSMDPs reach targets well above robust-MDP worst-case returns and scale better than Gurobi. — [PMLR](https://proceedings.mlr.press/v202/ruan23a/ruan23a.pdf)
- Assumptions (source): Finite states and actions, discount factor in (0,1), non-negative rewards, empirical kernel as reference, norm or KL ambiguity, positive target.
- Commentary (M7): A sequential (multi-stage) version. Relevant if the intramonth "second-stake trigger" is modelled as a policy rather than a static choice.

**V8 [V] Xue, Y., Rujeerapaiboon, N., & Sim, M. "Robust Benchmark Satisficing." SSRN abstract 5296720 (working paper, 2025).**
URL: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5296720 (SSRN page did not load. Abstract verified via talk record https://isca.dufe.edu.cn/content_93850.html, DUFE ISCA Forum No. 122, 17 Sep 2025, speaker M. Sim.)
- Summary (source, talk abstract): Chooses options whose expected revenue exceeds a comparator's by a set margin under distributional ambiguity. Extends Long et al. (2023) to benchmark criteria, uses Wasserstein DRO with finite-sample guarantees, and finds an optimal linear transformation of the uncertainty (a determinant-minimization problem) with spectral regularization. In portfolio optimization it consistently outperformed an equal-weighted benchmark. — [DUFE talk page](https://isca.dufe.edu.cn/content_93850.html); title and authors from [SSRN search record](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5296720)
- Assumptions (source): Wasserstein ambiguity. The deviation matrix may be estimated from data.
- Commentary (M7/eval): M7 could compare against a benchmark such as model Z or a passive CNQ hold ("beat model Z by a margin") instead of an absolute +5%. Caveat: I verified the talk abstract, not the paper itself.

**V9 [V] Ma, S., Lu, L., & Long, D. Z. "From Optimization to Satisficing: Robust Screening under Distributional Ambiguity." arXiv:2605.17741 (history: 19 May 2026).**
URL: https://arxiv.org/html/2605.17741
- Summary (source): Single-item selling with an ambiguous buyer valuation distribution in a Wasserstein ball. Robust satisficing, meaning reach a revenue target while minimizing worst-case shortfall, gives randomized pricing as optimal. It can improve out-of-sample revenue with positively skewed valuations. Its literature review cites robust satisficing applied to portfolio problems (Xue et al. 2025; Wang et al. 2025). — [arXiv](https://arxiv.org/html/2605.17741)
- Assumptions (source): Wasserstein ball around a reference distribution.
- Commentary: Not finance. It is included as the most recent (2026) evidence of the literature's direction and because it points to 2025 portfolio applications. I could not verify Wang et al. 2025 directly (see Gaps).

### Inferences
- The robust satisficing literature already covers portfolios, prediction residuals and recourse. M7's satisficing component therefore uses existing published machinery and does not create a new method.
- With the discrete menu (none / one / two / ladder × stop × trigger), the M7 MIP is small. V1 states that tractable models exist for combinatorial problems, and V5 shows Benders methods for discrete target-violation problems.
- Possible failure mode (my inference): if no stake configuration reaches +5% on the empirical residual distribution in a given month, robust satisficing returns no target-attaining solution. The model should then default to "no trade". That is consistent with the user's goals, which concern months with trades.

### Gaps
- I could not verify "Wang et al. 2025" (robust satisficing in portfolio construction, cited in V9) or any robust-satisficing inventory paper by title.
- The term "fortified decisions" was verified only through V2's title and abstract. No standalone "fortified" paper was found.

---

## Q2. Distributionally robust optimization (DRO), contextual and residual DRO, DRO chance constraints

### Takeaway
Wasserstein DRO (V10, V11, V12) and its chance-constrained versions (V15, V16) are mature. Chance-constrained Wasserstein DRO reformulates to **mixed-integer** programs, which matches M7's MIP structure. Residual-based DRO with covariates (V14) and conditional or OT-robust portfolio DRO (V17) are the closest prior work on "scenarios from the ML forecast's residuals".

### Cited Findings (ledger entries)

**V10 [V] Mohajerin Esfahani, P., & Kuhn, D. "Data-driven Distributionally Robust Optimization Using the Wasserstein Metric: Performance Guarantees and Tractable Reformulations." arXiv:1505.05116 (v2, Sep 2016).** Published version: *Mathematical Programming* (2018) (journal detail not shown on visited page).
URL: https://arxiv.org/abs/1505.05116v2
- Summary (source): The distribution is known only through finite training data. A Wasserstein ball is centred on the empirical distribution, and decisions perform best against the worst case in the ball. Under mild assumptions the problems reduce to finite convex programs, often LPs. Measure-concentration results give finite-sample performance guarantees. Illustrated with mean-risk portfolio optimization. — [arXiv](https://arxiv.org/abs/1505.05116v2)
- Assumptions (source): i.i.d. training data (via measure concentration) and "mild assumptions" not detailed in the abstract.
- Commentary (M7): This is the base of the user's earlier Wasserstein "adversary certificate", which was infeasible. Robust satisficing (V1) uses the same metric but inverts the problem: fix the target and minimize the needed robustness, instead of fixing the radius.

**V11 [V] Gao, R., & Kleywegt, A. J. "Distributionally Robust Stochastic Optimization with Wasserstein Distance." arXiv:1604.02199 (v3, Apr 2022); *Mathematics of Operations Research* 48(2), 603–655 (2023).**
URL: https://arxiv.org/abs/1604.02199v3; journal record https://ideas.repec.org/a/inm/ormoor/v48y2023i2p603-655.html (seen in search)
- Summary (source): Argues ambiguity sets should suit the application. Wasserstein balls give more reasonable worst-case distributions and a tractable worst-case expectation. Strong duality holds in very general settings. Worst-case distributions exist if and only if conditions on the objective's growth rate hold, and they have a concise structure. Data-driven DRO can be approximated arbitrarily well by robust optimization. — [arXiv](https://arxiv.org/abs/1604.02199v3)
- Assumptions (source): A Wasserstein ball around a nominal distribution. Existence depends on the objective's growth rate.
- Commentary (M7): The worst-case distribution structure (a few shifted atoms) explains why a stop-loss-heavy two-stake payoff, which is piecewise linear with a large left jump, gives very pessimistic worst cases.

**V12 [V] Kuhn, D., Shafiee, S., & Wiesemann, W. (2025). "Distributionally Robust Optimization." *Acta Numerica* 34, 579–804. arXiv:2411.02549.**
URL: https://arxiv.org/abs/2411.02549
- Summary (source): A unified, self-contained survey of DRO: ambiguity sets of distributions consistent with the information available, worst-case decisions, and links to regularization and adversarial training. — [arXiv](https://arxiv.org/abs/2411.02549)
- Assumptions: Survey.
- Commentary: The reference survey for choosing among ambiguity sets for M7's scenario generator.

**V13 [V] Bertsimas, D., & Kallus, N. (2020). "From Predictive to Prescriptive Analytics." *Management Science* 66(3), 1025–1044. arXiv:1402.5481.**
URL: https://arxiv.org/abs/1402.5481; journal record https://ideas.repec.org/a/inm/ormnsc/v66y2020i3p1025-1044.html (seen in search)
- Summary (source): Prescribes decisions from auxiliary covariates using local-regression, CART and random-forest weightings to solve conditional stochastic optimization. Introduces the "coefficient of prescriptiveness", an R²-like metric. Tractability and asymptotic optimality hold even for non-i.i.d. or censored data. Reports an 88% improvement on the prescriptiveness metric in a media-distribution inventory case. — [arXiv](https://arxiv.org/abs/1402.5481)
- Assumptions (source): Unknown joint distribution learned from data. Non-i.i.d. data allowed under their conditions.
- Commentary (M7 and evaluation): An alternative scenario generator (weighted nearest-neighbour months instead of residuals). **The coefficient of prescriptiveness is a directly usable evaluation metric for all seven models**: how much better the conditional decision does than the unconditional model-Z decision.

**V14 [V] Kannan, R., Bayraksan, G., & Luedtke, J. R. "Residuals-based distributionally robust optimization with covariate information." arXiv:2012.01088 (v2, May 2022); *Mathematical Programming* (online Sep 2023; volume/pages not shown on visited page).**
URL: https://arxiv.org/abs/2012.01088v2; venue: https://www.osti.gov/biblio/2377330
- Summary (source): Combines an ML prediction model with DRO under "limited joint observations of uncertain parameters and covariates". Studies asymptotic and finite-sample properties under Wasserstein, sample-robust and phi-divergence ambiguity sets, and uses cross-validation to size them. Helps with limited data even when the prediction model is misspecified. — [arXiv](https://arxiv.org/abs/2012.01088v2); venue per [OSTI](https://www.osti.gov/biblio/2377330)
- Assumptions (source abstract): Not detailed on the page. The title and framework indicate residuals of a regression model are added to the point prediction. My understanding of an additive-error model is not confirmed from the page.
- Commentary (M7): **The direct source for M7's "scenarios from the ML forecast's residuals"**. Its cross-validated radius selection is the principled way to tune M7's robustness. Note (mine): pooling residuals across 25 peer series ("whole daily panel") assumes exchangeability of residuals across series, which needs testing.

**V15 [V] Xie, W. (2021). "On distributionally robust chance constrained programs with Wasserstein distance." *Mathematical Programming*, pp. 115–155. DOI 10.1007/s10107-019-01445-5 (volume not shown on visited page).**
URL: https://academicnewsletter.sufe.edu.cn/info/397181
- Summary (source): A DR chance-constrained program over a Wasserstein ball around the empirical distribution can be rewritten as a CVaR-constrained problem with tight inner and outer approximations. With a bounded feasible region it becomes a big-M mixed-integer program. For pure binary decisions, a big-M-free submodular formulation is solvable by branch-and-cut. — [record](https://academicnewsletter.sufe.edu.cn/info/397181)
- Assumptions (source): Bounded feasible region (MIP), pure binary decisions (big-M-free form).
- Commentary (M7): The exact tool if M7's "P(month < −10%) ≤ α" is imposed as a DR chance constraint rather than certified afterwards. With binary stake choices, the submodular branch-and-cut applies.

**V16 [V] Chen, Z., Kuhn, D., & Wiesemann, W. "Data-Driven Chance Constrained Programs over Wasserstein Balls." arXiv:1809.00210 (v3, May 2022); *Operations Research* 72(1), 410–424 (2024).**
URL: https://arxiv.org/abs/1809.00210v3; journal record https://econpapers.repec.org/RePEc:inm:oropre:v:72:y:2024:i:1:p:410-424 (seen in search)
- Summary (source): Exact deterministic reformulation of individual chance constraints, and of joint chance constraints with right-hand-side uncertainty, over Wasserstein balls as a mixed-integer conic program. With 1-norm or ∞-norm balls it is a MILP. — [arXiv](https://arxiv.org/abs/1809.00210v3)
- Assumptions (source): Wasserstein ball. The joint case requires RHS uncertainty.
- Commentary (M7): Confirms M7 can stay a MILP if the loss chance constraint is enforced in DR form.

**V17 [V] Shapiro, A., Zhou, E., & Lin, Y. "Bayesian Distributionally Robust Optimization." Optimization Online (Dec 2021, updated Feb 2023); *SIAM J. Optimization* (2023) per dblp record seen in search.**
URL: https://optimization-online.org/2021/12/8729/
- Summary (source): The distribution belongs to a parametric family with an unknown parameter. The posterior is computed and the ambiguity set is centred on the parametric reference. Posterior consistency gives convergence of values and solutions. Compared against KL-DRO, Wasserstein-DRO and Bayesian risk optimization, with the choice among them stated as an open question. — [Optimization Online](https://optimization-online.org/2021/12/8729/)
- Assumptions (source): A parametric family, and simpler consistency conditions than classical Bayesian theory.
- Commentary (M7): An option for 34 months: put a prior over the monthly crash probability (for example, a beta-binomial model of sector slides) instead of relying on raw residuals.

**V18 [V] Nguyen, V. A., Zhang, F., Wang, S., Blanchet, J., Delage, E., & Ye, Y. "Robustifying Conditional Portfolio Decisions via Optimal Transport." arXiv:2103.16451 (v3, Apr 2024).**
URL: https://arxiv.org/abs/2103.16451
- Summary (source): Portfolio selection conditional on side information. Minimizes the worst-case conditional risk-return trade-off over an optimal-transport ambiguity set on the joint covariate-return distribution. Reduces to finite-dimensional programs, and to SOCP or SDP under mean-variance or mean-CVaR. Outperforms benchmarks on US equities. — [arXiv](https://arxiv.org/abs/2103.16451)
- Assumptions (source): Observed side information. OT ambiguity on the joint distribution.
- Commentary (M7): The closest finance paper to "contextual DRO for trading decisions". It uses continuous weights rather than discrete stake menus and no satisficing target.

**V19 [V] Swain, P., & Ojha, A. K. "Robust Portfolio Optimization under Ambiguous Chance Constraints." arXiv:2311.04598 (venue not stated).**
URL: https://arxiv.org/pdf/2311.04598
- Summary (source): The portfolio must reach a target return τ with probability ≥ β under partially known distributions (mean bounds, and optionally standard deviations). Convex safe approximations come from generating functions, giving tractable QP or QCQP robust counterparts. — [arXiv PDF](https://arxiv.org/pdf/2311.04598)
- Assumptions (source): Bounded means and known standard deviations in the second family.
- Commentary: A minor paper. It shows the "target return with probability" formulation is common, but it is moment-based, not satisficing.

**V20 [V] Bonami, P., & Lejeune, M. A. (2009). "An Exact Solution Approach for Portfolio Optimization Problems Under Stochastic and Integer Constraints." *Operations Research* 57(3), 650–670. DOI 10.1287/opre.1080.0599.**
URL: https://ideas.repec.org/a/inm/oropre/v57y2009i3p650-670.html
- Summary (source): Markowitz with uncertain expected returns plus a probabilistic constraint to hit a target return with high confidence. Integer variables model trading rules such as minimum positions, lots and sectors. An exact nonlinear branch-and-bound in Bonmin solves up to 200 assets. — [IDEAS](https://ideas.repec.org/a/inm/oropre/v57y2009i3p650-670.html)
- Assumptions (source): Distributions for which the deterministic equivalents are SOCPs.
- Commentary (M7): The closest prior example of a **mixed-integer, target-return chance-constrained** trading problem, which matches M7's integer stake menu. It is not data-driven or distributionally robust and gives no certificate.

### Inferences
- If M7 enforces the −10% loss limit as a constraint, the DR chance-constrained MILPs of V15 and V16 are off-the-shelf. If M7 only certifies it afterwards, the scenario approach (Q3) is the tool. The two should not be confused. A DR chance constraint shapes the decision, while a scenario certificate evaluates it.
- The user's earlier Wasserstein-DRO infeasibility is consistent with V11's worst-case structure (my inference). With fixed $1,000 stakes and a 10–15% stop, the adversary only needs to move a little probability mass to the "both stakes stopped" atom to break any loss-probability constraint at small α.

### Gaps
- I did not verify the Kuhn et al. 2019 Wasserstein DRO tutorial (INFORMS TutORials) by record. V12 supersedes it as the survey.
- Published volume and page numbers for V10, V14, V15 and V17 were not shown on the pages visited.

---

## Q3. Scenario approach (Campi–Garatti) and its use for a P(month < −10%) certificate

### Takeaway
The scenario approach gives distribution-free bounds on the probability that a data-driven decision is violated, assuming **i.i.d. scenarios**. The a-posteriori "wait-and-judge" and "risk-and-complexity" results tie the bound to the number of support scenarios (complexity). These now extend to **non-convex** decisions (Garatti–Campi 2025), which covers M7's discrete menu. Finance applications exist (Calafiore 2013, 2017: portfolios with a guaranteed shortfall probability). With only about 34 independent months, though, the certificate is necessarily weak.

### Cited Findings (ledger entries)

**V21 [V] Calafiore, G. C., & Campi, M. C. (2006). "The scenario approach to robust control design." *IEEE Transactions on Automatic Control* 51(5), 742–753. DOI 10.1109/TAC.2006.875041.**
URL: https://iris.polito.it/handle/11583/1398197
- Summary (source): Robust control problems (linear objective, convex parameter-dependent constraints, including NP-hard LMI problems) are approximated by sampling constraints into a "scenario problem". Its solution violates a shrinking fraction of constraints as samples grow. An explicit bound on the sample size needed for a given probabilistic robustness is given, making such problems polynomial-time in a risk-adjusted sense. — [IRIS PoliTo](https://iris.polito.it/handle/11583/1398197)
- Assumptions (source): Convex constraints, linear objective, randomly sampled constraints.
- Commentary (M7): The origin of the certificate idea.

**V22 [V] Campi, M. C., & Garatti, S. (2008). "The Exact Feasibility of Randomized Solutions of Uncertain Convex Programs." *SIAM Journal on Optimization* 19(3), 1211–1230.**
URL: https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf (journal details from my knowledge, not printed on the fetched excerpt, so flagged)
- Summary (source): For N i.i.d. sampled constraints and d decision variables, P^N{V(x*_N) > ε} ≤ Σ_{i=0}^{d−1} C(N,i) ε^i (1−ε)^{N−i}, with equality for "fully-supported" problems. The bound is therefore tight. — [PDF](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf)
- Assumptions (source): Convex closed constraint sets, linear objective, every instance feasible with existing unique solutions (tie-break rules relax this), and **independent** samples from P.
- Commentary (M7): Gives the a-priori certificate. See the numeric illustration under Inferences.

**V23 [V] Campi, M. C., & Garatti, S. (2018). "Wait-and-judge scenario optimization." *Mathematical Programming, Ser. B* 167, 155–189. DOI 10.1007/s10107-016-1056-9.**
URL: https://academicnewsletter.sufe.edu.cn/info/397778; PDF https://garatti.faculty.polimi.it/Publications/Journals/2018_Campi_Garatti.pdf (volume and pages from search-result title)
- Summary (source): Convex problems with probabilistically described uncertain constraints. Instead of tying robustness to the number of variables, robustness is judged after solving by counting the actual support constraints k. Observing k support constraints gives conclusions similar to a problem of dimension k from the start, which yields much better evaluations. — [record](https://academicnewsletter.sufe.edu.cn/info/397778)
- Assumptions (source): Convexity. The i.i.d. and non-degeneracy conditions are in the full paper, not the abstract.
- Commentary (M7): The "wait-and-judge" certificate M7 proposes. It needs the support-scenario count of M7's solution.

**V24 [V] Garatti, S., & Campi, M. C. (2022). "Risk and complexity in scenario optimization." *Mathematical Programming*, 243–279. DOI 10.1007/s10107-019-01446-4 (volume not shown on visited page).**
URL: https://academicnewsletter.sufe.edu.cn/info/397035; PDF https://marco-campi.unibs.it/pdf-pszip/MP-risk-complexity.pdf
- Summary (source): Studies the joint distribution of the risk of failing to achieve performance or violating constraints and the solution's "complexity". It is concentrated, so complexity gives tight risk judgements. Requires no knowledge of the problem or distribution beyond the scenarios. — [record](https://academicnewsletter.sufe.edu.cn/info/397035)
- Assumptions (source): Distribution-free. The convexity scope is not stated in the abstract.
- Commentary (M7): Gives **two-sided** risk bounds (upper and lower), which is useful for reporting a credible interval on P(month < −10%) rather than only an upper bound.

**V25 [V] Garatti, S., & Campi, M. C. (2025). "Non-convex scenario optimization." *Mathematical Programming*, 557–608. DOI 10.1007/s10107-024-02074-3.**
URL: https://academicnewsletter.sufe.edu.cn/info/395920; PDF https://marco-campi.unibs.it/pdf-pszip/2023-Nonconvex-MP.pdf
- Summary (source): Most scenario results "stand on the assumption of convexity". This paper shows the wait-and-judge achievements still hold in non-convex settings and extends them to data-driven decision-making generally. — [record](https://academicnewsletter.sufe.edu.cn/info/395920)
- Assumptions (source): Convexity removed. Sampling conditions are in the full paper.
- Commentary (M7): **Required for M7.** The stake menu is discrete and non-convex, so the convex results in V22–V23 do not apply directly. V25, via compression-set or complexity arguments, is the correct theorem to cite.

**V26 [V] Carè, A., Garatti, S., & Campi, M. C. (2019). "The wait-and-judge scenario approach applied to antenna array design." *Computational Management Science* 16(3), 481–499. DOI 10.1007/s10287-019-00345-5.**
URL: https://ideas.repec.org/a/spr/comgts/v16y2019i3d10.1007_s10287-019-00345-5.html
- Summary (source): Shows wait-and-judge for min–max sample-based design. Risk is assessed by the number of support scenarios rather than variables. — [IDEAS](https://ideas.repec.org/a/spr/comgts/v16y2019i3d10.1007_s10287-019-00345-5.html)
- Assumptions (source): Convex min–max.
- Commentary: A worked application template for computing the wait-and-judge ε from support-scenario counts.

**V27 [V] Calafiore, G. C. (2013). "Direct data-driven portfolio optimization with guaranteed shortfall probability." *Automatica* 49, 370–380. DOI 10.1016/j.automatica.2012.11.012.**
URL: https://iris.polito.it/handle/11583/2503507
- Summary (source): Computes portfolios directly from historical return data through a sequence of convex programs (typically LPs), without modelling the distribution. The resulting portfolios have shortfall no larger than a level set in advance, assuming market efficiency (as stated) and no assumption on the joint return distribution. — [IRIS PoliTo](https://iris.polito.it/handle/11583/2503507)
- Assumptions (source): Historical samples treated as random draws. The abstract wording says "expected shortfall" while the title says "shortfall probability", so check the full text.
- Commentary (M7): **The closest finance precedent for M7's certificate.** It already uses scenario-type guarantees on a portfolio shortfall probability. Differences: continuous weights, no satisficing target, no forecast residuals, no discrete stake menu.

**V28 [V] Calafiore, G. C. (2017). "Scenario Optimization Methods in Portfolio Analysis and Design." In Consigli, Kuhn & Brandimarte (eds.), *Optimal Financial Decision Making under Uncertainty*, ISOR vol. 245, Springer, pp. 55–87.**
URL: https://link.springer.com/chapter/10.1007/978-3-319-41613-7_3
- Summary (source): Data-driven estimation and optimization of portfolio risk statistics (for example VaR) from scenario samples with an "out-of-sample reliability tag". Extends to choosing weights under a required shortfall probability, single- and multi-period, via random convex programming, and to robust mean-variance. — [Springer](https://link.springer.com/chapter/10.1007/978-3-319-41613-7_3)
- Assumptions (source): A scenario-generation oracle. The bound form is not shown on the page.
- Commentary (M7): Confirms that "scenario certificate on a portfolio loss probability" is published practice in finance. M7's certificate is therefore an application, not a new method.

### Inferences
- **Numeric illustration (my computation with the V22 binomial bound, 95% confidence, β = 0.05).** With N = 34 independent monthly scenarios and zero violations, the smallest certifiable ε is about **8.4%** for k = 1 support scenario, 13.2% for k = 2, 17.4% for k = 3 and 24.9% for k = 5. With N = 100 these are 3.0%, 4.7%, 6.2% and 8.9%. With N = 500 they are 0.6%, 1.0%, 1.3% and 1.8%. So with real monthly data alone, M7 cannot certify P(month < −10%) below about 8% even in the best case. That is roughly one bad month per year, close to the "at most two losing months" goal and not tighter. (The wait-and-judge bound in V23 is a little looser than this a-priori formula at the same k.)
- **i.i.d. caveat (important, my inference).** If scenarios are generated from forecast residuals across the 25-series daily panel, N becomes large and the certificate tightens. But the guarantee then holds for the **residual-model distribution**, not the true distribution of CNQ months. Overlapping or panel scenarios are not independent, and sector slides are common shocks across the 25 peers. Reported honestly, the certificate is model-conditional. Only the monthly-outcome version (N ≈ 34 in development, about 30 held out) is distribution-free.
- Because M7 picks from a **finite menu** of configurations, a simpler alternative to V25 is an exact binomial (Clopper–Pearson) bound on each configuration's empirical loss frequency with a Bonferroni or Holm correction over the menu (V45). I have not verified a paper that frames it this way for trading.

### Gaps
- I saw Campi, Garatti & Ramponi (2018, IEEE TAC, "general scenario theory") only as a search-hit PDF link and did not open its abstract, so it is not in the ledger.
- The Campi & Garatti SIAM book "Introduction to the Scenario Approach" (2018) appeared only as a search hit and is not verified.
- I did not find a paper applying wait-and-judge or non-convex scenario theory to a trading strategy's monthly loss probability (see Q7).

---

## Q4. Stochastic dominance constraints, goal-based investing, quantile hedging

### Takeaway
These are the classical "reach a goal or avoid a bad outcome" formulations. Browne (1999) and Föllmer–Leukert (1999) maximize the probability of reaching a target, and their optimal policies are digital-option-like. That is a structural reason why a ~90% win, rare-large-loss profile (model Z) arises naturally when the goal is probability-of-success. Dentcheva–Ruszczyński provide a dominance-constraint alternative to a single loss-probability constraint.

### Cited Findings (ledger entries)

**V29 [V] Dentcheva, D., & Ruszczyński, A. "Optimization with stochastic dominance constraints." *SIAM Journal on Optimization* 14(2), 548–566. DOI 10.1137/S1052623402420528.** (The visited page lists the year as 2004. The paper is commonly cited as 2003. Discrepancy flagged.)
URL: https://researchwith.stevens.edu/en/publications/optimization-with-stochastic-dominance-constraints/
- Summary (source): Stochastic optimization with stochastic dominance constraints. Optimality conditions and duality are derived, and the Lagrange multipliers of dominance constraints are "concave nondecreasing utility functions". Illustrated with portfolio optimization. — [Stevens](https://researchwith.stevens.edu/en/publications/optimization-with-stochastic-dominance-constraints/)
- Assumptions: Not stated on the page.
- Commentary (M7): An alternative to "P(month < −10%) ≤ α": require M7's monthly P&L to second-order dominate model Z's. This controls the whole left tail, not one quantile.

**V30 [V] Dentcheva, D., & Ruszczyński, A. (2006). "Portfolio optimization with stochastic dominance constraints." *Journal of Banking & Finance* 30(2), 433–451.**
URL: https://ideas.repec.org/a/eee/jbfina/v30y2006i2p433-451.html
- Summary (source): A portfolio model from finitely many assets with discrete joint returns, imposing stochastic dominance constraints on portfolio return. Gives optimality and duality theory and equivalent utility-based models, with a numerical illustration. — [IDEAS](https://ideas.repec.org/a/eee/jbfina/v30y2006i2p433-451.html)
- Assumptions (source): Finite assets, discrete (scenario) joint distribution.
- Commentary (M7): The discrete-scenario setting matches M7's scenario set, so an SSD constraint relative to a benchmark is LP-representable.

**V31 [V] Browne, S. (1999). "Reaching goals by a deadline: digital options and continuous-time active portfolio management." *Advances in Applied Probability* 31(2), 551–577. DOI 10.1239/aap/1029955147.**
URL: https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A
- Summary (source): Finds the policy maximizing the probability of reaching a target wealth by a fixed deadline with n stocks and a risk-free asset. It extends to external income and beating a stochastic benchmark. For one stock with constant coefficients the optimal policy is drift-independent and equivalent to buying a European digital option. — [Cambridge](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)
- Assumptions (source): Continuous time, fixed deadline, continuous reallocation, constant coefficients in the special case.
- Commentary (M7 and evaluation): Theory warns that maximizing P(reach +5%) produces digital-like payoffs with rare large losses, which is exactly model Z's failure mode. M7's −10% loss certificate is the needed counterweight. M7 cannot rebalance continuously because stakes are fixed at $1,000.

**V32 [V] Das, S., Markowitz, H., Scheid, J., & Statman, M. (2010). "Portfolio Optimization with Mental Accounts." *Journal of Financial and Quantitative Analysis* 45(2), 311–334.**
URL: https://ideas.repec.org/a/cup/jfinqa/v45y2010i02p311-334_00.html
- Summary (source): Combines mean-variance theory and behavioural portfolio theory. Each mental account has a threshold, and risk is the probability of falling short of it. Mean-variance, mental accounting and VaR risk management are shown to be mathematically equivalent. The aggregate portfolio is mean-variance efficient when short selling is allowed. — [IDEAS](https://ideas.repec.org/a/cup/jfinqa/v45y2010i02p311-334_00.html)
- Assumptions (source): Threshold per account, shortfall-probability risk, short selling allowed at the aggregate level.
- Commentary (M7): A goal-based precedent for phrasing "≥ +5% month, never worse than −10%" as threshold-probability constraints.

**V33 [V] Föllmer, H., & Leukert, P. (1999). "Quantile hedging." *Finance and Stochastics* 3(3), 251–273.**
URL: https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html
- Summary (source): In incomplete markets superhedging may need large capital. The paper studies hedges that succeed with high probability rather than certainty when capital is limited. Keywords include the Neyman–Pearson lemma and VaR. — [IDEAS](https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html)
- Assumptions: Not stated on the page beyond the market setting.
- Commentary (M7): The "success with high probability under capital limit" idea is the probabilistic dual of M7. With a fixed $2,000 maximum stake, M7 maximizes the success set subject to the capital limit, as quantile hedging does.

### Inferences
- V31 and V33 (probability-of-success objectives produce digital payoffs) suggest any M7 objective based purely on P(≥ +5%) will push toward model Z-like payoffs. The fragility objective (V1) or the shortfall-aware objective (V4) should penalize shortfall size, not only its probability.

### Gaps
- I did not verify Das et al. (2018/2020) on dynamic goal-based wealth management by record.

---

## Q5. Decision-focused learning (DFL)

### Takeaway
DFL trains the forecaster on the downstream decision loss. For M7, the alternative to "fit the forecast, then take residual scenarios" is training the forecast directly on the stake-menu decision regret. The JAIR survey benchmarks 11 methods and is the best entry point. SPO+ needs a linear objective, which a discrete menu with stop-loss payoffs is not.

### Cited Findings (ledger entries)

**V34 [V] Elmachtoub, A. N., & Grigas, P. "Smart 'Predict, then Optimize'." *Management Science* 68. DOI 10.1287/mnsc.2020.3922.** (The visited page lists the year as 2017 and no pages. The DOI suggests a 2020 acceptance. Verify the year and pages.)
URL: https://ieor.berkeley.edu/publication/smart-predict-then-optimize-2/
- Summary (source): The SPO loss measures the decision error a prediction induces. SPO+ is a convex surrogate from duality and is statistically consistent under mild conditions. Shortest-path and portfolio experiments improve on standard approaches, especially under misspecification. — [Berkeley IEOR](https://ieor.berkeley.edu/publication/smart-predict-then-optimize-2/)
- Assumptions (source): Linear objective. Polyhedral, convex or mixed-integer feasible sets.
- Commentary (M7): The ML forecast in M7 could be trained with SPO+ only if the stake menu is cast with a linear objective in predicted returns. Stop-loss payoffs are non-linear, so DFL methods for non-linear decisions are needed instead (V35).

**V35 [V] Mandi, J., Kotary, J., Berden, S., Mulamba, M., Bucarey, V., Guns, T., & Fioretto, F. (2024). "Decision-Focused Learning: Foundations, State of the Art, Benchmark and Future Opportunities." *Journal of Artificial Intelligence Research* 81, 1623–1701. DOI 10.1613/jair.1.15320.**
URL: https://arxiv.org/abs/2307.13565v4
- Summary (source): Reviews DFL, which trains ML models end-to-end with constrained optimization. Analyses gradient-based and gradient-free methods and benchmarks 11 methods on 7 problems, with public code. — [arXiv](https://arxiv.org/abs/2307.13565v4)
- Assumptions: Survey.
- Commentary: The reference for choosing a DFL method if M7's forecaster is trained on decision regret.

**V36 [V] Donti, P. L., Amos, B., & Kolter, J. Z. "Task-based End-to-end Model Learning in Stochastic Optimization." arXiv:1703.04529 (NeurIPS 2017 per proceedings records seen in search).**
URL: https://arxiv.org/abs/1703.04529
- Summary (source): Trains probabilistic models end-to-end on the task-based objective in stochastic programming. On inventory, grid scheduling and energy-storage arbitrage, it beats traditional modelling and black-box policy optimization. — [arXiv](https://arxiv.org/abs/1703.04529)
- Assumptions: Not stated beyond the stochastic-programming setting.
- Commentary (M7): The probabilistic, scenario-producing version of DFL. This is what M7 needs, because M7 consumes a scenario distribution rather than a point forecast.

### Inferences
- With about 34 signal months, end-to-end DFL is at high risk of overfitting (my inference). V2's residual-plus-fortify route is more data-efficient, since it trains the forecast on the panel and then robustifies.

### Gaps
- No DFL paper on trading with stop-loss or discrete stake decisions was verified.

---

## Q6. Evaluation under multiple testing and small samples (applies to all seven models)

### Takeaway
With about 570 logged trials and about 34 development months, the standard toolkit is: (i) the Deflated Sharpe Ratio with the trial count, (ii) PBO via CSCV, (iii) White's Reality Check, Hansen's SPA or Romano–Wolf stepdown against the model-Z benchmark with stationary-bootstrap resampling, (iv) Holm or FDR-type control across the goal metrics, and (v) the t > 3 hurdle of Harvey–Liu–Zhu. For any early-warning or "skip-month" signal, use decision curves (net benefit) rather than AUC alone.

### Cited Findings (ledger entries)

**V37 [V] Bailey, D. H., & López de Prado, M. (2014). "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality." *Journal of Portfolio Management* 40(5), 94–107.**
URL: https://papers.ssrn.com/abstract=2460551
- Summary (source): Testing many strategy variants and reporting only favourable outcomes inflates performance. The DSR adjusts the Sharpe ratio for selection bias from multiple testing and for non-normal returns, helping separate real findings from flukes. — [SSRN](https://papers.ssrn.com/abstract=2460551)
- Assumptions (source/implicit): The number of trials is known or estimable. Non-normality inflates the SR.
- Commentary (evaluation): Use the ledger count (about 570, or the effective number of independent trials after clustering correlated configurations) as the DSR trial number. Note (mine): the user's goals are win rate and monthly sums, not Sharpe. The DSR logic of an expected-maximum-under-null correction should be applied to whichever statistic is selected on.

**V38 [V] Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). "The probability of backtest overfitting." *Journal of Computational Finance* 20(4), 39–69. DOI 10.21314/JCF.2016.322.**
URL: https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting
- Summary (source): Standard hold-out is unreliable for investment backtests. Proposes a framework for estimating PBO, implemented as CSCV (combinatorially symmetric cross-validation), which is model-free and nonparametric and gives reasonable PBO estimates in examples. — [Risk.net](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting)
- Assumptions (source): Model-free. Needs the performance matrix of all trials (trials × time blocks).
- Commentary (evaluation): Directly applicable. Split the 34 development months into S blocks (for example 8 or 10) and compute PBO across the roughly 570 configurations. With 34 months the blocks are small, so PBO will be noisy, and that should be reported.

**V39 [V] White, H. (2000). "A Reality Check for Data Snooping." *Econometrica* 68(5), 1097–1126. DOI 10.1111/1468-0262.00152.**
URL: https://www.econometricsociety.org/publications/econometrica/2000/09/01/reality-check-data-snooping
- Summary (source): Data snooping (reusing the same data for model selection) is hard to avoid with a single time series. Provides a procedure to test whether the best model from a specification search has no predictive advantage over a benchmark. — [Econometric Society](https://www.econometricsociety.org/publications/econometrica/2000/09/01/reality-check-data-snooping)
- Assumptions: Not listed on the page. Setting: many models compared with one benchmark on one history.
- Commentary (evaluation): Null hypothesis "the best of the 7 models (or the 570 configurations) beats model Z by nothing". This is the right null for the user's question.

**V40 [V] Hansen, P. R. (2005). "A Test for Superior Predictive Ability." *Journal of Business & Economic Statistics* 23(4), 365–380. DOI 10.1198/073500105000000063.** (The author name was not displayed on the visited record. The attribution is standard.)
URL: https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc
- Summary (source, truncated abstract): Proposes a test for superior predictive ability that compares favourably to the Reality Check. It is more powerful and less sensitive to poor and irrelevant alternatives. The references include the stationary bootstrap. — [Scilit](https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc)
- Assumptions: Not stated on the page.
- Commentary (evaluation): Prefer SPA to RC because hundreds of the 570 configurations are poor or irrelevant variants that would dilute RC's power.

**V41 [V] Romano, J. P., & Wolf, M. (2005). "Stepwise Multiple Testing as Formalized Data Snooping." *Econometrica* 73(4), 1237–1282. DOI 10.1111/j.1468-0262.2005.00615.x.**
URL: https://www.econometricsociety.org/publications/econometrica/browse/2005/07/01/stepwise-multiple-testing-formalized-data-snooping
- Summary (source): A stepwise procedure asymptotically controlling the FWER when comparing several strategies with a benchmark. It is more powerful than single-step methods, implicitly uses dependence among statistics, and studentization is recommended. — [Econometric Society](https://www.econometricsociety.org/publications/econometrica/browse/2005/07/01/stepwise-multiple-testing-formalized-data-snooping)
- Assumptions (source): Asymptotic validity. The visited page does not mention the bootstrap, though the method is commonly implemented with one.
- Commentary (evaluation): Identifies which of the 7 models beat model Z, not only whether the best one does.

**V42 [V] Politis, D. N., & Romano, J. P. (1994). "The Stationary Bootstrap." *Journal of the American Statistical Association* (vol. 89, pp. ~1303–1313; only the end page 1313 shown on visited record).**
URL: https://gnosis.library.ucy.ac.cy/handle/7/57533
- Summary (source): Resampling for weakly dependent stationary data using blocks of geometrically distributed random length, so the pseudo-series is stationary. Gives consistency and weak convergence. — [UCY repository](https://gnosis.library.ucy.ac.cy/handle/7/57533)
- Assumptions (source): Stationary, weakly dependent data.
- Commentary (evaluation): The resampling engine for RC, SPA and Romano–Wolf on monthly or daily strategy P&L. Caveat (mine): 2020–2023 includes the COVID crash and the 2022 energy spike, so stationarity is questionable, and that should be acknowledged.

**V43 [V] Harvey, C. R., Liu, Y., & Zhu, H. (2016). "... and the Cross-Section of Expected Returns." *Review of Financial Studies* 29(1), 5–68. DOI 10.1093/rfs/hhv059.**
URL: https://nber.org/papers/w20592
- Summary (source): With hundreds of factors tested, usual significance cutoffs fail. A multiple-testing framework tracks the hurdle over time, handles correlated tests and missing data, and recommends "a t-ratio greater than 3.0" for new factors. Many published findings are likely false. — [NBER](https://nber.org/papers/w20592)
- Assumptions (source): Correlated tests, with a count of tests that includes unpublished ones.
- Commentary (evaluation): A quick heuristic for a 570-trial programme: require t > 3 on per-trade or per-month mean return before declaring a model better than model Z.

**V44 [V] Barras, L., Scaillet, O., & Wermers, R. (2010). "False Discoveries in Mutual Fund Performance: Measuring Luck in Estimated Alphas." *Journal of Finance* 65(1), 179–216.**
URL: https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html
- Summary (source): Uses the false discovery rate to separate luck from skill and classify funds as unskilled, zero-alpha or skilled. It accommodates correlated alphas. About 75% of funds have zero alpha after expenses, and skilled funds nearly vanished by 2006. — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html)
- Assumptions (source): Cross-fund dependence accommodated. Net-of-expense alphas.
- Commentary (evaluation): The FDR template for finance. It estimates the share of the 570 configurations that are truly "zero-edge" over model Z.

**V45 [V] Holm, S. (1979). "A Simple Sequentially Rejective Multiple Test Procedure." *Scandinavian Journal of Statistics* 6(2), 65–70.**
URL: https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979
- Summary (source): A step-by-step rejective procedure that controls the Type I error at the stated level whatever hypotheses are true. Power and uses are discussed. — [BibBase](https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979)
- Assumptions: None beyond valid individual p-values (no dependence assumption).
- Commentary (evaluation): Use across the user's several goals (profit ≥ 1%, win-rate tiers 50/65/75%, 8+ months criteria) when each is tested separately for each of the 7 models. Also use across the configurations in a finite M7 menu certificate.

**V46 [V] Vickers, A. J., & Elkin, E. B. (2006). "Decision curve analysis: a novel method for evaluating prediction models." *Medical Decision Making* 26(6), 565–574. DOI 10.1177/0272989X06295361.**
URL: https://pmc.ncbi.nlm.nih.gov/articles/PMC2577036
- Summary (source): AUC ignores consequences. The threshold probability at which one acts encodes the harm of false positives relative to false negatives. Net benefit is computed across thresholds and plotted as a decision curve. Only validation predictions and outcomes are needed. — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC2577036)
- Assumptions (source): The threshold is an informative proxy for harm trade-offs, and predicted and threshold probabilities are independent. Uncertainty bands were left for future work.
- Commentary (evaluation): For any "sector-slide warning" used to skip or downsize a month, the net-benefit curve at the trader's threshold (cost of a skipped +3% month versus a −10% to −15% double stop) is more decision-relevant than ROC-AUC. Net benefit translates directly into expected dollars per month.

### Inferences
- **Recommended evaluation protocol for all 7 models (my synthesis):** (1) fix one primary statistic per goal before looking at the 2024–2026 hold-out. (2) On development data: PBO via CSCV across all logged trials (V38), plus a DSR-style deflation using the trial count (V37). (3) Test against model Z with SPA (V40) or Romano–Wolf (V41) on stationary-bootstrap resamples of monthly P&L (V42). (4) Use Holm (V45) across goal metrics and an FDR view (V44) of the configuration population. (5) Apply the t > 3 hurdle (V43). (6) Report early-warning components with decision curves (V46). (7) Report the coefficient of prescriptiveness (V13) for conditional-decision models.
- **Power warning (mine):** with about 34 development months and about 30 hold-out months, a goal such as "at most two losing months per year, none worse than −10%" is assessed on about 2.5 years of hold-out. Each loss-month count is a binomial with n ≈ 30, so even a perfect hold-out record bounds the true monthly loss rate only to about ≤ 9.5% at 95% (Clopper–Pearson upper bound at 0/30, my calculation: 1 − 0.05^{1/30} ≈ 0.095). The hold-out cannot statistically confirm the "two bad months per year" goal (≈ 16.7%/month) versus model Z's observed rate unless the difference is large.

### Gaps
- I did not verify these by record this session: Benjamini–Hochberg (1995) FDR, Harvey & Liu (2015) "Backtesting", Brier (1950), ROC references (for example Fawcett 2006), López de Prado's CPCV, and Hansen–Lunde–Nason Model Confidence Set. They may be useful but are not in the ledger.

---

## Q7. Novelty search: does published work already do what M7 proposes?

### Takeaway
**No published work found (as of 2026-12-03) combines all of M7's elements**: (a) a robust-satisficing target (+5%/month) over (b) a discrete stake menu (none / one / two / dip ladder, stop level, second-stake trigger) for (c) a single stock, using (d) forecast-residual scenarios and (e) a wait-and-judge or non-convex scenario certificate on P(month < −10%). **Every component is published**: (a+d) Sim et al. 2025 (V2); (d) Kannan et al. (V14); (b-like integer trading rules with target chance constraints) Bonami–Lejeune 2009 (V20); (e in finance) Calafiore 2013/2017 (V27, V28); (e non-convex) Garatti–Campi 2025 (V25); robust satisficing for portfolios (V1, V6, V8). M7's novelty is therefore an **integration and application** in a new setting (single-stock, monthly, discrete stake ladder, combined satisficing plus certificate), not a methodological novelty.

### Cited Findings — Query log (all run 2026-12-03)

| # | Query (WebSearch) | Top hits (relevant ones) | Verdict |
|---|---|---|---|
| 1 | `robust satisficing trading strategy` (extended) | Schwartz et al. 2010 "What makes a good decision? Robust satisficing as a normative standard" (info-gap/behavioural meaning, different concept; not opened); Long–Sim–Zhou preprint (V1); Ma–Lu–Long 2026 (V9); remaining hits were non-academic trading-robustness blogs | No trading-strategy application of Sim-style robust satisficing found |
| 2 | `robust satisficing portfolio target return` (extended) | V1; V2 (ResearchGate/OO); Ramachandra–Rujeerapaiboon–Sim "Robust Conic Satisficing" (V6); Ruan et al. RSMDP (V7); "Distributionally robust sparse portfolio optimization model under satisfaction criterion" (AIMS *Math. Foundations of Computing*, 2023, page not fetchable, so unverified); Swain–Ojha arXiv (V19) | Robust satisficing **portfolio** applications exist (V1, V6, V8). None uses discrete stake menus or a scenario certificate |
| 3 | `"robust satisficing" portfolio Xue 2025` (extended) | Xue–Rujeerapaiboon–Sim "Robust Benchmark Satisficing" SSRN 5296720 (V8, via talk abstract) | Benchmark-relative satisficing for portfolios exists |
| 4 | `robust satisficing portfolio optimization 2025 Wang` (extended) | V9; Nguyen et al. OT conditional portfolio (V18); SPO for portfolios (Wang & Hasuike, SSRN 6183042 / arXiv 2601.04062, not opened) | "Wang et al. 2025" robust-satisficing portfolio paper **not located** |
| 5 | `scenario approach certificate trading strategy loss probability` (extended) | Only practitioner "risk of ruin" or Monte Carlo blogs; Wikipedia "Scenario optimization" | **No academic hit** applying the scenario approach to a trading strategy's loss probability |
| 6 | `wait-and-judge scenario approach portfolio finance` (extended) | V23 PDFs; Carè et al. antenna (V26); "Scen-Opt" toolbox arXiv 2610.07846 (not opened) | **No finance application of wait-and-judge** found |
| 7 | `scenario optimization portfolio selection probabilistic guarantee Campi Garatti finance application` (extended) | Calafiore 2017 chapter (V28); "Risk-Return Trade-off with the Scenario Approach in Practice: A Case Study in Portfolio Selection" (ResearchGate; fetch failed, unverified); arXiv 2604.00553 "Scenario theory for multi-criteria data-driven decision making" (not opened); Optimization Online "Computational study of a chance constrained portfolio selection problem" (not opened) | Scenario approach **is** used for portfolio shortfall guarantees (a-priori, convex, continuous weights) |
| 8 | `Calafiore direct data-driven portfolio optimization with guaranteed shortfall probability Automatica 2013` | V27 | Closest certificate precedent |
| 9 | `mixed integer stake allocation monthly target loss constraint trading` (extended) | Bonami–Lejeune 2009 (V20); "Computing near-optimal Value-at-Risk portfolios using Integer Programming" arXiv 2107.07339 (not opened); MOSEK cookbook; practitioner pages | No monthly stake-ladder MIP with target and loss certificate found |
| 10 | `residual-based distributionally robust optimization trading portfolio covariate` (extended) | V14 (ResearchGate); Nguyen et al. (V18); "Deep Portfolio Optimization via Distributional Prediction of Residual Factors" (AAAI 2021, arXiv 2012.07245; not opened, and "residual factors" there means factor-model residual returns, a different concept) | Residual DRO is applied to portfolios only via conditional or OT DRO (V18). **No residual-DRO trading-rule paper found** |
| 11 | `scenario approach intraday trading strategy violation probability guarantee support scenarios` (extended) | Electricity intraday scenario generation arXiv 2605.13446 (not opened); "Sieving out unnecessary constraints in scenario optimization" (ar5iv 1907.09822, not opened) | No equity intraday or day-trading application found |

### Inferences
- **Novelty verdict (mine, with the limits of a web search on one day):** M7 is **not anticipated as a whole**. It is anticipated **component by component**, most strongly by V2 (residual-based robust satisficing with prediction), V27/V28 (scenario-type shortfall guarantees for portfolios), V25 (non-convex wait-and-judge) and V20 (integer trading rules with target chance constraints). A defensible claim is: "first application of robust satisficing plus a non-convex wait-and-judge certificate to a discrete, fixed-stake single-stock monthly allocation". A claim of a new optimization method is not defensible.
- **Practical implication (mine):** because the certificate's power is capped by the number of independent months (Q3 numeric illustration), M7's main value is likely **decision quality** (choosing "none" in fragile months), not the certificate. The certificate should be reported as model-conditional when it uses residual or panel scenarios.

### Gaps
- Search coverage was limited to one general web search engine. Scopus, Web of Science and Google Scholar citation-forward searches on V1, V2 and V25 were not available. A forward-citation search on Sim et al. 2025 (V2) and Garatti–Campi 2025 (V25) is the most likely way to find any closer 2025–2026 work.
- Several potentially relevant hits were not opened or could not be fetched (AIMS 2023 satisfaction-criterion sparse portfolio; ResearchGate scenario-approach portfolio case study; Wang & Hasuike SPO portfolio; arXiv 2604.00553). They are **not** in the ledger.

---

## Ledger index (all [V], verified 2026-12-03)

| ID | Short cite | Venue | Group |
|---|---|---|---|
| V1 | Long, Sim & Zhou 2023 | Oper. Res. 71(1) | Robust satisficing |
| V2 | Sim, Tang, Zhou & Zhu 2025 | Oper. Res. 73(5) | Robust satisficing + prediction residuals |
| V3 | Brown & Sim 2009 | Mgmt. Sci. 55(1) | Satisficing measures |
| V4 | Chen & Sim 2009 | Oper. Res. 57(2) | Goal-driven / aspiration |
| V5 | Jaillet, Qi & Sim 2016 | Oper. Res. 64(1) | RV index, discrete |
| V6 | Ramachandra, Rujeerapaiboon & Sim | arXiv 2107.06714 | Conic satisficing, portfolio |
| V7 | Ruan, Zhou, Chen & Ho 2023 | ICML (PMLR 202) | Satisficing MDP |
| V8 | Xue, Rujeerapaiboon & Sim 2025 | SSRN 5296720 (talk abstract verified) | Benchmark satisficing, portfolio |
| V9 | Ma, Lu & Long 2026 | arXiv 2605.17741 | Satisficing (pricing) |
| V10 | Mohajerin Esfahani & Kuhn | arXiv 1505.05116 (Math. Prog. 2018) | Wasserstein DRO |
| V11 | Gao & Kleywegt 2023 | Math. Oper. Res. 48(2) | Wasserstein DRO |
| V12 | Kuhn, Shafiee & Wiesemann 2025 | Acta Numerica 34 | DRO survey |
| V13 | Bertsimas & Kallus 2020 | Mgmt. Sci. 66(3) | Prescriptive analytics |
| V14 | Kannan, Bayraksan & Luedtke | Math. Prog. (2023 online) | Residual DRO |
| V15 | Xie 2021 | Math. Prog. | DR chance constraints (MIP) |
| V16 | Chen, Kuhn & Wiesemann 2024 | Oper. Res. 72(1) | DR chance constraints (MILP) |
| V17 | Shapiro, Zhou & Lin 2023 | SIAM J. Optim. | Bayesian DRO |
| V18 | Nguyen et al. | arXiv 2103.16451 | Conditional OT-DRO portfolio |
| V19 | Swain & Ojha | arXiv 2311.04598 | Ambiguous chance-constrained portfolio |
| V20 | Bonami & Lejeune 2009 | Oper. Res. 57(3) | Integer + target chance constraint portfolio |
| V21 | Calafiore & Campi 2006 | IEEE TAC 51 | Scenario approach |
| V22 | Campi & Garatti 2008 | SIAM J. Optim. 19(3) | Exact scenario bound |
| V23 | Campi & Garatti 2018 | Math. Prog. B 167 | Wait-and-judge |
| V24 | Garatti & Campi 2022 | Math. Prog. | Risk and complexity |
| V25 | Garatti & Campi 2025 | Math. Prog. | Non-convex scenario |
| V26 | Carè, Garatti & Campi 2019 | Comput. Manag. Sci. 16(3) | Wait-and-judge application |
| V27 | Calafiore 2013 | Automatica 49 | Scenario-type portfolio shortfall guarantee |
| V28 | Calafiore 2017 | Springer ISOR 245 chapter | Scenario portfolio methods |
| V29 | Dentcheva & Ruszczyński 2003/04 | SIAM J. Optim. 14(2) | SD constraints |
| V30 | Dentcheva & Ruszczyński 2006 | J. Bank. Finance 30(2) | SD portfolio |
| V31 | Browne 1999 | Adv. Appl. Prob. 31(2) | Goal reaching |
| V32 | Das, Markowitz, Scheid & Statman 2010 | JFQA 45(2) | Goal-based / mental accounts |
| V33 | Föllmer & Leukert 1999 | Finance Stoch. 3(3) | Quantile hedging |
| V34 | Elmachtoub & Grigas | Mgmt. Sci. 68 | SPO+ |
| V35 | Mandi et al. 2024 | JAIR 81 | DFL survey |
| V36 | Donti, Amos & Kolter 2017 | arXiv / NeurIPS | Task-based learning |
| V37 | Bailey & López de Prado 2014 | J. Portf. Mgmt. 40(5) | Deflated Sharpe |
| V38 | Bailey, Borwein, López de Prado & Zhu 2017 | J. Comput. Finance 20(4) | PBO / CSCV |
| V39 | White 2000 | Econometrica 68(5) | Reality Check |
| V40 | Hansen 2005 | JBES 23(4) | SPA test |
| V41 | Romano & Wolf 2005 | Econometrica 73(4) | Stepwise FWER |
| V42 | Politis & Romano 1994 | JASA | Stationary bootstrap |
| V43 | Harvey, Liu & Zhu 2016 | RFS 29(1) | Multiple testing, t > 3 |
| V44 | Barras, Scaillet & Wermers 2010 | J. Finance 65(1) | FDR in finance |
| V45 | Holm 1979 | Scand. J. Stat. 6(2) | Holm procedure |
| V46 | Vickers & Elkin 2006 | Med. Decis. Making 26(6) | Decision curves / net benefit |
