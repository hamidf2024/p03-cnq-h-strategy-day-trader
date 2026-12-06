# Finite-sample and distribution-free methods for safe sequential decisions (for tiny-data RL on CNQ)

Scope note: about 16 search/fetch calls. Exact theorem statements were checked against the full PDFs for Conformal Decision Theory, Conformal Risk Control, Adaptive Conformal Inference and Conformal Prediction Beyond Exchangeability. The other papers were checked at abstract or search-result level only. Numbers marked "(computed)" are my own arithmetic for the CNQ setup (n = 34 training months, T = 12 evaluation months). They are not quoted from the papers. Project shorthand: "breach" = a month below -10%. "Goal 4" = at least 8 of 12 months with total >= +5% AND no breach.

---

## Q1. Conformal methods that calibrate decisions directly (CDT, CRC, ACI, risk-averse calibration): mechanism, guarantees, assumptions

### Takeaway
The conformal family splits into two groups:
- **Batch/exchangeable methods** (CRC, split conformal, RAC). These give a finite-sample guarantee in expectation, which holds only if the 34 calibration months and the future month are exchangeable.
- **Online/adversarial methods** (ACI, Conformal Decision Theory). These need no distributional assumption, but they guarantee only a long-run *time-average*, with an O(1/T) slack. At T = 12 that slack is large, and they react only after losses occur.

So none of them can prevent a first July-2021-type breach unless the safe action is chosen up front.

### Cited Findings

