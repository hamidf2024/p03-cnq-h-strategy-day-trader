# Reinforcement Learning in Finance and Trading (2017-2026): Methods, Out-of-Sample Evidence, and Adaptations for a Low-Frequency CNQ Signal with Monthly Goals

Scope note: Problem context = one oil stock (CNQ), about 1 buy signal per month, about 34 training months (2021-2023), 5-minute bars. Goals: >=1% per trade, >=50% winners, 8/12 months with average >1%, 8/12 months with month total >= +5%, at most two losing months each >= -10%. Binding failure: multi-day sector slide right after a signal (July 2021). Already tried: PPO on daily data, Hedge/Thompson/LinUCB/UCB1 bandits, exponential weights over engines, ADP optimal stopping, RCPO constrained bandit, Dirichlet-TS goal bandit.

Peer-review status legend used below: [PR] = peer-reviewed journal or proceedings (confirmed from the fetched page or bibliographic record); [PRE] = preprint or unpublished; [PR?] = commonly cited as published but the fetched page only showed the arXiv version.

## 1. Surveys, benchmarks and the main method families (portfolio, single-asset, execution, deep hedging, risk-constrained, drawdown, target-return, imitation/IRL, LLM-assisted)

### Takeaway
The literature is large but thin on credible out-of-sample evidence. The strongest, peer-reviewed results come from settings with lots of data or a simulator: deep hedging (trained on simulated paths), execution (per-second order-book data), and multi-asset futures trend-following (50 contracts over 15 years). Single-stock, low-trade-count discretionary-style trading, which is the CNQ setting, is the weakest area. Surveys flag unrealistic set-ups, sample inefficiency and overfitting as recurring problems.

### Cited Findings

