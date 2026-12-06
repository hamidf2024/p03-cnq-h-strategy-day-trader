# Safe and Constrained RL with Zero- or Bounded-Violation Guarantees (2015-2026), Adapted to a Tiny-Sample Monthly CNQ Trading Goal

Scope: methods that promise few or no constraint violations (shields, safety layers, Lyapunov, CPO/RCPO, Recovery RL, conservative safety critics, control barrier functions, chance/CVaR constraints, Saute safety-budget augmentation, conservative bandits, high-confidence/Seldonian policy improvement, robust/pessimistic methods). Each method is judged for use with tens of episodes and a prior model.

Problem recap used for the adaptations: CNQ, about 1 signal/month, about 34 training months (2021-2023). Stake 1 is bought at the signal-day close (+3% target, 10-15% stop, 60-session limit). Stake 2 is optional (next morning, or a 3-6% dip limit). Goal 4: in 12 months, at least 8 months with month total >= +5%, at most 2 losing months, and each losing month >= -10%. Failure mode: a multi-day sector slide right after a signal (July 2021: four daily falls of 2-5%) breaks the -10% floor. Learners that need to see a breach first (RCPO Lagrangian bandit, UCB/LinUCB, Dirichlet-TS) never learn the floor before it is breached.

---

## Q1. Method catalog: core idea, paper, guarantee, pros/cons, data needs, adaptation

### Takeaway
Methods split into two groups. The first group (shields, safety layers with a known constraint model, CBFs, Lyapunov with a known-safe baseline, Saute solved on a model, conservative bandits with a safe baseline) puts the safety knowledge in before learning starts and can avoid the first violation. The second group (CPO, RCPO/Lagrangian, Recovery RL, conservative safety critics, HCPI/SPIBB) learns or certifies safety from data. With 34 episodes, the second group gives either expectation-only guarantees or certificates that need more data than is available.

### Cited Findings

**Surveys (for framing)**
- Garcia & Fernandez (2015), "A Comprehensive Survey on Safe Reinforcement Learning", JMLR 16. The canonical taxonomy splits methods that modify the optimization criterion (worst-case, risk-sensitive, constrained) from methods that modify exploration using external knowledge — [JMLR](https://jmlr.org/papers/v16/garcia15a.html). (The taxonomy is from my knowledge of the paper; the page was not fetched in this session.)
- Gu et al. (2022), "A Review of Safe Reinforcement Learning: Methods, Theory and Applications", arXiv 2205.10330 (revised through v5) — [arXiv](https://arxiv.org/abs/2205.10330).
- Brunke et al. (2022), "Safe Learning in Robotics: From Learning-Based Control to Safe RL", Annual Review of Control, Robotics, and Autonomous Systems, arXiv 2108.06266 — [arXiv](https://arxiv.org/abs/2108.06266). (ID and venue are from my knowledge; not fetched.)

**1. Shielding (Alshiekh, Bloem, Ehlers, Könighofer, Niekum, Topcu; AAAI 2018; arXiv 1708.08611)**
- Core idea: synthesize a reactive "shield" from a temporal-logic safety specification and an abstraction of the environment dynamics, and run it alongside the learner — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/11797).
- Two forms. A preemptive shield gives the learner the list of safe actions at each step ("minimum interference"). A post-posed shield monitors the learner's chosen action and overrides it only if it would violate the specification — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611).
- Construction: LTL safety specification, then a safety automaton, then a safety game against the abstraction. The winning strategy is the shield, computed upfront — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611).
- Guarantee: the specification holds during learning and execution "regardless of how fast the learning process converges". The guarantees are largely independent of the learning algorithm. Building the shield costs depend on the specification and the abstraction, not on parts of the state space irrelevant to safety — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611).
- Data needs: none for safety. The cost is a correct, conservative abstraction of the dynamics (prior knowledge). Con: if the abstraction misses a scenario (for example, a slide deeper than modeled), the guarantee does not cover it.

