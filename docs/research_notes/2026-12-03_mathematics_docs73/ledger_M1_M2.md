# Verified paper ledger and novelty search for M1 (Kelly-Ledger) and M2 (Budgeted Two-Entry Stopping)

**Date of search and verification: 2026-12-03 (UTC).**

**How things were verified.** **[V]** means I opened the paper's abstract page or publisher/index record this session with WebFetch (arXiv abs/HTML page, RePEc/IDEAS, author PDF, SciSpace, NSF-PAR, eCommons, iaorifors, SUFE newsletter record) and read the title, authors and abstract. **[V-rec]** means I opened the record and confirmed title, authors and venue, but the record had no abstract. Papers that appeared only as titles in search results are not counted. They are listed as "seen, not opened" in the query log.

**Tool limits worth knowing.** In this sandbox, direct `curl` calls to export.arxiv.org, arxiv.org, api.semanticscholar.org and api.crossref.org all returned proxy 403. WebFetch to the arXiv API was blocked by robots.txt. Google Scholar and Semantic Scholar could not be queried directly. "Novelty searches" were therefore run with the WebSearch tool, a general web engine that does index arXiv, RePEc and publishers. A Scholar/Semantic Scholar check by hand is still advisable before claiming novelty in print.

**Ledger total: 51 distinct papers (49 [V] and 2 [V-rec]).** Each entry gives the citation, URL, a summary (what the source says), assumptions, and its relationship to M1 or M2. The relationship line is **my commentary** and is marked "Commentary:".

---

## Q1. Kelly and growth-optimal investing under drawdown or ruin constraints (mainly M1)

### Takeaway
The verified literature covers three things. It constrains drawdown for **fixed-fraction or continuously rebalanced** strategies: a Busseti-Ryu-Boyd bound for IID returns with a constant bet vector, Grossman-Zhou/Cvitanić-Karatzas floors at a fraction of running max, Cherny-Obłój and Kardaras-Obłój-Platen extensions, and Hsieh-Barmish almost-sure modulation. It shrinks Kelly for estimation error (Baker-McHale, Sun-Boyd, Lillo et al.). One paper, Nielsen 2013, computes Kelly under a **periodically reset stop-loss**, which is the closest verified analogue of M1's monthly reset. None of the verified Kelly papers treats the constraint as an admission test for **discrete, fixed-dollar stakes** evaluated conditionally on realised intra-period P&L.

### Cited Findings (ledger entries)

