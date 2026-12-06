# Deep learning for trading decisions and risk control, not just forecasting (2016-2026)

Scope note: these notes cover deep learning used to make trading decisions or control risk directly, not only to forecast. Each approach is read against the CNQ project: one stock, about 34 monthly buy events in training (2020-2023), a +3% target or stop exit, non-differentiable yearly path scores, a known failure mode (a sector slide over 2-6 days after the buy), and only 2 CPU cores with no GPU.

Sourcing: claims tagged "(abstract)" or "(paper)" were checked this session through search results or page fetches. Claims about well-known papers that I could not fetch are cited to the canonical arXiv page and kept qualitative, with no numbers I could not verify.

---

## 1. Decision-focused / end-to-end learning, and surrogate losses for non-differentiable goals

### Takeaway
Training a network directly on a trading objective has the strongest out-of-sample record of anything in this survey. The record comes from the Oxford-Man line of work: Deep Momentum Networks (DMN), the Momentum Transformer, changepoint-augmented DMN and X-Trend. All of it is on diversified futures or ETF universes with thousands of training days, not on about 34 events in one stock. Differentiable optimisation layers and the general decision-focused learning (DFL) literature supply the machinery: cvxpylayers/OptNet, SPO+, and soft sorting, ranking and quantiles. The open gaps are DFL for non-linear, risk-sensitive, multistage objectives and DFL from very few samples, and the DFL survey itself lists those as gaps. That is where a CNQ design could contribute something new.

