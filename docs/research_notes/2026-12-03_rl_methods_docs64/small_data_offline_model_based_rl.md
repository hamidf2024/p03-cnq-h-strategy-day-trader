# Small-Data RL for a Tiny-Sample Monthly Trading Problem: Offline/Pessimistic RL, Model-Based RL, Synthetic Crash Scenarios, Bayesian and Meta-RL

Problem recap used for every "adaptation" bullet: one stock (CNQ), about 1 buy signal per month, about 34 training months (2021-2023). Each signal gets a first stake at the signal-bar close (+3% target) and an optional second stake. 5-minute bars exist for CNQ, 5 oil peers, refiners, XLE/XOP/USO and market ETFs from July 2020. The failure mode is a multi-day sector slide right after a signal (July 2021, the only case in training), which breaks the -10% monthly floor. A learner fit only on real history cannot "know" the floor before the first breach.

Source note: papers marked [fetched] had their arXiv or publisher page opened in this session to confirm authors and claims. Papers marked [id from memory] are canonical papers whose arXiv ids and venues come from prior knowledge. Their links are the standard arXiv abstract URLs, but this session did not open them. Check them before quoting exact figures.

## 1. Offline RL with pessimism (CQL, IQL, MOPO, MOReL, PEVI): what it is and how it behaves on tiny datasets

### Takeaway
Pessimism ("act as if anything poorly covered by the data is bad") is the right principle for about 34 episodes, and theory supports it: PEVI is minimax-optimal without a full-coverage assumption. Deep-network versions (CQL especially) are unreliable when there are only a handful of trajectories. For this problem, pessimism works best as a lower-confidence-bound (LCB) selection over a small, discrete set of stake rules, rather than deep Q-learning.