**2. Probabilistic shields (Jansen, Könighofer, Junges, Serban, Bloem; CONCUR 2020; arXiv 1807.06096)**
- Uses formal verification (probabilistic model checking) to compute the probabilities of critical decisions within a safety-relevant fragment of the MDP. The shield keeps the RL agent within safety constraints "with high probability". The paper reports orders of magnitude fewer episodes needed on PAC-MAN and a service-robot case — [arXiv](https://arxiv.org/abs/1807.06096v2); [Dagstuhl LIPIcs CONCUR 2020](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.CONCUR.2020.3).
- Needs a model of only the safety-relevant part of the MDP; the rest can be unknown — [arXiv](https://arxiv.org/abs/1807.06096v2).
- A 2025 follow-up, "Probabilistic Shielding for Safe Reinforcement Learning" (arXiv 2503.07671), exists — [arXiv](https://arxiv.org/html/2503.07671v3). Its content was not reviewed.

**3. Safety layer (Dalal, Dvijotham, Vecerik, Hester, Paduraru, Tassa; 2018; arXiv 1801.08757)**
- "Safe Exploration in Continuous Action Spaces". It adds a differentiable safety layer on top of the policy that projects each action onto a linearized constraint set in closed form. The constraint sensitivity model is learned from single-step transitions collected beforehand. The paper reports zero constraint violations in its physics environments — [arXiv](https://arxiv.org/pdf/1801.08757); [ar5iv](https://ar5iv.labs.arxiv.org/html/1801.08757). (Details are from my knowledge of the paper; the abstract was not fetched in this session.)
- Pros: a one-step, closed-form correction. Cons: it is only one-step (myopic), so a slide that unfolds over four days is not seen by a one-step linear model unless the constraint is defined on a multi-step quantity, such as a worst-case drawdown bound.

**4. Lyapunov-based safe RL (Chow, Nachum, Duenez-Guzman, Ghavamzadeh; NeurIPS 2018; arXiv 1805.07708; plus the 2019 continuous-control version, arXiv 1901.10031)**
- The abstract claims an "effective way to guarantee the global safety of a behavior policy during training via a set of local, linear constraints" — [arXiv](https://arxiv.org/abs/1805.07708v1); [NeurIPS](https://proceedings.neurips.cc/paper/2018/hash/4fe5149039b52765bde64beb9f674940-Abstract.html).
- (Not confirmed from the abstract.) The Lyapunov function is built from a baseline feasible policy, and each update stays inside the set of policies that the Lyapunov constraint certifies.

**5. Constrained Policy Optimization (CPO; Achiam, Held, Tamar, Abbeel; ICML 2017; arXiv 1705.10528)**
- A trust-region policy search for CMDPs with guarantees of near-constraint satisfaction at each iteration — [arXiv](https://arxiv.org/abs/1705.10528v1); [PMLR](https://proceedings.mlr.press/v70/achiam17a.html).
- Constraints are on the expected discounted cost. Saute experiments report outlier trajectories that violate the budget under CPO and Lagrangian TRPO — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Data needs: on-policy batches of many trajectories per update. Unsuitable for 34 episodes.

**6. RCPO / Lagrangian methods (Tessler, Mankowitz, Mannor; ICLR 2019; arXiv 1805.11074)**
- Lagrangian methods enforce the budget only in expectation, so individual trajectories can violate it — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- The multiplier rises only after violations are observed (a property of primal-dual updates). This is the mechanism behind the project's "cannot learn the floor before the first breach" finding. (The arXiv ID is from my knowledge; not fetched.)

**7. Recovery RL (Thananjeyan, Balakrishna, Nair, Luo, Srinivasan, Hwang, Gonzalez, Ibarz, Finn, Goldberg; IEEE RA-L 2021; arXiv 2010.15920)**
- Uses offline data to learn about constraint-violating zones before policy learning. It splits control into a task policy (reward only) and a recovery policy that takes over when violation is likely. It is reported 2-20x more efficient at trading violations against task success in simulation, and about 3x on a physical robot — [arXiv](https://arxiv.org/abs/2010.15920v1); [ar5iv](https://ar5iv.labs.arxiv.org/html/2010.15920).
- Data needs: an offline dataset that contains violations. Key adaptation point: that dataset can be synthetic (stress paths).

**8. Conservative Safety Critics (CSC; Bharadhwaj, Kumar, Rhinehart, Levine, Shkurti, Garg; ICLR 2021; arXiv 2010.14497)**
- Learns a conservative safety estimate of states with a critic, and "provably upper bound[s] the likelihood of catastrophic failures at every training iteration". The method converges and is asymptotically no worse than standard RL. It reports significantly fewer training failures than prior methods — [arXiv](https://arxiv.org/abs/2010.14497v2); [ICLR](https://iclr.cc/virtual/2021/poster/2600).
- Con: the critic is learned from experience, so the bound holds only to the extent the critic has seen failure-like states. Deep-RL data scale.

**9. Control barrier functions in RL (Cheng, Orosz, Murray, Burdick; AAAI 2019; arXiv 1903.08792)**
- "End-to-End Safe RL through Barrier Functions for Safety-Critical Continuous Control Tasks". It combines model-free RL with a model-based CBF safety filter, and learns the unknown dynamics online with Gaussian processes, to keep safety during learning — [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/4213); [arXiv](https://arxiv.org/pdf/1903.08792). (Mechanism from my knowledge of the paper.)
- The CBF idea: keep h(x) >= 0 by requiring h(x_{t+1}) >= (1 - eta) h(x_t). Safety is forward-invariant as long as the model (with its uncertainty bound) is right.

**10. Chance / percentile (CVaR) constraints (Chow, Ghavamzadeh, Janson, Pavone; JMLR 18, 2018; arXiv 1512.01629)**
- "Risk-Constrained RL with Percentile Risk Criteria". It treats CMDPs with chance constraints and CVaR constraints, solved with Lagrangian policy-gradient and actor-critic algorithms — [JMLR](https://jmlr.org/papers/v18/15-636.html); [arXiv](https://arxiv.org/abs/1512.01629v1).
- Con: still a Lagrangian, learned from sampled trajectories. It needs many tail samples to estimate CVaR at the 5-10% level.

**11. Saute RL (Sootla, Cowen-Rivers, Jafferjee, Wang, Mguni, Wang, Bou-Ammar; ICML 2022; arXiv 2202.06558)** — the details are under Q3
- Goal: satisfy constraints "almost surely (or with probability one)". The constraint is folded into the state as the remaining safety budget and the objective is reshaped. The paper says it is plug-and-play with any RL algorithm and that it generalizes across budgets — [arXiv](https://arxiv.org/abs/2202.06558); [PMLR](https://proceedings.mlr.press/v162/sootla22a.html).
- A follow-up, Simmer (Sootla et al., NeurIPS 2022, "Enhancing Safe Exploration Using Safety State Augmentation", arXiv 2206.02675), schedules the safety budget during training. (From my knowledge; not fetched.)

**12. Conservative (safe-baseline) bandits (Kazerouni, Ghavamzadeh, Abbasi-Yadkori, Van Roy; NeurIPS 2017; arXiv 1611.06426)**
- CLUCB keeps its performance "above a fixed percentage of the performance of a baseline strategy, uniformly over time". Its regret is standard LinUCB regret plus a constant (horizon-independent) cost of conservatism — [arXiv](https://www.arxiv.org/abs/1611.06426); [NeurIPS 2017](https://nips.cc/virtual/2017/poster/9172).
- Related work: "Improved Algorithms for Conservative Exploration in Bandits" (arXiv 2002.03221) — [arXiv](https://arxiv.org/pdf/2002.03221); "Safe Linear Stochastic Bandits" (arXiv 1911.09501) — [arXiv](https://arxiv.org/pdf/1911.09501).
- Why it matters: this is the bandit-native version of "explore only with money already earned". The project already uses LinUCB, so this is a direct drop-in.

**13. High-Confidence Policy Improvement / Seldonian (Thomas, Theocharous, Ghavamzadeh; ICML 2015)**
- The user picks a performance lower bound rho- and a confidence delta. The algorithm returns a policy whose chance of performing below rho- is at most delta, or else "No Solution Found" — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf).
- The bound is exact only with concentration inequalities. The t-test and BCa bootstrap variants are "semi-safe" (their assumptions are typically false but reasonable) — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf).
- Data: the concentration-inequality variant needed about 900 trajectories (about 400 with k-fold) on Mountain Car. BCa allowed guaranteed improvement from as few as 50 trajectories in the incremental setting — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf).
- Related work: SPIBB (Laroche, Trichelair, Tachet des Combes; ICML 2019; arXiv 1712.06924) keeps the baseline policy wherever data is scarce — [PMLR](https://proceedings.mlr.press/v97/laroche19a.html); [arXiv](https://arxiv.org/abs/1712.06924v5). The Seldonian framework appears in "On Ensuring that Intelligent Machines Are Well-Behaved" (arXiv 1708.05448) — [arXiv](https://arxiv.org/pdf/1708.05448).

### Inferences
- For 34 episodes, CPO, CSC, Recovery RL with a learned critic, and CVaR policy gradients are all data-starved. Their value here is conceptual (a task/recovery split, a conservative critic), not as trainable algorithms.
- HCPI needs at least about 50 trajectories even with the least conservative (BCa) test, so 34 real months cannot certify a new policy at useful confidence. HCPI-style certification would have to run on simulated or bootstrapped months, and then the guarantee is only as good as the simulator.
- The methods that fit the data size are (a) a prior-knowledge shield or safety filter, (b) a Saute budget state solved by dynamic programming on a small, hand-built state space, and (c) conservative bandits with a known-safe baseline arm.

### Gaps
- The exact CSC bound, the Lyapunov baseline requirement, and the Dalal/CBF mechanism text were not verified from full text in this session. They are marked as "from my knowledge" above.
- No paper found applies these safe-RL methods to monthly trading P&L floors specifically.

---

## Q2. Which methods guarantee safety BEFORE the first violation (prior-knowledge vs learned)?

### Takeaway
Only methods whose safety knowledge exists before deployment can avoid the first breach. That knowledge can be a shield or abstraction, a constraint model, a known-safe baseline policy, or a model-based Saute/DP solution. Lagrangian, UCB, and Thompson-sampling learners must observe costs to adapt, so a first breach is structurally unavoidable for them. This matches the project's experience.

### Cited Findings
- Shield guarantees hold "during learning and execution ... regardless of how fast the learning process converges", because the shield is computed upfront from the specification and a dynamics abstraction — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611).
- Probabilistic shields give high-probability safety from the first episode, provided the safety-relevant MDP fragment is modeled — [arXiv](https://arxiv.org/abs/1807.06096v2).
- Conservative bandits hold the baseline-relative constraint "uniformly over time", including round 1, because they fall back to the known baseline until confidence bounds certify the alternative — [arXiv](https://www.arxiv.org/abs/1611.06426).
- Saute explicitly "does not address constraint violations during training". Its almost-sure property belongs to the optimal policy of the augmented MDP — [Saute PDF](https://arxiv.org/pdf/2202.06558). So Saute avoids violations before the first breach only if the augmented MDP is solved offline (on a model or simulator) before deployment.
- Recovery RL learns violating zones from offline data before online learning — [arXiv](https://arxiv.org/abs/2010.15920v1). This is pre-breach safety only if the offline data contains the relevant violations.
- Lagrangian (RCPO, CPO-style) methods enforce budgets only in expectation, and individual trajectories can violate them — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- HCPI either returns a policy certified with probability 1-delta from historical data, or returns "No Solution Found" and keeps the current safe policy — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf).

### Inferences
- Ranking by how strongly each method protects before the first breach in this problem:
  1. A deterministic worst-case shield (from a path model).
  2. A probabilistic shield (from a stochastic path model).
  3. A conservative bandit with a safe baseline arm.
  4. A Saute/DP policy solved offline on stress-augmented simulation.
  5. Recovery RL with a synthetic violation dataset.
  6. HCPI certification (too little data).
  7. Lagrangian, UCB, or TS learners (no pre-breach protection).
- The July 2021 case is a structural problem: no learner can infer the floor from 2021-2023 data alone before July 2021 happens. The floor must come from a prior that covers slides like it, such as CNQ/XLE history from 2000-2020 (2008, 2014-15, 2020) or a parametric stress model.
- Statistical note (my own arithmetic): with 0 breaches observed in n months, the exact one-sided 95% upper bound on the monthly breach probability is 1 - 0.05^(1/n), about 3/n (the "rule of three"). For n = 34 that is about 8.4%. For a 12-month test window this gives an expected 1+ breaches, so empirical data alone cannot certify the floor.

### Gaps
- No source was found that quantifies how conservative a shield abstraction needs to be for financial gap risk, where an overnight gap jumps past the stop.

---

## Q3. How do budget-augmented states (remaining loss budget in the month) work?

### Takeaway
Saute adds a state variable z_t: the remaining safety budget, normalized to the range [0, 1]. Each step's safety cost is subtracted from it. When z_t goes negative, the task reward is replaced by a large penalty. The policy therefore conditions on how much budget is left, and the constraint is enforced per trajectory, not on average. The same augmentation fits a monthly loss budget naturally. For this problem's tiny state space, it can be solved exactly by dynamic programming instead of RL.

### Cited Findings
- Update rule: z_{t+1} = (z_t - l(s_t, a_t)) / gamma_l, with z_0 = d (the budget). In the implementation it is normalized as z_{t+1} = (z_t - l/d) / gamma_l with z_0 = 1, and gamma_l = 1 in the experiments — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Reshaped cost: c~_n(s, z, a) = c(s, a) if z >= 0, and n if z < 0. Here n is a hyperparameter (n = 200 for the double pendulum; ablation tested 0 to 100000). The deterministic derivation uses n = infinity — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Theory: the Bellman equation holds for the Saute MDP. Optimal values V_n* converge monotonically to V_inf* as n grows. If the n = infinity optimal policy has finite cost, it is optimal for the almost-surely constrained problem, because finite cost implies z_t >= 0 almost surely (Theorems 2-3). The authors note that the large-n policy may not approximate the almost-sure solution in some settings — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Generalization: the budget is the initial safety state, so one policy can run under different budgets. A policy trained at budget 60 performed like policies trained at 40 and 80. Training with budgets sampled from [5, 100] improved safety over the naive approach — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Limitations: multiple constraints are not treated; each constraint adds a state dimension; violations during training are not addressed; very large n can cause numerical issues; almost-sure safety may be too strict — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- In empirical results, Saute TRPO/PPO/SAC kept essentially all trajectories within budget, while Lagrangian TRPO and CPO had outlier violations — [Saute PDF](https://arxiv.org/pdf/2202.06558).

### Inferences
Mapping to Goal 4. This is a design proposal.
- **Monthly loss budget z_m.** Set z = (10% + month-to-date realized P&L + worst-case open-position mark) / 10%. Reset z = 1 at each month start (gamma_l = 1). The safety cost per day is the day's P&L loss.
- **Losing-month token count k.** Start with k = 2 tokens per 12-month window. A losing month spends a token, and k < 0 triggers the penalty. This is a second Saute dimension. The paper does not treat multiple constraints, but with a DP solver two dimensions are trivial.
- **Goal progress (not a safety constraint).** Track h = target months still needed (8 at start) and r = months remaining. Including (h, r) lets the policy know when it can afford to skip a risky second stake. This is the same augmentation trick applied to the goal rather than the constraint.
- **State size.** The state (z discretized into about 20 bins, k in {0, 1, 2}, h in 0..8, r in 1..12, trade-phase variables) has only tens of thousands of cells. It can be solved by backward induction on a return model (block bootstrap plus injected stress slides) in seconds. There is no function approximation and no online learning, so the almost-sure property holds with respect to the model, before deployment.
- **Budget generalization.** This lets the same table be queried at a tighter floor (for example -8%) as a safety margin against model error.

### Gaps
- Saute's multi-constraint extension and its interaction with a non-safety goal counter (h, r) have not been studied in the papers retrieved.

---

## Q4. Worst-case / robust MDPs and pessimistic safety for rare events

### Takeaway
For rare multi-day slides, the relevant tools are: worst-case (minimax) criteria from the Garcia & Fernandez taxonomy, robust MDPs with an uncertainty set over transition models, pessimistic offline methods (HCPI lower bounds, SPIBB baseline bootstrapping), and CVaR or chance constraints. With 34 episodes, the uncertainty set or stress scenarios must be specified from prior knowledge. They cannot be estimated.

### Cited Findings
- Garcia & Fernandez identify worst-case criteria as one class of safe RL: optimizing the return under the worst outcome or the worst model in an uncertainty set — [JMLR](https://jmlr.org/papers/v16/garcia15a.html). (Taxonomy from my knowledge of the paper.)
- Percentile (VaR/chance) and CVaR constraints in CMDPs: a policy can be required to keep P(loss > threshold) <= delta, or to keep CVaR_alpha bounded — [JMLR](https://jmlr.org/papers/v18/15-636.html).
- Pessimism in offline improvement: HCPI deploys a new policy only when a high-confidence lower bound beats a threshold. Otherwise it keeps the current policy ("No Solution Found") — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf). SPIBB copies the baseline policy in state-action pairs with too few samples — [PMLR](https://proceedings.mlr.press/v97/laroche19a.html).
- CSC applies pessimism to safety by overestimating risk with a conservative critic, which bounds the failure probability per iteration — [arXiv](https://arxiv.org/abs/2010.14497v2).
- Lagrangian/expectation constraints do not prevent tail trajectories — [Saute PDF](https://arxiv.org/pdf/2202.06558).

### Inferences
- **Robust-MDP adaptation.** Define an ambiguity set of daily-return models for CNQ after a signal: (i) the 2021-2023 empirical distribution; (ii) a regime with negative drift and higher volatility that reproduces sector slides; (iii) a gap-down regime where overnight moves exceed the stop. The policy for the second stake and for sizing maximizes the minimum (or the CVaR) of month value across these models. This is the robust counterpart of the Saute DP above.
- **Path-based worst case beats single-day worst case.** The July 2021 slide was four 2-5% falls. Compounded, four 2% falls give about -7.8% and four 5% falls give about -18.5% (my arithmetic). The uncertainty set must therefore cover multi-day cumulative drawdowns over 3-5 sessions, not single-day jumps. A one-step safety layer (Dalal-style) would miss it unless the constraint is defined on the multi-day worst-case drawdown.
- **Pessimism matched to sample size.** Use SPIBB-style rules, so the bot reverts to the baseline (stake 1 only, small size) in any context bin with fewer than N observed signals. Many bins will have fewer than 5 examples, so the learner deviates only where it has evidence.
- **Calibration source.** The stress magnitudes should come from a longer, out-of-sample history (CNQ or XLE/XEG, 2000-2020) or analyst priors, never from the 34 training months alone.

### Gaps
- No primary source was retrieved in this session on robust MDPs (for example, Iyengar 2005 or Nilim & El Ghaoui 2005; both pre-2015) or on newer distributionally robust safe RL, so these are not cited.
- No retrieved paper evaluates robust safe RL on financial drawdown floors.

---

## Q5. Concrete inventive adaptations for the CNQ monthly problem

### Takeaway
The most promising design layers several pieces. A worst-case path shield (prior knowledge) decides whether a second stake is allowed, and how large, using the remaining month budget. A Saute-style augmented state (z, k, h, r) is solved by DP on a stress-augmented simulator. A conservative-bandit learner explores only with cushion already earned. Recovery-RL-style exit rules with synthetic violation data handle a slide that has already started. Together these give a floor guarantee relative to the modeled worst slide from day 1, which none of the current learners can.

### Cited Findings (mechanisms being borrowed)
- Preemptive shield: give the learner only the safe action set — [ar5iv](https://ar5iv.labs.arxiv.org/html/1708.08611).
- Probabilistic shield: block actions whose model-checked violation probability is too high — [arXiv](https://arxiv.org/abs/1807.06096v2).
- Saute budget state and penalty when the budget is exhausted — [Saute PDF](https://arxiv.org/pdf/2202.06558).
- Conservative bandit: performance stays above (1 - alpha) times the baseline, uniformly over time — [arXiv](https://www.arxiv.org/abs/1611.06426).
- Recovery policy that takes over near violating zones, learned from offline data — [arXiv](https://arxiv.org/abs/2010.15920v1).
- HCPI/SPIBB fallback to the baseline when evidence is weak — [PDF](https://people.cs.umass.edu/%7Epthomas/papers/Thomas2015b.pdf); [PMLR](https://proceedings.mlr.press/v97/laroche19a.html).

### Inferences (proposals; none tested)

**A. Worst-case slide shield (deterministic, preemptive)**
- Define D(h) = the worst plausible cumulative fall over h sessions from the entry price, including an overnight gap through the stop. Take it from a prior path library: the CNQ/energy-sector 3-5-day drawdown quantile (for example the 99th percentile) over 2000-2020, plus the July 2021 path.
- Define the remaining budget B = 10% + month-realized P&L (in month-total units).
- Stake 1 is allowed at size s1 only if s1 · min(stop1 + gap allowance, D(h)) <= B - margin.
- Stake 2 is allowed only if s1 · L1_worst(path) + s2 · L2_worst(path) <= B - margin under the same joint path, because both stakes fall together in a slide.
- If the month total is the plain sum of full-size stakes, a 10-15% stop on stake 1 alone can already consume the whole -10% budget. The shield then forces one of three things: a smaller s1, a tighter stop, or skipping the trade. This is an explicit, auditable finding the shield exposes.
- For the dip-limit second stake (3-6% below), the worst case is conditional. If it fills, price has already fallen 3-6%, so stake 1 is underwater by the same amount. The shield must evaluate s2 against the residual slide D(h) minus the dip, not the unconditional D(h).
- This is a CPPI-like rule: exposure is proportional to the cushion. It guarantees the floor whenever the realized path is no worse than D (and stops fill within the gap allowance).

**B. Probabilistic version**
- Replace D with a path-risk model, for example a regime-switching or GARCH-t bootstrap, or block bootstrap with injected sector-slide blocks.
- Allow an action only if P(month total < -10% | action, z) <= delta, as in Jansen et al. The block rule can be relative to the safest action.
- Calibrate delta so that the per-window probability of more than 2 losing months (or any month below -10%) stays below the goal's tolerance.

**C. Saute-DP planner on the augmented state (z, k, h, r, trade phase)**
- Solve offline by backward induction on the stress-augmented simulator. Use penalty n = infinity, which means a hard infeasibility mask, for any action whose worst case under the model pushes z < 0. Use the budget-generalization trick: plan at a -8% floor and deploy at -10% for slack.
- Output: a lookup table saying whether to take stake 2, by which entry mode (morning vs dip-limit), and at what size, given the month cushion, the losing-month tokens left, and the hit-count deficit.
- It needs no real violation to learn the floor. The 34 months are used only to validate and to fit the non-tail part of the return model.

**D. Conservative LinUCB/TS for the reward side**
- Keep the project's LinUCB or Dirichlet-TS for choosing among shield-approved actions.
- Add the CLUCB rule: exploratory (non-baseline) actions are allowed only while the cumulative realized month result minus the action's worst-case loss stays above (1 - alpha) times what the baseline (stake 1 only, conservative size) would have earned.
- Effect: early in a month, or after a loss, the bot plays the baseline. It explores the second stake only with profit already banked, so exploration spends earned cushion, not the floor.

**E. Recovery layer for a slide in progress (Recovery-RL split)**
- The task policy chooses entries. A separate recovery rule triggers a de-risking exit (cancel the unfilled dip limit, cut stake 2, or tighten stake 1's stop) when the in-trade state enters a learned or defined "violating zone". Example trigger: two consecutive sector-wide daily falls of at least 2% with remaining cushion below D(remaining days).
- Train or tune the recovery trigger on a synthetic offline dataset of stress paths. Recovery RL itself uses offline violation data, which this problem lacks in 2021-2023.
- This targets the July 2021 failure mode directly. A multi-day slide is detectable after day 1-2, before the floor breaks, unlike a single gap.

**F. Certification step**
- Before deployment, run HCPI-style lower-bound tests on bootstrap or simulated months, not the 34 real ones, which are below HCPI's demonstrated minimum of about 50 trajectories even with BCa.
- Report the result honestly as a guarantee relative to the stress model.
- Keep a SPIBB-style rule: any context with fewer than about 5 historical signals uses the baseline action.

### Gaps
- Whether the monthly total is the sum of stake returns or a capital-weighted return determines whether any 10-15% stop on a full-size stake is compatible with a -10% floor. This must be checked against the project's P&L definition. It is not covered by the literature.
- Gap-through-stop magnitudes for CNQ (overnight moves during sector slides) need empirical estimation from longer history. They were not researched here.
- None of the proposals have been backtested. Their effect on the "8 of 12 months at +5% or better" objective (the reward side) is unknown, and a tight shield may reduce hit rate.