### Cited Findings
**Sharpe-loss / end-to-end trading networks (Oxford-Man line)**
- Deep Momentum Networks (Lim, Zohren & Roberts, 2019). An LSTM outputs a position in [-1, 1] directly and is trained by minimising the negative Sharpe ratio of the volatility-scaled strategy return. Trend estimation and position sizing are learned jointly, in place of hand-made momentum rules. The abstract reports that the Sharpe-optimised LSTM improved on traditional time-series momentum (TSMOM) by more than two times before transaction costs, on a diversified futures universe — [arXiv 1904.04912](https://arxiv.org/abs/1904.04912)
- Deep Learning for Portfolio Optimization (Zhang, Zohren & Roberts, 2020; Journal of Financial Data Science). Networks "directly optimise the portfolio Sharpe ratio" and output weights, with no return-forecasting step. The assets are ETFs across asset classes. The test period runs 2011 to April 2020 and includes the COVID crash. The paper reports the best performance among "a wide range of algorithms" and analyses transaction-cost and volatility-scaling sensitivity (abstract) — [arXiv 2005.13665](https://arxiv.org/abs/2005.13665)
- Momentum Transformer (Wood, Giegerich, Roberts & Zohren, 2021, revised 2022). An attention-LSTM hybrid whose multiple attention heads capture regimes at different timescales. The abstract claims it beats TSMOM and mean-reversion benchmarks net of costs, adapts to new regimes such as COVID, and is interpretable through attention weights (abstract) — [arXiv 2112.08534](https://arxiv.org/abs/2112.08534)
- Slow Momentum with Fast Reversion (Wood, Roberts & Zohren, 2021, Journal of Financial Data Science). An online Gaussian-process changepoint detection (CPD) module outputs a changepoint severity ν and location γ, each normalised to (0, 1). These feed the Sharpe-trained LSTM DMN as extra inputs. The paper reports about one-third higher Sharpe over 1995-2020 and about two-thirds higher over 2015-2020, a period when plain momentum underperformed. The CPD lookback window was the most sensitive hyperparameter. The model assumes at most one changepoint per window (paper) — [arXiv 2105.13727](https://arxiv.org/abs/2105.13727)
- X-Trend (Wood, Kessler, Roberts & Zohren, 2023/2024). A few-shot, episodically trained model. Asset histories are split into regimes by CPD. A context set of past regimes from other assets, all strictly earlier in time, is attended to by the target sequence through cross-attention. The loss is a joint Sharpe loss plus Gaussian negative log-likelihood. Reported results for 2018-2023: Sharpe about 18.9% higher than a neural forecaster baseline, about 10x TSMOM, recovery from the COVID drawdown about twice as fast, and a zero-shot Sharpe of about 0.47 on unseen assets. Transaction costs were set to zero in the main results (paper) — [arXiv 2310.10500](https://arxiv.org/abs/2310.10500); code at [github.com/kieranjwood/x-trend](https://www.github.com/kieranjwood/x-trend)

**Differentiable optimisation layers and predict-then-optimise**
- OptNet (Amos & Kolter, ICML 2017) embeds a quadratic program as a network layer and backpropagates through its KKT conditions — [arXiv 1703.00443](https://arxiv.org/abs/1703.00443)
- cvxpylayers (Agrawal et al., NeurIPS 2019) makes any disciplined convex program differentiable, for example a mean-CVaR allocation layer — [arXiv 1910.12430](https://arxiv.org/abs/1910.12430)
- Smart Predict-then-Optimize, SPO/SPO+ (Elmachtoub & Grigas, 2017; Management Science 2022). A convex surrogate of decision regret for linear objectives — [arXiv 1710.08005](https://arxiv.org/abs/1710.08005)
- Finance applications of end-to-end layers: Butler & Kwon, "Integrating prediction in mean-variance portfolio optimization" — [arXiv 2102.09287](https://arxiv.org/abs/2102.09287); Uysal, Li & Mulvey, "End-to-end risk budgeting portfolio optimization with neural networks" — [arXiv 2107.04636](https://arxiv.org/abs/2107.04636)
- DFL survey and benchmark (Mandi et al., 2023, JAIR 2024):
  - Taxonomy: (i) analytical differentiation of optimisation mappings (KKT, OptNet, conic programs); (ii) analytical smoothing of LPs and ILPs; (iii) smoothing by random perturbation (DBB, Perturb-and-MAP, differentiable perturbed optimisers, I-MLE); (iv) surrogate losses (SPO+, noise-contrastive estimation, solution caches, learning-to-rank).
  - Prediction error and decision regret do not move together: two predictions with identical squared error can give different regret.
  - Computational cost is a major obstacle, because every sample in every epoch needs a solve plus a differentiation.
  - Listed open directions include non-linear objectives, robust/risk-sensitive DFL, zeroth-order gradients, multistage settings and generalisation across related tasks (paper) — [arXiv 2307.13565](https://arxiv.org/abs/2307.13565)

**Surrogates for non-differentiable, rank- or quantile-based goals**
- Fast differentiable sorting and ranking (Blondel, Teboul, Berthet & Djolonga, ICML 2020). Soft sort and rank operators, computed in O(n log n) by projecting onto the permutahedron. They give differentiable surrogates for ranks, medians and trimmed statistics — [arXiv 2002.08871](https://arxiv.org/abs/2002.08871)
- Differentiable ranking and sorting via optimal transport (Cuturi, Teboul & Vert, NeurIPS 2019). Soft quantile operators — [arXiv 1905.11885](https://arxiv.org/abs/1905.11885)
- Differentiable sorting networks (Petersen et al., ICML 2021) — [arXiv 2105.04019](https://arxiv.org/abs/2105.04019)
- Learning with differentiable perturbed optimizers (Berthet et al., NeurIPS 2020). Turns any argmax or threshold decision into a smooth expectation through noise. This is relevant to "buy / don't buy" thresholds — [arXiv 2002.08676](https://arxiv.org/abs/2002.08676)

### Inferences
- Why the Oxford group chose Sharpe losses: they remove the forecast-to-position mismatch and let the network learn sizing and turnover. The cost is a high-variance, batch-level loss. A Sharpe ratio estimated on a small mini-batch is noisy, so their models rely on large pooled multi-asset panels, which is the opposite of the CNQ setting. X-Trend's joint Sharpe-plus-NLL loss and its context set from other assets are the published remedy for scarce target data. For CNQ, the 5 peers, XLE/XOP and the oil funds could act as "context assets" whose own entry events fill the training episodes.
- Mapping the CNQ goals to differentiable surrogates. This is a design suggestion, not a published result.
  - Goal 1 (profit ≥ 1% per trade) and goal 2 (win rate ≥ 50%, target > 75%): use a sigmoid-smoothed indicator of "the +3% barrier is hit before the stop", with probabilities from the network.
  - Goal 3 (≥ 8 of 12 months averaging > 1%) and goal 4 (≥ 8 of 12 months at +5%, at most 2 losing months, none below -10%): these are counts of months above a threshold. Write them as a sum of sigmoids of (monthly P&L − threshold)/τ, or as a soft-rank / soft-quantile constraint on the third-worst month (Blondel; Cuturi). Optimise the expectation over bootstrapped or generated years (see Section 5).
  - "None below -10%" can be imposed as a soft-min / log-sum-exp penalty on the worst month.
  - All of these are cheap on CPU, because the "optimisation layer" is a threshold rule, not a QP solve.
- Learning the probability of hitting yearly targets: maximise E[ Π or Σ σ((R_month − c)/τ) ] over simulated years. This is a goal-based investing objective. With only about 34 real events, the expectation must come from resampled or generated paths.
- CPU feasibility: the DMN, Momentum Transformer and X-Trend models are small (LSTM/attention with tens of hidden units) and trained on daily data. On roughly 1,600 days × 25 symbols they train in minutes to tens of minutes on 2 cores. Training on 5-minute bars at full resolution would be heavier, so aggregate to the decision horizon.

### Gaps
- I found no published DFL or end-to-end trading model trained on as few as about 30-40 events in one stock. All the evidence is on futures or ETF panels with years of daily decisions.
- I found no peer-reviewed paper that optimises a "number of months above X%" or "probability of hitting an annual target" score with deep learning in trading. Goal-based wealth management with RL exists, but I did not verify specific DL papers this session.
- The DFL benchmark's portfolio results, and its findings on when DFL beats predict-then-optimise (for example under model misspecification), were not retrievable from the fetched excerpt.
- I could not fetch exact Sharpe figures for the Momentum Transformer.

---

## 2. Deep hedging, deep optimal stopping, and barrier / first-passage problems

### Takeaway
Deep hedging and deep optimal stopping are the cleanest templates for "a network makes a path-dependent decision trained on a risk objective." Their evidence is mainly on simulated, model-based markets. The CNQ exit rule is a stopping problem: +3% target, stop, dip-adds at -3%/-6%, all over a 2-6 day window. The Becker-Cheridito-Jentzen binary-decision decomposition, or a neural stopping boundary, maps onto it directly. What it needs is a scenario generator, because real paths are too few.

### Cited Findings
- Deep Hedging (Buehler, Gonon, Teichmann & Wood, 2018/2019, Quantitative Finance).
  - A semi-recurrent network outputs hedge positions at each step. It is trained to minimise a convex risk measure, for example CVaR / expected shortfall or an entropic risk, of the terminal hedged P&L, including transaction costs and market frictions.
  - The design was chosen because classical replication breaks down under frictions. The network learns the policy directly from simulated paths, and the method is model-agnostic given a simulator.
  - [arXiv 1802.03042](https://arxiv.org/abs/1802.03042)
- Deep hedging with a learned market simulator (Wiese, Bai, Wood, Morgan & Buehler, 2019). A generative model of equity option markets is trained, and its paths are then used to train deep hedging policies. This is the first explicit "generated scenarios → decision model" pipeline in this literature — [arXiv 1911.01700](https://arxiv.org/abs/1911.01700)
- Deep Optimal Stopping (Becker, Cheridito & Jentzen, JMLR 2019).
  - The stopping time is decomposed into a sequence of binary stop/continue decisions, each produced by a feedforward net and trained to maximise the expected stopped reward.
  - The method gives a lower bound and, through a dual method, an upper bound with confidence intervals.
  - It was tested on high-dimensional Bermudan options and on fractional Brownian motion, a non-Markovian setting.
  - [arXiv 1804.05394](https://arxiv.org/abs/1804.05394) (fetched link: [PDF](https://arxiv.org/pdf/1804.05394))
- Neural Optimal Stopping Boundary (Reppen, Soner & Tissot-Daguette, 2022) parametrises the stopping boundary itself with a network, in place of a per-time decision function — [arXiv 2205.04595](https://arxiv.org/abs/2205.04595); companion "Deep Stochastic Optimization in Finance" — [arXiv 2205.04604](https://arxiv.org/abs/2205.04604)
- RL for speculative trading as sequential optimal stopping, with an entry time and an exit time (Zhao, Tse & Zheng, about 2026).
  - Stopping times are relaxed to Cox-process jump intensities capped at M, with entropy regularisation. Optimal policies are closed-form Gibbs distributions. An offline, model-free policy-iteration algorithm with a deep-network value function is given, along with error bounds.
  - It was tested only on a simulated Ornstein-Uhlenbeck pairs spread, with no real market data. A low intensity cap prevents timely exits.
  - (paper) — [arXiv 2604.02035](https://arxiv.org/pdf/2604.02035)

### Inferences
- The CNQ trade is a two-barrier, first-passage problem: take-profit at +3%, a stop, and a time limit, with optional scale-ins.
  - A Becker-style network that outputs "exit now / hold / add a stake" at each 5-minute or daily step can be trained to maximise expected P&L minus λ·CVaR of the per-trade loss. That is the deep-hedging objective applied to one position.
  - The failure mode (a 2-6 day sector slide) is exactly the set of paths a CVaR-trained stopping policy is meant to cut early, if the inputs include sector and peer state: XLE/XOP and peer drawdown, and oil-fund moves.
- Assumption to watch: both methods assume a simulator whose paths look like reality. With about 34 events, the stopping net will overfit unless trained on (a) all historical days treated as hypothetical entries, giving thousands of pseudo-entries, or (b) generated paths.
- CPU feasibility: Becker-style nets are tiny MLPs. Training on 10^5 simulated paths × 78 five-minute steps × 5 days is feasible on 2 cores within an hour or so. That is an estimate, not a benchmark.

### Gaps
- I found no paper that applies deep optimal stopping to stock-level take-profit/stop exits with real data and reports out-of-sample results. The evidence is option pricing on simulated models.
- No paper I found treats scale-in decisions (adding stakes on dips) jointly with stopping using neural nets.

---

## 3. Deep tail-risk models: quantile / expected-shortfall regression, extreme-value models, crash prediction and regime-shift detection

### Takeaway
Joint VaR-ES learning has a sound theoretical basis: Fissler-Ziegel strictly consistent scoring functions. Neural versions are numerically awkward because the joint losses are non-convex and non-smooth, and 2022-2025 work moves to two-step or robust estimators. Deep crash-prediction evidence is weak and inconsistent. One 2025 multi-layer graph "crash radar" reports AUROC below 0.5 for its GNN and loses to logistic regression. Changepoint features fed to a decision network have the best documented trading value (Section 1). For CNQ, the most defensible use is a tail-quantile or changepoint input to the decision or stop network, not a standalone crash classifier.

### Cited Findings
- Fissler & Ziegel (2016, Annals of Statistics) show that VaR and ES are jointly elicitable and characterise the strictly consistent joint scoring functions — [arXiv 1507.00244](https://arxiv.org/abs/1507.00244). Patton, Ziegel & Chen (2019, Journal of Econometrics) build dynamic semiparametric VaR-ES models on the "FZ0" loss — [arXiv 1707.05108](https://arxiv.org/abs/1707.05108)
- Deep neural ES regression with tail-robustness (2025).
  - The authors note that Fissler-Ziegel joint losses are "non-differentiable and non-convex", which causes numerical difficulties for complex networks.
  - They propose two steps: (1) deep quantile regression with the check loss; (2) Huber-robust regression of a surrogate response Z = min{Y − q(X), 0} + α·q(X), using an orthogonal score so first-stage errors enter only at second order. A non-crossing variant is included.
  - They prove near-minimax rates, plus exponential deviation bounds under heavy tails that need only a finite p-th moment.
  - The empirical application is climate (El Niño precipitation), not finance.
  - (paper) — [arXiv 2511.08772](https://arxiv.org/abs/2511.08772)
- Statistical learning of VaR and ES (Barrera, Crépey et al., 2022) is a two-step learning approach for VaR then ES, with finance applications — [arXiv 2209.06476](https://arxiv.org/abs/2209.06476)
- Extreme quantile regression with neural networks, EQRN (Pasche & Engelke, 2022; Annals of Applied Statistics 2024). The network outputs the parameters of a generalised Pareto tail above an intermediate quantile. This allows extrapolation beyond the range of the data, with a flood-risk application — [arXiv 2208.07590](https://arxiv.org/abs/2208.07590)
- Deep crash classification (Siswara, Soleh & Wigena, 2024).
  - Data: ASEAN-5 index crashes defined as falls beyond the 5%, 2.5% or 1% VaR, 2010-2023 daily, with 213 predictors and lags up to 200 days, rebalanced with SMOTE-ENN.
  - All RNN variants beat Random Forest and XGBoost, and a simple RNN was best.
  - This is a single-study, preprint-level result (abstract) — [arXiv 2406.07888](https://arxiv.org/abs/2406.07888)
- Systemic Risk Radar, a multi-layer graph crash early warning (2025).
  - Data: correlation-graph GCN plus a GRU temporal prototype, about 44 instruments per crisis.
  - Snapshot GNN AUROC: 0.412 (Dot-com), 0.248 (GFC), 0.000 (COVID). Logistic regression scored 0.463 and 0.738.
  - The GNN often flagged every sample (false-positive rate 1.0).
  - The authors call it a proposal with preliminary evidence (paper) — [arXiv 2512.17185](https://arxiv.org/abs/2512.17185)
- Deep kernel changepoint detection, KL-CPD (Chang et al., ICLR 2019). Kernel two-sample tests with learned deep kernels for online CPD — [arXiv 1901.06077](https://arxiv.org/abs/1901.06077). In trading, GP-based CPD features improved Sharpe-trained LSTMs by about 1/3 to 2/3 (Section 1, [arXiv 2105.13727](https://arxiv.org/abs/2105.13727)).

### Inferences
- The CNQ failure case, a sector slide that "looks like a normal dip by day 2", is a regime-shift detection problem where the signal is cross-sectional: peers, XLE/XOP and oil funds falling together. Univariate CNQ tail models will struggle there.
- A deep conditional quantile or ES head can be cheap and useful. One option is a small MLP or LSTM giving q_5% and ES_5% of the 2-6 day forward sector return, trained with the check loss and then the two-step ES loss. It can be trained on all days, not just the 34 entry days, which gives far more samples, and its output can gate entries or tighten stops.
- Fissler-Ziegel losses work as evaluation metrics even if training uses the two-step approach.
- Evidence quality: crash-prediction DL papers are mostly preprints with weak baselines, imbalanced labels and AUROC instability. Treat any standalone crash classifier skeptically and benchmark it against logistic regression and gradient-boosted trees, which the project already has.

### Gaps
- I found no published out-of-sample evidence that deep VaR/ES models improve the trading P&L of a single-stock strategy, as opposed to improving VaR backtests.
- I did not locate solid 2022-2026 evidence on deep HMMs or neural regime-switching models for trading. That area remains unverified here.
- Extreme-value DL (EQRN) has no finance application that I verified.

---

## 4. Graph neural networks and cross-asset deep models for contagion between related stocks and sectors

### Takeaway
Cross-asset graph signals do add trading value. The strongest example is network momentum on 64 futures, with Sharpe about 1.5 versus 0.7-1.1 for single-asset momentum and much smaller drawdowns. That work used learned graphs with linear propagation, not deep GNNs. Evidence that GNNs foresee joint drawdowns is weak to negative. For a 6-stock oil cluster plus ETFs, a full GNN is likely overkill. Peer and sector features, or a small learned adjacency, capture most of the benefit.

### Cited Findings
- Network Momentum across Asset Classes (Pu, Roberts, Dong & Zohren, 2023).
  - A convex graph-learning model infers a sparse, non-negative adjacency from 8 momentum features per asset. Five graphs built on 1-5 year lookbacks are averaged for stability, and momentum is propagated along the edges into a linear regression forecast.
  - Data: 64 futures, 1990-2022, out-of-sample 2000-2022.
  - Results: annual return about 22.2%, Sharpe about 1.51 versus about 1.13 for regression on individual momentum, 0.70 for MACD and 0.73 for long-only. Maximum drawdown about 20% versus about 63% for long-only.
  - Limitations: linear relations, and graph hyperparameters chosen by grid search.
  - (paper) — [arXiv 2308.11294](https://arxiv.org/abs/2308.11294)
- Learning to Learn Financial Networks for Optimising Momentum Strategies, L2GMOM (Pu, Roberts, Dong & Zohren, 2023). An end-to-end version: the graph-learning step is unrolled as a neural network and trained on a portfolio (Sharpe-type) objective — [arXiv 2308.12212](https://arxiv.org/abs/2308.12212)
- Temporal Relational Ranking for Stock Prediction (Feng et al., ACM TOIS 2019). A temporal graph convolution over sector and supplier relations, trained with a ranking loss for stock selection — [arXiv 1809.09441](https://arxiv.org/abs/1809.09441). Survey of GNNs in finance: Wang et al., 2021 — [arXiv 2111.15367](https://arxiv.org/abs/2111.15367)
- A GNN crash early-warning model on correlation graphs underperformed logistic regression in 2 of 3 crises and failed on COVID, which the authors blame on exogenous shocks that correlation graphs miss — [arXiv 2512.17185](https://arxiv.org/abs/2512.17185)

### Inferences
- The case for graphs in CNQ: the July 2021 and May 2024 failures are joint sector moves, so peer and ETF state at entry, and over the first 1-2 days, is the natural early-warning input.
- With 6 related equities plus XLE/XOP and oil funds, the "graph" is small and fairly stable. A dynamic correlation or learned-adjacency feature can be computed cheaply on CPU: rolling peer co-drawdown, the fraction of peers below their 5-day low, and CNQ's residual versus XLE.
- A full temporal GNN adds parameters without adding nodes, a poor trade with about 34 labelled events.
- L2GMOM shows the graph can be learned end-to-end with the trading loss. A mini version over about 25 symbols is CPU-feasible.

### Gaps
- I found no paper showing a GNN predicts joint multi-day drawdowns in a sector cluster better than simple peer-return features, out of sample.
- I found no work on intraday (5-minute) cross-stock contagion graphs used for exits.

---

## 5. Deep generative models for market scenarios and stress tests, and their use to train decision models

### Takeaway
Generative market models are mature enough to supply augmented training paths: Quant GANs, TimeGAN, neural SDE-GANs, signature-based GANs and diffusion models such as FTS-Diffusion. The literature already shows the pipeline "train a generator → train or tune a decision model on generated paths" (deep hedging with learned simulators; cGAN strategy tuning). Generators fit unconditional stylised facts much better than conditional, event-specific dynamics. A CNQ design would need a generator conditioned on "first strong-forecast day of the month" plus sector state, and that is largely unexplored.

### Cited Findings
- Quant GANs (Wiese, Knobloch, Korn & Kretschmer, 2019/2020, Quantitative Finance). Temporal convolutional network generators for S&P 500 log-returns, designed to reproduce heavy tails, volatility clustering and leverage effects. Long-range dependence is handled through dilated convolutions — [arXiv 1907.06673](https://arxiv.org/abs/1907.06673)
- TimeGAN (Yoon, Jarrett & van der Schaar, NeurIPS 2019). Combines adversarial and supervised step-ahead losses in a learned embedding space to keep temporal dynamics — [NeurIPS 2019](https://papers.nips.cc/paper/2019/hash/c9efe5f26cd17ba6216bbe2a7d26d490-Abstract.html)
- Neural SDEs as Infinite-Dimensional GANs (Kidger, Foster, Li, Oberhauser & Lyons, ICML 2021). The generator is a neural SDE and the discriminator a neural controlled differential equation (CDE), giving a Wasserstein-GAN in continuous time. This handles irregular sampling naturally — [PMLR v139](https://proceedings.mlr.press/v139/kidger21b.html), [arXiv 2102.03657](https://arxiv.org/abs/2102.03657)
- Sig-Wasserstein GANs (Ni, Szpruch, Sabate-Vidales, Xiao, Wiese & Liao, 2021). Signature-based discriminators for conditional time-series generation — [arXiv 2111.01207](https://arxiv.org/abs/2111.01207)
- FTS-Diffusion (Huang et al., ICLR 2024 spotlight). Decomposes financial series into irregular, scale-invariant patterns, then recognises, generates and evolves them with a diffusion model. The paper reports that augmenting real data with its synthetic data reduces stock-forecasting error (up to about 17.9% in its experiments) — [ICLR 2024 paper](https://proceedings.iclr.cc/paper_files/paper/2024/file/f90fc76b199fe6b0ec2a51aaf72c3277-Paper-Conference.pdf), [poster page](https://iclr.cc/virtual/2024/poster/19166)
- GANs for trading-strategy fine-tuning and combination (Koshiyama, Firoozye & Treleaven, 2019; Quantitative Finance 2021).
  - A conditional GAN, conditioned on lagged values, generates series. Strategy hyperparameters are tuned on synthetic validation paths, and models trained on many generated samples are ensembled, as an alternative to stationary bootstrap and cross-validation.
  - Data: 579 assets, mostly equities.
  - Reported "outperformance when the traditional techniques fail to generate any alpha".
  - Stated costs: a generator must be fit per series, and evaluating many samples is expensive.
  - (paper) — [arXiv 1901.01751](https://arxiv.org/abs/1901.01751)
- Deep hedging trained on a learned equity-option market simulator — [arXiv 1911.01700](https://arxiv.org/abs/1911.01700)

### Inferences
- For CNQ, the most useful role of a generator is to produce many synthetic multi-asset paths for the 6 days after an entry-like day. The paths would cover CNQ, peers, XLE/XOP and oil, including sector-slide paths. They would let the project (a) train the stopping and scale-in network (Section 2) and (b) estimate the yearly goal scores (Section 1) as smooth expectations over thousands of simulated years.
- The cheapest credible starting point on 2 CPUs is a block or stationary bootstrap of multi-asset daily and 5-minute segments, or a small conditional TCN/Quant-GAN-style generator on daily returns.
  - Neural SDE-GANs and diffusion models are much heavier and less suited to a CPU-only setup.
  - Diffusion sampling in particular is slow without a GPU (an estimate, not a benchmark).
- Main risk: a generator fit on 2020-2023 has never seen a slide like May 2024. Generated stress paths should therefore be conditioned on, or tilted toward, sector-drawdown states, for example by oversampling or rescaling the July 2021-type episode. Unconditional realism scores (ACF, kurtosis) do not certify that the decision-relevant tail is right.

### Gaps
- I found no study that uses deep generative scenarios to train a single-stock entry/exit policy and reports real out-of-sample trading results.
- Koshiyama et al.'s numeric out-of-sample comparison against bootstrap was in the unfetched results section.
- The evidence that GAN or diffusion augmentation beats a simple block bootstrap for decision training is thin. Most papers evaluate distributional fidelity or forecast error, not decision P&L.

---

## 6. Practical out-of-sample evidence for single assets or small universes, and research gaps for event-conditioned decisions with very few events

### Takeaway
Robust out-of-sample evidence for decision-trained deep models comes from multi-asset futures or ETF universes: DMN, Momentum Transformer, CPD-DMN, X-Trend, network momentum and Sharpe-loss ETF portfolios. None of it is a single stock with a monthly event rule. The best-matched technique for very few events is X-Trend-style few-shot learning: episodic training, a context set of past regimes from related assets, and a joint Sharpe-plus-likelihood loss. Changepoint and peer inputs, plus tail-aware stopping trained on augmented paths, also fit this regime.

### Cited Findings
- Out-of-sample periods and universes: DMN on diversified futures — [arXiv 1904.04912](https://arxiv.org/abs/1904.04912); CPD-DMN 1995-2020 (+1/3 Sharpe) and 2015-2020 (+2/3) — [arXiv 2105.13727](https://arxiv.org/abs/2105.13727); X-Trend 2018-2023 (+18.9% Sharpe versus a neural baseline; zero-shot Sharpe about 0.47) — [arXiv 2310.10500](https://arxiv.org/abs/2310.10500); network momentum 2000-2022 (Sharpe about 1.51) — [arXiv 2308.11294](https://arxiv.org/abs/2308.11294); ETF Sharpe-portfolio 2011-2020 — [arXiv 2005.13665](https://arxiv.org/abs/2005.13665)
- X-Trend explicitly targets settings where a regime is new or rare, by attending to similar past regimes in other assets — [arXiv 2310.10500](https://arxiv.org/abs/2310.10500)
- The DFL survey lists "generalizing DFL across related tasks", "robust/risk-sensitive DFL" and "multistage settings" as open problems — [arXiv 2307.13565](https://arxiv.org/abs/2307.13565)
- Deep stopping and deep hedging have strong evidence only in simulated markets — [arXiv 1804.05394](https://arxiv.org/abs/1804.05394), [arXiv 1802.03042](https://arxiv.org/abs/1802.03042)

### Inferences
These are research gaps and design openings for CNQ. They are suggestions, not published findings.
1. **Few-shot, event-conditioned decision learning.** Treat each candidate entry day (CNQ and each of the 5 peers, plus XOP/XLE) as an episode, giving hundreds of episodes instead of 34. Train with a context set of earlier episodes and cross-attention (X-Trend style). The loss would combine P(+3% before stop), expected trade P&L and a CVaR penalty.
2. **Decision-focused training on smoothed yearly scores.** Sample synthetic "years" of 12 entries from bootstrapped or generated episodes, then backpropagate through sigmoid- or soft-rank-smoothed versions of goals 3 and 4 (Blondel/Cuturi operators). Published DFL does not cover multi-period count-of-months objectives.
3. **Joint entry-gate plus neural stopping and scale-in policy.** A Becker-style decision net per step (hold / exit / add a stake) trained on deep-hedging-style risk objectives. The inputs would be CPD severity on XLE/XOP and peers, and a deep ES head on the 2-6 day sector return. This targets the day-2 sector-slide failure directly.
4. **Conditional stress generation.** Augment the rare sector-slide paths with a conditional generator or a tilted bootstrap, and validate the policy on held-out real events (2024-2026) only.
5. **Evaluation discipline.** With about 34 training events, report results per event with bootstrap confidence intervals and compare against the project's existing tree models. Published DL trading gains are on universes with thousands of decisions. That is an inference about statistical power, not a cited result.
- CPU feasibility summary (estimates): CPD-DMN- and X-Trend-scale networks, small MLP stopping nets, quantile/ES heads and block-bootstrap generators are all feasible on 2 cores. GP changepoint detection over many symbols and windows can be the slowest step, and its cost was not reported in the paper. Neural SDE-GANs and diffusion generators are borderline. Full temporal GNNs bring little benefit at this universe size.

### Gaps
- I found no published out-of-sample study of decision-trained DL on one equity with about 30-40 discrete event trades. All the transfer to CNQ is by analogy.
- Compute details for X-Trend were not in the fetched excerpt.
- No source verified whether these methods survive realistic costs at a 5-minute frequency for a single stock.
