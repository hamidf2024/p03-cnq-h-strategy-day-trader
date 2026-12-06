# Latest RL model families (2019-2026) not covered earlier, and how they fit the CNQ monthly-signal project

Scope: sequence-model RL and RL via supervised learning, diffusion policies and planners, modern world models, evolution strategies and population search, ensemble and uncertainty RL, and foundation-model or in-context agents. For each family the notes give its origin and motivation, how it works, key papers, reported strengths and weaknesses, data needs, a verdict on tiny data (tens of episodes) versus needing a simulator, and an adaptation idea for the project.

Project facts used throughout: 1 stock (CNQ), about 1 buy signal a month, about 34 training months (2021-2023), 5 oil peers plus sector ETFs from 2020-07. Each signal has stake 1 at the signal close (+3% target, 10-15% stop) and an optional stake 2 (next morning, or a 3-6% dip limit). The yearly scorecard needs: at least 1% per trade, at least 50% winners, 8 of 12 months averaging above 1%, 8 of 12 months totalling at least +5%, no month below -10%, and at most two losing months. The one crash month (July 2021, a 4-day sector slide) could not be told apart from recoverable dips by day 2.

Already tried: PPO, bandits (Hedge, Thompson, LinUCB, UCB1, RCPO, Dirichlet-TS), ADP optimal stopping, slide guard / safety critic, belief gating, Saute year planner, adversarial certification, and an optimistic/pessimistic bandit.

Source note: the arXiv API was blocked from this session. Papers whose arXiv page or proceedings page was fetched or surfaced in search during this session are marked **[verified]**. Other arXiv ids come from prior knowledge, are very likely correct, and should be spot-checked before they are quoted in a final document (see the Gaps under Q7).

---

## Q1. Sequence-model RL and RL via supervised learning (UDRL, Decision Transformer, Trajectory Transformer, RvS, Elastic DT, Q-Transformer)

### Takeaway
These methods turn RL into supervised learning: predict the action given the history plus a desired return (or goal). They are simple and stable, but they are known to fail in stochastic environments, because a high return in the data may come from luck rather than from good actions. A one-stock trading problem with about 34 episodes is exactly that kind of environment. The parts worth borrowing are the cheap ideas: outcome-conditioned or filtered behaviour cloning, and ESPER-style conditioning on cluster-averaged returns. A transformer itself is not worth using here.