**Conformal Decision Theory (CDT)**
- Lekeufack, Angelopoulos, Bajcsy, Jordan, Malik. "Conformal Decision Theory: Safe Autonomous Decisions from Imperfect Predictions." arXiv:2310.05921 (v1 Oct 2023, v3 May 2024). It "extends results from conformal prediction to calibrate decisions directly, without requiring the construction of prediction sets." It claims guarantees "without any assumptions on the world model whatsoever." Observations "need not be I.I.D. and can even be adversarial." — [arXiv abs](https://arxiv.org/abs/2310.05921)
- **Mechanism.** A scalar "conformal control variable" λ indexes a family of decision rules D^λ, from aggressive to conservative. After each step it updates as λ_{t+1} = λ_t + η(ε − ℓ_t), where ℓ_t is the realized loss in [0,1] and ε is the target risk. — [arXiv PDF v3](https://arxiv.org/pdf/2310.05921v3)
- **Theorem 1.** For any data sequence, the average realized risk satisfies R̂_t ≤ ε + ((λ_1 − λ^safe)/η + K)/t for t ≥ K. Conditions:
  - "Eventual safety": there are λ^safe and a horizon K such that keeping λ_k ≤ λ^safe for K steps gives average loss ≤ ε^safe ≤ ε.
  - λ_1 ≥ λ^safe − η.
  - The loss is bounded in [0,1].
  - No Lipschitz assumption is needed. There is no guarantee before t = K, and the slack decays only like 1/t.
  - The batch variant of CDT does assume n+1 exchangeable decision functions and a monotone loss.

  — [arXiv PDF v3](https://arxiv.org/pdf/2310.05921v3)
- **Experiments include stock trading.** Simulated geometric Brownian motion over 5 years, 100 runs, annualized loss threshold ε = 25%. With a good predictor the conformal controller kept returns high while meeting the threshold. Greedy violated the threshold and ACI was overly conservative. Other experiments: robot navigation on the Stanford Drone Dataset, and a simulated assembly line with T = 2000. — [arXiv PDF v3](https://arxiv.org/pdf/2310.05921v3)

**Conformal Risk Control (CRC)**
- Angelopoulos, Bates, Fisch, Lei, Schuster. "Conformal Risk Control." arXiv:2208.02814 (2022; v4 June 2025). It controls "the expected value of any monotone loss function," generalizes split conformal, and is tight up to O(1/n). Listed extensions: distribution shift, quantile risk control, multiple/adversarial risk control, U-statistics. — [arXiv abs](https://arxiv.org/abs/2208.02814)
- **Mechanism.** λ̂ = inf{λ : (n/(n+1))·R̂_n(λ) + B/(n+1) ≤ α}, where R̂_n is the empirical calibration risk and B bounds the loss.
- **Guarantees.** Theorem 1: E[L_{n+1}(λ̂)] ≤ α. Theorem 2 adds a lower bound α − 2B/(n+1), which needs i.i.d. losses and no discontinuities.
- **Assumptions.** The losses are an "exchangeable collection of non-increasing, random functions," right-continuous, bounded by B, with L(λ_max) ≤ α. Without monotonicity the guarantee can fail (Prop. 1). The guarantee is marginal, i.e., in expectation over calibration and test data, not conditional on the realized calibration set.

  — [arXiv PDF](https://arxiv.org/pdf/2208.02814)
- **Under arbitrary shift (Prop. 3).** Risk ≤ α + B·Σ_i TV(Z_i, Z_{n+1}). With a known bounded likelihood ratio, the procedure can be applied to reweighted losses. Covariate shift uses importance-weighted, test-point-dependent thresholds. — [arXiv PDF](https://arxiv.org/pdf/2208.02814)

**Adaptive Conformal Inference (ACI)**
- Gibbs & Candès. "Adaptive Conformal Inference Under Distribution Shift." arXiv:2106.00170 (2021; the PDF is labelled a preprint, and I did not verify the venue in this session). — [arXiv PDF v3](https://arxiv.org/pdf/2106.00170v3)
- **Mechanism.** Update rule α_{t+1} = α_t + γ(α − err_t), where err_t is the miscoverage indicator.
- **Proposition 4.1.** |(1/T)Σ err_t − α| ≤ (max{α_1, 1−α_1} + γ)/(γT), with probability one and no assumption on the data-generating process.
- **Tuning and tightness.** The authors say this bound is roughly tight for worst-case behaviour right after initialization. They used γ = 0.005, and choosing γ adaptively is an open problem. Larger γ adapts faster but is more volatile.
- **Data used.** Experiments use stock-market realized volatility (NVDA, AMD, BlackBerry, Fannie Mae, plus 8 more in the appendix), with local coverage measured over 500-trading-day windows.
- **Stronger results.** Tighter results need a hidden Markov model with a spectral gap.

  — [arXiv PDF v3](https://arxiv.org/pdf/2106.00170v3)

**Risk-Averse Calibration (RAC)**
- Kiyani, Pappas, Roth, Hassani. "Decision Theoretic Foundations for Conformal Prediction: Optimal Uncertainty Quantification for Risk-Averse Agents." arXiv:2502.02561. ICML 2025 (PMLR v267).
- **Results.** Prediction sets are the right uncertainty object for agents optimizing value-at-risk, and a max-min rule mapping sets to actions is optimal. RAC builds sets with a distribution-free finite-sample guarantee, keeping risk within a user threshold while maximizing the risk quantile of utility.
- **Assumptions.** The abstract does not spell out the exchangeability assumption.

  — [arXiv](https://arxiv.org/abs/2502.02561); [PMLR](https://proceedings.mlr.press/v267/kiyani25a.html)

### Inferences
- **Why these were developed.** Conformal prediction gave finite-sample, model-agnostic coverage for prediction *sets*. CRC generalized "coverage" to any monotone loss. ACI dropped exchangeability by turning the quantile level into an online-learned parameter. CDT then moved from predicting to deciding: it calibrates the action's aggressiveness knob directly against realized loss. RAC formalized which set-to-action map is optimal for a risk-averse user.
- **ACI at T = 12 (computed).** With α_1 = 0.1 and γ = 0.05, the bound is (0.9+0.05)/(0.05·12) ≈ 1.58, which is vacuous. Even γ = 0.5 gives ±0.23 average miscoverage over 12 months. The guarantee is meaningful only over hundreds of steps.
- **CDT at T = 12 (computed).**
  - With K = 1 and λ_1 = λ^safe, the excess over ε is 1/t. That is 0.083 at t = 12 on a [0,1] loss, and nothing is guaranteed at t = 1 beyond the trivial bound. In practice the only first-step protection is to *start* at the safe setting. "Eventual safety" requires a λ^safe that is safe *for all sequences*. For CNQ that means "no second stake, or a tight stop", e.g. a hard -X% stop on stake 1 that makes a -10% month mechanically impossible.
  - CDT's real contribution is then *how fast it lets you relax away from λ^safe* while keeping the time-averaged breach rate ≤ ε + O(1/t).
  - A loss defined as 1{month < −10%} means CDT bounds the *frequency* of breaches. It cannot enforce Goal 4's "zero breaches in 12".
- **CRC with n = 34 (computed).** Take B = 1, loss = breach indicator, target α = 1/12. Then λ̂ must satisfy (34/35)R̂ + 1/35 ≤ 0.0833, i.e., R̂ ≤ 0.0564. So the chosen aggressiveness may produce at most 1 breach among the 34 calibration months. The guarantee is "expected breach probability ≤ 8.3% for an exchangeable future month". If July 2021 is the only crash month, it alone consumes the entire budget.
- **Usable CNQ knobs** (monotone in λ, as CRC requires):
  - second-stake size,
  - stop-loss distance on stake 1,
  - a sector-ETF drawdown filter threshold below which stake 2 is not added,
  - the day-2 "confirm" threshold.

  Monotonicity holds naturally for a stop distance (a tighter stop never increases the breach indicator). It may not hold for entry filters, and that needs checking.
- **RAC framing fits the CNQ decision well.** Build a set of plausible day-2→day-4 sector paths, including "four-day slide". Then choose the action (add stake 2 or not, stop level) that maximizes the worst-case month return over the set. This is a principled version of "don't add stake 2 unless even the crash scenario stays above -10%".

### Gaps
- I did not verify the CDT venue (reportedly ICRA 2024), the CRC venue (reportedly ICLR 2024) or the ACI venue (reportedly NeurIPS 2021) from primary pages in this session.
- I did not fetch the full text of the RAC paper, so its exact exchangeability assumptions are unconfirmed.
- Related online-conformal follow-ups, recalled from background and not verified this session (they need checking before citing):
  - Gibbs & Candès, "Conformal inference for online prediction with arbitrary distribution shifts" (DtACI, JMLR 2024, arXiv:2208.08401)
  - Zaffran et al., AgACI (ICML 2022, arXiv:2202.07282)
  - Bhatnagar et al., strongly adaptive online CP (ICML 2023, arXiv:2302.07869)
  - Angelopoulos, Candès, Tibshirani, "Conformal PID control for time series" (NeurIPS 2023, arXiv:2307.16895)
  - Bates et al., RCPS (JACM 2021, arXiv:2101.02703)
  - Angelopoulos et al., "Learn then Test" (arXiv:2110.01052). This is the high-probability (PAC) analogue of CRC and is likely better suited to "breach probability ≤ δ with confidence 1−δ'".

---

## Q2. Do the guarantees survive non-exchangeable financial data and only tens of samples?

### Takeaway
Only partly:
- **Exchangeable-style guarantees** degrade by a weighted total-variation term that is unknown and unbounded for regime changes such as July 2021.
- **Adversarial-online guarantees** hold exactly for any sequence, but with 12 steps their slack is vacuous or near-vacuous.
- **With n = 34**, even an exchangeable split-conformal guarantee is only marginal, and the coverage of any one calibration set fluctuates by several percentage points.

### Cited Findings
- **Barber, Candès, Ramdas, Tibshirani, "Conformal Prediction Beyond Exchangeability."** arXiv:2202.13415 (2022; v5 Mar 2023). I did not confirm the venue in this session.
  - Theorem 2: with fixed normalized weights w̃_i = w_i/(Σw + 1), coverage ≥ 1 − α − Σ_i w̃_i·d_TV(R(Z), R(Z^i)), where Z^i swaps the test point with point i. There is no loss when the data are exchangeable.
  - For time series they suggest w_i = ρ^{n+1−i}. Under drift d_TV(Z_i, Z_{n+1}) ≤ ε(n+1−i) the gap is about 2ε/(1−ρ). Under a changepoint k steps back the gap is ≤ ρ^k.
  - On ELEC2 electricity data, standard CP gave 0.852 coverage (target 0.90) versus 0.890–0.893 for the weighted NexCP. On randomly permuted data all methods gave about 0.90.

  — [arXiv PDF](https://arxiv.org/pdf/2202.13415)
- **CRC under shift.** The risk bound inflates by B·Σ TV(Z_i, Z_{n+1}). — [arXiv PDF](https://arxiv.org/pdf/2208.02814)
- **The ACI and CDT guarantees are deterministic and hold for any sequence,** but their slack is O(1/(γT)) and O(1/(ηt)) respectively. — [ACI PDF](https://arxiv.org/pdf/2106.00170v3); [CDT PDF](https://arxiv.org/pdf/2310.05921v3)

### Inferences
- **Weighted CP with n = 34, ρ = 0.9 (computed).** Σw ≈ 8.75, so the test point's own weight is ≈ 0.103. You cannot request α below about 10% without getting an infinite or trivial set. Down-weighting old months for robustness cuts the effective sample to about 10 and raises the attainable risk floor.
- **Split conformal with n = 34 (computed).** The smallest attainable α is 1/(n+1) ≈ 2.9%.
- **Coverage of one calibration set (background, computed).** For α = 0.1, the coverage conditional on the calibration set follows Beta(n+1−l, l) with l = ⌊(n+1)α⌋ = 3. That is Beta(32, 3): mean 0.914, standard deviation ≈ 0.047. So a single realized calibration set can easily give 85–87% true coverage. The Beta result is from Vovk 2012 and the Angelopoulos & Bates tutorial (arXiv:2107.07511), which I did not re-fetch this session.
- **Why July 2021 breaks the TV term.** The TV distance between "four-day sector slide" months and normal dip months, *given day-2 features*, is by the project's own finding not detectable from day-2 data. A conformal score built on day-2 features therefore cannot separate them. The guarantee collapses to "on average over months, X% breach", which is honest but not protective.
- **Exchangeability is plausible only at the month-signal level**, and only if signals are roughly one per month and feature-standardized, e.g. returns scaled by trailing ATR. It is implausible across 2021 (recovery/inflation) vs 2022 (energy spike) vs 2023 regimes. Report every guarantee as "conditional on exchangeability of signal-months".
- **Practical stance.** Treat the conformal and PAC numbers as *sanity floors* (if a rule cannot pass CRC at α = 1/12 on 34 months, reject it). Do not treat them as forecasts of Goal-4 success.

### Gaps
- I found no paper that gives conformal guarantees specifically for monthly trading signals with n < 50. Applied finance-conformal papers exist, but I did not survey them this session.
- E-value-based conformal methods (e.g. Gauthier, Bach, Jordan 2025, arXiv:2503.13050, recalled from background) may allow anytime-valid stopping. Not verified.

---

## Q3. Conformal off-policy prediction and conformal RL safety

### Takeaway
Conformal off-policy prediction (OPP) gives distribution-free intervals for the *return* a new (target) policy would have obtained, using data logged under a different (behaviour) policy. It does this by reweighting with the policy likelihood ratio. This is directly usable for "what would month returns have been if I had added stake 2 under rule X", but it requires exchangeable episodes and known or estimated propensities. With 34 episodes the weighted-quantile intervals will be wide.

### Cited Findings
- **Bandits.** Taufiq et al. "Conformal Off-Policy Prediction in Contextual Bandits." NeurIPS 2022, arXiv:2206.04405. It gives finite-sample-valid prediction intervals for outcomes under a target policy from data logged by a behaviour policy. Authors (background): Taufiq, Ton, Cornish, Teh, Doucet. — [arXiv PDF](https://arxiv.org/pdf/2206.04405); [NeurIPS 2022 poster](https://neurips.cc/virtual/2022/poster/54058)
- **Sequential settings.** Zhang, Shi, Luo. "Conformal Off-Policy Prediction." AISTATS 2023 (PMLR v206), arXiv:2206.06711. It extends conformal OPP to sequential/longitudinal settings. — [arXiv](https://arxiv.org/pdf/2206.06711); [PMLR](https://proceedings.mlr.press/v206/zhang23c/zhang23c.pdf)
- **MDPs.** Foffano, Russo, Proutiere (authors from background). "Conformal Off-Policy Evaluation in Markov Decision Processes." arXiv:2304.02574. Conformal intervals for a target policy's return in MDPs. — [arXiv HTML v2](https://arxiv.org/html/2304.02574v2)
- **Survey/thesis.** A 2025 work, "Uncertainty Quantification and Causal Considerations for Off-Policy Decision Making," covers this area. — [arXiv:2502.06011](https://arxiv.org/pdf/2502.06011)

### Inferences
- **Mechanism.** These build on weighted conformal prediction under covariate shift. The behaviour→target policy change is a known shift in the action distribution given state, so calibration points are reweighted by π_target(a|x)/π_behaviour(a|x).
- **For CNQ this is unusually clean,** because the decision "add stake 2 or not" can be evaluated *counterfactually from price data*. Both arms' outcomes are computable for every historical month: it is a full-information problem, not bandit feedback. Importance weighting is then unnecessary. You can directly compute both arms' month returns for all 34 months and apply plain split conformal or CRC.
  - The lesson: the CNQ problem is closer to *offline full-information policy selection* than to RL. That cuts the sample-complexity problem a lot.
  - The OPP machinery matters only if the policy influences future states, e.g. capital or path dependence across months, which here is minor.
- **Conformal "shielding" pattern** (from robotics, e.g. the CDT experiments). Keep a conservative fallback action. Let an RL policy act only when a conformal upper bound on its downside stays within budget. For CNQ: stake 2 is permitted only if the conformal lower bound on the month return given the day-2 state is above −10%.

### Gaps
- I did not find a dedicated "conformal policy learning" paper that *optimizes* a policy under a conformal constraint with finite-sample guarantees on the learned policy. Selection over many candidate policies needs multiple-testing control, e.g. Learn-then-Test (unverified).
- Robotics conformal-safety planning papers were not verified this session: Lindemann et al., RA-L 2023, arXiv:2210.10254; Dixit et al., L4DC 2023, arXiv:2212.00278.

---

## Q4. PAC-Bayes and high-confidence guarantees for policies trained on few episodes

### Takeaway
PAC-Bayes control gives high-probability upper bounds on a stochastic policy's expected cost, and you can optimize the bound directly. But it assumes training environments (here, signal-months) are i.i.d. draws, and with 34 episodes the bound slack is about ±28 percentage points even for a rule fixed in advance. Seldonian / high-confidence policy improvement offers the more practical template: return "No Solution Found" unless a held-out safety test passes.

### Cited Findings
- **PAC-Bayes control.** Majumdar, Farid, Sonar. "PAC-Bayes Control: Learning Policies that Provably Generalize to Novel Environments." arXiv:1806.04225 (v5 Aug 2020). A conference version, "PAC-Bayes Control: Synthesizing Controllers that Provably Generalize to Novel Environments", appeared at CoRL 2018 (PMLR v87). The paper gives high-probability upper bounds on the expected cost of stochastic policies across novel environments. For a finite policy class the bound is minimized by convex optimization ("Relative Entropy Programming"), and for neural policies by SGD. — [arXiv](https://arxiv.org/abs/1806.04225v5); [PMLR CoRL 2018](https://proceedings.mlr.press/v87/majumdar18a.html)
- **Seldonian algorithms.** Thomas et al. "Preventing undesirable behavior of intelligent machines." *Science* 366 (2019). The framework lets the user specify a behavioural constraint g(θ) ≤ 0 that must hold with probability ≥ 1−δ. The algorithm splits data into candidate selection and a safety test using high-confidence bounds, and returns "No Solution Found" if it cannot certify the constraint. — [ADS record](https://ui.adsabs.harvard.edu/abs/2019Sci...366..999T); [UMass Seldonian overview](https://aisafety.cs.umass.edu/seldonian/overview.html)

### Inferences
- **Bound size at n = 34 (computed, standard McAllester/Maurer-type bound, form from background).** Use L ≤ L̂ + sqrt((KL + ln(2√n/δ))/(2n)) with δ = 0.05:
  - KL = 0 (one rule fixed before seeing data): slack ≈ 0.283.
  - A uniform prior over 20 candidate rules (KL = ln 20): slack ≈ 0.352.

  On a [0,1] success indicator this is close to uninformative. The kl-inverse form is tighter near 0 or 1 and is the right choice for rare-breach indicators.
- **Clopper–Pearson on breach frequency (computed).** If a candidate rule has 0 breaches in 34 months, the 95% upper bound on the per-month breach probability is 8.4%. With 1 breach it is 13.2%. Goal 4 needs zero breaches in 12. Under i.i.d. months with q = 8.4%, P(no breach in 12) = 0.916^12 ≈ 0.35. With q = 3%, it is ≈ 0.69. **The "no month below −10%" clause cannot be certified statistically from 34 months.** It has to be made *structural*, via stops or position caps that make a −10% month mechanically impossible or very improbable irrespective of the signal.
- **Clopper–Pearson on success frequency (computed).** 95% lower bounds from 34 months: 26 successes → 0.615; 28 → 0.681; 30 → 0.751. Under i.i.d., P(≥8 of 12) is 0.632 at p = 0.667, 0.842 at p = 0.75, and 0.927 at p = 0.80. So even 28/34 historical successes certify only about a 60–70% chance of meeting the 8/12 count.
- **Non-i.i.d. PAC-Bayes.** Variants exist for martingale or mixing data (Seldin et al. 2012; Alquier & Guedj 2018, arXiv:1610.07193; Chugg, Wang, Ramdas 2023, arXiv:2302.03421, time-uniform bounds; all from background, not verified). They pay with mixing-time constants that are unknowable for regime-switching commodity markets.
- **CNQ adaptation (Seldonian).** Split the 34 months, e.g. 2021–22 for candidate search and 2023 for the safety test. Accept a rule (stake-2 trigger plus stop) only if the one-sided Clopper–Pearson or Hoeffding bound on the breach rate is ≤ threshold AND the bound on the success rate exceeds the target. Otherwise default to "stake 1 only with hard stop". The honest outcome with 12 safety-test months is usually "No Solution Found" for anything aggressive. That outcome is informative in itself.

### Gaps
- I did not fetch the number of training environments used in the PAC-Bayes control experiments, or the exact bound form in that paper.
- PAC-Bayes for RL value functions (e.g. PAC-Bayesian soft actor-critic, arXiv:2301.12776, from background) was not verified.

---

## Q5. Transfer / multi-task learning across related assets (hierarchical Bayesian pooling)

### Takeaway
Hierarchical Bayesian bandits and meta-Thompson-sampling formalize "learn a shared prior from related tasks, then adapt per task". Their regret bounds improve with the number of tasks. That is the right tool to borrow strength from the 5 oil peers plus ETFs, raising the effective sample from about 34 to about 150–200 signal-months. But the bounds are Bayesian (they assume the hierarchical model is correct) and do not protect against a common sector shock that hits all assets simultaneously.

### Cited Findings
- **Hierarchical Bayesian bandits.** Hong, Kveton, Zaheer, Ghavamzadeh (authors from background). "Hierarchical Bayesian Bandits." AISTATS 2022 (PMLR v151), arXiv:2111.06929. A hierarchical Thompson-sampling framework covering multi-task, meta-learning and federated bandits, with Bayes regret bounds that reflect the benefit of the shared hyper-prior. — [arXiv](https://arxiv.org/abs/2111.06929v2); [PMLR](https://proceedings.mlr.press/v151/hong22c.html)
- **Offline version.** "Multi-Task Off-Policy Learning from Bandit Feedback" (arXiv:2212.04720) extends hierarchical pooling to *offline* policy learning from logged data. That matches the CNQ backtest setting better than online bandits do. — [ar5iv](https://ar5iv.labs.arxiv.org/html/2212.04720)
- **Empirical-Bayes variant.** "Empirical Bayesian Multi-Bandit Learning" (arXiv:2510.26284, 2025) is a recent variant that estimates the shared prior from data. — [arXiv](https://arxiv.org/abs/2510.26284)

### Inferences
- **Why these were developed.** Per-task data is scarce but tasks are related. A hyper-prior μ ~ Q, with θ_task ~ P(·|μ), lets each new task start from an informed prior. Regret then scales with the uncertainty about θ_task given μ, not with the uncertainty from scratch.
- **CNQ adaptation.**
  - Model each asset's signal-month outcome (success indicator, month return, breach indicator) as θ_asset ~ N(μ_sector, τ²), with partial pooling via a Bayesian logistic or beta-binomial model.
  - Fit μ_sector and τ on peers. CNQ's posterior then shrinks toward the sector mean in proportion to how little CNQ data there is.
  - This is particularly useful for the *rare breach event*. Peers give more instances of "sector slide" months, so a rule that kept every peer above −10% in those months is more credible than one tested on CNQ's single July 2021.
- **Caveats.**
  - Peers are highly correlated: oil beta and sector shocks are common. Pooled observations in the same calendar month are *not* independent, so the effective sample is far less than 6×34.
  - Pool across assets *within* a month only through a shared month-level random effect, or the posterior will be overconfident.
  - Exchangeability across assets (not across time) is the more defensible assumption, and it can feed conformal/CRC calibration with about 150+ asset-months. Use a cluster/group-conformal treatment that respects within-month dependence.
- **Data needs.** The same signal definition must be applied mechanically to every peer. If the CNQ signal is discretionary (screenshots), it must first be codified.

### Gaps
- I did not verify the exact regret bounds or the author list of arXiv:2212.04720 and arXiv:2510.26284.
- I found no paper applying hierarchical Bayesian bandits to cross-asset trading rules with monthly signals. Finance-specific Bayesian shrinkage of strategy performance was not surveyed.

---

## Q6. Active learning / experimental design for trading rules

### Takeaway
No source was gathered in this session that applies active learning to trading rules. The structural reason: in markets you cannot choose which states to observe. Only *which hypotheses or rules to evaluate* is under the researcher's control. Experimental-design ideas therefore become multiple-testing and best-arm-identification discipline on a fixed historical dataset, plus paper-trading allocation going forward.

### Cited Findings
- No primary sources were retrieved this session on active learning for trading. The satisficing-bandit work below (Feng, Ma, Zhu) frames "find any arm above threshold" as a sample-efficient alternative to finding the best arm. — [arXiv:2406.06802](https://arxiv.org/abs/2406.06802)

### Inferences
- **Fixed-budget best-arm identification / top-two Thompson sampling** (background: Russo 2016/2020; Karnin et al. 2013; not verified). Use these for *forward* paper-trading: with ~12 new signals a year, allocate shadow tracking to the 2–3 candidate rules whose posterior probability of being the best "Goal-4-satisficing" rule is highest. Stop tracking dominated rules.
- **Backtest overfitting control is the relevant "design" constraint with 34 months.** Examples are the deflated Sharpe ratio and the probability of backtest overfitting (Bailey, Borwein, López de Prado, Zhu; pre-2019, background, not verified). Every additional rule variant tried on the same 34 months erodes any guarantee from Q1–Q4. PAC-Bayes's KL = ln M and Learn-then-Test's family-wise correction are the formal versions of this.
- **"Synthetic experiments" via peers.** Choose which peer-months to inspect, e.g. all sector-slide months across peers, to stress-test the crash-separation question. That is the closest legitimate analogue of active learning here: a targeted search for counterexamples.

### Gaps
- No verified 2019–2026 papers on active learning or Bayesian experimental design for trading rules. This needs a dedicated search.

---

## Q7. RL objectives tied to "k-of-n" counting goals (satisficing, probability of reaching a target count)

### Takeaway
Goal 4 is a *threshold/probability-of-success* objective, not an expected-return objective. Satisficing-bandit theory shows that targeting "good enough" instead of "best" can give constant (not growing) regret when a satisficing option exists. Separately, the exact Goal-4 objective is a small finite-horizon MDP over the state (months left, successes so far, breach flag) and can be solved by dynamic programming over a calibrated per-month outcome model.

### Cited Findings
- **Satisficing regret.** Feng, Ma, Zhu. "Satisficing Regret Minimization in Bandits: Constant Rate and Light-Tailed Distribution." arXiv:2406.06802. ICLR 2025 (poster listed on iclr.cc).
  - Satisficing regret = cumulative deficit of the chosen arm's mean reward relative to a threshold.
  - SELECT attains constant expected satisficing regret in the realizable case (some arm exceeds the threshold) and falls back to the oracle's standard regret otherwise.
  - SELECT-LITE adds a light-tailed regret distribution.
  - Experiments: synthetic data and dynamic pricing.

  — [arXiv](https://arxiv.org/abs/2406.06802); [ICLR 2025 poster](https://iclr.cc/virtual/2025/poster/30941)

### Inferences
- **Exact Goal-4 formulation.** State s_t = (months remaining m, successes so far k, breached ∈ {0,1}). Terminal reward 1{k ≥ 8 and breached = 0}. Each month the action a ∈ {stake 1 only, stake 1 + stake 2, tighter stop, skip} induces a distribution over (success, breach). The Bellman recursion V(m,k,0) = max_a [p_a·V(m−1,k+1,0) + (1−p_a−q_a)·V(m−1,k,0) + q_a·0] is tiny (12×13 states) and can be solved exactly. Here p_a is P(success, no breach) and q_a is P(breach).
- **What the DP prescribes.**
  - This is like Dubins–Savage "bold vs timid play" (background). When behind schedule (k small, m small), take more risk (stake 2).
  - When ahead, play timid. Once k reaches 8, *any* breach risk is pure downside, so the optimal action is "stake 1 only with tight stop" or "skip".
  - This gives a principled schedule for the optional second stake.
- **Calibrating p_a and q_a.** Use the hierarchical pooled posterior (Q5) for the point estimate and Clopper–Pearson or CRC for conservative bounds (Q2, Q4). Then solve the DP under the pessimistic (p_a lower bound, q_a upper bound) model. This is a robust-MDP variant that guards against overestimating stake-2 safety.
- **Satisficing view of rule selection.** Among candidate rules, pick any rule whose certified lower bound on P(Goal 4) exceeds a threshold, e.g. 0.5. Do not chase the best backtest. SELECT-style lower-confidence-bound testing matches this and is less prone to overfitting than argmax selection.
- **Related objectives (background, not verified):** quantile/percentile MDPs (Li, Zhong, Brandeau, Operations Research 2022), CVaR RL, and chance-constrained MDPs with state augmentation by accumulated reward (Bäuerle & Rieder). The DP above is the special case for a counting goal.

### Gaps
- I did not verify Russo & Van Roy, "Satisficing in time-sensitive bandit learning" (Math. OR 2022, arXiv:1803.02855), or Hajiabolhassan & Ortner on satisficing in MDPs (2023).
- I found no paper that targets "k-of-n months above threshold with no catastrophic month" in trading specifically.

---

## Q8. Synthesis: what these methods can and cannot do for the CNQ first-breach problem

### Takeaway
Every adaptive method surveyed (ACI, CDT, online learners) reacts only *after* realized losses. Their guarantees are time-averages with O(1/T) slack, so none can prevent the first breach. Batch methods (CRC, conformal OPP, PAC-Bayes, Seldonian) give pre-commitment guarantees, but only under exchangeability of signal-months and with wide margins at n = 34. Given the finding that July 2021 is not separable by day 2, the defensible design is:
1. a *structural* breach cap (stop/position limits) that makes −10% unreachable,
2. conformal/CRC calibration of the *aggressiveness knob* (stake-2 size, stop distance), using peer-pooled data,
3. a k-of-n DP that schedules stake 2 by how far ahead or behind the count is.

### Cited Findings
- CDT needs a λ^safe that is safe for *all* sequences ("eventual safety") and gives no guarantee before step K. — [CDT PDF](https://arxiv.org/pdf/2310.05921v3)
- ACI's bound is roughly tight right after initialization, i.e. early-period miscoverage can be large. — [ACI PDF](https://arxiv.org/pdf/2106.00170v3)
- CRC's guarantee is marginal and degrades by B·ΣTV under shift. — [CRC PDF](https://arxiv.org/pdf/2208.02814)
- Weighted (non-exchangeable) conformal loses coverage by Σ w̃_i·d_TV, and is small only when drift is slow or the changepoint is far back. — [Barber et al. PDF](https://arxiv.org/pdf/2202.13415)

### Inferences
- **Concrete pipeline for CNQ:**
  - (a) Codify the signal and apply it to CNQ plus the 5 peers plus ETF proxies, giving about 150–200 signal-months.
  - (b) For each candidate (stop distance s, stake-2 rule r), compute full-information month returns. Both arms are computable from prices, so no importance weighting is needed.
  - (c) Use CRC with the loss 1{month < −10%}, monotone in s, to pick the loosest stop with expected breach ≤ α. Calibrate on pooled peer-months with month-clustered exchangeability, and report CNQ-only as a check.
  - (d) Validate with a Seldonian-style held-out 2023 safety test.
  - (e) Run the Goal-4 DP with pessimistic p_a and q_a to schedule stake 2.
  - (f) Live, run CDT on the stake-2 knob, initialized at λ^safe = "no stake 2". It only *relaxes* after demonstrated safe months, which makes the first-breach risk the stake-1-with-stop risk alone.
- **State plainly in the final report:**
  - With 34 months, a 95% guarantee of "≤ 1 breach per 12 months" is unattainable statistically. Even 0/34 breaches gives a 95% upper bound of 8.4% per month, i.e. about a 65% chance of at least one breach in 12 months under the pessimistic rate.
  - So the no-breach clause must be engineered (stops and caps), not learned.
- **Where the extra statistical strength would come from:**
  - Peer pooling, which is the biggest lever.
  - Treating the stake-2 decision as full-information, not bandit.
  - Satisficing selection instead of argmax.

### Gaps
- Whether a hard stop on stake 1 is realistic intraday (gap risk on 5-min bars, overnight gaps across a four-day slide) was not researched. It determines whether the "structural cap" is truly structural.
- I found no empirical study of conformal or PAC methods on monthly single-stock signals with n < 50 to benchmark against.
