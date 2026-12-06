# Risk-sensitive, distributional, goal-conditioned and hierarchical RL for a tiny-sample monthly trading problem (CNQ, ~34 training months)

Scope note: I fetched and checked these sources in this session: Lim & Malik 2022, Keramati et al. 2020, Greenberg et al. 2022, Xu & Mannor 2011, Farhi 2025 (R2L), Feng/Ma/Zhu (satisficing), Zhou et al. (TQL), Browne 1999, Russo & Van Roy (IDS), and Leukam et al. 2025. Search results confirmed the bibliographic details (title, venue, arXiv ID) of Li/Zhong/Brandeau 2022, Chow et al. 2017 JMLR and Fei et al. 2020. A few canonical papers (C51, QR-DQN, IQN, Chow 2015, Tamar 2015, option-critic) are cited from prior knowledge with their standard arXiv IDs and were **not re-fetched**; they are marked [not fetched].

Problem recap, for the writer: one signal a month. The first stake is bought at the signal close (+3% target, 10-15% stop). An optional second stake goes in the next morning or at a 3-6% dip limit. The month is the episode. Month-level goals: total >= +5% in at least 8 of 12 months, and at most two months at or below -10%. Trade-level goals: >= 1% average per trade and >= 50% winners. Known failure: July 2021, when a multi-day sector slide right after the signal stopped out both stakes.

---

## Q1. Distributional and risk-sensitive RL (C51/QR-DQN/IQN, CVaR RL, entropic utility, chance constraints): what they offer, data needs, and fit to ~34 episodes

### Takeaway
Distributional RL and CVaR RL give the right *objects*: the full month-return distribution and its lower tail. But the deep variants need far more than 34 episodes. Recent work also shows that naive "CVaR on the per-state distribution" action selection is wrong unless the agent conditions on return already accumulated. For this problem the usable core is (a) static CVaR, quantile or entropic evaluation of a *small discrete policy set* on a simulator plus the 34 real months, (b) state augmentation with month-to-date PnL at the stake-2 decision, and (c) CeSoR-style soft-risk plus stress-sampling to avoid the "risk-averse optimizer never adds stake 2" collapse.