**Surveys**
- Hambly, Xu & Yang, "Recent Advances in Reinforcement Learning in Finance", arXiv:2112.04553 (v1 Dec 2021, v4 Feb 2023), 60 pages. [PR] Published in *Mathematical Finance* 33(3):437-503 (2023). It contrasts RL with classical stochastic control, which depends heavily on model assumptions. It covers MDPs, value-based and policy-based methods and deep RL, with applications to optimal execution, portfolio optimization, option pricing and hedging, market making, smart order routing and robo-advising. The abstract sells RL as able to "make full use of the large amount of financial data", which presupposes large data. — [arXiv](https://arxiv.org/abs/2112.04553v3); [RePEc record, Math Finance 33(3) 437-503](https://econpapers.repec.org/RePEc:bla:mathfi:v:33:y:2023:i:3:p:437-503)
- Pricope, "Deep Reinforcement Learning in Quantitative Algorithmic Trading: A Review", arXiv:2106.00123 (May 2021). [PRE] Many DRL studies show statistically significant gains over baselines, but most do not reach a "decent profitability level". DRL rivals professional traders only "under strong assumptions". Many studies are proof-of-concept in unrealistic settings, with few or no live or online-platform tests and few meaningful comparisons between DRL types or against human traders. — [arXiv](https://arxiv.org/abs/2106.00123)
- Pippas, Ludvig & Turkay, "The Evolution of Reinforcement Learning in Quantitative Finance: A Survey", arXiv:2408.10932, listed as *ACM Computing Surveys* (2025). [PR per page metadata] It reviews 167 publications (1996-2022). Publication counts by algorithm: DQN 37, Q-learning 36, RRL 31, DDPG 14, PPO 14, PG 13, SARSA 10, DPG 6, A2C 4, model-based only 3. It says sample efficiency "is crucial in RL, especially in financial applications where data can be sparse, have a short history, or be expensive to obtain". On-policy methods are inefficient for lower-frequency trading because data are scarce, and off-policy methods may do better there. It describes financial data as noisy and non-stationary, which "can lead to unpredictable results", and notes that many models assume fixed costs and certain execution. Proposed remedies: model-based RL, experience replay, transfer learning. The author discloses partial funding from HSBC Asset Management. — [arXiv html](https://arxiv.org/html/2408.10932v3)
- FinRL ecosystem: "FinRL Contests: Data-Driven Financial Reinforcement Learning Agents for Stock and Crypto Trading" (Wang et al., 2025, *Artificial Intelligence for Engineering*, Wiley/IET). I confirmed only the title and venue; contents not reviewed. — [Wiley](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/aie2.12004)

**Portfolio management**
- Jiang, Xu & Liang (2017), "A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem", arXiv:1706.10059. [PRE] It introduced EIIE (ensemble of identical independent evaluators), Portfolio-Vector Memory and online stochastic batch learning, tested on crypto. — [arXiv](https://arxiv.org/abs/1706.10059)
- An independent replication (Li, Univ. of Waterloo MQF research paper, 2019; posted as arXiv:2409.08426) [PRE/thesis]:
  - Crypto (2017-05-04 to 07-01): reproduced large backtest gains (final portfolio value CNN 56.99, RNN 59.49, LSTM 52.49 vs Best Stock 2.31, UCRP 1.74).
  - US stocks (2019-10-14 to 12-11): all EIIE variants reached 1.079 vs UCRP 1.070, UBAH 1.072 and Best Stock 1.149. Weights stayed near 1/m, so the agent behaved like an equal-weight portfolio.
  - Conclusion: the crypto result did not transfer to stocks. Test windows were only about two months each. — [arXiv html](https://arxiv.org/html/2409.08426v1)
- Li & Han, "Making Tail Constraints Bind: Two Silent Failure Modes in CVaR-Constrained Portfolio RL", Proc. 7th ACM ICAIF (Nov 2026), pp. 1470-1477, DOI 10.1145/3858063.3858848. [PR] Code at the GitHub repo below. I could not read the repo page because the fetch was rate-limited twice; the summary comes from an aggregator abstract page.
  - Failure 1, scale mismatch: when the Lagrangian penalty and the reward are on different scales, the multiplier stays at about 0. The CVaR budget is never enforced, even though tail metrics "keep improving".
  - Failure 2, evaluation protocol: a single stress window ranks the RL allocator above every classical optimiser, but rolling walk-forward reverses the ranking.
  - Data: two ETF universes, weekly data with trading costs.
  - Fixing the scale makes the constraint bind in training, but the budget is still breached in most OOS weeks.
  - A decision-time filter (forecast CVaR from trailing data; shift toward minimum variance if the forecast exceeds budget) cut the breach rate from 75.1% to 7.4%, close to classical optimisers, with Sharpe comparable to rolling min-variance. The reduction is significant after calendar-clustered folds and Benjamini-Hochberg correction.
  - — [ScholarBro abstract page](https://mail.scholarbro.com/p/511578-making-tail-constraints-bind-two-silent-failure-modes-in-cvar-constra); [GitHub repo](https://github.com/nl2992/ICAIF_cvar-rl-portfolio-allocator)

**Single-asset / per-instrument trading**
- Zhang, Zohren & Roberts, "Deep Reinforcement Learning for Trading", arXiv:1911.10107 (Oxford-Man Institute). [PR?] Widely cited as *Journal of Financial Data Science* (2020); the fetched page showed only arXiv.
  - Data: 50 continuous futures (commodities, equity indices, fixed income, FX), 2005-2019. Retrained every 5 years; OOS 2011-2019.
  - Algorithms: DQN, PG, A2C with LSTMs. Reward = volatility-scaled P&L (position x vol target / 60-day EWMA vol) minus transaction costs.
  - Results: in commodities, DQN Sharpe 0.723 vs time-series momentum Sign(R) 0.354, MACD -0.175, Long Only -0.726. DQN was best overall and A2C second.
  - Long Only beat RL in equity indices (strong trend). A2C has high turnover. PG is sample-hungry and gets stuck in local optima.
  - — [ar5iv](https://ar5iv.labs.arxiv.org/html/1911.10107)
- Goluža, Kovačević, Begušić & Kostanjčar, "Robot See, Robot Do: Imitation Reward for Noisy Financial Environments", arXiv:2411.08637. [PRE; venue not stated]
  - Method: PPO with long-only position {0,1}. Reward = agent's net P&L minus the P&L of an oracle trend-labelling dynamic-programming expert (optimal positions after commissions), used as a noise-reducing baseline.
  - Data: 1-minute bars of GC (gold), CL (crude oil) and ES futures. Rolling 1-year train / 3-month validation / 3-month test. OOS Oct 2022-Mar 2024 (388 trading days).
  - Annualized OOS:
    - CL (crude): imitation-reward agent -6.53% (Sharpe -0.48, MDD 27.0%) vs plain RL -12.77% vs buy & hold -22.91%.
    - GC: 3.39% / Sharpe 0.69 vs RL 2.01% vs B&H 1.32%.
    - ES: 10.98% / Sharpe 1.28 vs RL 8.82% vs B&H 10.35%.
  - Behavioral cloning alone "performed poorly" and was dropped from the tables. Win rate improved for only 2 of 3 assets. No significance tests. The oracle uses future data.
  - — [arXiv PDF](https://arxiv.org/pdf/2411.08637)
- Srivastava, Aryan & Singh, "A Risk-Aware Reinforcement Learning Reward for Financial Trading", arXiv:2506.04358. [PRE/unpublished] PPO in FinRL with composite reward w1·annual return − w2·downside deviation + w3·differential return + w4·Treynor, weights chosen by grid search. Results are single runs with unnamed baselines shown as screenshots and no reported test splits. It claims competitiveness with Renaissance. This is an example of low-quality evidence. — [arXiv PDF](https://arxiv.org/pdf/2506.04358)

**Execution**
- Ning, Lin & Jaimungal, "Double Deep Q-Learning for Optimal Execution", arXiv:1812.06600. [PR] *Applied Mathematical Finance* 28(4):361-380 (2021).
  - Setup: DDQN with experience replay. State = time, inventory, price, optional quadratic variation. Reward = proceeds minus a quadratic penalty on order size.
  - Data: 9 stocks, second-level LOB midprices, Jan 2017-Mar 2018. One-hour episodes, 20 lots, 5 decision points.
  - Gains vs TWAP are a few to about 15 bps (e.g., INTC median 11.6 bps, VOD 14.7 bps, MSFT 6.0 bps). There was no gain for AMZN and GOOG (about 0 bps, P(gain) about 46-50%).
  - Caveats: market orders only at mid (spread ignored), no own price impact, hand-picked hyperparameters, no separate OOS period described.
  - — [arXiv PDF](https://arxiv.org/pdf/1812.06600); [RePEc AMF 28(4)](https://econpapers.repec.org/RePEc:taf:apmtfi:v:28:y:2021:i:4:p:361-380)

**Deep hedging (risk-measure-based policy optimization)**
- Buehler, Gonon, Teichmann & Wood, "Deep Hedging", arXiv:1802.03042. [PR] *Quantitative Finance* 19(8):1271-1291 (2019).
  - Hedging decisions are neural networks fed by prices and other information (signals, past decisions). Trained by Adam on mini-batches to minimize a convex risk measure of terminal hedged P&L. The excerpt names OCE (optimized certainty equivalent) risk measures.
  - The method is model-free and greek-free, includes transaction costs, market impact and liquidity constraints, and scales with the number of hedging instruments.
  - Experiments use a synthetic Heston market. It beats the complete-market hedge under transaction costs, with results reported on out-of-sample simulated paths.
  - Results depend on the chosen market scenario generator, loss and friction model.
  - — [ar5iv](https://ar5iv.labs.arxiv.org/html/1802.03042); [RePEc QF 19(8)](https://econpapers.repec.org/RePEc:taf:quantf:v:19:y:2019:i:8:p:1271-1291)

**Target-return / goal-based RL and inverse RL**
- Dixon & Halperin, "G-Learner and GIRL: Goal Based Wealth Management with Reinforcement Learning", arXiv:2002.10990 (Feb 2020). [PRE per page]
  - G-learning (entropy-regularized Q-learning) for goal-based wealth plans. The one-step reward penalizes shortfall below a target portfolio value. The target is set well above expected wealth so that the quadratic penalty approximates a shortfall-only penalty. With quadratic reward and a Gaussian prior policy it reduces to an entropy-regularized LQR with a semi-analytic solution.
  - GIRL (inverse RL) recovers reward parameters from observed state-action trajectories, e.g., λ 0.001 vs 0.000987 and ρ 0.4 vs 0.406, converging in about 200 iterations.
  - Simulated only (100 assets, 30 quarterly periods). The advantage depends on the alpha model having predictive power, which was weak in their simulation.
  - — [arXiv PDF](https://arxiv.org/pdf/2002.10990)

**LLM-assisted RL**
- Benhenda, "FinRL-DeepSeek: LLM-Infused Risk-Sensitive Reinforcement Learning for Trading Agents", arXiv:2502.07393 (2025). [PRE] This was also the basis of FinRL Contest 2025 Task 1.
  - Method: extends CVaR-PPO (CPPO). An LLM recommendation score (1-5) multiplies the action by about 0.9-1.1. An LLM risk score (1-5) scales trajectory returns inside the CVaR term. LLMs: DeepSeek V3, Qwen 2.5 72B, Llama 3.3 70B. News: FNSPID, about 2M articles after sampling. Universe: Nasdaq-100.
  - Results: with LLM signals, PPO improved in a 2023 test but did not beat the Nasdaq-100. In the 2019-2023 test the LLM "always worsens performance". In 2M-step runs, plain PPO had the best Rachev ratio (1.0637). Information ratios are about ±0.01, which is likely noise.
  - Evidence comes from 1-2 stochastic runs with no confidence intervals and no transaction costs, and needed 128 GB RAM.
  - — [arXiv PDF](https://arxiv.org/pdf/2502.07393); [Contest Task 1 docs](https://finrl-contest.readthedocs.io/en/latest/finrl2025/task1.html)

### Inferences
- Deep hedging's lasting lesson is methodological rather than a trading edge. Write down the risk measure you care about, such as CVaR or OCE, and optimize a parameterized policy against it directly by gradient descent on a scenario generator. CVaR is a member of the OCE family, which is standard background and not verified from the fetched excerpt. This transfers to a single-stock exit or exposure policy far better than generic DRL does.
- Execution RL is irrelevant to the CNQ goals. Its gains are measured in basis points, while the targets are about 100+ bps per trade.
- The only multi-year, multi-asset, peer-reviewed trading-RL OOS success (Zhang et al.) has two features. Its reward is essentially volatility-targeted trend-following. And its edge over simple momentum is modest and asset-class dependent.
- On crude oil specifically, the most comparable intraday study (Goluža et al., CL 1-minute) has two results. RL lost money OOS (-6.5% to -12.8% annualized). The imitation baseline only reduced losses relative to buy & hold during a falling crude market.
- Evidence for LLM-assisted RL is weak and mostly preprint, single-run, and does not hold across test windows.

### Gaps
- Millea (2021) "Deep reinforcement learning and its application to trading" (likely in *Entropy*): the search did not surface the paper, so its content and venue are unverified.
- FinRL's original framework paper (Liu et al., about 2020) and the FinRL-Meta/TradeMaster benchmarks were not fetched. I can't give their reported numbers.
- Deep hedging follow-ups with explicit CVaR (e.g., arXiv:2506.22611 appeared in search) were not reviewed. The excerpt of Buehler et al. did not show the number of simulated paths or the explicit CVaR experiments.
- Drawdown-specific RL methods (e.g., "Combining Reinforcement Learning and Barrier Functions for Adaptive Risk Management in Portfolio Optimization", arXiv:2306.07013; MARS, arXiv:2508.01173) surfaced in search but were not read. Their results are unverified.
- Barycenter-based adversarial IRL for stock trading (arXiv:2608.15770) and "Improving algorithmic trading consistency via human alignment and imitation learning" (Expert Systems with Applications, 2024) surfaced but were not read.

## 2. Which methods report robust out-of-sample results, under what data sizes, and what is known about RL failing with small samples?

### Takeaway
Credible OOS results come with one of three things: (a) a simulator or market generator (deep hedging), (b) millions of high-frequency decisions (execution), or (c) dozens of instruments times many years (Zhang et al.). Results built on short windows, single runs, or a best-of-many hyperparameter trial tend not to replicate. Examples: the EIIE crypto-to-stocks failure, ranking reversals under walk-forward, and LLM-RL gains that vanish across periods. No surveyed study supports learning a trading policy from about 34 episodes.

### Cited Findings
- Data scale of the "robust" studies:
  - Zhang et al.: 50 futures, daily, 2005-2019, with 5-year retraining and 9 years OOS. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1911.10107)
  - Ning et al.: per-second LOB, 9 stocks, about 15 months. — [arXiv](https://arxiv.org/pdf/1812.06600)
  - Deep hedging: unlimited synthetic Heston paths. — [ar5iv](https://ar5iv.labs.arxiv.org/html/1802.03042)
  - Goluža et al.: about 1 year of 1-minute bars per training window, 18 months OOS. Still mixed (negative on crude). — [arXiv](https://arxiv.org/pdf/2411.08637)
- Backtest overfitting in DRL trading. Gort, Liu, Gao, Chen & Wang, "Deep Reinforcement Learning for Cryptocurrency Trading: Practical Approach to Address Backtest Overfitting", arXiv:2209.05559 (Jan 2023). [PRE; an OpenReview version exists, venue not confirmed]
  - Claims: walk-forward tests only one market situation and "can easily lead to overfitting". K-fold assumes IID data and leaks information. DRL is highly sensitive to hyperparameters, so picking the best trial yields an overfit agent. Prior work "overlooked the backtest overfitting issue".
  - Method: estimates the probability of backtest overfitting (PBO) via combinatorial cross-validation (N groups, k for validation, C(N,k) splits) and rejects agents that fail a hypothesis test.
  - Data: 10 cryptos, train Feb-Apr 2022, test May-Jun 2022 (two crashes), 0.3% costs. They claim less-overfit agents earned higher returns.
  - — [arXiv html](https://arxiv.org/html/2209.05559v6)
- Gort et al. call walk-forward over-optimistic, while Li & Han (ICAIF 2026) find rolling walk-forward is what exposes a single-stress-window result as spurious (ranking reversal). Both agree that one test window is insufficient. — [Gort et al.](https://arxiv.org/html/2209.05559v6); [Li & Han abstract](https://mail.scholarbro.com/p/511578-making-tail-constraints-bind-two-silent-failure-modes-in-cvar-constra)
- Henderson, Islam, Bachman, Pineau, Precup & Meger, "Deep Reinforcement Learning that Matters", arXiv:1709.06560. [PR] *AAAI 2018*. Non-determinism in environments plus variance intrinsic to methods make reported results hard to interpret. Gains over prior state-of-the-art often can't be judged without significance metrics, and reproduction is "rarely straightforward". — [arXiv](https://arxiv.org/abs/1709.06560v3); [AAAI OJS](https://ojs.aaai.org/index.php/AAAI/article/view/11694)
- Related: "How Many Random Seeds? Statistical Power Analysis in Deep RL Experiments", arXiv:1806.08295 (title only; not read). — [arXiv](https://arxiv.org/pdf/1806.08295)
- Replication failure across markets: the EIIE agent's crypto edge vanished on stocks. Weights collapsed toward equal weight (1.079 vs UCRP 1.070). — [Li 2019 replication](https://arxiv.org/html/2409.08426v1)
- Learned constraints fail OOS even when they bind in training: the CVaR budget was breached in most OOS weeks (75.1%) until a simple decision-time forecasting filter was added (7.4%). — [Li & Han](https://mail.scholarbro.com/p/511578-making-tail-constraints-bind-two-silent-failure-modes-in-cvar-constra)
- LLM-RL: gains in one test window (2023) reversed in another (2019-2023, "always worsens"). — [Benhenda 2025](https://arxiv.org/pdf/2502.07393)
- Sample scarcity at low frequency is a recognized obstacle. On-policy methods (PPO) are inefficient for lower-frequency trading. Remedies: off-policy RL, model-based RL, experience replay, transfer learning. — [Pippas et al.](https://arxiv.org/html/2408.10932v3)
- Behavioral cloning from oracle labels "performed poorly" on 1-minute futures. — [Goluža et al.](https://arxiv.org/pdf/2411.08637)

### Inferences
- Rough power arithmetic (illustrative assumption, not from a source): with 34 trades and a per-trade standard deviation of about 3% (plausible for multi-day oil-stock holds), the standard error of the mean per-trade return is about 3%/√34 ≈ 0.5%. A true 1% edge is only about 2 SE. Any RL or bandit that selects among several engines or hyperparameters will mostly be selecting noise. This explains why the user's PPO, bandits, ADP and RCPO attempts plateau.
- A single July-2021-type sector slide in the training set is one sample of the binding tail event. A learner either memorizes it (overfit) or averages it away (ignores the tail). Neither generalizes. The tail has to be supplied from outside the 34 months: peer stocks, other years, or synthetic stress paths.
- In the literature, robust results come from rules or filters wrapped around learners (vol targeting, the decision-time CVaR filter) more than from end-to-end learning.

### Gaps
- I found no study that directly quantifies DRL trading performance as a function of the number of training episodes or trades. The "small-sample failure" evidence is indirect: replication failures, seed variance, PBO.
- I found no peer-reviewed study of RL on a single equity with about 1 signal per month.

## 3. Ideas that combine RL with monthly accounting constraints (episode = month, reward shaping toward targets with floors, drawdown-aware MDPs, CPPI-like learned exposure)

### Takeaway
The closest published building blocks are three. Shortfall-to-target rewards (G-Learner). Risk-measure objectives optimized directly over simulated paths (deep hedging, OCE/CVaR). And hard decision-time filters that override a learned policy when a forecast risk budget is exceeded (Li & Han). No reviewed paper implements month-as-episode accounting with "N of 12 months" goals. That has to be engineered, ideally as a state-augmented, goal-conditioned exposure policy with a mechanical floor.

### Cited Findings
- Shortfall-below-target reward with an entropy-regularized policy has a semi-analytic LQR solution when the reward is quadratic. A target set above expected wealth turns a quadratic penalty into an approximate shortfall penalty. — [Dixon & Halperin 2020](https://arxiv.org/pdf/2002.10990)
- The objective can be any convex risk measure of terminal P&L (OCE family named). Optimize the policy end-to-end by gradient descent over simulated paths, with frictions and constraints included. — [Buehler et al. 2019](https://ar5iv.labs.arxiv.org/html/1802.03042)
- Lagrangian (RCPO-style) constraints silently fail when penalty and reward scales mismatch: the multiplier stays at 0. Even when they bind in training they breach OOS. A forecast-based decision-time override works better (75.1% → 7.4% breaches). — [Li & Han ICAIF 2026](https://mail.scholarbro.com/p/511578-making-tail-constraints-bind-two-silent-failure-modes-in-cvar-constra)
- Volatility-scaled reward and position sizing (position x σ_target/σ_ex-ante) is built into the most robust trading-RL result. Positions shrink automatically when volatility spikes. — [Zhang et al.](https://ar5iv.labs.arxiv.org/html/1911.10107)
- A CVaR term inside PPO (CPPO) is used in the FinRL-DeepSeek line, but its benefit is not robust across windows. — [Benhenda 2025](https://arxiv.org/pdf/2502.07393)
- An imitation baseline in the reward (agent P&L minus oracle P&L) reduces reward noise and lengthens holds. — [Goluža et al.](https://arxiv.org/pdf/2411.08637)

### Inferences
- **Month-as-episode MDP:**
  - State: month-to-date P&L, trades taken this month, trading days left, losing months used so far this year (0/1/2), current open-trade P&L, sector context.
  - Actions: exposure fraction on the open trade (0, 0.25, 0.5, 1), exit now, or hold.
  - Terminal reward = goal-indicator mixture, for example: +a if month total ≥ +5%; +b if month average per trade > 1%; −c·max(0, −10% − month total)² for a breach; and a large penalty if a third losing month occurs.
  - With about 34 real months this cannot be learned from real data. It must be trained on generated months (Section 4) and only validated on real months.
- **CPPI-like learned exposure (no source; synthesis):**
  - Exposure_t = min(1, m·(cushion_t)), where cushion_t = month-to-date equity − floor and the floor is about −8% to −9% of month-start equity, leaving a buffer below the −10% rule. The multiplier m could be learned or chosen by goal-conditioned optimization.
  - This mechanically caps the month loss near the floor, except for overnight gaps. It directly targets the "at most two losing months ≥ −10%" rule.
  - Weakness: after an early loss, CPPI de-risks, which makes the +5% month target harder. That is a genuine trade-off between the floor and the target goals, and it should be tuned explicitly.
- **Drawdown-aware state:** add "drawdown from trade peak" and "sector drawdown over the last N days" to the state. Use a deep-hedging-style OCE/CVaR objective on per-trade return, so the policy's gradient is dominated by tail paths such as July 2021.
- **Goal-conditioned policy:** condition the exit policy on a "needed return this month" variable (G-Learner-like target). The same policy then behaves more conservatively when the month is already at +5% and more aggressively early in the month, within the floor.

### Gaps
- I found no paper that evaluates RL against "k of 12 months above threshold" style objectives, or against month-boundary accounting in trading.
- I found no peer-reviewed paper on CPPI with learned multipliers in an RL trading setting within the sources reviewed.

## 4. Concrete inventive adaptations for the CNQ problem (one signal/month, 34 months, 5-min bars, July-2021 sector-slide failure)

### Takeaway
Stop trying to learn entry, and stop trying to learn from 34 real episodes. Restrict learning to a few-parameter exit/exposure policy. Train it deep-hedging-style on a large generated set of post-signal paths that includes sector-slide stress scenarios from peers and other years. Wrap it in a hard, forecast-based sector-risk filter and a CPPI monthly floor. Validate with combinatorial purged CV/PBO and multiple seeds.

### Cited Findings (evidence each adaptation leans on)
- Training on a scenario generator and optimizing a convex risk measure directly is the most robust published RL-in-finance pattern. — [Buehler et al. QF 2019](https://ar5iv.labs.arxiv.org/html/1802.03042)
- A decision-time risk-forecast override beats a learned constraint out of sample. — [Li & Han ICAIF 2026](https://mail.scholarbro.com/p/511578-making-tail-constraints-bind-two-silent-failure-modes-in-cvar-constra)
- Vol-targeted sizing is embedded in the main robust trading-RL result. — [Zhang et al.](https://ar5iv.labs.arxiv.org/html/1911.10107)
- An oracle-imitation baseline reduces reward noise. On crude-oil futures RL still lost money OOS. — [Goluža et al.](https://arxiv.org/pdf/2411.08637)
- PBO via combinatorial CV is needed to avoid picking an overfit hyperparameter trial. — [Gort et al.](https://arxiv.org/html/2209.05559v6)
- Multi-seed reporting and significance testing are needed. — [Henderson et al. AAAI 2018](https://arxiv.org/abs/1709.06560v3)
- Transfer learning, model-based RL and replay are the recognized remedies for sparse low-frequency data. — [Pippas et al.](https://arxiv.org/html/2408.10932v3)
- Shortfall-to-target reward formulation. — [Dixon & Halperin](https://arxiv.org/pdf/2002.10990)
- LLM signals did not robustly help. Use them, if at all, as a risk flag. — [Benhenda 2025](https://arxiv.org/pdf/2502.07393)

### Inferences (proposed designs; these are my syntheses, not tested results)
1. **"Deep exit hedging" (deep hedging transplanted to post-signal management).**
   - Policy: a tiny network or a 4-8 parameter rule family (initial stop, trailing stop as a multiple of ATR on 5-min bars, time stop in days, partial-exit fraction, sector-filter threshold).
   - Inputs: trade age, open P&L, 5-min realized vol, CNQ return relative to the energy sector (XLE/XEG/peers SU, CVE, IMO), WTI/WCS move since entry.
   - Objective: E[trade return] − λ·CVaR_10%(trade return) − μ·P(month total < −10%). Optimize by gradient or CMA-ES over thousands of generated post-signal paths, then evaluate only on the real 34 signals plus held-out 2024+.
2. **Stress-path generator so the July 2021 tail is not one sample.**
   - Block-bootstrap 5-min bars of the 1-10 days after every historical CNQ signal. Add post-signal windows from peer oil names (SU, CVE, IMO, XOM) and from oil-slide episodes in other years (2014-15, 2018 Q4, 2020, 2022 H2) that match the signal's trigger conditions.
   - Optionally add a regime-switching drift shock calibrated to sector slides.
   - Transfer learning across peers is the literature's recommended remedy for scarce data.
3. **Hard sector-slide override (Li & Han style) rather than a learned constraint.**
   - At signal time and at each daily close, forecast multi-day sector downside from trailing data: energy-sector 3-5 day momentum, crude term-structure or front-month drop, breadth of peer stocks below VWAP or 20-day MA, realized-vol jump.
   - If the forecast exceeds a budget, skip the entry, halve size, or exit. Tune one threshold, which is a far smaller search space than RL.
   - The RCPO constrained bandit the user tried is exactly the setting where Li & Han found the multiplier can silently stay at 0. Check whether it ever bound.
4. **CPPI monthly floor with a goal-conditioned multiplier.**
   - Size = min(1, m·(MTD equity − floor)/price risk), with the floor at −8% to cap month losses near −10% including slippage.
   - Learn or choose m per "needed-return" bucket: early month vs. already ≥ +5%. With 1 signal per month, the floor mostly acts as a per-trade max-loss tied to month status, which is simple and robust.
5. **Imitation-baselined reward for exit timing.**
   - Compute oracle optimal exits (DP over 5-min bars after each signal, with costs). Train the exit policy on reward = realized − oracle (Goluža et al.) on the generated paths.
   - This gives a dense, lower-variance learning signal from each of the 34 trades. Don't use pure behavioral cloning, which failed in that study, and remember the oracle sees the future.
6. **Volatility-scaled sizing as the default exposure rule** (Zhang et al. style σ_target/σ_ex-ante). Post-signal vol spikes, which typically accompany sector slides, then cut exposure automatically. Evaluate against the monthly goals before adding any learning.
7. **Off-policy / offline evaluation instead of on-policy PPO.**
   - Treat the 34 trades plus generated paths as an offline dataset. Evaluate candidate exit policies by counterfactual replay on the 5-min path, which is fully observable because the policy does not affect the price at CNQ size.
   - That turns "RL" into exact policy evaluation plus a small search, avoiding PPO's sample inefficiency.
8. **Month-level goal scoring for model selection.**
   - Score each candidate by a lexicographic or penalty function of the user's five annual goals, computed over combinatorial purged CV folds of months. Report PBO.
   - Pick the candidate with the best worst-fold goal score, not the best average. Run at least 5-10 seeds for any stochastic learner and report dispersion.
9. **LLM role, if any:** a daily sector-risk flag (e.g., OPEC, inventory or pipeline news scored for downside risk) feeding the override in #3. Not a policy. Evidence that LLM-infused RL helps is window-dependent and preprint-only.
10. **Execution RL: skip.** Published gains are about 0-15 bps vs TWAP, which is immaterial relative to the 1%/trade target.

### Gaps
- None of these adaptations has been tested on CNQ or an equivalent single-stock monthly-signal problem in the reviewed literature. Their value must be established by the user's own CPCV/PBO validation on 2021-2023 plus forward months.
- The effectiveness of peer-stock or other-year transfer for oil-sector slides is not documented in the reviewed sources.
- I found no source quantifying how often sector-slide filters (momentum, breadth, crude term structure) correctly anticipate multi-day energy-equity declines at the 1-5 day horizon.