**1. [V] Busseti, E., Ryu, E. K., & Boyd, S. (2016). "Risk-Constrained Kelly Gambling." arXiv:1603.06183 (q-fin.PM).** — [arXiv abs](https://arxiv.org/abs/1603.06183); [author PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)
- Summary: The paper adds a drawdown-risk constraint to Kelly gambling. Drawdown risk is defined as "Prob(Wmin < α)". The paper states that for α, β ∈ (0,1) with λ = log β / log α, E(rᵀb)^(−λ) ≤ 1 ⟹ Prob(Wmin < α) < β. This gives a convex problem, and the paper says it beats fractional Kelly at equal drawdown risk. A quadratic approximation links it to Markowitz. — [author PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf), [arXiv](https://arxiv.org/abs/1603.06183)
- Proof as written: the proof does **not** use the words martingale or Ville. It uses the stopping time τ = inf{t: w_t < α} and a stopped-random-walk identity under a tilted measure, which the paper calls "a modification of an identity from" Wald (1944) and Feller/Gallager. — [author PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)
- Assumptions: IID returns at every epoch. "We place a fixed fraction of our total wealth" on n bets, so the same b is used every period. The last asset is cash. — [author PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)
- Venue: the arXiv page lists no journal. A search hit on OpenAIRE carried DOI 10.3905/joi.2016.25.3.118 (Journal of Investing), but I did not open it. — [OpenAIRE search hit](https://oamonitor.ireland.openaire.eu/national/search/publication?pid=10.3905%2Fjoi.2016.25.3.118)
- Commentary: This is M1's **direct parent**. Its theorem covers a constant fraction with IID returns over an infinite horizon. M1 changes all three: fixed $1,000 stakes (so the fraction varies with ledger wealth), conditional or time-varying distributions, and a one-month horizon with reset.

**2. [V] Long, C. D. (2026). "Risk-Constrained Kelly for Mutually Exclusive Outcomes: CRRA Support Invariance and Logarithmic One-Dimensional Calibration." arXiv:2604.11577 (math.OC, q-fin.PM), submitted 13 Apr 2026.** — [arXiv](https://arxiv.org/abs/2604.11577)
- Summary: The setting is finitely many mutually exclusive outcomes with state prices and a CRRA objective. A "drawdown-surrogate constraint" limits a weighted sum of terminal wealth raised to a negative power λ. Under a uniqueness assumption, the constrained optimiser funds exactly the same set of states as the unconstrained one. For log utility, the problem reduces to a 1-D calibration. The main regime is the overround case (state prices sum to more than 1).
- Commentary: This is a 2026 extension of the Busseti-Ryu-Boyd (BRB) constraint, still about **fractional sizing**. The abstract mentions no admission rules, discrete stakes or resets. It is the newest verified BRB descendant and is not M1.

**3. [V] Nielsen, M. (2013). "The Kelly growth optimal strategy with a stop-loss rule." arXiv:1311.2550 (q-fin.PM).** — [arXiv](https://arxiv.org/abs/1311.2550)
- Summary: The paper derives a nonlinear PDE for the optimal strategy from the HJB equation, independent of terminal utility. It uses this to compute "the Kelly growth optimal strategy when a stop-loss rule is applied and reset periodically."
- Assumptions: continuous-time diffusion and a PDE/HJB framework, with boundary conditions determined separately.
- Commentary: This is the **closest verified prior work to M1's "monthly reset"**: Kelly growth optimisation with a loss floor that resets each period. It differs from M1 in two ways. It is continuous fractional sizing, not discrete stake admission. It enforces the floor deterministically through the strategy, not as a probability-β guarantee.

**4. [V] Hsieh, C.-H., & Barmish, B. R. (2017). "On Drawdown-Modulated Feedback Control in Stock Trading." arXiv:1710.01503; IFAC-PapersOnLine, DOI 10.1016/j.ifacol.2017.08.167.** — [arXiv](https://arxiv.org/abs/1710.01503)
- Summary: The central result is a "Drawdown Modulation Lemma" that characterises investments keeping percentage drawdown below a set level **with probability one**. The authors build a drawdown-modulated feedback controller from it and apply it to a drawdown-constrained Kelly problem. They illustrate with historical stock data.
- Commentary: This is the almost-sure counterpart to BRB's probabilistic bound. For M1 it is the "hard floor" alternative. With fixed $1,000 stakes and a 10–15% stop, a hard monthly floor can be enforced by counting worst-case stop losses, so no lemma is needed.

**5. [V] Grossman, S. J., & Zhou, Z. (1993). "Optimal Investment Strategies for Controlling Drawdowns." Mathematical Finance 3(3):241–276. DOI 10.1111/j.1467-9965.1993.tb00044.x.** — [IDEAS/RePEc](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html)
- Summary: Wealth must stay above a fraction α of its running maximum M_t. Under CRRA, the optimal risky investment is proportional to the surplus W_t − αM_t. This is like CPPI, but the floor moves with the maximum.
- Commentary: This is the classic "floor-proportional" design. The analogue for M1 is that capacity to add stakes should scale with the remaining monthly budget (surplus over the floor). This is a **component or contrast**: it uses a running-max floor, not a monthly reset, and continuous sizing.

**6. [V] Cvitanić, J., & Karatzas, I. (preprint dated 16 Mar 1994). "On Portfolio Optimization under 'Drawdown' Constraints." IMA / Columbia preprint.** — [SciSpace PDF](https://scispace.com/pdf/on-portfolio-optimization-under-drawdown-constraints-36ds75vqlb.pdf)
- Summary: Wealth may never fall below a fixed fraction of its running maximum, and the goal is to maximise the long-run growth rate of expected utility. The paper simplifies and extends Grossman-Zhou to several stocks with deterministic coefficients, using an auxiliary finite-horizon problem with martingale and duality methods. The optimal portfolio does not depend on the horizon.
- Note: the PDF names no journal, and the published venue was not verified this session.
- Commentary: This is a **component**, like Grossman-Zhou.

**7. [V] Cherny, V., & Obłój, J. (2011; v3 2013). "Portfolio optimisation under non-linear drawdown constraints in a semimartingale financial model." arXiv:1110.6289.** — [arXiv](https://arxiv.org/abs/1110.6289)
- Summary: This generalises Grossman-Zhou to semimartingale markets with general utilities and non-linear drawdown limits. The constrained problem is equivalent to an unconstrained one with a modified utility, so value and strategy come out explicitly.
- Commentary: This **contrasts** with M1. It handles the constraint through a utility transform, whereas M1 uses an admission test.

**8. [V] Kardaras, C., Obłój, J., & Platen, E. (2012). "The numeraire property and long-term growth optimality for drawdown-constrained investments." arXiv:1206.2305.** — [arXiv](https://arxiv.org/abs/1206.2305)
- Summary: The setting is path-wise growth optimality under a linear drawdown constraint. Drawdown-constrained numeraire portfolios exist and are unique, and asymptotically they are a model-independent transformation of the unconstrained numeraire portfolio.
- Commentary: This is theoretical background for "growth-optimal subject to a drawdown floor". It is not about discrete stakes.

**9. [V] MacLean, L. C., Thorp, E. O., & Ziemba, W. T. (2010). "Good and bad properties of the Kelly criterion."** — [Berkeley-hosted PDF](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)
- Summary: Kelly maximises the limiting exponential growth rate, but its wagers can be very large and risky in the short term. Fractional Kelly trades growth for security, and for lognormal assets it matches negative-power utility (half Kelly ↔ δ = −1). The paper cites MacLean-Sanegre-Zhao-Ziemba (2004) for computing the fraction needed to stay above a growth path or a drawdown with a given confidence. In the blackjack example, P(double before half) is about 0.89 at half Kelly, 0.67 at full Kelly and 0.50 at double Kelly.
- Note: the PDF names no journal, and the venue was not verified.
- Commentary: This is the **contrast baseline**: fractional Kelly is what M1 explicitly does *not* do. The negative-power-utility link (δ = −1 for half Kelly) is the same algebra as BRB's E[(1+R)^(−λ)].

**10. [V] Baker, R. D., & McHale, I. G. (2013). "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion." Decision Analysis 10(3):189–199. DOI 10.1287/deca.2013.0271.** — [IDEAS](https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html)
- Summary: Plugging in estimated probabilities over-bets out of sample. Bets should be shrunk, and several shrinkage estimators are compared. Shrunken Kelly beats raw Kelly in simulations and on tennis data, and the paper gives a "back of envelope" shrinkage.
- Commentary: This is a **component for M1**. The admission test uses an *estimated* outcome distribution from about 34 signal months, so the plug-in E[(1+R)^(−λ)] is optimistically biased. A shrinkage or robust step is needed.

**11. [V] Sun, Q., & Boyd, S. (2018; v3 2021). "Distributional Robust Kelly Gambling: Optimal Strategy under Uncertainty in the Long-Run." arXiv:1812.10371.** — [arXiv](https://arxiv.org/abs/1812.10371)
- Summary: The paper maximises worst-case expected log growth over an uncertainty set of distributions. The problem is convex and tractable for finite outcomes with disciplined convex programming. The robust Kelly strategy asymptotically maximises the worst-case growth rate.
- Commentary: This is a **component**: a robust version of M1's test would require sup over P in the uncertainty set of E_P[(1+R)^(−λ)] ≤ 1.

**12. [V] Lillo, F., Mazzarisi, P., & Tsaknaki, I.-Y. (2025). "Tackling estimation risk in Kelly investing using options." arXiv:2508.18868 (v2 dated 4 Nov 2025).** — [arXiv HTML](https://arxiv.org/html/2508.18868v2)
- Summary: Kelly's optimal strategy is sensitive to errors in estimated probabilities. In a binomial model, adding a European option gives growth-optimal portfolios that are robust to estimation risk.
- Commentary: This is background on estimation risk only. Options are outside the model Z design space.

**13. [V] Hakobyan, L., & Lototsky, S. (2025). "Optimal Betting: Beyond the Long-Term Growth." arXiv:2503.17927 (q-fin.RM).** — [arXiv](https://arxiv.org/abs/2503.17927)
- Summary: A single discrete- and continuous-time framework for Kelly risk, based on an asymptotic variance of growth fluctuations. Two new risk measures are proposed.
- Commentary: This is a minor **component**, an alternative risk metric for Kelly-type rules. It has no admission or reset.

**14. [V] Ryan, R. J. (2026). "Conformal Kelly: When Marginal Coverage Transfers and the Economics Do Not." arXiv:2608.01494 (v3 20 Oct 2026); DOI 10.1145/3858063.3858791.** — [arXiv](https://arxiv.org/abs/2608.01494)
- Summary: A capped fractional-Kelly rule is scaled by conformal interval width and evaluated under a pre-registered protocol on 8 ETFs, with development 2016–2021 and a sealed test 2022–2024. Realised coverage was 0.745 against a 0.750 target. The two final configurations returned 8.5% and 7.0% annualised log growth, below an equal-weight book (9.5%), and ranked last of 11 on Sharpe and Calmar. A post-hoc split showed coverage of 0.592 in 2022.
- Commentary: This is a **cautionary contrast** for M1. A distribution-calibrated sizing rule can satisfy its statistical guarantee and still lose economically. Conditional (regime) coverage failure mattered, which is the same slide-regime risk model Z faces. It also models a pre-registered dev/sealed-test protocol worth copying.

### Inferences (my commentary, not claims of the papers)
- The BRB guarantee can be restated as a test-supermartingale argument. If each step satisfies the conditional version E_t[(W_{t+1}/W_t)^(−λ)] ≤ 1, then M_t = (W_t/W_0)^(−λ) is a nonnegative supermartingale with M_0 = 1. Ville's inequality then gives P(sup_t M_t ≥ α^(−λ)) ≤ α^λ = β, which is P(min W ≤ αW_0) ≤ β. This conditional form is what lets M1 evaluate the test **stake by stake, given the month's realised P&L**. BRB's own proof is via a Wald-type identity and assumes IID returns with a constant b ([BRB PDF](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf)), so the conditional or time-varying extension is M1's own step. It is straightforward, but it is not stated in BRB.
- If the monthly ledger W is "budget remaining", a fixed $1,000 stake is a *larger fraction* as the budget shrinks. The conditional test therefore automatically refuses later stakes after early losses. This is a discrete analogue of Grossman-Zhou's surplus-proportional exposure.
- Monthly reset means each month carries its own ≤ β guarantee. Across 12 months, P(at least one month breaches α) ≤ 12β by a union bound. For example, β = 0.02 gives ≤ 24%/yr. This matters for the goal of "at most two losing months, each no worse than −10%".
- With about 34 signal months, a plug-in estimate of E[(1+R)^(−λ)] is driven by the few slide months. Baker-McHale-style shrinkage or a Sun-Boyd robust set is likely needed.

### Gaps
- I did not verify the published venues of BRB (the Journal of Investing DOI was seen only in a search hit), Cvitanić-Karatzas, or MacLean-Thorp-Ziemba.
- Kelly (1956), Breiman (1961), Thorp's blackjack/stock-market papers, and MacLean-Sanegre-Zhao-Ziemba (2004) were not opened.
- "Kelly for discrete bets with fixed stake sizes": the only hit was a Cambridge J. Appl. Prob. title, "The action gambler and equal-sized wagering", which I did not open. No verified paper treats fixed-dollar stakes under a Kelly-type risk condition.
- "Optimal Kelly Portfolio under Risk Constraints" (SCIRP 2025) was seen in search results but not opened.

---

## Q2. Test supermartingales, e-processes, Ville's inequality, testing by betting, e-values for risk control (M1 machinery)

### Takeaway
The e-process and testing-by-betting literature supplies M1's mathematical machinery, all verified: Ville's inequality, test (super)martingales, optional stopping or continuation, borrowing and leverage effects, restarts and change detection. Its applications are to **testing, estimation, backtesting and monitoring**. None of them uses a test supermartingale as a **trading loss budget that admits or refuses discrete stakes**. The nearest structural analogues are a 2026 credit-model monitoring paper that restarts e-processes **monthly**, and a 2026 paper on testing by betting **with borrowing**.

### Cited Findings (ledger entries)

**15. [V] Shafer, G. (2021). "Testing by betting: A strategy for statistical and scientific communication." Journal of the Royal Statistical Society Series A 184(2):407–431. DOI 10.1111/rssa.12647.** Preprint: arXiv:1903.06991 (titled "The Language of Betting as a Strategy for Statistical and Scientific Communication"). — [EconPapers record](https://econpapers.repec.org/RePEc:bla:jorssa:v:184:y:2021:i:2:p:407-431); [arXiv](https://arxiv.org/abs/1903.06991)
- Summary: The paper proposes reporting evidence as the result of a bet against the null instead of p-values. It discusses likelihood, alternatives to power and confidence, and meta-analysis for planned and exploratory tests, building on Shafer-Vovk game-theoretic probability.
- Commentary: This is the **foundation** for treating a "wealth" process as evidence or budget. M1 turns the interpretation around: the bettor's wealth is the trader's monthly ledger, and the "null" is that the stake sequence is safe.

**16. [V] Waudby-Smith, I., & Ramdas, A. (2024). "Estimating means of bounded random variables by betting." JRSS Series B 86(1); arXiv:2010.09686.** — [arXiv](https://arxiv.org/abs/2010.09686); [NSF-PAR record (JRSS-B 86/1, OUP)](https://par.nsf.gov/biblio/10379214)
- Summary: The paper builds confidence intervals and time-uniform confidence sequences for bounded means from composite nonnegative martingales, framed as betting and the method of mixtures. It handles sampling without replacement and adapts to variance, and it beats Hoeffding, empirical Bernstein and earlier supermartingale bounds.
- Note: the NSF-PAR record shows the journal, volume and issue but leaves year and DOI blank. The year 2024 comes from the caller's brief.
- Commentary: This is a **component** for M1's estimation side. A time-uniform confidence sequence for a signal's mean outcome, or for E[(1+R)^(−λ)], can feed a conservative admission test that stays valid as data accrue.

**17. [V] Ramdas, A., Grünwald, P., Vovk, V., & Shafer, G. (2022; v2 2023). "Game-theoretic statistics and safe anytime-valid inference." arXiv:2210.01948.** — [arXiv](https://arxiv.org/abs/2210.01948)
- Summary: This is a survey of SAVI: e-processes for testing and confidence sequences for estimation, both valid under continuous monitoring and optional stopping, built on test martingales read as bettor's wealth.
- Note: the arXiv page shows no journal ref. The caller cites it as Statistical Science 2023, which I did not verify.
- Commentary: This is the **reference framework**. M1's "e-process budget" fits SAVI's definitions.

**18. [V] Grünwald, P., de Heide, R., & Koolen, W. (2019; v5 2023). "Safe Testing." arXiv:1906.07801.** — [arXiv](https://arxiv.org/abs/1906.07801)
- Summary: E-value tests keep Type-I error under optional continuation, and growth-rate optimality (GRO) plays the role of power. Optimal e-variables for composite hypotheses are Bayes factors with special priors.
- Commentary: GRO is mathematically the Kelly criterion for e-values. It is a **component**: a GRO-type objective could choose which admissible stake schedule to use.

**19. [V] Vovk, V., & Wang, R. (2021). "E-values: Calibration, combination, and applications." Annals of Statistics; DOI 10.1214/20-AOS2020; arXiv:1912.06116.** — [arXiv](https://arxiv.org/abs/1912.06116)
- Summary: E-values are proposed as an alternative to p-values, linked to betting, Bayes factors and likelihood ratios. They can be combined by averaging, which helps multiple testing.
- Commentary: Averaging e-values is relevant if M1 combines admission evidence across peer series. This is a **component**.

**20. [V] Wang, Q., Wang, R., & Ziegel, J. (2022; v7 6 Nov 2026). "E-backtesting." arXiv:2209.00991.** — [arXiv](https://arxiv.org/abs/2209.00991)
- Summary: A model-free backtest of VaR and Expected Shortfall forecasts via e-values and e-processes. The paper characterises backtest e-statistics through identification functions and gives criteria for building e-processes optimally.
- Commentary: This is the **closest finance application** of e-processes to risk. It *monitors* whether a risk forecast is adequate rather than *gating positions*. M1 could reuse it to check whether its estimated outcome distribution stays valid, as a kill-switch on the model rather than on a stake.

**21. [V] Shin, J., Ramdas, A., & Rinaldo, A. (2022; v4 2023). "E-detectors: a nonparametric framework for sequential change detection." arXiv:2203.03532.** — [arXiv](https://arxiv.org/abs/2203.03532)
- Summary: Sums of e-processes started at consecutive times give Shiryaev-Roberts and CUSUM-type detectors with nonasymptotic average-run-length (false alarm) bounds and near-optimal delay. The setting is nonparametric with no IID requirement.
- Commentary: This is a **component for both models**. It is a distribution-free "slide regime" alarm that could replace or audit M2's parametric Wonham/HMM filter, and it is the restart structure behind a monthly reset.

**22. [V] Ruf, J., Larsson, M., Koolen, W. M., & Ramdas, A. (2022; v3 28 Aug 2026). "A composite generalization of Ville's martingale theorem using e-processes." arXiv:2203.04485.** — [arXiv](https://arxiv.org/abs/2203.04485)
- Summary: Ville's theorem is extended to composite nulls with e-processes and an "inverse capital outer measure". The paper proves a line-crossing inequality needing only a finite first moment.
- Commentary: This is theoretical support for using Ville-type bounds when the outcome distribution is only known to lie in a family, which is M1's robust variant.

**23. [V] Wang, H., Pérez-Ortiz, M. F., Koolen, W. M., & Ramdas, A. (2026, dated 13 May 2026). "Testing by betting while borrowing and bargaining." arXiv:2407.11465 (v4).** — [arXiv HTML](https://arxiv.org/html/2407.11465v4)
- Summary: Bettors may borrow, so they can wager more than current wealth. If the rejection threshold depends only on outstanding debt, it must exceed 1/α even on paths with no borrowing. If it depends on past leverage ratios, that extra cost disappears.
- Commentary: This is **highly relevant to M1**. A fixed $1,000 second stake on a depleted monthly budget is effectively a bet larger than the remaining ledger. The paper shows the Ville threshold must be adjusted when stakes can exceed wealth, and that a path-dependent (leverage-history) threshold avoids the penalty.

**24. [V] Waudby-Smith, I., Sandoval, R. J., & Jordan, M. I. (2025; v2 14 Sep 2026). "Instance-Log-Optimality of Portfolio-Based E-Processes and their Sequential Hypothesis Tests." arXiv:2504.02818.** — [arXiv](https://arxiv.org/abs/2504.02818)
- Summary: E-processes with sublinear regret are asymptotically instance-log-optimal for broad composite problems. The construction uses numeraire portfolios and needs weak moment assumptions.
- Commentary: This makes the e-process/portfolio-theory link (Kelly ↔ log-optimal e-process) rigorous. It is background for M1.

**25. [V] Hultberg, B., Zachariah, D., & Ribeiro, A. H. (2026). "Anytime-Valid Conformal Risk Control." arXiv:2602.04364.** — [arXiv HTML](https://arxiv.org/html/2602.04364)
- Summary: Conformal risk control guarantees are extended to hold with high probability uniformly over a growing calibration set, including under distribution shift, with a matching lower bound.
- Commentary: This is the **anytime-valid risk control** strand. It controls prediction-set risk, not trading loss. It is a possible tool for M1's "estimated outcome distribution" step.

**26. [V] Xu, X. (2026, submitted 24 Nov 2026). "Which Loans, Not How Many: Exactly Level-Invariant, Anytime-Valid Monitoring of Deployed Risk Models." arXiv:2611.28342.** — [arXiv](https://arxiv.org/abs/2611.28342)
- Summary: The paper conditions on the **monthly** prepayment count to remove the intercept. It builds a fixed-start slope product (threshold 20 gives ≤ 5% ever-crossing under the null), a **restarted** level sum, confidence sequences, and a restart-intersection change rule. It is applied to Freddie Mac loans.
- Commentary: This is the **closest structural analogue found for monthly-restarted e-processes** in a financial risk setting. It monitors a model, not a P&L budget. Its point that conditioning on the monthly count removes a nuisance parameter is loosely parallel to M1 conditioning on the month's realised P&L.

**27. [V] Lan, K. K. G., & DeMets, D. L. (1983). "Discrete Sequential Boundaries for Clinical Trials." Biometrika, pp. 659–663. DOI 10.2307/2336502.** — [SUFE record](https://academicnewsletter.sufe.edu.cn/info/449838)
- Summary: Pocock and O'Brien-Fleming boundaries need the number of looks fixed in advance. Lan-DeMets instead specify a **spending function** for how the overall error level is used up over the trial, so each boundary depends only on past and current decision times.
- Commentary: This is the **out-of-finance analogue of M1's monthly budget**. α-spending maps to "loss-probability spending" across the stakes in a month. A spending function for the monthly risk budget, front-loading less onto the first stake, is a design option M1 could borrow directly.

**28. [V] Simon, R. (1989). "Optimal Two-Stage Designs for Phase II Clinical Trials." Controlled Clinical Trials 10:1–10.** — [course-hosted PDF](https://eclass-b.uoa.gr/modules/document/file.php/MATH301/PracticalSession1/Simon_PhaseII.pdf) (the PubMed page [2702835](https://pubmed.ncbi.nlm.nih.gov/2702835/) blocked automated access)
- Summary: Two-stage designs minimise expected sample size under low activity subject to type I and II error limits ("optimal"), or minimise maximum sample size ("minimax"). Tables are provided.
- Commentary: This is an **analogue for M2's two-entry structure**: stage 1 is the first stake, and stage 2 (the second stake) proceeds only if interim evidence clears a threshold, with an error budget across both stages. The "optimal vs minimax" split maps to "expected-P&L vs worst-month" design criteria.

### Inferences (commentary)
- The pieces M1 needs exist and are verified: Ville and test supermartingales (#15–19, #22), adjustments when stakes can exceed wealth (#23), restarts (#21, #26) and spending functions (#27). No verified paper assembles them into a **trading-side admission rule**. All the e-process finance papers found (#20, #26) are about *monitoring models*, not *gating exposure*.
- Wang et al. (#23) is a real caution for M1. If the ledger "wealth" can hit zero while a fixed $1,000 stake is still allowed, the naive 1/β threshold is invalid, and a leverage-path-dependent threshold is needed.

### Gaps
- Howard-Ramdas-McAuliffe-Sekhon (confidence sequences) and Johari et al. ("always valid inference") were not opened.
- Ramdas & Wang's e-values monograph appeared in search but was not opened.
- "E-Backtesting Expected Shortfall without VaR forecasts" (arXiv 2610.17681), "On E-Backtesting: Generalizations and Sample Size Determination" (2609.05089) and "Sequential Randomization Tests Using e-values" (2512.04366) were seen in search results but not opened.
- Venues for SAVI (Stat Sci) and WS-R (year and DOI) are only partly verified.

---

## Q3. Optimal stopping with constraints/budgets, drawdown, scale-in, regime switching, filtering, numerics (mainly M2)

### Takeaway
Every *component* of M2 has verified prior work:
- **Target/stop selling under regime switching:** Q. Zhang 2001 is essentially model Z's exit structure in a Markov-switching GBM.
- **Filtered-probability trend trading:** Dai-Zhang-Zhu 2010, Ekström-Vaicenavicius.
- **Entry-then-exit double stopping:** Leung-Zhang, Leung-Li-Wang.
- **Multiple stopping:** Carmona-Touzi, Lempa.
- **Constrained stopping with the conditional constraint level as an extra state:** Bayraktar-Yao.
- **Risk-constrained MDPs:** Chow et al.
- **Control of the Wonham filter:** Confortola-Fuhrman.
- **Simulation-based solvers:** Longstaff-Schwartz, Becker-Cheridito-Jentzen, Ludkovski.

No verified paper combines a **second-stake (scale-in) decision** with a **hard per-period loss floor** and a **filtered slide-regime state**.

### Cited Findings (ledger entries)

**29. [V] Zhang, Q. (2001). "Stock trading: An optimal selling rule." SIAM Journal on Control and Optimization 40(1):64–87.** — [IAOR record](https://iaorifors.com/paper/38299)
- Summary: The selling decision uses a **target price and a stop-loss level**. Prices are several GBMs coupled by a finite-state Markov chain (regime switching). Optimal thresholds come from two-point boundary value ODEs, and the paper also gives expected time to target and the probabilities of profit or loss.
- Commentary: This is the **closest verified prior work to model Z's exit rule**: a +3% target and 10–15% stop under regime switching. M2 = this + a second-entry decision + a monthly budget state + a filtered (unobserved) regime.

**30. [V-rec] Guo, X., & Zhang, Q. (2003). "Optimal selling rules in a regime switching model." Cornell ORIE Technical Report 1390, hdl:1813/9267.** — [eCommons record](https://ecommons.cornell.edu/entities/publication/202a16db-eb3c-4edd-ad37-7dbef35c19f8)
- The record has no abstract, only the title. The caller cites a 2005 IEEE TAC version, which I did not verify.
- Commentary: This is a **component** (regime-switching selling). Its content was not verified beyond the title.

**31. [V] Zhang, Q. (2013). "When to sell a Markov chain asset?" arXiv:1309.7507.** — [arXiv](https://arxiv.org/abs/1309.7507)
- Summary: The price follows a Markov chain. The optimal selling time maximises expected return, with closed-form threshold levels, a verification theorem and numerics.
- Commentary: This is a **component**: a discrete-state version, useful for building M2's grid.

**32. [V] Dai, M., Zhang, Q., & Zhu, Q. J. (2010). "Trend Following Trading Under a Regime Switching Model." SIAM Journal on Financial Mathematics 1(1):780–; DOI 10.1137/090770552.** — [WMU ScholarWorks record](https://scholarworks.wmich.edu/math_pubs/38)
- Summary: Bull and bear phases are modelled through the **conditional probability of a bull market given observed prices**, i.e. a Wonham-type filter. Optimal buy and sell times are stopping times set by **two threshold curves** in that probability.
- Commentary: This is the **closest verified prior for M2's filtered-regime state**, with buy and sell thresholds in filtered probability. M2 extends it to two stakes, a budget state and jumps.

**33. [V] Ekström, E., & Vaicenavicius, J. (2015). "Optimal liquidation of an asset under drift uncertainty." arXiv:1509.00686.** — [arXiv](https://arxiv.org/abs/1509.00686)
- Summary: The setting is Bayesian with an arbitrary prior on the unknown drift, updated by filtering. Sell when the posterior mean drops below a monotone boundary, which solves a nonlinear integral equation.
- Commentary: This is a **component**: a filtered-drift exit.

**34. [V] Vaicenavicius, J. (2017; v3 2019). "Asset liquidation under drift uncertainty and regime-switching volatility." arXiv:1701.08579; DOI 10.1007/s00245-018-9518-5 (Springer; the page does not name the journal).** — [arXiv](https://arxiv.org/abs/1701.08579)
- Summary: Unknown constant drift plus volatility driven by an m-state Markov chain. Filtering gives a 4-D stopping problem, analysed via 3-D approximations, with a detailed two-point-prior case.
- Commentary: This is a **component**. It shows the state dimension grows quickly. M2's 5-D state (price, regime probability, budget, stakes, time) is in the same range, so grid or regression numerics are justified.

**35. [V] Guan, C., Peng, J., & Xu, Z. Q. (2020). "A free boundary problem arising from a multi-state regime-switching stock trading model." arXiv:2008.07082.** — [arXiv](https://arxiv.org/abs/2008.07082)
- Summary: A regime-switching trading problem leads to a variational inequality system. Four switching free boundaries are shown to be non-overlapping, monotone and C∞, and optimal strategies follow.
- Commentary: This is theoretical structure for regime-dependent buy/sell boundaries. It is a **component**.

**36. [V] Lv, S., Wu, Z., Xiong, J., & Zhang, X. (2024; v2 2025). "Robust optimal stopping with regime switching." arXiv:2411.06522.** — [arXiv](https://arxiv.org/abs/2411.06522v2)
- Summary: Max-min robust stopping with regime switching. The value function is the unique viscosity solution of the HJB, with smooth fit and verification. A two-time-scale reduction handles large chains, illustrated with a stock-selling example.
- Commentary: This is a **component for robustness** of M2 to misspecified regime dynamics, which matters with only about 34 training months.

**37. [V] Rodosthenous, N., & Zhang, H. (2020). "When to sell an asset amid anxiety about drawdowns." Mathematical Finance 30(4):1422–1460; DOI 10.1111/mafi.12278; arXiv:2006.00282.** — [IDEAS](https://ideas.repec.org/a/bla/mathfi/v30y2020i4p1422-1460.html)
- Summary: Drawdowns can build continuously or through jumps. Exceeding a private tolerance raises impatience, modelled as a random discount driven by time spent in deep drawdown. The optimal sale can include take-profit, **stop-loss and trailing stops**.
- Commentary: This is a **component**: a drawdown-dependent stopping problem with jumps. Drawdown enters as a *soft* discount penalty, whereas M2 uses a *hard* monthly floor.

**38. [V] Bayraktar, E., & Yao, S. "Optimal Stopping with Expectation Constraints." arXiv:2011.04886 (v3).** — [arXiv](https://arxiv.org/abs/2011.04886v3)
- Summary: Optimal stopping under inequality and equality expectation constraints in a non-Markovian setting. The strong formulation equals a weak formulation over joint laws. A dynamic programming principle is obtained in which **conditional expected costs act as extra state variables tracking constraint levels at intermediate times**.
- Note: the dates and journal were not shown on the fetched page. A search hit pointed to an IDEAS record in Stochastic Processes and their Applications vol. 176 (2024), which I did not open, so I cannot confirm it is this paper.
- Commentary: This is the **key methodological component for M2**. It justifies adding a "remaining budget" (conditional constraint level) to the DP state. M2's constraint is a hard pathwise floor rather than an expectation constraint, which is simpler: it is a state constraint with no measurability subtleties.

**39. [V] Pedersen, J. L., & Peskir, G. (2016). "Optimal Mean-Variance Selling Strategies." Mathematics and Financial Economics 10(2):203–220.** — [author PDF](https://personalpages.manchester.ac.uk/staff/goran.peskir/markowitz.pdf)
- Summary: For GBM, the paper maximises E[X_τ] − c·Var[X_τ], a nonlinear stopping problem solved with Lagrange multipliers and free boundaries. With γ = µ/(σ²/2) and 0 < µ < σ²/2, the dynamically optimal rule sells at the fixed threshold γ/(c(1−γ)), independent of the starting price.
- Commentary: This is a **contrast**: a mean-variance objective handled dynamically. It is relevant if M2's objective adds a variance or semi-variance penalty on monthly P&L, because of time inconsistency.

**40. [V] Leung, T., & Zhang, H. (2017). "Optimal trading with a trailing stop." arXiv:1701.03960.** — [ar5iv](https://ar5iv.arxiv.org/html/1701.03960)
- Summary: Buy and sell timing under a trailing stop for a general linear diffusion is framed as **optimal double stopping with random path-dependent maturity**. The liquidation problem is solved first, then entry, with an exponential-OU example.
- Commentary: This is a **component**. Its backward structure (solve exit, then entry) is exactly how M2 would place the second stake: solve the two-stake exit value, then the add-stake decision.

**41. [V] Leung, T., Li, X., & Wang, Z. (2015). "Optimal Multiple Trading Times Under the Exponential OU Model with Transaction Costs." arXiv:1504.04682.** — [arXiv](https://arxiv.org/abs/1504.04682)
- Summary: Optimal double stopping (enter, then exit) and an optimal switching version with infinitely many trades. The entry region can be **disconnected**: wait when the price is very near zero.
- Commentary: This is a **component**. A disconnected waiting region is a warning that M2's add-stake region need not be a simple "price below X" rule.

**42. [V] Lempa, J. (2016). "A class of Solvable Multiple Entry Problems with Forced Exits." arXiv:1610.02877.** — [arXiv](https://arxiv.org/abs/1610.02877)
- Summary: Multiple entries with forced exits at Poisson times. Catastrophe risk enters through Bernoulli trials at each jump that can end re-entry permanently. The optimal threshold does not depend on the survival probability.
- Commentary: This is a **component and analogue**. Multiple entries plus "catastrophe" (a slide that stops everything) loosely resembles model Z's slide risk.

**43. [V] Carmona, R., & Touzi, N. (2008). "Optimal Multiple Stopping and Valuation of Swing Options." Mathematical Finance 18(2):239–268; DOI 10.1111/j.1467-9965.2007.00331.x.** — [IDEAS](https://ideas.repec.org/a/bla/mathfi/v18y2008i2p239-268.html)
- Summary: The Snell envelope is extended to multiple exercise rights. Optimal policies exist, with an explicit perpetual Black-Scholes solution and finite-horizon approximations.
- Commentary: This is the **mathematical template for "two stakes = two exercise rights"** within a month. The ladder version of M2 is a multiple-stopping problem with a budget.

**44. [V] Zhao, Y., Tse, A. S. L., & Zheng, H. (2026). "Reinforcement Learning for Speculative Trading under Exploratory Framework." arXiv:2604.02035.** — [arXiv](https://arxiv.org/abs/2604.02035)
- Summary: Sequential entry and exit stopping is relaxed to Cox-process jump times with entropy regularisation. This gives exploratory HJB equations with a Gibbs-form policy and convergence to the original value, demonstrated on pairs trading.
- Commentary: This is a **2026 component and contrast**: an RL route to entry/exit stopping with no budget or second stake.

**45. [V] Polson, N., & Witte, J. H. (2014). "A Bellman View of Jesse Livermore." arXiv:1407.2642.** — [arXiv](https://arxiv.org/abs/1407.2642)
- Summary: The abstract examines Livermore's 1923 trading principles from a Bellman (dynamic programming) perspective.
- Note: the abstract does not say whether pyramiding is modelled.
- Commentary: This is the **only verified academic hit for "pyramiding" plus dynamic programming**. Its relevance to scale-in is unconfirmed from the abstract alone.

**46. [V] Glover, K., & Hulley, H. (2019). "Short Selling with Margin Risk and Recall Risk." arXiv:1903.11804.** — [arXiv](https://arxiv.org/abs/1903.11804)
- Summary: An optimal stopping model of closing a short position. Margin calls and lender recall can force early close-out, which changes the strategy and lowers value.
- Commentary: This is a minor **analogue**: optimal stopping with an exogenous forced-exit constraint, comparable to M2's floor-triggered forced exit.

**47. [V] Chow, Y., Ghavamzadeh, M., Janson, L., & Pavone, M. (2015; v3 2017). "Risk-Constrained Reinforcement Learning with Percentile Risk Criteria." arXiv:1512.01629.** — [arXiv](https://arxiv.org/abs/1512.01629)
- Summary: MDPs minimise expected cost under a **chance constraint or CVaR constraint** on cumulative cost. Lagrangian policy-gradient and actor-critic methods converge locally and are tested on an **optimal stopping** problem.
- Commentary: This is the **closest verified "budgeted stopping" in the RL/OR literature**. M2 with a soft probabilistic floor (e.g. P(month < −10%) ≤ β) is exactly a percentile-risk-constrained MDP. With a hard floor it becomes a state-constrained DP.

**48. [V] Confortola, F., & Fuhrman, M. (2026). "Partially observed controlled Markov chains and optimal control of the Wonham filter." arXiv:2602.16392.** — [arXiv](https://arxiv.org/abs/2602.16392)
- Summary: A hidden finite-state chain is observed in Brownian noise. A Girsanov change gives a separated problem whose state equations are the Wonham filter. The value function is the unique viscosity solution, with verification and a maximum principle.
- Commentary: This **justifies M2's "filtered probability as state" separation**. Note that here control affects transition rates, whereas in M2 the control (stakes) does not affect the regime. Diffusion observations only, no jumps.

**49. [V] Ludkovski, M. "Monte Carlo Methods for Adaptive Disorder Problems."** (year and venue not shown on the PDF) — [author PDF](https://ludkovski.pstat.ucsb.edu/sites/default/files/2023-01/nmfLudkovski.pdf)
- Summary: Bayesian quickest detection and identification of a change, where observations combine a **Wiener channel and a Poisson (jump) channel**. Particle filtering is paired with regression Monte Carlo for the stopping problem.
- Commentary: This is the **closest verified component for "filter with jumps + simulation-based stopping"**, essentially the numerical recipe M2 proposes. Its regime is a single permanent change, not a recurrent switch.

**50. [V] Longstaff, F. A., & Schwartz, E. S. (2001). "Valuing American Options by Simulation: A Simple Least-Squares Approach." Review of Financial Studies 14(1):113–147.** — [IDEAS](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p113-47.html)
- Summary: Least-squares regression estimates continuation values at each exercise date. It handles path dependence and many state variables, and is demonstrated with a jump-diffusion underlying.
- Commentary: This is a **numerical component** for M2, an alternative to a full grid when the state includes the budget and stakes held.

**51. [V] Becker, S., Cheridito, P., & Jentzen, A. (2018; v4 2020). "Deep optimal stopping." arXiv:1804.05394.** — [arXiv](https://arxiv.org/abs/1804.05394)
- Summary: Neural networks learn stopping rules directly from Monte Carlo paths. The method is accurate and fast in high dimension (Bermudan max-call, callable barrier convertible, fractional Brownian motion).
- Note: the arXiv page shows no journal ref.
- Commentary: This is a **numerical component** and GPU-friendly. With about 34 training months, overfitting the simulator matters more than solver accuracy.

### Inferences (commentary)
- Model Z is close to Q. Zhang (2001)'s optimal target/stop rule (#29), with a heuristic second entry added. M2 adds state that the literature handles one piece at a time:
  - filtered regime probability (#32, #33, #48);
  - second entry (#40, #41, #43);
  - budget-as-state (#38, #47);
  - jumps in the filter (#49).
- Bayraktar-Yao (#38) and Chow et al. (#47) are the two most useful references for formally defending "remaining monthly loss budget" as a state variable, the first for exact DP and the second for Lagrangian/RL.
- Leung-Li-Wang (#41) shows that entry regions can be non-convex or disconnected. M2's grid should not impose a monotone threshold shape on the add-stake region a priori.

### Gaps
- No verified primary source for the **Wonham filter with jumps** in a regime-switching jump-diffusion. Wonham (1964) and Elliott-type HMM filters were not opened. A McMaster thesis on this blocked automated access, and arXiv 0904.2888 ("Optimal filtering of Markov jump processes in additive white noise") appeared in search but was not opened.
- Guo-Zhang's abstract and its IEEE TAC 2005 venue were not verified.
- **Inventory control with budgets**: search hits (budget-constrained newsvendor and quick-response papers) appeared but none were opened, so this out-of-finance analogue is unverified.
- Not opened: the Becker-Cheridito-Jentzen journal (JMLR, per common citation), "Minimax Policies for Selling an Asset and Dollar Averaging" (Management Science 1971), "An Optimal Stopping Problem Modeling Technical Analysis" (arXiv 1707.05253), and "The Support and Resistance Line Method: An Analysis via Optimal Stopping" (arXiv 2103.02331).

---

## Q4. Novelty search — queries, dates, closest hits, and verdicts on M1 and M2

### Takeaway
As of **2026-12-03**, none of the queries below found a published work that does what M1 proposes: a BRB/Ville-type condition used as a **conditional, monthly-resetting admission rule for discrete fixed-size stakes**. None found what M2 proposes either: a DP over price × filtered slide probability × remaining monthly budget × stakes held × time, choosing a second entry and exit under a hard monthly loss floor. Both appear to be **new combinations of verified components** rather than new mathematics. This is "not found with the tools available", not proof of absence, because Google Scholar and Semantic Scholar APIs were not directly reachable.

### Cited Findings — query log (all run 2026-12-03 with WebSearch; "opened" = abstract or record fetched)

| # | Query | Closest hits | Verdict for M1/M2 |
|---|---|---|---|
| 1 | `risk-constrained Kelly drawdown constraint arXiv` | BRB ([arXiv](https://arxiv.org/abs/1603.06183)); Long 2026 ([arXiv](https://arxiv.org/abs/2604.11577)); Nielsen 2013 ([arXiv](https://arxiv.org/abs/1311.2550)); Hsieh-Barmish ([arXiv](https://arxiv.org/abs/1710.01503)); Kardaras-Obłój-Platen ([arXiv](https://arxiv.org/abs/1206.2305)), all opened | Fractional sizing only. No admission rule. |
| 2 | `risk-constrained Kelly monthly drawdown reset` (extended) | BRB; Nielsen 2013 (periodically reset stop-loss, opened); practitioner blogs (E. Chan blog, swing-trader pages; not academic) | Nielsen is the closest "reset" analogue but uses continuous sizing. **No M1 match.** |
| 3 | `Kelly admission rule discrete bets fixed stake` | "The action gambler and equal sized wagering" (J. Appl. Prob., Cambridge; seen, not opened); unrelated arXiv betting papers (2603.13581, 2502.16859, 2604.24018; seen, not opened) | **No M1 match** found. |
| 4 | `e-process trading loss budget test supermartingale position sizing` (extended) | Waudby-Smith-Sandoval-Jordan 2025 ([arXiv](https://arxiv.org/abs/2504.02818), opened); E-backtesting ES without VaR (2610.17681) and On E-Backtesting (2609.05089), seen, not opened; Ramdas-Wang e-values book (seen); practitioner position-sizing pages | E-processes are used for **backtesting and monitoring**, not stake gating. **No M1 match.** |
| 5 | `optimal second entry pyramiding stopping problem scaling in position` | Leung-Li-Wang 2015 ([arXiv](https://arxiv.org/abs/1504.04682)); Lempa 2016 ([arXiv](https://arxiv.org/abs/1610.02877)), both opened; otherwise practitioner pyramiding pages | Multiple entry exists, but as sequential round-trips, not concurrent scale-in under a budget. **No M2 match.** |
| 6 | `averaging down optimal stopping budget constraint stock` | Glover-Hulley ([arXiv](https://arxiv.org/abs/1903.11804)); Polson-Witte ([arXiv](https://arxiv.org/abs/1407.2642)), both opened; "Minimax Policies for Selling an Asset and Dollar Averaging" (Mgmt Sci; seen, not opened); arXiv 1707.05253 (seen, not opened) | **No M2 match.** |
| 7 | `two-stage entry optimal stopping regime switching buy sell hidden Markov` | Zhao-Tse-Zheng 2026 ([arXiv](https://arxiv.org/abs/2604.02035)); Lv et al. 2024 ([arXiv](https://arxiv.org/abs/2411.06522v2)); Q. Zhang 2013 ([arXiv](https://arxiv.org/abs/1309.7507)), all opened; arXiv 2103.02331 (seen, not opened) | Regime-switching entry/exit exists. No budget state and no second concurrent stake. **No M2 match.** |
| 8 | `drawdown constrained Kelly criterion arXiv 2023 2024 2025 growth optimal` (extended) | Conformal Kelly ([arXiv](https://arxiv.org/abs/2608.01494)); Hakobyan-Lototsky ([arXiv](https://arxiv.org/abs/2503.17927)); Lillo et al. ([arXiv](https://arxiv.org/html/2508.18868v2)), all opened; "Optimal Kelly Portfolio under Risk Constraints" (SCIRP 2025) and bioRxiv growth-risk paper (seen, not opened) | **No M1 match.** |
| 9 | `anytime-valid risk control e-values sequential risk monitoring` | Hultberg et al. 2026 ([arXiv](https://arxiv.org/html/2602.04364)); Xu 2026 ([arXiv](https://arxiv.org/abs/2611.28342)), both opened; 2512.04366 and an SOA paper (seen, not opened) | Monitoring, not trading admission. Xu uses monthly restarts. **No M1 match.** |
| 10 | `daily loss limit trader optimal stopping dynamic programming drawdown constraint intraday` (extended) | **Only practitioner and prop-firm pages**, no academic hits | The "per-period loss limit as DP state" is common practice but has no academic hit through this engine. Supports M2 novelty, weakly. |
| 11 | `Ville inequality bet sizing fixed stakes nonnegative supermartingale ruin probability gambling` | Wang-Pérez-Ortiz-Koolen-Ramdas ([arXiv](https://arxiv.org/html/2407.11465v4)); Ruf et al. ([arXiv](https://arxiv.org/abs/2203.04485)), both opened; WS-R; SAVI | Wang et al. (borrowing/leverage) is the nearest theoretical neighbour to fixed stakes exceeding the ledger. **No M1 match.** |
| 12 | `extension of risk-constrained Kelly gambling Busseti Ryu Boyd drawdown probability bound E[r^-lambda]` (extended) | Only copies of BRB (Stanford, Semantic Scholar, ResearchGate, arXiv HTML), an AMPL Kelly notebook, and aggregators | Search found no follow-up work applying BRB to discrete or conditional stakes. **No M1 match.** |
| 13 | `newsvendor inventory budget constraint dynamic programming multiperiod` | Budget-constrained newsvendor and quick-response papers (Bilkent, NJIT, arXiv 2602.11821, 2312.00521; seen, not opened) | Analogue domain is unverified. |
| 14 | `Wonham filter regime switching with jumps …` / `Wonham filter Markov-modulated jump diffusion …` | Confortola-Fuhrman 2026 ([arXiv](https://arxiv.org/abs/2602.16392)); Ludkovski ([PDF](https://ludkovski.pstat.ucsb.edu/sites/default/files/2023-01/nmfLudkovski.pdf)); Guan-Peng-Xu ([arXiv](https://arxiv.org/abs/2008.07082)), all opened; arXiv 0904.2888, 2211.02032 and a McMaster thesis (seen, not opened or blocked) | Components only. |
| 15 | Targeted lookups for named papers (Grossman-Zhou, Cvitanić-Karatzas, MacLean-Thorp-Ziemba, Rodosthenous-Zhang, Bayraktar-Yao, Pedersen-Peskir, Q. Zhang 2001, Guo-Zhang, Dai-Zhang-Zhu, Ekström-Vaicenavicius, Simon, Lan-DeMets, Carmona-Touzi, Longstaff-Schwartz, Shafer JRSS-A, WS-R JRSS-B, Baker-McHale) | All opened as listed in Q1–Q3 except Guo-Zhang (record only) | — |

### Inferences (commentary)
- **M1 verdict:** The closest prior works are:
  - **BRB #1:** the exact inequality, but constant-fraction, IID and infinite-horizon.
  - **Nielsen #3:** Kelly with a periodically reset stop-loss.
  - **Wang et al. #23:** Ville thresholds when stakes can exceed wealth.
  - **Xu #26:** monthly-restarted e-processes, in monitoring.
  - **Lan-DeMets #27:** the spending-function analogue.

  The proposed combination was not found: a conditional supermartingale ledger, reset each calendar month, used as a yes/no **admission test for fixed $1,000 stakes**. The novelty is in *application and formulation*, not new theory. The underlying math (conditional E_t[(1+R)^(−λ)] ≤ 1 ⇒ supermartingale ⇒ Ville) is a one-line generalisation of BRB.
- **M2 verdict:** The closest prior works are:
  - **Q. Zhang 2001 #29:** target/stop under regime switching, i.e. model Z's exit.
  - **Dai-Zhang-Zhu #32:** filtered-probability buy/sell thresholds.
  - **Leung-Zhang #40 and Leung-Li-Wang #41:** double stopping.
  - **Carmona-Touzi #43:** multiple stopping.
  - **Bayraktar-Yao #38:** constraint level as DP state.
  - **Chow et al. #47:** percentile-risk-constrained MDP tested on stopping.
  - **Ludkovski #49:** a jump-channel filter plus regression-MC stopping.

  The full product state (price, filtered slide probability, remaining monthly loss budget, stakes held, time) with a second-entry decision and a hard floor was not found. The novelty is again a *new composition*. Its main risk is not novelty but **calibration**: about 34 signal months for a regime-switching jump-diffusion. Ryan 2026 (#14) and Lv et al. (#36) are relevant cautions.
- Practical implication: M1 and M2 nest. M1's admission test can be one constraint inside M2's DP, used as the feasibility check for "add stake". Model Z remains a feasible policy in both, so any M1/M2 backtest can be benchmarked directly against it.

### Gaps
- Google Scholar and Semantic Scholar were not directly queryable (proxy 403 on APIs), and no citation-graph ("cited by BRB") traversal was possible. A forward-citation check of BRB 1603.06183 and of Q. Zhang 2001 on Semantic Scholar is the single most valuable follow-up to firm up the novelty claims.
- Search found no academic literature for "daily/monthly loss limit as a DP state" in trading. Prop-firm practice is common, so unpublished or industry work likely exists.