### Cited Findings
**Distributional RL core (the canonical deep-RL papers)**
- C51: Bellemare, Dabney & Munos, "A Distributional Perspective on Reinforcement Learning", ICML 2017, arXiv 1707.06887. It models the return distribution Z(s,a) on a fixed 51-atom support with a distributional Bellman operator. [not fetched] — [arXiv](https://arxiv.org/abs/1707.06887)
- QR-DQN: Dabney, Rowland, Bellemare & Munos, "Distributional RL with Quantile Regression", AAAI 2018, arXiv 1710.10044. It learns quantile locations with a quantile-Huber loss, so tail quantiles and CVaR can be read off directly. [not fetched] — [arXiv](https://arxiv.org/abs/1710.10044)
- IQN: Dabney, Ostrovski, Silver & Munos, "Implicit Quantile Networks", ICML 2018, arXiv 1806.06923. It samples quantile levels τ, which allows distortion risk measures (CVaR, Wang, CPW) at action selection. [not fetched] — [arXiv](https://arxiv.org/abs/1806.06923)

**The pitfall of Markovian risk-sensitive action selection**
- Lim & Malik (NeurIPS 2022, pp. 30977-30989) show that "the standard action-selection strategy" with the distributional Bellman optimality operator "can converge to neither the dynamic, Markovian CVaR nor the static, non-Markovian CVaR". They propose a new distributional Bellman operator and modified action selection, as a simple extension of standard distributional RL. — [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/c88a2bd0e793550d0e885aa6e31ca277-Abstract.html)
- Zhou, Liu, Ren, Luo, Zhang & Li, "Is Risk-Sensitive RL Properly Resolved?" (arXiv 2307.00547; DAI '25). Applying a distortion risk measure to the per-state return distribution "lacks optimal substructure", and policies "may even be arbitrarily bad". Their Trajectory Q-Learning conditions on history and accumulated return. It assumes deterministic transitions, is computationally heavy, and was tested only on simple environments. — [arXiv 2307.00547](https://arxiv.org/pdf/2307.00547)
- A related paper on risk-sensitive policies with distributional RL appeared in search results: arXiv 2212.14743. I did not fetch it, so I cannot confirm its details. — [arXiv 2212.14743](https://arxiv.org/abs/2212.14743v1)

**CVaR optimization**
- Chow, Tamar, Mannor & Pavone, "Risk-Sensitive and Robust Decision-Making: a CVaR Optimization Approach", NeurIPS 2015, arXiv 1506.02188. CVaR MDP via state augmentation with a confidence level y, and an interpolation-based value iteration. [not fetched] — [arXiv](https://arxiv.org/abs/1506.02188)
- Tamar, Glassner & Mannor, "Optimizing the CVaR via Sampling", AAAI 2015, arXiv 1404.3862. A CVaR policy gradient that uses only the worst α-fraction of sampled episodes, so it wastes a fraction (1-α) of the data. [not fetched] — [arXiv](https://arxiv.org/abs/1404.3862)
- Chow, Ghavamzadeh, Janson & Pavone, "Risk-Constrained RL with Percentile Risk Criteria", JMLR vol. 18 (2017/18), arXiv 1512.01629. Lagrangian actor-critic for chance-constrained and CVaR-constrained MDPs. This is the formal ancestor of the RCPO-style Lagrangian approach the user already tried. — [JMLR](https://jmlr.org/papers/v18/15-636.html); [arXiv](https://arxiv.org/abs/1512.01629v1)
- Greenberg, Chow, Ghavamzadeh & Mannor, "Efficient Risk-Averse RL", NeurIPS 2022, arXiv 2205.05138. Risk-averse optimizers that focus on worst returns "overlook high-return strategies", and under some conditions this produces a "local-optimum barrier". CeSoR (Cross-entropy Soft-Risk) has two parts: (i) soft risk, which relaxes the risk level early in training, and (ii) a cross-entropy sampler that oversamples episodes from poor *conditions*. "The sampler stays risk-averse … while the optimizer learns from successful strategies." CeSoR can wrap any risk-averse policy gradient, and the authors report it improves sample efficiency. — [arXiv](https://arxiv.org/abs/2205.05138v1); [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2022/hash/d2511dfb731fa336739782ba825cd98c-Abstract.html)

**Entropic / exponential utility**
- Fei, Yang, Chen, Wang & Xie, "Risk-Sensitive RL: Near-Optimal Risk-Sample Tradeoff in Regret", NeurIPS 2020 (spotlight), arXiv 2006.13827. Entropic-risk (exponential utility) episodic RL with regret bounds that show a risk-sample tradeoff. In my recollection the regret blows up exponentially in |β|·H [the exact form is not verified from the fetched page]. A follow-up on the exponential Bellman equation is arXiv 2111.03947 (NeurIPS 2021). — [NeurIPS 2020](https://proceedings.neurips.cc/paper/2020/hash/fdc42b6b0ee16a2f866281508ef56730-Abstract.html); [arXiv 2006.13827](https://arxiv.org/pdf/2006.13827); [arXiv 2111.03947](https://arxiv.org/abs/2111.03947)

**Chance-constrained MDPs**
- Xu & Mannor (IJCAI 2011) treat the chance-constrained MDP as the constraint form of the probabilistic-goal MDP. Both are NP-hard, and both have pseudo-polynomial algorithms. — [IJCAI 2011](https://www.ijcai.org/Abstract/11/341)

### Inferences
- **Data needs.** C51, QR-DQN and IQN are deep function approximators trained on millions of transitions. With 34 episodes (68 decisions at most) they are not viable as learners. Their *representation* (quantiles of month return) is still the right evaluation output: report q05, q17, q33 and CVaR_{1/6} for every candidate policy.
- **Lim & Malik and TQL apply directly here.** At the stake-2 decision, the month-to-date PnL of stake 1 is already realized. A policy that picks "add / don't add" by CVaR of the *future* distribution, ignoring that PnL, is the exact inconsistency they describe. Fix: make month-to-date PnL (and distance to the -10% floor) a state variable, as in Bäuerle-Ott / Chow 2015 state augmentation. With 2 decisions per episode this is a trivial table, not a network.
- **CeSoR explains a likely failure of the user's RCPO Lagrangian bandit.** A floor-penalizing Lagrangian will tend to collapse to "never take stake 2 / tight stop", which blocks the +5% month (+5% needs both stakes to win when the target is +3%). Two CeSoR ideas carry over: (1) anneal the risk level α from 1.0 to about 0.17 over training rounds, and (2) build a *conditions sampler* for the simulator that oversamples sector-slide regimes (oil/XLE multi-day drawdowns after a signal) at a controlled rate, then importance-reweight. This turns one July-2021 event into many stress paths without letting it dominate the mean.
- **Entropic utility is a one-knob alternative to CVaR.** Use a certainty-equivalent ranking CE_β = -(1/β)·log E[exp(-β·R_month)]. With H = 2 decisions, the exp(|β|H) regret penalty is mild. Tune β on the simulator so that the implied floor-breach probability is at most about 10%.
- **Practical recipe.** Enumerate about 10-30 discrete policies: stop ∈ {10%, 12%, 15%} × stake-2 ∈ {none, next-AM, -3% limit, -6% limit} × a gating rule on sector state. Estimate each one's month-return distribution from the 34 real months plus a block-bootstrap or factor simulator. Choose lexicographically: posterior P(breach) small enough, then maximize P(month ≥ +5%). This is "distributional RL" reduced to distributional *policy evaluation*, which is what 34 episodes can support.

### Gaps
- I could not verify the exact regret expression in Fei et al. 2020 from the fetched content.
- I did not fetch the full Lim & Malik paper, so I could not confirm whether their fix uses explicit state augmentation with accumulated reward (the abstract mentions only a new operator and action selection).
- I found no paper applying CVaR or distributional RL to a single stock with about 30 episodes. All benchmarks found are simulators with thousands of episodes.

---

## Q2. Probability-of-goal / satisficing / quantile objectives: "reach +5% with maximum probability, subject to a -10% floor"

### Takeaway
"Maximize P(return ≥ target)" is a well-studied objective. It becomes an ordinary MDP when the state is augmented with the remaining-to-target amount (Xu & Mannor 2011, Farhi 2025 R2L), and quantile MDPs (Li, Zhong & Brandeau, OR 2022) generalize it. The user's yearly goals map *exactly* onto quantile constraints on the month-return distribution, plus a binomial count across 12 months. Browne (1999) shows the goal-maximizing policy is "digital-option-like": it takes risk when behind and de-risks when ahead.

### Cited Findings
- Xu & Mannor, "Probabilistic Goal MDPs", IJCAI 2011, pp. 2046-2051. The objective is to maximize the probability of reaching a predetermined target performance. The chance-constrained variant uses that probability as a constraint. Both are NP-hard, and both are solvable with pseudo-polynomial algorithms. — [IJCAI](https://www.ijcai.org/Abstract/11/341)
- Farhi, "R2L: Reliable RL: Guaranteed Return & Reliable Policies" (arXiv 2510.18074, Oct 2025):
  - The objective is max_π P_π(G_T ≥ ρ). The state is augmented to (s, ρ), where ρ is the remaining return required, updated as ρ' = clip(ρ − r).
  - The reward is 0 at non-terminal states and 1 at a terminal state with the threshold met.
  - Proposition 4.2 says the augmented problem is equivalent to the original, so standard Q-learning and DQN apply.
  - The learned routing policies sometimes take longer routes to raise the probability of on-time arrival.
  - Related criteria listed: percentile criteria (Filar et al. 1995), quantile MDPs (Li et al. 2022), chance constraints (Dentcheva & Ruszczyński 2003).
  — [arXiv 2510.18074](https://arxiv.org/pdf/2510.18074)
- Li, Zhong & Brandeau, "Quantile Markov Decision Processes", Operations Research 70(3):1428-1447 (2022), arXiv 1711.05788. Optimizes a quantile of the cumulative reward rather than its mean. — [IDEAS/RePEc](https://ideas.repec.org/a/inm/oropre/v70y2022i3p1428-1447.html); [arXiv](https://arxiv.org/pdf/1711.05788v4.pdf); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC9401554)
- Browne, "Reaching goals by a deadline: digital options and continuous-time active portfolio management", Advances in Applied Probability 31(2):551-577 (1999). It maximizes the probability of reaching a target wealth by a deadline. With a single stock and constant coefficients, the optimal policy does not depend on the stock's drift and is "equivalent to simply buying a European digital option with a particular strike price and payoff". Extensions cover beating a stochastic benchmark, including the log-optimal portfolio. — [Cambridge Core](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)
- An arXiv paper on target-attainment probability exists: "Maximizing the probability of attaining a target prior to extinction" (arXiv 0904.4143; not fetched). — [arXiv](https://arxiv.org/pdf/0904.4143)
- Goal-based wealth management with RL is an active applied area. Examples are G-Learner/GIRL (arXiv 2002.10990, not fetched) and Leukam, Koffi & Djagba (arXiv 2511.18076, Nov 2025). The latter maximizes portfolio value by a target date while minimizing contributions; it does **not** optimize the probability of reaching the goal, and reports Sharpe 0.42 → 0.483. — [arXiv 2511.18076](https://arxiv.org/abs/2511.18076v1); [arXiv 2002.10990](https://arxiv.org/pdf/2002.10990)

**Satisficing bandits (threshold goals rather than optimality)**
- Satisficing regret = E[Σ_t max{S − r(X_t), 0}], the shortfall below a threshold S. SELECT (Feng, Ma & Zhu; arXiv 2406.06802; the PDF is hosted on proceedings.iclr.cc 2025) gets *constant* (T-independent) satisficing regret when a satisficing arm exists. It uses forced sampling of a candidate arm and an LCB test: it keeps playing the arm until its lower confidence bound drops below S. — [arXiv 2406.06802](https://arxiv.org/html/2406.06802v2); [ICLR 2025 PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/c16cb9e89527009a8e95c212f6199102-Paper-Conference.pdf)
- From that paper's related work:
  - Michel, Hajiabolhassan & Ortner (TMLR 2023): SAT-UCB, with constant regret when a satisficing arm exists.
  - Hajiabolhassan & Ortner (2023): satisficing in MDPs.
  - Reverdy, Srivastava & Leonard (IEEE TAC 2017): Bayesian satisficing bandits.
  - Russo & Van Roy (MOR 2022): satisficing in time-sensitive bandit learning.
  - Threshold bandits: Locatelli et al. 2016; Abernethy et al. 2016.
  — [arXiv 2406.06802](https://arxiv.org/html/2406.06802v2); [dblp TMLR 2023](https://dblp.uni-trier.de/rec/journals/tmlr/MichelHO23.html)

**Computed for this problem** (binomial arithmetic, my calculation with scipy):
- If P(month ≥ +5%) = p independently each month, then P(≥ 8 of 12 succeed) is 0.30 / 0.44 / 0.63 / 0.72 / 0.84 / 0.93 for p = 0.55 / 0.60 / 0.667 / 0.70 / 0.75 / 0.80.
- If P(month ≤ −10%) = q, then P(≤ 2 breaches in 12) is 0.98 / 0.89 / 0.74 / 0.56 for q = 0.05 / 0.10 / 0.15 / 0.20.
- With 1 breach in 34 training months, a Beta(2,34) posterior gives a mean breach rate of 0.056 and a 95% upper bound of 0.129 (Jeffreys prior: 0.109).

### Inferences
- **The goals are quantile constraints.** "≥ 8/12 months with total ≥ +5%" means the empirical 1/3-quantile of month return is ≥ +5%. "At most two months ≤ −10%" means roughly the 2.5/12 ≈ 0.21-quantile is > −10% (VaR_{0.21} floor). So a quantile-MDP formulation (Li et al. 2022) maximizes q_{1/3}(R_month) s.t. q_{0.2}(R_month) > −10%. Quantile objectives depend only on ranks, which makes them robust to the fat left tail that ruins mean or CVaR estimates with n = 34.
- **Augmented-state month MDP** (R2L / Xu-Mannor applied):
  - State at the stake-2 decision: (realized stake-1 PnL r1, remaining-to-goal g = 5% − r1, cushion to floor f = r1 + 10%, sector/oil features).
  - Actions: {no stake 2, next-AM, −3% limit, −6% limit, cut stake 1}.
  - Terminal reward: 1{R ≥ 5%} − λ·1{R ≤ −10%}.
  - The state space is tiny (r1 discretized to about 20 bins), so solve exactly by backward induction on a simulator (block-bootstrapped CNQ 5-min paths conditioned on XLE/WTI regime). Use the 34 real months for validation only.
- **Browne's lesson, translated.** A pure goal-maximizer *adds risk when behind*. Here, "stake 1 is down 3-6%, so add at the dip" is the behind state, and that is precisely where a sector slide breaks the floor. So the probability-of-goal objective *must* be paired with the floor as a hard chance constraint. Otherwise the optimal policy is a martingale-like "double down" that reproduces July 2021.
- **Year-level is a binomial/counting problem.** To get P(≥ 8/12) ≈ 0.7+, per-month success must be about 0.70. The Beta upper bound (≈ 0.11-0.13 breach rate) gives P(≤ 2 breaches) of only about 0.80-0.85, so floor robustness is a binding constraint, not a side condition.
- **Satisficing versus optimizing.** The user's goals are thresholds (≥1%/trade, ≥50% winners, ≥+5% month), so satisficing algorithms (SAT-UCB, SELECT) are the matching learning formalism. Once a policy's LCB on P(goal) clears the bar, stop exploring and keep playing it. This avoids wasting scarce months chasing the "best" policy.

### Gaps
- I did not find a published paper titled "Optimizing the probability of reaching a target" in trading/RL beyond Browne 1999 (continuous time) and R2L (routing).
- The Bäuerle & Ott average-value-at-risk MDP paper (Math. Methods of OR, ~2011) was not fetched. Its details (state augmentation with running wealth) are from memory and unverified here.
- Kelly versus target-based: Browne's paper covers beating the log-optimal (Kelly) growth benchmark. I did not fetch a direct Kelly-versus-goal comparison for discrete trades.
- I did not fetch the Li et al. quantile-MDP algorithm details (augmented threshold DP), only its bibliographic record.

---

## Q3. Optimism and information-directed exploration with tiny data (why the Dirichlet Thompson goal bandit failed)

### Takeaway
Thompson sampling on a goal probability under-explores when posteriors are tight or skewed and when rewards are rare tail events. Two documented fixes fit tiny data: an **optimistic distributional operator** (Keramati et al. 2020, built for CVaR objectives) and **information-directed sampling** (Russo & Van Roy), which explicitly values information. A third route is to remove the need for online exploration altogether by exploring in a simulator / Bayes-adaptive planner.

### Cited Findings
- Keramati, Dann, Tamkin & Brunskill, "Being Optimistic to Be Conservative: Quickly Learning a CVaR Policy", AAAI 2020, arXiv 1911.01546. It is presented as the first sample-efficient algorithm for CVaR-optimal policies in MDPs. It uses an *optimistic distributional Bellman operator* that shifts probability mass from the lower tail toward the upper tail of the empirical return distribution, which applies optimism to a CVaR objective. The authors prove asymptotic convergence and optimism for tabular evaluation, and report finding CVaR-optimal policies "substantially faster" than baselines. — [arXiv](https://arxiv.org/abs/1911.01546v1); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/5870)
- Russo & Van Roy, "Learning to Optimize via Information-Directed Sampling", NeurIPS 2014 and Operations Research 66(1):230-252 (2018), arXiv 1403.5556:
  - IDS picks actions to minimize the ratio of squared expected single-period regret to information gain, where information gain is the mutual information between the optimal action and the next observation.
  - The regret bound scales with the entropy of the optimal-action distribution.
  - Simple analytic examples show IDS capturing information other approaches miss, which can give "dramatic performance gains".
  — [arXiv](https://arxiv.org/abs/1403.5556); [OR via RePEc](https://econpapers.repec.org/RePEc:inm:oropre:v:66:y:2018:i:1:p:230-252)
- Greenberg et al. (CeSoR) also address exploration under risk aversion: the risk-averse sampler and the optimizer that learns from successes are separated. — [arXiv 2205.05138](https://arxiv.org/abs/2205.05138v1)
- SAT-UCB and SELECT are optimistic (UCB/LCB) and achieve constant satisficing regret, as covered in Q2. — [arXiv 2406.06802](https://arxiv.org/html/2406.06802v2)

### Inferences
- **Why the Dirichlet Thompson goal bandit failed.** The goal (month ≥ +5%) is a near-binary outcome. Arms that start with a few failures get posterior mass concentrated low and are rarely resampled. With about 12 pulls a year there is no time to recover. Optimism fixes this by construction.
- **Keramati-style fix for the user's bandit.** For each arm, take its empirical month-return histogram (Dirichlet counts over return bins). Move mass c/√n_arm from the lowest bins to the top bin before computing the goal probability or CVaR. For the floor, compute breach probability *without* optimism (pessimistic on the floor, optimistic on the goal). That asymmetric rule is "optimistic to explore, conservative to stay safe".
- **IDS on the goal indicator.** With a discrete arm set and Beta posteriors over (P(goal), P(breach)), the information ratio is cheap to compute exactly. It will favor arms whose outcome most reduces uncertainty about *which arm is satisficing*. That is better suited than TS when one arm (e.g., "−6% dip limit stake 2") is informative but rarely triggered.
- **Better still: explore in a simulator.** Use the 34 real months to fit a prior over regimes (oil trend, sector drawdown, volatility). Plan Bayes-adaptively offline: run a posterior over regime parameters, sample a regime, simulate months, and evaluate policies. This converts "online exploration with 12 pulls a year" into "posterior predictive evaluation", which is the only regime where tens of episodes suffice. Live trading is then the satisficing check (SAT-UCB/SELECT-style LCB test), not the learner.

### Gaps
- I did not fetch or verify Bayes-adaptive methods (BAMCP, Guez et al. 2012; VariBAD, Zintgraf et al. 2020); they are mentioned from memory only.
- I found no paper on optimistic or IDS exploration for *chance-constrained / goal-probability* bandits specifically. The adaptation above is my synthesis.
- Russo & Van Roy's satisficing Thompson sampling (MOR 2022) is listed only via a secondary citation; its mechanics were not verified.

---

## Q4. Options / hierarchical RL as "commit stake 1, then decide to scale in"

### Takeaway
The options framework fits the problem shape naturally: a temporally extended "hold stake 1" option with a learned termination (exit early on a sector slide), then a "scale-in" choice. But end-to-end option-critic is far too data-hungry. The useful version is a **two-level hand-structured hierarchy**: a year-level manager over a monthly risk-profile menu, solved by exact DP, with monthly options whose termination rules have 1-2 tunable thresholds. Scaling-in has essentially no peer-reviewed literature; it is practitioner lore.

### Cited Findings
- Options framework: Sutton, Precup & Singh 1999 (Artificial Intelligence 112), "Between MDPs and semi-MDPs". An option = (initiation set, intra-option policy, termination condition β). [not fetched; classic]
- Option-critic: Bacon, Harb & Precup, AAAI 2017, arXiv 1609.05140. It learns intra-option policies and termination functions end-to-end by policy gradient. [not fetched] — [arXiv](https://arxiv.org/abs/1609.05140)
- A provably efficient option-based algorithm for both high- and low-level learning exists (arXiv 2406.15124; seen in search results, not fetched). — [arXiv](https://arxiv.org/pdf/2406.15124)
- Hierarchical RL in trading:
  - HRT (bi-level: stock selection and execution), arXiv 2410.14927.
  - Hierarchical pair trading ("Select and Trade"), arXiv 2301.10724.
  - TradeR (hierarchical trade execution), arXiv 2104.00620.
  All are seen in search results and none was fetched. All target many assets or high-frequency data, not about 34 episodes. — [HRT](https://arxiv.org/abs/2410.14927v1); [Select and Trade](https://ar5iv.labs.arxiv.org/html/2301.10724); [TradeR](https://arxiv.org/pdf/2104.00620)
- Scaling in / pyramiding: the search returned only practitioner sources (LuxAlgo, trading blogs, forums) and no academic studies. — [LuxAlgo pyramiding](https://www.luxalgo.com/library/concept/pyramiding/); [example blog](https://therighttrader.com/learn/risk-management/scaling-in)

### Inferences
- **Mapping to options.**
  - Option O1 "first stake": initiation at the signal close. Intra-option policy: hold, with the +3% target and stop. Termination β1(s): target hit, stop hit, *or* a sector-slide trigger (e.g., XLE/WTI down more than x% from the signal close within d days).
  - At O1's intermediate state the meta-policy chooses O2 ∈ {scale-in next AM, scale-in at a −3% / −6% limit, no scale-in}.
  - O2's own termination includes a joint stop so that the *combined* loss is capped at −10% (a "month-floor stop"). That stop would have capped July 2021 by construction.
- **Floor-aware joint stop as an option-level invariant.** If stake 2 is added at −k%, set its stop so that worst case(stake1 + stake2) ≥ −10% minus slippage. This makes the floor a hard constraint of the option rather than something the learner must discover from one event. The cost is that it may cut the +5% path. Evaluate the trade-off in the simulator.
- **The hierarchy that actually pays off is the year-level manager** (an inventive adaptation):
  - High-level state: (months elapsed m, successes so far k, breaches so far b, optionally YTD average per trade).
  - High-level action: pick a monthly *profile* from about 3 low-level policies. Profiles: A = defensive (no stake 2, 10% stop), B = standard (dip-limit stake 2), C = aggressive (next-AM stake 2).
  - Each profile has simulator-estimated (p_success, p_breach, mean per trade).
  - Exact DP over 13 × 13 × 3 states maximizes P(k ≥ 8 and b ≤ 2 at m = 12) subject to the trade-level goals.
  - Browne's result predicts the shape: aggressive when behind on k, defensive once k is near 8 or b = 2 (when b = 2, any further breach fails the year, so profile A becomes forced).
  - This needs only per-profile probabilities, which 34 months plus a simulator can estimate.
- **Why PPO, option-critic and similar fail here.** The policy-gradient variance on about 34 binary-ish episodes swamps the signal. Hand-structured options with 1-2 parameters each, solved by DP or grid search on a simulator, are the right complexity.

### Gaps
- No academic literature on "scale-in" decisions as an RL / optimal-stopping problem was found in this search. Treat practitioner claims as unvalidated.
- The hierarchical trading papers were not fetched, so their data requirements are inferred, not verified.

---

## Q5. Concrete inventive adaptations for month-level episodes with a +5% target and a -10% floor (ranked by feasibility with ~34 episodes)

### Takeaway
The highest-value moves are structural, not algorithmic:
- Recast the goals as quantile/probability constraints.
- Augment the state with month-to-date PnL and floor cushion.
- Solve exact DPs on a regime simulator.
- Add a year-level manager.
- Use asymmetric optimism (optimistic on the goal, pessimistic on the floor) for any live learning.
- Stress-sample sector slides CeSoR-style.

### Cited Findings (anchors for each idea)
- State augmentation with remaining-to-target turns a probability-of-goal objective into an ordinary RL/DP problem — [R2L arXiv 2510.18074](https://arxiv.org/pdf/2510.18074); [Xu & Mannor IJCAI 2011](https://www.ijcai.org/Abstract/11/341)
- Quantile objectives as MDPs — [Li, Zhong & Brandeau OR 2022](https://ideas.repec.org/a/inm/oropre/v70y2022i3p1428-1447.html)
- Risk-sensitive action selection must account for accumulated return — [Lim & Malik NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/c88a2bd0e793550d0e885aa6e31ca277-Abstract.html); [Zhou et al. arXiv 2307.00547](https://arxiv.org/pdf/2307.00547)
- Optimistic distributional operator for CVaR learning — [Keramati et al. AAAI 2020](https://arxiv.org/abs/1911.01546v1)
- Soft risk plus cross-entropy sampling of hard conditions — [Greenberg et al. NeurIPS 2022](https://arxiv.org/abs/2205.05138v1)
- Goal-probability-optimal policies are digital-option-like (behind means risk-on) — [Browne 1999](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)
- Satisficing with constant regret via an LCB stopping test — [Feng, Ma & Zhu arXiv 2406.06802](https://arxiv.org/html/2406.06802v2)

### Inferences (the concrete adaptation list)
1. **Quantile-constrained policy selection (do first).** For each of about 10-30 discrete policies, compute on simulator plus real data: q_{1/3}(R_month) (needs ≥ +5%), q_{0.2}(R_month) (needs > −10%), mean per trade (≥ 1%) and win rate (≥ 50%). Select the feasible policy with the largest margin. Ranks-based quantiles are robust with n = 34.
2. **Augmented two-decision month MDP (exact backward induction).**
   - State: (r1 bucket, floor cushion, sector regime).
   - Actions: {add next-AM, add at −3%, add at −6%, no add, cut early}.
   - Terminal reward: 1{R ≥ 5%}, with the chance constraint P(R ≤ −10%) ≤ q* solved by a Lagrangian sweep over λ (a 1-D grid, not a learned multiplier).
   - q* ≈ 0.08-0.10 keeps P(≤ 2 breaches/yr) at about 0.89+ (see Q2 arithmetic).
3. **Sector-slide circuit breaker as an option termination.** Termination β on stake 1: if the oil/XLE drawdown since the signal exceeds x% within d days, exit both stakes and forbid stake 2. Tune (x, d) by CVaR or floor-breach rate on stress-sampled simulator paths. This targets the July-2021 failure directly, with only 2 parameters.
4. **Month-floor joint stop.** Size stake 2's stop so the combined worst case is ≥ −10%. This makes the floor a hard invariant rather than a learned behavior.
5. **CeSoR-style stress simulator.** Build a regime-conditioned block bootstrap (or a 1-factor oil model plus CNQ idiosyncratic residual). A cross-entropy sampler oversamples post-signal sector slides at, say, 20-30% of paths, then importance-weights back. Use soft risk: rank policies first by mean, then progressively by CVaR_{1/6}. This avoids the "never add stake 2" local optimum the RCPO Lagrangian probably fell into.
6. **Asymmetric-optimism goal bandit (replacement for Dirichlet TS).** Optimistic on goal probability (Keramati mass-shift, or a UCB on P(R ≥ 5%)) and pessimistic on breach probability (Beta posterior upper bound). Pick arms that pass breach UCB ≤ q* and maximize goal UCB. Stop exploring once an arm's goal LCB clears the threshold (SAT-UCB/SELECT logic).
7. **Year-level manager DP (hierarchical).** High-level state (m, k successes, b breaches) over a profile menu {defensive, standard, aggressive}, solved exactly. It encodes Browne's "risk-on when behind, risk-off when ahead or near the breach cap", and directly maximizes P(≥ 8/12 and ≤ 2 breaches) rather than per-month expectations.
8. **Entropic certainty-equivalent as a robustness check.** Report CE_β for β on a grid. A policy that wins on the goal objective but loses badly on CE_β at moderate β is likely overfit to the 34 months.
9. **Validation discipline for tiny samples.** Use leave-one-month-out or leave-one-quarter-out across 2021-2023. Report Beta posterior intervals for P(goal) and P(breach), not point estimates. With 1 breach in 34 months, the 95% upper bound on breach rate is about 0.11-0.13, which implies P(≤ 2 breaches/yr) of only about 0.80-0.85 even before model error.

### Gaps
- None of these combined adaptations has been tested in the literature on single-stock monthly signals. They are syntheses and need backtesting.
- How well a CNQ regime simulator reproduces multi-day sector slides is unknown. Its calibration (oil/XLE factor loading, regime persistence) is the key modeling risk, and no source here addresses it.
- How the trade-level goals (≥1% average, ≥50% winners) interact with the month-level quantile constraints depends on the user's exact stake sizing (whether a month total of +5% requires both stakes to hit +3% at full size). That needs to be confirmed from the project's own definitions.