### Cited Findings
**Origin and why**
- Upside-Down RL (UDRL), Schmidhuber 2019 and Srivastava et al. 2019. The idea is to "turn RL upside down": learn a mapping from a command (desired return, desired horizon) plus the state to an action, using plain supervised learning on the agent's own past experience. There are no value functions and no bootstrapping. Papers: arXiv 1912.02875 (Schmidhuber, "Reinforcement Learning Upside Down: Don't Predict Rewards -- Just Map Them to Actions") and arXiv 1912.02877 (Srivastava, Shyam, Mutz, Jaśkowski, Schmidhuber, "Training Agents using Upside-Down RL") — [arXiv 1912.02875](https://arxiv.org/abs/1912.02875), [arXiv 1912.02877](https://arxiv.org/abs/1912.02877)
- Reward-Conditioned Policies (Kumar, Peng, Levine 2019) is a closely related idea that conditions the policy on the return — [arXiv 1912.13465](https://arxiv.org/abs/1912.13465)

**Decision Transformer (DT)**
- Chen, Lu, Rajeswaran, Lee, Grover, Laskin, Abbeel, Srinivas, Mordatch, NeurIPS 2021, arXiv 2106.01345.
- Mechanism: a causal GPT is fed a sequence of (return-to-go, state, action) tokens and trained to predict actions. At test time you set the target return and decrement it by the reward received.
- Motivation: avoid the instability of bootstrapped TD learning ("deadly triad") and reuse transformer scaling.
- Source: [arXiv 2106.01345](https://arxiv.org/abs/2106.01345)

**Trajectory Transformer (TT)**
- Janner, Li, Levine, NeurIPS 2021, arXiv 2106.02039.
- Mechanism: discretise every dimension of states, actions and rewards, model the whole trajectory autoregressively, and plan with beam search scored by predicted reward plus value.
- Planning is expensive, but the model doubles as a learned dynamics model.
- Source: [arXiv 2106.02039](https://arxiv.org/abs/2106.02039)

**RvS (RL via Supervised learning)**
- Emmons, Eysenbach, Kostrikov, Levine, "RvS: What is Essential for Offline RL via Supervised Learning?", ICLR 2022, arXiv 2112.10751.
- Finding: a plain feed-forward MLP conditioned on a goal or reward, with enough capacity and regularisation, matches or beats DT-style transformers on D4RL. The transformer architecture is not the essential ingredient. Whether to condition on goals or on rewards depends on the domain.
- Source: [arXiv 2112.10751](https://arxiv.org/abs/2112.10751)

**Elastic Decision Transformer (EDT)** [verified]
- Wu, Wang, Hamaya, NeurIPS 2023, arXiv 2307.02484.
- Problem: DT struggles with "trajectory stitching", meaning building a good trajectory out of good pieces of several suboptimal ones.
- Fix: at test time EDT varies how much history the model uses. It keeps a long history when the past looks optimal and a short one when the past looks suboptimal, so it can "switch" onto a better trajectory.
- Claimed results: it narrows the gap to Q-learning methods, and in multi-task settings it beats Q-learning methods on D4RL locomotion and Atari.
- Sources: [arXiv 2307.02484](https://arxiv.org/abs/2307.02484v1), [NeurIPS 2023 proceedings](https://proceedings.neurips.cc/paper_files/paper/2023/hash/3b3889d313ba9476c12c2d77ea66b24f-Abstract.html)

**Q-Transformer**
- Chebotar et al. (Google DeepMind), CoRL 2023, arXiv 2309.10150.
- Mechanism: a transformer Q-function trained by offline TD. Each action dimension is discretised and its Q-value is predicted autoregressively. A conservative regulariser pushes down the values of unseen actions, and Monte Carlo returns are used as a lower bound to speed learning.
- It was built for large multi-task robot datasets, which include human demonstrations and autonomous data.
- Source: [arXiv 2309.10150](https://arxiv.org/abs/2309.10150)

**Online Decision Transformer**
- Zheng, Zhang, Grover, ICML 2022: offline pretraining followed by online fine-tuning, with entropy regularisation.
- Source: [arXiv 2202.05607](https://arxiv.org/abs/2202.05607)

**Multi-Game DT**
- Lee et al., NeurIPS 2022: a single DT trained across 46 Atari games. It shows scaling, and that large, diverse data is required.
- Source: [arXiv 2205.15241](https://arxiv.org/abs/2205.15241)

**Known weaknesses (central to this project)** [verified]
- "You Can't Count on Luck: Why Decision Transformers and RvS Fail in Stochastic Environments", Paster, McIlraith, Ba, NeurIPS 2022, arXiv 2205.15967.
  - Return-conditioned methods "can fail dramatically in stochastic environments", because a trajectory can earn a high return through luck rather than good decisions.
  - Their fix, ESPER, clusters trajectories and conditions on the cluster-average return, which is independent of environment randomness.
  - ESPER aligned target and achieved returns better in every domain tested (2048, Connect Four against a stochastic opponent).
  - Sources: [arXiv 2205.15967](https://arxiv.org/abs/2205.15967v2), [NeurIPS 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/fe90657b12193c7b52a3418bdc351807-Abstract.html)
- Brandfonbrener, Bietti, Buckman, Laroche, Bruna, "When does return-conditioned supervised learning work for offline RL?", NeurIPS 2022. The analysis shows return-conditioned supervised learning needs near-deterministic dynamics and good data coverage. In stochastic settings it can do worse than dynamic-programming methods — [arXiv 2206.01079](https://arxiv.org/abs/2206.01079)
- Dichotomy of Control (Yang, Schuurmans, Abbeel, Nachum, ICLR 2023) conditions on a latent variable trained to be independent of environment stochasticity. It is another fix for the luck problem — [arXiv 2211.13030](https://arxiv.org/abs/2211.13030)

**Trading application evidence** [verified]
- Yun 2024, "Pretrained LLM Adapted with LoRA as a Decision Transformer for Offline RL in Quantitative Trading", arXiv 2411.17900.
- Setup: a DT initialised from GPT-2 and LoRA-tuned on trajectories from expert A2C/DDPG agents trading the 29 DJIA stocks in a simulated environment.
- Results: 43.72% return with A2C-expert data versus 48.00% for CQL. CQL also had the best Sharpe ratio (2.23). The paper only claims superiority "in certain trading scenarios", and its introduction acknowledges that transformers are data-hungry while market data has limited diversity.
- Takeaway: even a favourable finance study used simulated environments and agent-generated data, not tens of real episodes.
- Source: [arXiv 2411.17900](https://arxiv.org/html/2411.17900v1)

**Data needs**
- D4RL-style datasets hold roughly 10^5 to 10^6 transitions, and Multi-Game DT used far more.
- RvS shows a small MLP can replace the transformer, but it still learned from datasets of that size — [arXiv 2112.10751](https://arxiv.org/abs/2112.10751)

### Inferences
- **Tiny-data verdict: No for transformers.** At about 34 episodes of 1 to 3 decisions each, there are fewer than about 100 labelled decision points. Even if 5 peers are pooled with the same signal rule, that is low hundreds. That is several orders of magnitude below what DT, TT or Q-Transformer were tested on.
- **Stochasticity verdict.** This environment is maximally stochastic: the outcome of a +3%/-10% bracket is mostly noise given the information available at decision time. So Paster et al. and Brandfonbrener et al. apply directly. Naive return conditioning ("give me +5% this month") would mostly learn the lucky months.
- **Adaptation idea: "RvS-lite with ESPER conditioning" on pooled peer signal events.**
  1. Generate signal events for CNQ and each peer with the same buy-signal rule. Each event records features at signal close, the stake-2 decision options, and the realised outcome.
  2. Cluster events by pre-decision features (ESPER's step), for example a k-means on sector-ETF 5-day trend, peer breadth and oil-price momentum. Label each event with its cluster's average outcome, not its own outcome.
  3. Train a small regularised MLP or logistic model: action (stake 2 yes/no, dip level, stop width) given features and a target outcome class. At decision time, condition on "cluster-average return ≥ 1%".
  4. In practice this is close to filtered behaviour cloning plus a regime classifier. It is cheap and transparent, and it is directly comparable to the existing LinUCB.
  5. Expected gain is modest. Its main value is a principled way to pool peers while not rewarding luck.
- EDT's "shorten the history when it looks bad" idea maps onto the project only as a heuristic: forget the earlier part of the month once a slide is detected. The slide guard already covers this.

### Gaps
- No published study was found applying DT, RvS or ESPER to a low-frequency (monthly) single-asset signal problem with tens of real episodes.
- The exact D4RL dataset sizes and DT-versus-%BC numbers were not re-verified in this session.

---

## Q2. Diffusion policies and diffusion planners (Diffuser, Decision Diffuser, Diffusion-QL, Diffusion Policy)

### Takeaway
Diffusion models produce trajectories or actions by iterative denoising. They handle multi-modal behaviour well and allow flexible conditioning and constraint composition at test time. However, they need a lot of data, are slow to sample, and their authors report they degrade under highly stochastic dynamics and can overfit small datasets. For this project the useful role is a pooled-peer scenario generator for stress-testing rules, not a policy.

### Cited Findings
**Diffuser**
- Janner, Du, Tenenbaum, Levine, "Planning with Diffusion for Flexible Behavior Synthesis", ICML 2022, arXiv 2205.09991.
- Mechanism: a diffusion model denoises an entire state-action trajectory at once. Planning works by guiding the sampling with gradients of a learned return model, and goals or constraints are imposed by inpainting.
- Motivation: it removes the split between learning a model and planning with it, and avoids the compounding errors of step-by-step model rollouts.
- Source: [arXiv 2205.09991](https://arxiv.org/abs/2205.09991)

**Decision Diffuser** [verified]
- Ajay, Du, Gupta, Tenenbaum, Jaakkola, Agrawal, "Is Conditional Generative Modeling all you need for Decision-Making?", ICLR 2023, arXiv 2211.15657.
- Mechanism:
  - A return-conditioned diffusion model over state sequences only. A separate inverse-dynamics model recovers the action between consecutive states.
  - Classifier-free guidance with low-temperature sampling replaces dynamic programming and Q-functions.
  - Constraints and skills are conditioned with one-hot labels and combined at test time by summing guidance terms. Only AND and NOT are supported, not OR.
- Results: D4RL locomotion average 81.8 versus 77.6 for CQL.
- Limitations stated by the authors:
  - Only fully observable MDPs are handled; partially observable settings risk "self-delusions".
  - Offline only.
  - Performance drops in highly stochastic dynamics, where it is similar to Diffuser and CQL.
  - Like other diffusion models, it may overfit limited data.
  - About 1.26 s per action with 100 denoising steps, or about 0.06 s with warm-starting and 5 steps at under 20% performance loss.
- Source: [arXiv 2211.15657v4](https://arxiv.org/html/2211.15657v4)

**Diffusion-QL**
- Wang, Hunt, Zhou, "Diffusion Policies as an Expressive Policy Class for Offline RL", ICLR 2023, arXiv 2208.06193.
- Mechanism: a conditional diffusion model is the actor. Its loss combines a behaviour-cloning denoising term with Q-value maximisation from a learned critic, i.e. policy regularisation toward the data with an expressive, multi-modal policy.
- It reported state-of-the-art D4RL results at publication time.
- Source: [arXiv 2208.06193](https://arxiv.org/abs/2208.06193)

**Diffusion Policy (imitation)**
- Chi, Feng, Du, Xu, Cousineau, Burchfiel, Song, RSS 2023, arXiv 2303.04137.
- Visuomotor behaviour cloning with action-sequence diffusion and receding-horizon control. It is strong on robot manipulation with tens to hundreds of human demonstrations per task, but each demonstration contains many dense control steps.
- Source: [arXiv 2303.04137](https://arxiv.org/abs/2303.04137)

**Survey**
- Zhu et al., "Diffusion Models for Reinforcement Learning: A Survey", 2023. It covers diffusion as planner, as policy, and as data synthesiser for augmentation — [arXiv 2311.01223](https://arxiv.org/abs/2311.01223)

**Data needs**
- All benchmark results are on D4RL-scale offline datasets (about 10^5 to 10^6 transitions) or many-step robot demonstrations.
- Decision Diffuser's authors explicitly warn about overfitting with limited data and about degradation under high stochasticity — [arXiv 2211.15657v4](https://arxiv.org/html/2211.15657v4)

### Inferences
- **Tiny-data verdict: No as a policy.** About 34 monthly episodes cannot train a diffusion policy. The decision space here is also tiny and discrete (stake 2 yes/no, 2-3 dip levels, a stop width), so multi-modal expressiveness, the main advantage, is wasted.
- **Where it could help: a data synthesiser or simulator.**
  - Sizing: the 6 tickers plus ETFs have about 5.5 years of 5-minute bars from 2020-07, roughly 250 days × 78 bars × 5.5 years ≈ 100k bars per ticker. That gives thousands of overlapping 5-15 day windows per ticker after a signal-like day.
  - A small conditional diffusion model (or a simpler conditional VAE, or a block bootstrap) could be trained on pooled windows, conditioned on the sector-ETF regime (for example the 5-day ETF drawdown and the oil trend).
  - Its job would be to sample many "post-signal 10-day paths", including rare multi-day sector slides like July 2021. That supports stress-testing any rule on thousands of synthetic years instead of 3 real ones.
- **Adaptation idea: "regime-conditioned path diffuser" plus constraint guidance.**
  1. Train on pooled peer 5-minute (or 30-minute) normalised return paths for the first 10 trading days after each buy-signal-like day.
  2. Use classifier-free guidance to oversample stress regimes ("ETF down ≥ 6% over 4 days").
  3. Evaluate the existing Saute planner, slide guard or ES-tuned rule (Q4) on, say, 10,000 synthetic years, and report the probability of meeting each scorecard condition.
- **Honest caveat.** A stationary block bootstrap over the pooled peers is a strong, much cheaper baseline. The diffusion model only earns its place if it generates plausible new crash shapes, meaning shapes that are not copies of July 2021. Check this with held-out-year likelihood or discriminator tests.

### Gaps
- No peer-reviewed evidence was found that diffusion-generated equity paths improve out-of-sample strategy selection over block bootstrap for single-stock signals.
- Exact sizes of the Diffuser and Diffusion-QL training sets were not re-checked this session.

---

## Q3. Modern world models and planners (MuZero, Stochastic MuZero, EfficientZero, DreamerV3, TD-MPC2)

### Takeaway
Learned world models plus planning are the state of the art for sample-efficient online RL. But "sample efficient" there still means 10^5 to 10^7 environment steps, so these methods need a simulator or a very large dataset. The conceptually useful piece for this project is Stochastic MuZero's split of each step into a decision, an afterstate and a chance outcome. That can be implemented with a hand-built chance model from pooled peers instead of a learned one.

### Cited Findings
**MuZero**
- Schrittwieser et al., "Mastering Atari, Go, Chess and Shogi by Planning with a Learned Model", Nature 2020, arXiv 1911.08265.
- Motivation: AlphaZero needed the true game rules; MuZero learns a value-equivalent latent model (representation, dynamics and prediction networks) and runs MCTS inside it.
- Source: [arXiv 1911.08265](https://arxiv.org/abs/1911.08265)

**MuZero Unplugged / Reanalyse**
- Schrittwieser et al., NeurIPS 2021: the same agent trained online or fully offline by re-running search on logged data.
- Source: [arXiv 2104.06294](https://arxiv.org/abs/2104.06294)

**Stochastic MuZero** [verified]
- Antonoglou, Schrittwieser, Ozair, Hubert, Silver, "Planning in Stochastic Environments with a Learned Model", ICLR 2022 (OpenReview, no arXiv listing found).
- Mechanism: extends MuZero to stochastic or partially observed environments. It learns a stochastic model with afterstates (the state after the agent's action but before nature moves) and discrete chance codes, and plans with stochastic tree search.
- Results: matches or beats the prior state of the art on 2048 and backgammon, and matches MuZero on Go.
- Sources: [mlanthology / ICLR 2022](https://mlanthology.org/iclr/2022/antonoglou2022iclr-planning), [OpenReview](https://openreview.net/forum?id=X6D9bAHhBQ1)

**EfficientZero**
- Ye, Liu, Kurutach, Abbeel, Gao, NeurIPS 2021.
- MuZero plus self-supervised consistency, value-prefix prediction and off-policy correction. It reached above-human mean performance on the Atari 100k benchmark (about 2 hours of gameplay per game).
- Source: [arXiv 2111.00210](https://arxiv.org/abs/2111.00210)

**DreamerV3** [verified]
- Hafner, Pasukonis, Ba, Lillicrap, "Mastering Diverse Domains through World Models", arXiv 2301.04104; published in Nature 2025 as "Mastering diverse control tasks through world models".
- Mechanism: learns a recurrent latent world model and trains actor-critic in imagined rollouts. Normalisation, balancing and transformation techniques give stable learning across domains.
- Results: outperforms specialised methods on more than 150 tasks with a single configuration, and was the first to collect Minecraft diamonds from scratch.
- Sources: [arXiv 2301.04104](https://arxiv.org/abs/2301.04104), [Nature index entry](https://www.nature.com/nature-index/article/10.1038/s41586-025-08744-2)

**TD-MPC and TD-MPC2** [verified]
- Hansen, Su, Wang, "TD-MPC2: Scalable, Robust World Models for Continuous Control", ICLR 2024, arXiv 2310.16828.
- Mechanism: local trajectory optimisation in the latent space of an implicit (decoder-free) world model, with TD-learned values for the terminal value.
- Results: a single hyperparameter set across 104 online tasks in 4 domains, and a single 317M-parameter agent trained on 80 tasks. Capabilities grow with model and data size.
- Predecessor: TD-MPC (Hansen, Wang, Su), ICML 2022.
- Sources: [arXiv 2310.16828](https://arxiv.org/abs/2310.16828v2), [ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/cf73d57b6dcda32b293df7c2d5341f49-Abstract-Conference.html), [TD-MPC arXiv 2203.04955](https://arxiv.org/abs/2203.04955)

**Data needs**
- Atari 100k (100,000 agent steps) is considered the "low-data" regime for these methods — [arXiv 2111.00210](https://arxiv.org/abs/2111.00210)
- DreamerV3 and TD-MPC2 are evaluated with online interaction on tasks run for 10^5 to 10^7 steps — [arXiv 2301.04104](https://arxiv.org/abs/2301.04104); [arXiv 2310.16828](https://arxiv.org/abs/2310.16828v2)

### Inferences
- **Tiny-data verdict: No for learned world models.** A latent dynamics model fitted to about 34 episodes (or a few hundred pooled events) would memorise them. Planning in it would then exploit model errors, the classic model-exploitation failure.
- **Simulator verdict.** All of these need either a simulator or millions of transitions. Market data is non-reactive (at small size, our trades do not move CNQ), so the "environment" is just the exogenous price path. That makes a non-parametric simulator legitimate: block bootstrap or the Q2 path generator over pooled peers.
- **Adaptation idea: "Stochastic-MuZero-shaped expectimax with a known chance model".** Keep the structure, drop the learning.
  - Decision nodes, per month:
    - At the signal close: enter stake 1, or skip.
    - On day 1: add stake 2 at the open, place a 3% or 6% dip limit, or do nothing.
    - On days 2 to 4: hold, tighten the stop, or exit.
  - Afterstates: position size and entry prices.
  - Chance nodes: the next 1-day OHLC bar, drawn from K regime-conditional bootstrap samples of pooled peer paths, with regime taken from sector-ETF features.
  - Year layer: add the Saute budget state (months so far that are ≥ 5%, losing months used, worst month) so the tree optimises the scorecard, not expected return.
  - Size: depth about 4 days × 4 actions × K = 20 chance samples per node is about 10^6 leaves, which is easy for exhaustive or sampled expectimax.
- **Honest caveat.** This is basically the existing ADP optimal-stopping solution with a richer action set and a regime-conditional chance model. If the ADP already used pooled bootstrap paths, the expected improvement is small. The win is a unified planner for stake 2 and exit timing under the year budget.
- July 2021 still will not be separable by day 2 if the chance model, conditioned on day-2 information, gives the same distribution as recoverable dips. Planning cannot create information that is not in the state.

### Gaps
- No evidence was found of DreamerV3 or TD-MPC2 being applied successfully to real single-asset trading with small data. Finance papers using "world models" mostly train on simulated or synthetic markets.
- The Stochastic MuZero arXiv id could not be found; it appears to be OpenReview-only.

---

## Q4. Evolution strategies and population-based direct policy search (OpenAI ES, CMA-ES, ARS, Deep GA, PBT/PB2)

### Takeaway
Black-box direct policy search optimises the actual episodic objective (including non-differentiable, sparse or delayed ones such as "8 of 12 months ≥ +5%") with no value function and no gradient. In low dimensions (tens of parameters), CMA-ES is the standard tool and needs only hundreds to thousands of objective evaluations. That makes it the best fit in this list for the yearly scorecard, provided the evaluations come from a simulator or bootstrap over pooled peers rather than the 34 raw months.

### Cited Findings
**OpenAI ES**
- Salimans, Ho, Chen, Sidor, Sutskever, "Evolution Strategies as a Scalable Alternative to Reinforcement Learning", 2017, arXiv 1703.03864.
- Mechanism: Gaussian perturbations of the policy parameters, with fitness-weighted averaging to estimate the gradient of expected return. Only scalar returns need to be communicated between workers, so it parallelises across thousands of CPUs.
- Motivation: it is invariant to action frequency and delayed rewards, needs no value function, and copes with long horizons.
- Weakness: less data-efficient than policy-gradient methods. The paper reports needing more environment steps than TRPO on MuJoCo, roughly 3-10x from memory, to be verified.
- Source: [arXiv 1703.03864](https://arxiv.org/abs/1703.03864)

**ARS (Augmented Random Search)**
- Mania, Guy, Recht, NeurIPS 2018: static linear policies trained with simple random search match deep-RL results on MuJoCo. Simple low-dimensional policies plus black-box search are competitive.
- Source: [arXiv 1803.07055](https://arxiv.org/abs/1803.07055)

**Deep GA**
- Such et al. (Uber AI), 2017: gradient-free genetic algorithms train deep networks with millions of parameters competitively on Atari.
- Source: [arXiv 1712.06567](https://arxiv.org/abs/1712.06567)

**CMA-ES**
- Hansen, "The CMA Evolution Strategy: A Tutorial", arXiv 1604.00772 (algorithm originally Hansen & Ostermeier 2001).
- Mechanism: adapts a full covariance matrix of a Gaussian search distribution, so it is invariant to rotation and scaling of the search space. It is quasi-parameter-free.
- Practical range: up to a few hundred parameters, because covariance cost grows quadratically.
- Source: [arXiv 1604.00772](https://arxiv.org/abs/1604.00772)

**Population Based Training (PBT)**
- Jaderberg et al. (DeepMind), 2017, arXiv 1711.09846.
- Mechanism: train a population of agents in parallel; periodically under-performers copy the weights of better ones ("exploit") and perturb their hyperparameters ("explore"). The result is an adaptive hyperparameter schedule.
- PB2 (Parker-Holder, Nguyen, Roberts, NeurIPS 2020) replaces random perturbation with a GP-bandit model, so small populations can be used.
- Sources: [arXiv 1711.09846](https://arxiv.org/abs/1711.09846), [arXiv 2002.02518](https://arxiv.org/abs/2002.02518)

**Data needs**
- ES and GA on Atari or MuJoCo use millions to billions of frames — [arXiv 1703.03864](https://arxiv.org/abs/1703.03864); [arXiv 1712.06567](https://arxiv.org/abs/1712.06567)
- CMA-ES on low-dimensional problems typically converges in hundreds to a few thousand objective evaluations; the default population is about 4 + 3 ln(n) — [arXiv 1604.00772](https://arxiv.org/abs/1604.00772)

### Inferences
- **Tiny-data verdict: Yes, but only through a simulator.** Each evaluation can be "one synthetic year" or "the scorecard over N bootstrap years", so CMA-ES needs a year generator, not more real episodes. Optimising directly on the 34 real months would overfit a roughly 10-parameter rule very quickly, because many parameter sets will "pass" 3 historical years by chance.
- **Adaptation idea: "CMA-ES on a 6-12 parameter rule against a bootstrap/peer year simulator, with a scorecard fitness".**
  1. Parameters: target (2-4%), stop (8-15%), stake-2 mode weights, dip-limit depth (3-6%), stake-2 gating thresholds on sector-ETF 3-day and 5-day returns, a slide-guard exit trigger, and optionally a skip-signal threshold.
  2. Simulator: regime-aware stationary block bootstrap of post-signal paths. Use CNQ signals plus peer signals produced by the same rule, rescaled to CNQ volatility, plus Q2 synthetic stress paths.
  3. Fitness: the lower quantile of a smooth surrogate for the scorecard across, say, 500 simulated years. For example, the 20th percentile of [#months ≥ 5% − 8] + λ·[hit-rate − 0.5] − μ·max(0, −10% − worst month). This is the CVaR-style pessimism the project's goals call for.
  4. Validation: leave-one-year-out (2021, 2022, 2023) and a 2024-2025 holdout. Accept only parameter sets that sit on a flat plateau of the fitness, and check robustness by re-running CMA-ES with different seeds.
- **PBT/PB2 role.** Not needed for a rule with about 10 parameters. It is only relevant if a neural policy is ever trained in the simulator, for tuning its hyperparameters.
- **Why this beats the earlier bandits here.** Bandits learn online, one month at a time, so they cannot use simulated years. ES optimises the non-additive yearly objective (counts of months over thresholds) directly, which a per-trade bandit reward cannot express.

### Gaps
- No peer-reviewed study was found that applies CMA-ES with a yearly "months-above-threshold" fitness to a single-stock signal. The design above is a synthesis.
- The exact ES-versus-TRPO data-efficiency multiplier was not re-verified in this session.

---

## Q5. Ensemble and uncertainty RL (Bootstrapped DQN, Randomized Prior Functions, REDQ, SAC-N, EDAC)

### Takeaway
Ensembles of Q-networks estimate epistemic uncertainty. The optimistic use is exploration (Bootstrapped DQN). The pessimistic use is avoiding overestimation and out-of-distribution actions offline (REDQ, SAC-N, EDAC). The pessimistic "min over an ensemble" idea transfers to small data with small models. It quantifies "we have not seen this situation", but cannot reduce the aleatoric risk of a July-2021-type month.

### Cited Findings
**Bootstrapped DQN**
- Osband, Blundell, Pritzel, Van Roy, "Deep Exploration via Bootstrapped DQN", NeurIPS 2016, arXiv 1602.04621.
- Mechanism: K Q-heads on a shared torso, each trained on a bootstrap-masked subset of the data. Acting greedily with one randomly chosen head per episode gives temporally consistent, Thompson-sampling-like deep exploration.
- Source: [arXiv 1602.04621](https://arxiv.org/abs/1602.04621)

**Randomized Prior Functions**
- Osband, Aslanides, Cassirer, NeurIPS 2018: each ensemble member gets a fixed, untrained random "prior" network added to its output. This keeps uncertainty in regions with no data, where plain bootstrap ensembles collapse.
- Source: [arXiv 1806.03335](https://arxiv.org/abs/1806.03335)

**REDQ**
- Chen, Wang, Zhou, Ross, "Randomized Ensembled Double Q-Learning: Learning Fast Without a Model", ICLR 2021, arXiv 2101.05982.
- Mechanism: an ensemble of about 10 Q-networks; the target takes the min over a random subset of 2; update-to-data ratio about 20. This gave model-based-level sample efficiency on MuJoCo while controlling overestimation bias.
- Source: [arXiv 2101.05982](https://arxiv.org/abs/2101.05982)

**SAC-N and EDAC** [verified]
- An, Moon, Kim, Song, "Uncertainty-Based Offline RL with Diversified Q-Ensemble", NeurIPS 2021, arXiv 2110.01548.
- Finding: plain clipped Q-learning (min over N critics, called SAC-N) penalises out-of-distribution actions in proportion to the ensemble's uncertainty, which already makes a strong offline RL method. EDAC adds a gradient-diversity term that cuts the required ensemble size "down to a tenth" of the naive ensemble.
- Results: state of the art on most of D4RL.
- Sources: [arXiv 2110.01548](https://arxiv.org/abs/2110.01548), [NeurIPS 2021 paper](https://papers.nips.cc/paper_files/paper/2021/file/3d3d286a8d153a4a58156d0e02d8570c-Paper.pdf)

**Follow-up** [verified]
- Nikulin et al., "Q-Ensemble for Offline RL: Don't Scale the Ensemble, Scale the Batch Size", arXiv 2211.11092. Large batches let much smaller ensembles reach similar performance.
- Source: [arXiv 2211.11092](https://arxiv.org/pdf/2211.11092)

**SUNRISE**
- Lee, Laskin, Srinivas, Abbeel, ICML 2021: ensemble-weighted Bellman backups plus UCB exploration.
- Source: [arXiv 2007.04938](https://arxiv.org/abs/2007.04938)

**Data needs**
- REDQ and SAC-N/EDAC were benchmarked on MuJoCo and D4RL, with 10^5 to 10^6 transitions — [arXiv 2101.05982](https://arxiv.org/abs/2101.05982); [arXiv 2110.01548](https://arxiv.org/abs/2110.01548)

### Inferences
- **Tiny-data verdict: Partially.** The deep-network versions need large datasets. The principle (an ensemble of small models, with a pessimistic min or lower quantile for risky actions and randomized priors for unseen regions) works with logistic or gradient-boosted models on a few hundred pooled events.
- **Adaptation idea: "SAC-N-style pessimistic stake-2 gate".**
  1. Train N = 20-50 small outcome models, for example "probability the +3% target is hit before the stop within 10 days" and the expected P&L of adding stake 2. Each is fit on a bootstrap resample of pooled CNQ plus peer signal events. Add a random-prior term in the Osband sense so regimes far from the data stay uncertain.
  2. Take stake 2 only if the ensemble minimum (or 10th percentile) of expected stake-2 P&L is above 0.
  3. Use ensemble disagreement as a separate "unknown regime" flag that cuts size or skips the month. This is cheaper and more principled than hand-tuned belief gating.
  4. REDQ's high update-to-data ratio is irrelevant here because there is no online stream; the useful parts are the ensemble min and random subsets.
- **What it cannot do.** The dip audit says July 2021 was not separable from recoverable dips by day 2. If so, the uncertainty is aleatoric, not epistemic: an ensemble will agree on "likely recoverable" and still be wrong. The gate only helps if July-2021-like states sit in a sparse region of feature space, which is a hypothesis to test with peers. For example, check whether peer slides in 2020-2025 (2020-Q4, 2022-Q3 and 2023-Q1 oil drawdowns) fall in high-disagreement regions.
- This overlaps with the already-tried safety critic and optimistic/pessimistic bandit. The new element is the bootstrapped/random-prior ensemble as the uncertainty source, which can be checked against a held-out year.

### Gaps
- The exact SAC-N ensemble sizes per D4RL task (reportedly up to hundreds of critics for some tasks) were not re-verified in this session.
- No trading-specific evidence was found on ensemble-min gating for single-stock signal sizing.

---

## Q6. Foundation-model and generalist agents and in-context RL (Gato, Algorithm Distillation, DPT)

### Takeaway
Generalist transformers such as Gato, and in-context RL (Algorithm Distillation, DPT), learn to adapt from context instead of from gradient updates. This only works after pretraining on very many tasks, usually generated in simulation. The idea that transfers is DPT's result that supervised pretraining on simulated tasks with optimal-action labels produces approximate Bayesian posterior sampling. For this project that means meta-training a small sequence model on thousands of simulated "years" drawn from a peer-fitted prior. Its likely ceiling is a better-specified Thompson sampler, which the project already has in simpler form.

### Cited Findings
**Gato**
- Reed et al. (DeepMind), "A Generalist Agent", TMLR 2022, arXiv 2205.06175.
- Setup: a single 1.2B-parameter transformer trained by supervised learning on 604 tasks (Atari, robotics, captioning, dialogue), with all modalities tokenised. It is trained purely on expert data from specialist agents.
- Source: [arXiv 2205.06175](https://arxiv.org/abs/2205.06175)

**Algorithm Distillation (AD)**
- Laskin et al. (DeepMind), "In-context Reinforcement Learning with Algorithm Distillation", ICLR 2023, arXiv 2210.14215.
- Mechanism: a causal transformer is trained on the across-episode learning histories of a source RL algorithm over many tasks. At test time it improves its policy within its context window with no weight updates, sometimes more data-efficiently than the source algorithm.
- Requirement: many tasks, plus long multi-episode contexts.
- Source: [arXiv 2210.14215](https://arxiv.org/abs/2210.14215)

**Decision-Pretrained Transformer (DPT)** [verified]
- Lee, Xie, Pacchiano, Chandak, Finn, Nachum, Brunskill, "Supervised Pretraining Can Learn In-Context Reinforcement Learning", NeurIPS 2023, arXiv 2306.14892.
- Mechanism: the transformer predicts the optimal action for a query state given an in-context dataset of interactions, across a diverse set of tasks. This requires optimal-action labels, which are available in simulation.
- Theory: DPT can be viewed as an efficient implementation of Bayesian posterior sampling, with regret guarantees.
- Behaviour: it shows online exploration and offline conservatism without being trained explicitly for either, and generalises to new tasks. Bandits and MDPs are both studied.
- Sources: [arXiv 2306.14892](https://arxiv.org/abs/2306.14892), [NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/8644b61a9bc87bf7844750a015feb600-Abstract-Conference.html)

**Data needs**
- Gato used hundreds of tasks of expert data — [arXiv 2205.06175](https://arxiv.org/abs/2205.06175)
- AD and DPT need many pretraining tasks sampled from a task distribution, usually procedurally generated — [arXiv 2210.14215](https://arxiv.org/abs/2210.14215); [arXiv 2306.14892](https://arxiv.org/abs/2306.14892)

### Inferences
- **Tiny-data verdict.** No for real-data pretraining. Yes at test time: once pretrained in simulation, in-context learners are designed to adapt from a handful of in-context episodes, which is exactly the "tens of episodes" regime. The cost moves entirely to building a credible task prior and simulator.
- **Adaptation idea: "DPT over simulated signal-years".**
  1. Task prior: each "task" is a regime parameter vector (drift, volatility, crash-month probability, dip-recovery probability, peer correlation), fitted hierarchically across CNQ, the 5 peers and the ETFs, then widened.
  2. For each sampled task, simulate a year of monthly signals with paths from the Q2/Q4 simulator, and compute the optimal action per month. Optimal actions are known because the task parameters are known (stake-2 mode, dip level, skip).
  3. Train a small transformer or GRU: given the context of the past k months (features, actions, outcomes) and the current month's features, predict the optimal action.
  4. Deploy on CNQ with the real 2021-2023 history as context.
- **Honest assessment.** DPT's theory says it approximates posterior sampling under the pretraining prior. The project already runs Dirichlet Thompson sampling, which is exact posterior sampling under a simpler conjugate prior. So DPT only adds value if the richer simulated prior captures structure the conjugate one misses: regime persistence, cross-peer signals, the crash-month tail. It also adds a sizeable mis-specification risk if the simulator is wrong.
- Gato-style generalist models are irrelevant at this scale. Treat Q-Transformer, Multi-Game DT and Gato as evidence of what not to attempt with 34 episodes.

### Gaps
- No in-context RL application to equity trading with real data was found this session.
- A recent in-context RL survey (2025) exists but its arXiv id could not be verified, so it is not cited.

---

## Q7. Cross-family synthesis: what can work with tens of episodes, and what is the best next experiment?

### Takeaway
Every high-capacity family (sequence models, diffusion, learned world models, generalist agents, deep ensembles) was validated on 10^5 to 10^9 transitions or on simulators. None can be trained on about 34 monthly episodes. The families that transfer are the ones that put learning into a simulator and keep the deployed policy low-dimensional:
- CMA-ES/ES on a scorecard fitness;
- expectimax planning with a known (bootstrap) chance model;
- small bootstrapped/random-prior ensembles for pessimistic gating;
- ESPER-style conditioning on cluster-average outcomes to avoid rewarding luck;
- optionally DPT-style meta-training.

### Cited Findings
- Return-conditioned supervised methods fail in stochastic environments unless conditioning is on luck-independent statistics — [Paster et al. 2022](https://arxiv.org/abs/2205.15967v2); [Brandfonbrener et al. 2022](https://arxiv.org/abs/2206.01079)
- Diffusion planners degrade in highly stochastic dynamics and may overfit limited data, per their own authors — [Ajay et al. 2023](https://arxiv.org/html/2211.15657v4)
- The low-data benchmark for world-model agents is still 100k environment steps — [Ye et al. 2021](https://arxiv.org/abs/2111.00210)
- Direct black-box search optimises raw episodic returns with no value function and is robust to delayed or sparse rewards — [Salimans et al. 2017](https://arxiv.org/abs/1703.03864); simple linear policies plus random search are competitive — [Mania et al. 2018](https://arxiv.org/abs/1803.07055)
- Pessimism via the ensemble min is a strong, simple offline-RL principle — [An et al. 2021](https://arxiv.org/abs/2110.01548)
- Supervised meta-pretraining over a task distribution yields approximate posterior sampling at test time — [Lee et al. 2023](https://arxiv.org/abs/2306.14892)
- A DT trading study used simulated markets and agent-generated trajectories, and was beaten by CQL on Sharpe ratio — [Yun 2024](https://arxiv.org/html/2411.17900v1)

### Inferences
**Ranked adaptation shortlist, by expected value per effort for this project:**
1. **CMA-ES on a regime-aware rule with a scorecard-quantile fitness, evaluated on a pooled-peer block-bootstrap year simulator** (Q4). This directly optimises the non-additive yearly goals, which no per-trade bandit can, and is cheap. The main risk is simulator realism, so validate leave-one-year-out and on a 2024-2025 holdout.
2. **Bootstrapped plus random-prior small-model ensemble as a pessimistic stake-2 gate and "unknown regime" flag** (Q5). Cheap, testable on pooled peers, and complementary to the existing safety critic.
3. **Stochastic-MuZero-shaped expectimax** over (stake 2, dip level, exit) × bootstrap chance outcomes, with the Saute year-budget state (Q3). This unifies the ADP stopping and the year planner.
4. **ESPER-style RvS-lite** on pooled peer events (Q1). Mainly a sanity check that existing classifiers are not learning luck.
5. **Diffusion path generator** for stress scenarios (Q2), and **DPT meta-training** (Q6). These are research-grade, worth it only if (1)-(3) show the bootstrap simulator is the bottleneck (too few crash shapes) or that conjugate priors are too simple.

**A structural point worth surfacing.** With 12 trades a year, the scorecard ("8 of 12 months ≥ +5%", "at most two losing months") is a small-count statistic. Even a strategy with a true 75% chance of a ≥ 5% month will miss 8 of 12 in roughly 1 year in 3 or 4: Binomial(12, 0.75), P(X < 8) ≈ 0.16 (my own calculation, not from a source). Any family above should therefore be judged on simulated probability of passing the scorecard, not on pass/fail over 3 real years.

None of these families solves the "July 2021 not separable by day 2" finding. That is an information limit. The only levers are:
- new information, such as peer and ETF breadth or oil futures term structure at day 1-2;
- position sizing or skip rules that make one crash month survivable (stop ≤ 10%, stake 2 only after confirmation);
- a portfolio-level budget (Saute) that spends the "two losing months" allowance deliberately.

### Gaps
- **Verification gap.** The arXiv API was blocked. These ids are from prior knowledge and were not fetched this session: 1912.02875, 1912.02877, 1912.13465, 2106.01345, 2106.02039, 2112.10751, 2309.10150, 2202.05607, 2205.15241, 2206.01079, 2211.13030, 2205.09991, 2208.06193, 2303.04137, 2311.01223, 1911.08265, 2104.06294, 2111.00210, 2203.04955, 1703.03864, 1803.07055, 1712.06567, 1604.00772, 1711.09846, 2002.02518, 1602.04621, 1806.03335, 2101.05982, 2007.04938, 2205.06175, 2210.14215. Spot-check them before final publication.
- Verified in this session: 2205.15967, 2307.02484, Stochastic MuZero (OpenReview X6D9bAHhBQ1), 2211.15657, 2301.04104, 2310.16828, 2306.14892, 2110.01548, 2211.11092, 2411.17900.
- Some venue details are from prior knowledge rather than fetched pages: DT at NeurIPS 2021, RvS at ICLR 2022, Q-Transformer at CoRL 2023, Diffusion-QL at ICLR 2023, Gato at TMLR 2022, AD at ICLR 2023, and MuZero in Nature 2020.
- No primary-source evidence was found for any of these families succeeding on real single-stock data at roughly 30 to 100 episodes.