### Cited Findings
**Survey / framing**
- Levine, Kumar, Tucker, Fu (2020), "Offline Reinforcement Learning: Tutorial, Review, and Perspectives on Open Problems", arXiv 2005.01643. Central difficulty: distributional shift between the behaviour data and the learned policy. Value errors on out-of-distribution (OOD) actions get exploited by the policy optimizer [id from memory] — [arXiv](https://arxiv.org/abs/2005.01643)

**Theory: "Is Pessimism Provably Efficient for Offline RL?"** Jin, Yang, Wang, ICML 2021 (PMLR v139), arXiv 2012.15085 [fetched]
- PEVI (pessimistic value iteration) subtracts an uncertainty penalty from value estimates, the sign-flipped version of an online exploration bonus — [arXiv](https://arxiv.org/abs/2012.15085v1); [PMLR](https://proceedings.mlr.press/v139/jin21e.html)
- Gives a data-dependent suboptimality bound for general MDPs without assuming the data covers the state-action space well. Minimax optimal for linear MDPs up to dimension and horizon factors. The learned policy is "best effort" given the data — [arXiv](https://arxiv.org/abs/2012.15085v1)
- Mechanism: pessimism removes spurious correlations that come from weakly covered, uninformative trajectories. This is exactly the risk with 34 episodes — [arXiv](https://arxiv.org/abs/2012.15085v1)

**CQL: Conservative Q-Learning.** Kumar, Zhou, Tucker, Levine, NeurIPS 2020, arXiv 2006.04779 [id from memory]
- Core idea: add a regularizer that pushes Q down on actions sampled from the current policy and up on dataset actions, giving a lower bound on the policy value — [arXiv](https://arxiv.org/abs/2006.04779)
- Small-data behaviour: in robotic offline RL with 1-10 demonstrations, "CQL ... often struggles to learn an effective policy from small offline datasets". Example: Block-in-Bowl with 5 optimal demos gives non-equivariant CQL a score of 0.0 ± 0.0. Adding an invariant critic (a symmetry prior) raises it to 0.78 — [Tangri et al., Equivariant Offline RL, arXiv 2406.13961](https://arxiv.org/pdf/2406.13961) [fetched]

**IQL: Implicit Q-Learning.** Kostrikov, Nair, Levine, ICLR 2022, arXiv 2110.06169 [id from memory]
- Core idea: never evaluate OOD actions. Fit V by expectile regression on in-dataset Q-values, then extract the policy by advantage-weighted regression — [arXiv](https://arxiv.org/abs/2110.06169)
- Small-data behaviour: in the same equivariance study, IQL "performs reasonably well on small datasets". Example: Drawer-Opening with 5 demos gives non-equivariant IQL 0.70 versus CQL 0.41. IQL is the more forgiving deep method for tiny data — [arXiv 2406.13961](https://arxiv.org/pdf/2406.13961) [fetched]

**MOPO: Model-based Offline Policy Optimization.** Yu, Thomas, Yu, Ermon, Zou, Levine, Finn, Ma, NeurIPS 2020, arXiv 2005.13239 [id from memory]
- Core idea: learn an ensemble dynamics model. Roll out short synthetic trajectories with reward r(s,a) − λ·u(s,a), where u is ensemble disagreement, so the policy is penalized for going where the model is uncertain — [arXiv](https://arxiv.org/abs/2005.13239)

**MOReL: Model-Based Offline RL.** Kidambi, Rajeswaran, Netrapalli, Joachims, NeurIPS 2020, arXiv 2005.05951 [id from memory]
- Core idea: build a "pessimistic MDP". Wherever the ensemble disagrees beyond a threshold (an unknown state-action pair), send the agent to an absorbing HALT state with a large negative reward — [arXiv](https://arxiv.org/abs/2005.05951)

**RAMBO-RL.** Rigter, Lacerda, Hawes, NeurIPS 2022, arXiv 2204.12581 [fetched]
- Treats offline RL as a two-player zero-sum game against an adversarial world model. The model is trained to lower the policy's value while still fitting the dataset transitions, "forcing the policy to act conservatively in areas not covered by the dataset". Comes with a PAC guarantee and a pessimistic value that lower-bounds the true value — [arXiv](https://arxiv.org/abs/2204.12581v3); [NeurIPS](https://proceedings.neurips.cc/paper_files/paper/2022/hash/6691c5e4a199b72dffd9c90acb63bcd6-Abstract.html)

**Risk-averse offline RL (relevant to the -10% floor)**
- O-RAAC (Urpí, Curi, Krause, ICLR 2021, arXiv 2102.05371) optimizes CVaR of the return distribution in the offline setting [id from memory] — [arXiv](https://arxiv.org/abs/2102.05371)
- CODAC (Ma et al., NeurIPS 2021, arXiv 2107.06106) is conservative distributional offline RL that can optimize risk measures [id from memory] — [arXiv](https://arxiv.org/abs/2107.06106)
- CVaR optimization for MDPs: Chow, Tamar, Mannor, Pavone, NeurIPS 2015, arXiv 1506.02188 [id from memory] — [arXiv](https://arxiv.org/abs/1506.02188)

**Model and hyperparameter selection with limited data.** Nie, Flet-Berliac, Jordan, Steenbergen, Brunskill, NeurIPS 2022, arXiv 2210.08642 [fetched]
- With a small dataset, choosing among offline RL algorithms and hyperparameters is itself the main failure point. The authors propose a train/compare/select/deploy pipeline with multiple data splits (as in supervised model selection). It "substantially" improves the deployed policy on small datasets in healthcare, education and robotics simulations — [arXiv](https://arxiv.org/abs/2210.08642v2); [NeurIPS poster](https://neurips.cc/virtual/2022/poster/53224)

**Offline RL in finance overfits**
- Yuan, Pan, Wang, Gao, Yu, Yang, "Your Offline Policy is Not Trustworthy: Bilevel RL for Sequential Portfolio Optimization" (MetaTrader, arXiv 2505.12759, around 2025) [fetched]
  - RL trading policies tend to "memorize" optimal but impractical buy/sell behaviour in a fixed dataset.
  - Their fix trains on the original data plus transformed (OOD-simulating) versions of it: short-term noise, long-term trend changes and multi-scale changes.
  - It uses a worst-case TD target over the batch of transformed targets to curb overestimation when offline data is limited.
  - Data was about 86-88 stocks over 2011-2022, roughly 2,000 training days, about 1,000 times more data points than this problem — [arXiv](https://arxiv.org/html/2505.12759v1)

### Inferences
- With about 34 real episodes and one bad tail event, a deep CQL/IQL actor-critic over 5-minute states would mostly memorize, which is the MetaTrader warning. A defensible use of pessimism here is:
  - define K candidate stake rules: first stake size; second stake yes/no; second-stake trigger, such as a further −x% or a time delay; and a stop or exit rule.
  - score each rule by an LCB across episodes: mean P&L − κ·(bootstrap standard error), plus a CVaR penalty on the monthly P&L distribution.
  - deploy the arg-max of the LCB.
  - This is the PEVI principle in a tabular/bandit setting, where its guarantees are most meaningful.
- "Behaviour coverage" matters. Every candidate rule can be replayed counterfactually on every historical signal using 5-minute bars, because the actions (stake sizes and timing) barely move the CNQ price. Replay therefore gives full action coverage, so offline evaluation of each rule is nearly unbiased. That removes the main OOD-action problem CQL/IQL were designed for. What remains is state coverage: only one sector-slide month.
- RAMBO's adversarial-model idea maps naturally onto "after a signal, an adversary chooses the worst plausible sector path consistent with the data".
- Use a Nie-style repeated split for selection, for example many leave-k-months-out or blocked walk-forward splits. Never select on a single split of 34 months.

### Gaps
- No paper was found that benchmarks CQL/IQL/MOPO on fewer than about 50 financial episodes. Small-data evidence comes from robotics (1-10 demos) and is only indirectly transferable.
- Exact D4RL numbers for MOPO/MOReL on small subsets were not verified in this session.

## 2. Model-based RL and world models (PETS, MBPO, Dreamer) when data is tiny; "learn in simulation, test in reality"

### Takeaway
Model-based methods are the most data-efficient RL family. Their benefit depends on the learned model being right where the policy goes, and with tiny data the model is wrong precisely in the tails. For this problem, the "world model" should be a simple, interpretable market simulator (a factor or regime model of CNQ vs sector), not a neural world model. Pessimism (MOPO/MOReL/RAMBO) or stress injection should then be layered on top.

### Cited Findings
- **World Models.** Ha and Schmidhuber 2018, arXiv 1803.10122. A VAE plus RNN world model; the controller is trained "inside the dream" and transferred to the real environment [id from memory] — [arXiv](https://arxiv.org/abs/1803.10122)
- **PETS.** Chua, Calandra, McAllister, Levine, NeurIPS 2018, arXiv 1805.12114. Ensembles of probabilistic neural dynamics models plus trajectory-sampling MPC. Reached model-free asymptotic performance with far fewer samples on MuJoCo; handles both aleatoric (probabilistic outputs) and epistemic (ensemble) uncertainty [id from memory] — [arXiv](https://arxiv.org/abs/1805.12114)
- **MBPO.** Janner, Fu, Zhang, Levine, NeurIPS 2019, arXiv 1906.08253. Uses short model rollouts branched from real states, because model error compounds with rollout length; gives a monotonic-improvement analysis that trades rollout length against model error [id from memory] — [arXiv](https://arxiv.org/abs/1906.08253)
- **Dreamer.** Hafner, Lillicrap, Ba, Norouzi, ICLR 2020, arXiv 1912.01603: learns behaviours by backpropagating through imagined latent trajectories. DreamerV3 (Hafner et al., arXiv 2301.04104) is a fixed-hyperparameter world-model agent across many domains [id from memory] — [arXiv Dreamer](https://arxiv.org/abs/1912.01603); [arXiv DreamerV3](https://arxiv.org/abs/2301.04104)
- **Offline model-based RL** (MOPO, MOReL, COMBO arXiv 2102.08363, RAMBO) is surveyed in "A Survey on Offline Model-Based RL" (arXiv 2305.03360) — [arXiv](https://arxiv.org/pdf/2305.03360)
- **Finance, small data.** Bühler, Horvath, Lyons, Perez Arribas, Wood (2020), "A Data-driven Market Simulator for Small Data Environments", arXiv 2006.14498 [fetched]
  - Built explicitly for settings where generative models usually fail for lack of data.
  - Uses a "parsimonious Variational Autoencoder" with a rough-path (signature) perspective to encode and evaluate financial paths.
  - Proposes a performance metric for generated financial series and links the simulator to deep hedging (training a policy entirely in simulation) — [arXiv](https://arxiv.org/abs/2006.14498v1)
- **Learn in simulation, test in reality.** Deep Hedging (Bühler, Gonon, Teichmann, Wood, Quantitative Finance 2019, arXiv 1802.03042) trains hedging policies entirely on simulated paths and evaluates them on real or held-out paths. It is the canonical finance template for sim-trained policies [id from memory] — [arXiv](https://arxiv.org/abs/1802.03042)

### Inferences
- The decision has a short horizon (one month, a few actions: second stake yes/no and when, exit), and the price process barely depends on the agent's actions, since CNQ is liquid. So the "world model" is essentially a generator of joint CNQ/peer/sector paths conditional on a signal. A model-free policy or a simple rule search can then be optimized against it. This is the deep-hedging pattern, not Dreamer.
- Neural world models (Dreamer/PETS) fit on 34 months × about 78 5-minute bars a day would capture intraday texture but cannot invent a multi-day sector slide they never saw. Such a slide appears once in training, as a 1-in-34 event. MBPO's lesson, that short rollouts reduce compounding error, applies: generate within-month paths by bootstrapping real daily blocks, rather than rolling a neural model forward 20 days.
- A sensible structure for the simulator:
  - daily layer: a sector factor (XLE/XOP) with a regime switch between normal, trend-down slide and spike.
  - stock layer: CNQ = β·sector + idiosyncratic, with peers providing the cross-section.
  - intraday layer: resample real 5-minute days, scaled to the simulated daily move.
  - The parameters are few, so 34 months (plus peers and pre-2021 daily data if available) can pin them down.

### Gaps
- No published study was found that trains a trading policy in a learned world model from fewer than 50 episodes and reports sim-to-real performance.
- Exact sample-efficiency figures for PETS/MBPO were not re-verified here.

## 3. Synthetic market generators and stress or adversarial scenario generation for rare crashes

### Takeaway
Generators range from model-free resampling (block bootstrap), through parametric regime-switching, to deep generators (QuantGAN, TimeGAN, signature-VAE, diffusion, Tail-GAN). Deep generators need years of data and still reproduce only the stylized facts they were trained on. They cannot create a crash type absent from training unless it is conditioned or injected. Tail risk is the target only in Tail-GAN and the adversarial/robust-RL line (RARL, domain randomization, Bayesian adversarial market data, 2026). For about 34 months, the practical recipe is to bootstrap normal behaviour and explicitly inject parameterized multi-day sector slides, with frequency and severity calibrated by extreme-value methods on longer daily history and peer/ETF cross-sections.

### Cited Findings
**Deep generators**
- **QuantGAN.** Wiese, Knobloch, Korn, Kretschmer, Quantitative Finance 2020, arXiv 1907.06673. Temporal convolutional network GAN for S&P 500 log-returns that reproduces fat tails and volatility clustering [id from memory] — [arXiv](https://arxiv.org/abs/1907.06673)
- **TimeGAN.** Yoon, Jarrett, van der Schaar, NeurIPS 2019 (proceedings paper, no arXiv). Combines a supervised step-ahead loss with adversarial training in a learned embedding space [id from memory]. In the Takahashi and Mizuno diffusion comparison, TimeGAN was dropped after failing the basic "shape of time series" check on minute data — [arXiv 2410.18897](https://arxiv.org/html/2410.18897v1) [fetched]
- **Diffusion for financial series.** Takahashi and Mizuno (2024), arXiv 2410.18897 [fetched]
  - Method: wavelet-transform log returns, spreads and volumes into image channels, then train a DDPM.
  - Data: AAPL minute data 2005-2014 (2,481 days × 390 minutes).
  - Reproduces fat tails (to about 10σ), slow autocorrelation decay and volatility clustering, the intraday U-shape (which non-wavelet DDPM and QuantGAN missed) and cross-correlations.
  - Limits: one stock, mostly visual evaluation, and the authors say "no model has successfully reproduced every stylized fact" — [arXiv](https://arxiv.org/html/2410.18897v1)
- **CoFinDiff** (arXiv 2503.04164, 2025): a controllable financial diffusion model whose generation can be conditioned on specified market conditions, such as trend and volatility [title from search result; details not fetched] — [arXiv](https://arxiv.org/html/2503.04164v1)
- **Diffusion-TS** (Yuan and Qiao, ICLR 2024, arXiv 2403.01742): an interpretable diffusion model for general time series [id from memory] — [arXiv](https://arxiv.org/abs/2403.01742)
- **Signature-based small-data generator** (Bühler et al. 2020, arXiv 2006.14498): see Section 2. It is the main deep generator explicitly designed for small data — [arXiv](https://arxiv.org/abs/2006.14498v1) [fetched]

**Tail-focused generator.** Tail-GAN, Cont, Cucuringu, Xu, Zhang, arXiv 2203.01664, revised for Management Science (2025) [fetched]
- Uses the joint elicitability of VaR and Expected Shortfall to build a GAN loss that preserves the tail risk of the P&L of a given class of static and dynamic trading strategies.
- The authors say earlier data-driven generators get this wrong. It scales to multi-asset settings via PCA — [arXiv](https://arxiv.org/abs/2203.01664); [Management Science](https://pubsonline.informs.org/doi/epdf/10.1287/mnsc.2023.00936)

**Using synthetic data to tune trading strategies.** Koshiyama, Firoozye, Treleaven, arXiv 1901.01751, Quantitative Finance 21(5):797-813, 2021 [fetched]
- Conditional GAN samples are used to calibrate (fine-tune) trading strategies and to build ensembles, evaluated on 579 assets.
- Reported to beat time-series cross-validation and ensemble baselines in cases where traditional methods "fail to generate any alpha" — [arXiv](https://arxiv.org/abs/1901.01751v3); [RePEc](https://econpapers.repec.org/RePEc:taf:quantf:v:21:y:2021:i:5:p:797-813)

**Market simulators for RL**
- ABIDES (Byrd, Hybinette, Balch, arXiv 1904.12066) and ABIDES-Gym (Amrouni et al., arXiv 2110.14771) are agent-based limit-order-book simulators with gym interfaces [id from memory] — [arXiv ABIDES](https://arxiv.org/abs/1904.12066); [arXiv ABIDES-Gym](https://arxiv.org/abs/2110.14771)
- Coletta et al. (arXiv 2110.13287) use a conditional GAN for realistic, responsive market simulation [id from memory] — [arXiv](https://arxiv.org/abs/2110.13287)
- An RL agent-based market simulation that reproduces stylized facts: arXiv 2403.19781 — [arXiv](https://arxiv.org/html/2403.19781v1)

**Adversarial and robust training**
- **RARL.** Pinto, Davidson, Sukthankar, Gupta, ICML 2017, arXiv 1703.02702. Trains a protagonist against an adversary that applies destabilizing forces, giving robustness to model mismatch between training and test [id from memory] — [arXiv](https://arxiv.org/abs/1703.02702)
- **EPOpt.** Rajeswaran et al., ICLR 2017, arXiv 1610.01283. Trains on an ensemble of simulated models and optimizes the CVaR (worst ε fraction) of returns across sampled models, with Bayesian adaptation of the model distribution from real data [id from memory] — [arXiv](https://arxiv.org/abs/1610.01283)
- **Domain randomization.** Tobin et al., IROS 2017, arXiv 1703.06907. Randomize simulator parameters widely enough that reality looks like just another sample. Dynamics randomization: Peng et al., arXiv 1710.06537 [id from memory] — [arXiv](https://arxiv.org/abs/1703.06907); [arXiv](https://arxiv.org/abs/1710.06537)
- **Finance, adversarial RL for market making.** Spooner and Savani, IJCAI 2020, arXiv 2003.01820, "Robust Market Making via Adversarial RL" [id from memory] — [arXiv](https://arxiv.org/abs/2003.01820). Also a TU Delft thesis combining self-play with domain randomization for robust market making — [TU Delft](https://repository.tudelft.nl/record/uuid:5252d039-7ec8-4fba-b729-281364f37279)
- **Finance, Bayesian adversarial synthetic data (2026).** Xia, Li, Xu, ... Bo An, "Bayesian Robust Financial Trading with Adversarial Synthetic Market Data", arXiv 2601.17008 (January 2026) [fetched]
  - Generator: a macro-conditioned TimeGAN-style GAN.
  - Adversary: perturbs the macro indicators to simulate regime shifts, in a two-player zero-sum Bayesian Markov game.
  - The agent keeps a quantile belief network over hidden market states and is trained by Bayesian neural fictitious self-play.
  - Evaluated on 9 ETFs (commodities, FX, indices, including UNG and QQQ). The authors claim it beats 9 baselines and handles extreme events (COVID) better. Quantitative tables were not inspected — [arXiv](https://arxiv.org/html/2601.17008v1)

**Classical tools**
- Stationary block bootstrap: Politis and Romano, JASA 1994 [from memory; no URL verified]
- Markov regime switching: Hamilton, Econometrica 1989 [from memory; no URL verified]
- Extreme value theory (peaks-over-threshold / GPD) for multi-day sector returns: standard [no specific paper fetched]
- These are recorded in Gaps rather than cited.

### Inferences
- **Why deep generators alone cannot fix the July 2021 problem.** A GAN or diffusion model trained on 2021-2023 5-minute data has seen one sector slide. It will either memorize it (generating near-copies, which overfits the policy to that exact shape) or treat it as noise. The diffusion paper used 10 years of minute data for a single stock. Even the small-data signature-VAE targets path statistics, not rare-event frequency.
- **Recommended hierarchy for this problem**
  1. **Normal months:** stationary block bootstrap of real post-signal trajectories. Resample days or 2-5 day blocks jointly across CNQ, peers, XLE/XOP/USO and SPY to keep cross-correlation. Peers multiply effective sample size: apply the same signal definition to 5 peers to get roughly 6× more signal-months, an approximate exchangeability assumption.
  2. **Regime layer:** a 2-3 state regime-switching model on the daily sector factor (normal / slide / rebound), fit on XLE/XOP daily data. The slide state has negative drift and higher vol, persists for 3-8 days, and is triggered with probability p per month.
  3. **Crash injection (EVT):** fit a GPD to multi-day (3-5 day) XLE/XOP drawdowns using all available daily history. Sample slide depth from the tail and splice it into synthetic months starting 0-3 days after the signal, with CNQ's response = β_CNQ,sector × slide + idiosyncratic. Randomize β, slide duration and depth, and whether peers lead.
  4. **Adversarial layer (RAMBO/RARL/EPOpt):** let an adversary choose the slide timing and depth within an "ambiguity set" bounded by the EVT quantiles, to minimize the policy's monthly P&L. Optimize the policy for CVaR over these months (the EPOpt worst-ε idea).
  5. **Tail-GAN-style check:** verify that synthetic months reproduce the historical VaR/ES of the specific stake rules being compared. That is the Tail-GAN loss principle, usable as an acceptance test even without training a GAN.
- **Sim-to-real risks**
  - Simulator bias: the injected slide shape is the designer's assumption.
  - Over-conservatism: a policy that never takes the second stake avoids the floor but gives up return.
  - Leakage: never fit generator parameters on test months.
  - Template overfitting: if every injected crash looks like July 2021, the policy learns a July-2021 detector rather than a general slide defence. Randomize shapes widely.

### Gaps
- No verified source was found for the CoFinDiff method details or for FTS-Diffusion (ICLR 2024).
- No paper was found that injects EVT-calibrated sector crashes into an RL training set for single-stock trading. The recipe above is a synthesis, not a published method.
- Whether pre-July-2020 daily data for CNQ, peers and ETFs is available is not stated in the brief. It is needed to calibrate slide frequency independently of the training window.

## 4. Bayesian RL / posterior sampling and meta-RL / transfer across stocks or synthetic markets

### Takeaway
Bayesian methods suit tiny data because they make prior knowledge explicit: from peers, from longer daily history, and from synthetic markets. Posterior sampling (PSRL/Thompson) gives principled exploration and uncertainty, and hierarchical priors across 6 oil stocks provide pooled transfer. Meta-RL (MAML, RL², PEARL, VariBAD) formalizes "train on many related tasks, adapt fast on a new one". The many tasks would have to come from peers × years or from synthetic markets, with the risk that the task distribution misses the real test regime.

### Cited Findings
- **PSRL.** Osband, Russo, Van Roy, "(More) Efficient RL via Posterior Sampling", NeurIPS 2013, arXiv 1306.0940. Sample an MDP from the posterior each episode and act optimally for it, with Õ(τS√(AT)) Bayesian regret [id from memory] — [arXiv](https://arxiv.org/abs/1306.0940)
- **Bootstrapped DQN** (Osband et al., NeurIPS 2016, arXiv 1602.04621) approximates posterior sampling with a bootstrap ensemble of Q-heads [id from memory] — [arXiv](https://arxiv.org/abs/1602.04621)
- **MAML.** Finn, Abbeel, Levine, ICML 2017, arXiv 1703.03400. Learns an initialization that adapts to a new task in a few gradient steps [id from memory] — [arXiv](https://arxiv.org/abs/1703.03400)
- **RL².** Duan et al., arXiv 1611.02779. A recurrent policy whose hidden state "learns to learn" across episodes of a task [id from memory] — [arXiv](https://arxiv.org/abs/1611.02779)
- **PEARL.** Rakelly, Zhou, Quillen, Finn, Levine, ICML 2019, arXiv 1903.08254. Off-policy meta-RL that infers a probabilistic latent task variable z from context transitions, then acts by posterior sampling over z. Reported as 20-100× more meta-training sample-efficient than prior meta-RL [id from memory] — [arXiv](https://arxiv.org/abs/1903.08254)
- **VariBAD.** Zintgraf et al., ICLR 2020, arXiv 1910.08348. Approximately Bayes-optimal behaviour by variational inference of a task belief [id from memory] — [arXiv](https://arxiv.org/abs/1910.08348)
- **Meta-RL survey:** Beck et al. 2023, arXiv 2301.08028 [id from memory] — [arXiv](https://arxiv.org/abs/2301.08028)
- **Finance, belief over hidden market states.** The 2026 Bayesian robust trading paper keeps a quantile belief network over hidden regimes and trains against adversarial regime shifts. This is a Bayesian-RL plus robust-RL hybrid in trading — [arXiv 2601.17008](https://arxiv.org/html/2601.17008v1) [fetched]
- **Finance, training on transformed data as meta-tasks.** MetaTrader's bilevel training over original and transformed market data acts like meta-training over a family of synthetic task variants, with a worst-case TD target — [arXiv 2505.12759](https://arxiv.org/html/2505.12759v1) [fetched]
- **Finance, meta-learning across stocks:** used for sub-new stock prediction with few samples (Meta-Stock, arXiv 2308.11117) and for online portfolio strategy mixtures (arXiv 2505.03659). These are prediction or portfolio settings, not single-stock RL — [arXiv 2308.11117](https://arxiv.org/pdf/2308.11117); [arXiv 2505.03659](https://arxiv.org/html/2505.03659v2)

### Inferences
- **Hierarchical Bayes over peers (the most useful idea for 34 months)**
  - Model the post-signal outcome per stake rule, for example P(hit +3% before slide) and the P&L distribution, with stock-level parameters drawn from an oil-sector hyper-prior: θ_CNQ ~ N(θ_oil, τ²).
  - Fit it on 6 stocks × about 34 months, which is roughly 200 signal-episodes if the signal generalizes to peers.
  - CNQ's posterior shrinks toward the sector mean. A July-2021-type slide seen in any peer, in any year, then informs CNQ's tail.
- **PSRL / Thompson sampling across stake rules for live deployment:** each month, sample outcome parameters from the posterior and pick the best rule under that sample, constrained by a CVaR(5%) ≥ −10% check under the same sample. With only about 12 decisions a year, exploration should be mostly turned off: use the posterior LCB rather than pure Thompson sampling. In practice the posterior is used for pessimism, not exploration.
- **PEARL / VariBAD-style latent regime inference:** use the first N 5-minute bars or days after a signal (sector ETF slope, peer breadth, USO move, refiner divergence) as "context" to infer a latent regime z ∈ {normal, slide-onset}. The second stake is then gated on the posterior P(slide | context). Meta-train the inference network on thousands of synthetic months (Section 3), where the ground-truth regime is known, then validate on real months.
- **Meta-learning risk:** the meta-test task (real 2024+ months) must lie inside the meta-training distribution. Synthetic task families must be wider than history (domain randomization) to avoid an overconfident posterior.

### Gaps
- No paper was found that applies PEARL, VariBAD or MAML to single-stock monthly signal trading. All finance meta-learning found was prediction- or portfolio-level.
- PEARL's exact sample-efficiency claim was taken from memory, not re-verified.

## 5. Concrete adaptations for the CNQ monthly-signal problem (synthesis, with risks)

### Takeaway
With tens of real episodes, the defensible pipeline is: (a) a small discrete action set of stake rules, (b) a simple factor/regime simulator built from bootstrapped real days plus EVT-calibrated injected sector slides, (c) pessimistic (LCB/CVaR) or adversarial (RAMBO/EPOpt) optimization over that simulator and over peer-pooled real data, and (d) Nie-style repeated-split selection, with July 2021 kept as a "never trained on" stress test. Deep offline RL on raw 5-minute states is not recommended at this sample size.

### Cited Findings
These ideas build on the findings above; each anchor is cited:
- Pessimism as an LCB penalty is minimax-efficient without full coverage — [Jin et al. 2021](https://arxiv.org/abs/2012.15085v1)
- An adversarial world model consistent with the data gives conservative policies — [RAMBO-RL](https://arxiv.org/abs/2204.12581v3)
- CVaR over an ensemble of simulators gives robustness to model mismatch — [EPOpt](https://arxiv.org/abs/1610.01283)
- Generator losses that target VaR/ES of strategy P&L — [Tail-GAN](https://arxiv.org/abs/2203.01664)
- Synthetic samples can calibrate trading strategies better than plain time-series cross-validation — [Koshiyama et al.](https://arxiv.org/abs/1901.01751v3)
- Repeated data splits for small-data offline RL selection — [Nie et al. 2022](https://arxiv.org/abs/2210.08642v2)
- Worst-case value over transformed market data curbs overfitting with limited data — [MetaTrader](https://arxiv.org/html/2505.12759v1)
- The HALT/absorbing penalty for unknown states — [MOReL](https://arxiv.org/abs/2005.05951)
- Symmetry and invariance priors rescue CQL on tiny datasets — [Equivariant offline RL](https://arxiv.org/pdf/2406.13961)

### Inferences
**A. Domain-randomized synthetic months so the policy has "seen" crashes before July 2021**
- Generate 10,000-100,000 synthetic signal-months. Each month bootstraps a real post-signal 5-minute trajectory (from CNQ or a peer, rescaled by β). With probability p ~ U(2%, 15%), it also overlays a sector slide:
  - start 0-3 days after the signal, last 2-8 days, total XLE/XOP move drawn from an EVT tail (for example −6% to −20%);
  - CNQ beta to the slide ~ U(0.8, 1.5).
- Optimize the stake rule (or a small policy: second-stake gate on sector and peer features) to maximize mean P&L subject to P(monthly P&L < −10%) ≤ α, or CVaR_5% ≥ −10%.
- The −10% floor is a known constraint, so encode it directly in the objective (a CMDP, e.g., CPO, arXiv 1705.10528 [id from memory]) rather than hoping it is learned from a breach.
- Walk-forward test: freeze p and the slide distribution from information available before July 2021, then check whether the July 2021 real month stays above −10%.

**B. Pessimistic offline selection over stake sets**
- Enumerate K ≈ 10-40 rules: first stake size; second stake none, at −x%, at day d, or only if XLE has not made a k-day low; and exit at +3%, a time stop or a hard stop.
- Replay every rule on every real signal: CNQ plus peers, about 200 episodes.
- Score = mean − κ·SE(block bootstrap by month) − λ·max(0, −10% − CVaR_5%).
- Pick the arg-max, with κ chosen by repeated splits. Report the full LCB table so the conservatism is visible.

**C. MOReL/RAMBO-style "unknown state = halt"**
- In the simulator, if the sector drawdown since the signal exceeds the deepest level seen in real data, or the ensemble of simulators disagrees, force liquidation with a penalty.
- The learned behaviour then becomes "cut and do not add the second stake when the sector moves into unseen territory", which is exactly the July 2021 defence.

**D. Adversarial stress training (RARL/EPOpt)**
- An adversary chooses the slide's onset, depth and duration within EVT-bounded limits to minimize the policy's monthly P&L.
- Train the protagonist on a mix of, for example, 80% normal bootstrap months and 20% adversarial months. Measure the cost of robustness as the drop in mean P&L on real non-slide months.

**E. Hierarchical Bayesian / meta prior from peers**
- Pool all 6 oil stocks, 2020-07 onward, into a hierarchical model of rule outcomes.
- Train a PEARL-like regime-inference gate on synthetic months, using early-month sector, peer and USO features. Use the posterior LCB for deployment decisions.

**Validation protocol**
- Hold out the July 2021 month, or all slide-like months, from generator fitting.
- Use blocked or purged repeated splits.
- Compare synthetic and real distributions of: post-signal max adverse excursion, time-to-+3%, and the VaR/ES of each rule's P&L (a Tail-GAN-style acceptance test).
- Report the sim-to-real gap: rule ranking in simulation vs ranking on real held-out months (rank correlation).

**Key risks**
- Simulator bias, since the designer chooses the crash family.
- Template overfitting to July 2021.
- Excess conservatism that kills the second stake and lowers returns.
- Peer exchangeability may fail: CNQ is a Canadian oil-sands producer with different beta and FX exposure.
- Non-stationarity (2024+ regimes).
- Multiple-testing over K rules: deflate, or use the LCB.

### Gaps
- None of the combined pipelines above (A-E) has been validated in the literature for single-stock monthly signals. They are adaptations, so effect sizes are unknown until backtested.
- The brief does not say whether the signal definition transfers to peers. If it does not, peer pooling only informs the sector-slide model, not rule outcomes.
- Arxiv ids marked [id from memory] should be spot-checked before final citation.
