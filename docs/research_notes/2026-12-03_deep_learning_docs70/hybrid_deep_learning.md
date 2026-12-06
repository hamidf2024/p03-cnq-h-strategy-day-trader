# Hybrid Deep-Learning Models (DL + dynamical systems, statistics, trees, Bayesian, symbolic/causal, RL, EVT) — for CNQ 5-min / daily, ~34-170 buy events

Scope note for the report writer: sources marked [F] were fetched or found by search in this session and their content checked. Sources marked [C] are canonical papers cited from prior knowledge with their standard arXiv/DOI links. Their existence and core claims are well established, but they were not re-opened in this session, so treat exact numbers attributed to them as approximate. "CPU" notes assume 2 cores and no GPU.

Project constraint that dominates everything below: training has about 34 CNQ buy events (about 170 pooled over six oil stocks) and only 2-3 instances of the failure regime (a multi-day sector slide right after entry). No hybrid can learn the slide regime from labels alone. A hybrid has to take its inductive bias from structure (dynamics, priors, simulators, invariances, tail theory) or from the dense 5-min/daily panel (self-supervised or auxiliary targets), and then use the sparse buy events only for a small decision head or a calibration step.

---

## 1. DL + dynamical systems / physics (neural ODE/SDE, PINN, Koopman, deep Kalman, KalmanNet, differentiable particle filters, deep state-space, neural point processes)

### Takeaway
These hybrids keep an explicit latent-state or dynamics structure (a Kalman recursion, an SDE, a Koopman linear operator, a Hawkes intensity) and replace only the parts that are hard to specify (the gain, the drift and diffusion, the observation map, the intensity) with small networks. That is the right shape for small, noisy data. Finance evidence is thin and mostly self-reported. The clearest gap is a KalmanNet-style or neural-SDE filter for CNQ-vs-sector equilibrium whose learned correction is trained on the dense panel and whose regime switch toward "slide" is driven by cross-asset state rather than by CNQ's own price.

### Cited Findings
**Neural ODEs / SDEs / CDEs**
- Neural ODEs (Chen et al., NeurIPS 2018) set the hidden state's derivative as a neural network and integrate it with an ODE solver, trained by the adjoint method. They were motivated by continuous-depth models with constant memory and by irregularly sampled time series. — [C] [arXiv 1806.07366](https://arxiv.org/abs/1806.07366)
- Latent ODEs (Rubanova et al., 2019) handle irregularly sampled series with an ODE-RNN encoder. — [C] [arXiv 1907.03907](https://arxiv.org/abs/1907.03907)
- Latent SDEs (Li et al., AISTATS 2020) give scalable adjoint gradients for SDEs and a variational latent-SDE model. — [C] [arXiv 2001.01328](https://arxiv.org/abs/2001.01328)
- Kidger et al. developed neural CDEs (controlled differential equations driven by the data path, 2020), neural SDEs trained as infinite-dimensional GANs (ICML 2021), and more efficient and accurate SDE gradients (2021). These are aimed at generative modelling of path distributions, including finance. — [C] [Neural CDE 2005.08926](https://arxiv.org/abs/2005.08926); [Neural SDEs as GANs 2102.03657](https://arxiv.org/abs/2102.03657); [Efficient gradients 2105.13493](https://arxiv.org/abs/2105.13493)
- Neural jump SDEs (Jia & Benson, 2019) combine continuous flows with discrete jumps, which links neural ODEs to point processes. — [C] [arXiv 1905.10403](https://arxiv.org/abs/1905.10403)
- "Robust financial calibration: a Bayesian approach for neural SDEs" (2024) puts Bayesian inference on neural-SDE parameters for derivative calibration. It shows that point-estimate neural SDEs are fragile in finance and that uncertainty over the network parameters matters. — [F] [arXiv 2409.06551](https://arxiv.org/abs/2409.06551)
- ARTEMIS (Ray, 2026) chains a Laplace neural operator encoder, a neural-SDE latent, Feynman-Kac no-arbitrage and bounded-Sharpe penalties, a symbolic bottleneck and conformal allocation. It reports 64.96% directional accuracy on a synthetic crash-regime LOB set (DSLOB) against 62.38% for Chronos-2. On real data it is weak: it ties LSTM at 51.5% on Jane Street and is negative (RankIC -0.056) on Optiver. Its own tables contradict several headline claims (Time-IMM 96.0% in the text against 86.0% in the table). Training is about 3x slower than an LSTM. — [F] [arXiv 2603.18107](https://arxiv.org/pdf/2603.18107)

**Physics-informed NNs (PINN-style regularisation)**
- PINNs (Raissi, Perdikaris & Karniadakis, 2017 preprint / JCP 2019) add the residual of a known differential equation to the loss so the network respects the physics with little data. — [C] [arXiv 1711.10561](https://arxiv.org/abs/1711.10561)
- GARCH-Informed Neural Networks (GINN; Xu et al., 2024) carry the PINN idea over to econometrics: an LSTM whose loss is regularised toward GARCH volatility dynamics. The authors claim better out-of-sample R², MSE and MAE than other time-series models; the abstract gives no margins. — [F] [arXiv 2410.00288](https://arxiv.org/abs/2410.00288)

**Koopman-operator deep learning**
- Lusch, Kutz & Brunton (2018) learn an autoencoder whose latent coordinates evolve linearly (Koopman eigenfunctions), with an auxiliary network for a continuous spectrum. — [C] [arXiv 1712.09707](https://arxiv.org/abs/1712.09707); earlier Yeung et al. [F] [arXiv 1708.06850](https://arxiv.org/pdf/1708.06850)
- Koopman methods for non-stationary forecasting are an active 2023-2026 area: Koopa (NeurIPS 2023), IJCAI 2023/2024 Koopman papers, and a learnable Koopman-enhanced transformer with spectral control (2026). Results come from generic benchmarks (ETT, weather, exchange-rate) rather than from trading. — [C] [Koopa 2305.18803](https://arxiv.org/abs/2305.18803); [F] [arXiv 2602.02592](https://arxiv.org/html/2602.02592v1); [F] [IJCAI 2024](https://ijcai.org/proceedings/2024/676.md)
- I found no peer-reviewed Koopman-DL paper showing out-of-sample trading profit on single stocks.

**Deep Kalman / KalmanNet / deep state-space**
- Deep Kalman filters (Krishnan et al., 2015) and Deep Markov Models (Krishnan, Shalit & Sontag, AAAI 2017) replace the linear-Gaussian transition and emission with networks and train by structured variational inference. — [C] [DKF 1511.05121](https://arxiv.org/abs/1511.05121); [DMM 1609.09869](https://arxiv.org/abs/1609.09869)
- DeepState (Rangapuram et al., NeurIPS 2018) has an RNN output the parameters of a per-series linear-Gaussian state-space model. Kalman likelihoods stay exact, and the authors pitched it as interpretable and data-efficient for short series. — [C] NeurIPS 2018, "Deep State Space Models for Time Series Forecasting" ([proceedings index](https://proceedings.neurips.cc/paper_files/paper/2018))
- KalmanNet (Revach, Shlezinger et al., IEEE TSP 2022) keeps the Kalman predict/update structure but learns the Kalman gain with a small RNN. It targets partially known or mismatched dynamics and noise statistics, and it needs much less data than end-to-end RNN filters because the model structure is kept. — [F] [arXiv 2107.10043](https://arxiv.org/abs/2107.10043)
- KalmanNet in trading (KBPT; Milstein, Shlezinger et al., 2022/2023): a partially cointegrated state-space model for a pair, with KalmanNet correcting model mismatch. Training has two stages: (1) unsupervised tracking; (2) end-to-end revenue maximisation through a differentiable Bollinger-band approximation. The authors claim "systematically improved revenue" over model-based and data-driven baselines; the abstract gives no figures. — [F] [arXiv 2210.15448](https://arxiv.org/abs/2210.15448)
- An independent Liverpool study compares Kalman-MLE with KalmanNet; I located it but did not read the content. — [F] [Liverpool repository PDF](https://livrepository.liverpool.ac.uk/3184477/1/A%20comparison%20between%20Kalman-MLE%20and%20KalmanNet.pdf)

**Differentiable particle filters**
- Differentiable particle filters (Jonschkowski et al., RSS 2018; Karkus et al., CoRL 2018; Corenflos et al., ICML 2021, optimal-transport resampling) allow end-to-end learning of non-Gaussian, multimodal belief tracking, so a "dip vs slide" bimodal latent can be represented. — [C] [1805.11122](https://arxiv.org/abs/1805.11122); [1805.08975](https://arxiv.org/abs/1805.08975); [2102.07850](https://arxiv.org/abs/2102.07850)

**Neural point processes**
- The neural Hawkes process (Mei & Eisner, NeurIPS 2017) uses a continuous-time LSTM for intensities with self-excitation and inhibition. The Transformer Hawkes process followed in 2020. — [C] [1612.09328](https://arxiv.org/abs/1612.09328); [2002.09291](https://arxiv.org/abs/2002.09291)

### Inferences
- Why authors choose these models: a known structure (Kalman recursion, SDE, cointegration) gives sample efficiency and interpretability, and the network only learns the residual misspecification. That suits the CNQ problem, where the project already has working Kalman oil-beta and OU equilibrium models to use as the "physics".
- Assumptions: a Markov latent state, a correctly specified backbone (KalmanNet degrades gracefully only if the structure is roughly right), and stationarity of the learned correction. Neural SDEs also assume path statistics are learnable from one realised history, which is weak with 6 years of data.
- Weaknesses: training instability (adjoint SDE gradients, GAN-SDE). Neural ODE/SDE solvers on 5-min bars over 6 years are slow on CPU. The ARTEMIS evidence suggests the "physics" losses help on synthetic crash data but not on real data.
- CPU feasibility: KalmanNet and DeepState-style models are small (thousands to tens of thousands of parameters) and train in minutes on CPU with daily data. Neural CDEs/SDEs using torchsde/torchcde are feasible on daily data (about 1,600 steps × a dozen assets) and borderline on 5-min data. Differentiable particle filters with about 100 particles are feasible on daily data.
- Gap a new hybrid could fill:
  - (a) A KalmanNet-corrected multi-asset equilibrium filter. The state is CNQ's deviation from its oil/sector equilibrium plus a sector-momentum state, and the learned gain is conditioned on cross-asset features (XLE/XOP breadth, oil-fund term structure, absorption ratio). It is trained unsupervised on the full 2020-2023 panel, and only a threshold head is fit on the buy events.
  - (b) A two-regime differentiable particle filter or neural jump-SDE whose "slide" mode has an explicit drift-persistence parameter, so the posterior probability of a slide on day 1-2 can be read directly. No finance paper I found does this for post-entry exit decisions.

### Gaps
- No independent, out-of-sample, cost-inclusive replication of KalmanNet trading (KBPT) was found; the abstract gives no figures.
- No Koopman or neural-ODE paper was found that targets multi-day sector drawdowns in equities or commodities.
- I did not verify neural Hawkes applications to daily equity event timing; most applications are to order-book or social event streams.

---

## 2. DL + statistics / econometrics (DeepAR, ES-RNN, neural GARCH, deep factor models, conditional autoencoders, neural copulas)

### Takeaway
The successful statistics hybrids put a classical model's structure on the outside: per-series exponential-smoothing levels and seasonality (ES-RNN), likelihood heads (DeepAR), GARCH dynamics (GINN), or a factor-pricing equation (conditional autoencoders, Chen-Pelger-Zhu). Learning is pooled across many series. Their wins come from large cross-sections (M4: 100k series; asset pricing: thousands of stocks over decades). With 6-11 related assets, the pooling advantage is small, and the useful transferable idea is the structure-as-constraint pattern rather than the scale.

### Cited Findings
- DeepAR (Salinas et al., 2017; IJF 2020) is an autoregressive RNN with a parametric likelihood head, trained globally across many related series. Its probabilistic forecasts improved on per-series methods mainly through cross-series learning. — [C] [arXiv 1704.04110](https://arxiv.org/abs/1704.04110)
- ES-RNN (Smyl, IJF 2020) won M4. Per-series Holt-Winters level and seasonality coefficients are learned jointly with a global dilated LSTM on the deseasonalised, level-normalised series. — [C] [IJF 2020, doi:10.1016/j.ijforecast.2019.03.017](https://doi.org/10.1016/j.ijforecast.2019.03.017)
- M4 overall: hybrids and combinations beat pure ML and pure statistics. The ES-RNN margin over the combination benchmark was roughly 10% (sMAPE), cited from memory. — [C] [Makridakis et al., IJF 2020, doi:10.1016/j.ijforecast.2019.04.014](https://doi.org/10.1016/j.ijforecast.2019.04.014)
- M5 (2020-2022): LightGBM-based solutions dominated the top of the accuracy track, which supports trees for tabular-feature forecasting. — [C] [Makridakis et al., IJF 2022, doi:10.1016/j.ijforecast.2021.11.013](https://doi.org/10.1016/j.ijforecast.2021.11.013)
- Neural GARCH / GARCH-RNN hybrids:
  - GINN (LSTM regularised by GARCH; 2024). — [F] [arXiv 2410.00288](https://arxiv.org/abs/2410.00288)
  - Integrated GARCH-GRU (2025) embeds the GARCH recursion in the GRU cell. — [F] [arXiv 2504.09380](https://arxiv.org/abs/2504.09380)
  - S&P 500 volatility ensembled from VIX, GARCH and LSTM (2024). — [F] [arXiv 2407.16780](https://arxiv.org/abs/2407.16780)
  - These target volatility, not direction, and report error metrics rather than trading P&L.
- Deep factor models:
  - Deep Factors for forecasting (Wang et al., ICML 2019) combines global deep factors with local probabilistic models. — [C] [arXiv 1905.12417](https://arxiv.org/abs/1905.12417)
  - Feng, Polson & Xu build deep characteristic-sorted factor models. — [C] [arXiv 1805.01104](https://arxiv.org/abs/1805.01104)
- Conditional autoencoder asset pricing (Gu, Kelly & Xiu, J. Econometrics 2021): factor loadings are a neural function of firm characteristics, factors are portfolios of returns, and the no-arbitrage factor structure is kept. It beat IPCA and PCA out of sample in total and predictive R² on a US stock panel spanning decades. — [C] [doi:10.1016/j.jeconom.2020.07.009](https://doi.org/10.1016/j.jeconom.2020.07.009)
- Chen, Pelger & Zhu, "Deep Learning in Asset Pricing" (Management Science 2024): a GAN-style adversary chooses the moment conditions of the no-arbitrage SDF while LSTMs summarise macro states. The reported out-of-sample SDF Sharpe ratio is high (about 2.6 annualised, from memory). — [C] [arXiv 1904.00745](https://arxiv.org/abs/1904.00745)
- Neural copulas: TACTiS (Drouin et al., ICML 2022) and TACTiS-2 (ICLR 2024) are transformer-attentional copulas for multivariate probabilistic forecasting. They separate the marginals from a learned dependence structure. — [C] [2202.03528](https://arxiv.org/abs/2202.03528); [2310.01327](https://arxiv.org/abs/2310.01327)

### Inferences
- Why chosen: the statistical shell gives normalisation and parsimony (ES levels, GARCH), a likelihood for uncertainty (DeepAR), or economic restrictions (no-arbitrage SDF) that stop the network from fitting noise.
- Data needs: asset-pricing autoencoders and the SDF GAN need thousands of assets over decades. DeepAR and ES-RNN need many series. A six-stock oil panel is far too small for these as published.
- Transferable ideas for CNQ:
  - (i) Gu-Kelly-Xiu style: CNQ's 1-5-day return = β(state)·sector factors + α(state). The network outputs time-varying exposures to XLE/XOP/oil/macro factors, so a slide shows up as a jump in factor loading times factor drift rather than as a CNQ-specific pattern.
  - (ii) A conditional copula (TACTiS-like, much smaller) between CNQ and the sector over the next 2-6 days, to estimate the probability of a joint drawdown.
- Weakness: the published evidence is in forecast loss metrics, not in a per-trade, event-level win rate.
- CPU feasibility: DeepAR, ES-RNN and GARCH-RNN are small and feasible. TACTiS at full size needs a GPU, but a 2-layer, 32-dim version on daily data for about 12 assets is feasible.

### Gaps
- No paper was found applying conditional autoencoder or SDF-GAN methods to a sector-specific universe as small as the 6-10 oil producers here.
- No GARCH-hybrid paper reports event-conditioned trading outcomes.

---

## 3. DL + trees / classical ML (NODE, deep forests, GBDT-feature embeddings, DeepGBM, residual stacking) and evidence against pure GBM

### Takeaway
On small or medium tabular data, tuned GBDTs remain at or near the top. The two developments since 2024 that change this are (1) tabular foundation models such as TabPFN v2, which lead on datasets under 10k rows, and (2) cross-family ensembles, which beat either family alone. Neural-tree architectures (NODE, deep forests, DeepGBM) have not shown consistent gains over GBDTs. For CNQ, the most promising tree-DL hybrid is to keep the 108-feature GBM and add a DL component that supplies new information (sequence or cross-asset embeddings, regime posteriors) or a different inductive bias (an in-context prior), combined by stacking.

### Cited Findings
- NODE (Popov et al., ICLR 2020) makes ensembles of oblivious decision trees differentiable. — [C] [arXiv 1909.06312](https://arxiv.org/abs/1909.06312)
- Deep forest / gcForest (Zhou & Feng, 2017) uses cascaded random forests in place of neural layers, aimed at small data. — [C] [arXiv 1702.08835](https://arxiv.org/abs/1702.08835)
- DeepGBM (Ke et al., KDD 2019) distils GBDT structure into neural networks for online tabular tasks. — [C] [doi:10.1145/3292500.3330858](https://doi.org/10.1145/3292500.3330858)
- Grinsztajn, Oyallon & Varoquaux (NeurIPS 2022 D&B) found trees still state of the art on medium-sized (about 10k-sample) data. Their reasons: NNs are biased toward overly smooth functions, are hurt by uninformative features, and are rotation-invariant where the data are not. — [C] [arXiv 2207.08815](https://arxiv.org/abs/2207.08815)
- Shwartz-Ziv & Armon (2021/2022), "Tabular data: deep learning is not all you need": XGBoost beat the deep tabular models, and ensembles of XGBoost with DL did best. — [C] [arXiv 2106.03253](https://arxiv.org/abs/2106.03253)
- RealMLP / "Better by Default" (Holzmüller et al., NeurIPS 2024): strong pre-tuned MLP and GBDT defaults; MLPs became competitive with tuned defaults. — [F] [arXiv 2407.04491](https://arxiv.org/abs/2407.04491)
- TabArena (Erickson et al., NeurIPS 2025 D&B; living benchmark, 51 IID datasets of 500-250k rows):
  - CatBoost ranks first under conventional tuning.
  - DL catches up only with post-hoc ensembling of configurations.
  - TabPFN v2 leads by a large margin within its limits (≤10k training rows, ≤500 features) even untuned.
  - The authors call trees vs DL a "false dichotomy": cross-family ensembles are best.
  - — [F] [arXiv 2506.16791](https://arxiv.org/abs/2506.16791)
- TabPFN (Hollmann et al., Nature 2025) is a transformer pre-trained on synthetic data from structural-causal-model priors that does Bayesian-like in-context prediction on small tables. — [C] [Nature 2025](https://www.nature.com/articles/s41586-024-08328-6)
- 2024 survey "Tabular Data: Is Deep Learning all you need?" — [F] [arXiv 2402.03970](https://arxiv.org/abs/2402.03970)

### Inferences
- Why trees win in the CNQ project: 108 hand-built, heterogeneous features, a low signal-to-noise ratio, few labelled events, and irrelevant features. These are exactly the conditions Grinsztajn identified as unfavourable to NNs.
- Caution: the TabArena and TabPFN evidence is for IID data. Time-series leakage and non-stationarity are not covered, so TabPFN on about 170 pooled events needs purged walk-forward validation. TabPFN v2 runs on CPU for a few hundred rows (inference only, no training), which makes it unusually cheap here.
- Gap / new hybrid idea: a "GBM + DL residual-specialist" stack. The GBM forecasts as now. A small DL model (sequence encoder over the cross-asset daily panel, pre-trained self-supervised on all days, not just buy days) predicts the GBM's residual or failure probability, and a logistic or conformal layer combines them. This is the cross-family ensemble that TabArena recommends, specialised to the failure mode.
- Alternative: feed tree leaf indices or GBM SHAP vectors as features into a DL regime model (a DeepGBM-like reversal).

### Gaps
- No benchmark was found that evaluates TabPFN or neural-tree hybrids on non-IID financial event data with only a few hundred labels.
- No found paper tests DeepGBM or NODE on trading.

---

## 4. DL + Bayesian / probabilistic / conformal (informative priors, deep kernel learning, neural processes, conformal risk control)

### Takeaway
Bayesian and conformal hybrids do not usually raise accuracy. What they add is calibrated uncertainty and abstention, which matter directly for the project's goals: a >75% win rate is mostly an abstention problem. Deep kernel GPs showed their financial edge mainly in high-volatility periods. Adaptive conformal methods give distribution-free coverage under drift. The gap is a conformal or Bayesian gate trained to control the specific loss "drawdown > X within 6 days after entry", rather than generic interval coverage.

### Cited Findings
- Deep kernel learning (Wilson et al., AISTATS 2016) puts a GP on top of a neural feature extractor, with kernel hyperparameters and network weights learned jointly through the marginal likelihood. — [F] [arXiv 1511.02222](https://arxiv.org/pdf/1511.02222)
- GP-LSTM deep kernel for financial prediction (Shi, Dai, Long & Li, 2021): forecasts the conditional mean and volatility of Shenzhen Component Index stocks, combines them into a conditional Sharpe ratio, and trades long-short. It beat benchmarks, with the advantage concentrated in highly volatile sub-periods. — [F] [arXiv 2105.12293](https://arxiv.org/abs/2105.12293)
- A 2022 deep-kernel/GP paper found in the same search is relevant but was not read. — [F] [arXiv 2212.01048](https://arxiv.org/abs/2212.01048)
- Neural processes (Garnelo et al., 2018) are meta-learned stochastic processes that condition on a context set at test time. They suit few-shot regression across related tasks, for example one task per stock-regime. — [C] [arXiv 1807.01622](https://arxiv.org/abs/1807.01622); Conditional NPs [arXiv 1807.01613](https://arxiv.org/abs/1807.01613)
- Bayesian neural network priors: Fortuin et al. (2021) show that isotropic Gaussian priors are often poor and that heavier-tailed or correlated priors improve performance. — [C] [arXiv 2102.06571](https://arxiv.org/abs/2102.06571)
- Deep ensembles (Lakshminarayanan et al., 2017) are a strong, cheap uncertainty baseline. — [C] [arXiv 1612.01474](https://arxiv.org/abs/1612.01474)
- Conformal methods:
  - Adaptive conformal inference (Gibbs & Candès, NeurIPS 2021) keeps long-run coverage under distribution shift. — [C] [arXiv 2106.00170](https://arxiv.org/abs/2106.00170)
  - Conformal risk control (Angelopoulos et al., ICLR 2024) bounds the expected value of any monotone loss, not just miscoverage. — [C] [arXiv 2208.02814](https://arxiv.org/abs/2208.02814)
  - Conformal PID control for time series (2023). — [C] [arXiv 2307.16895](https://arxiv.org/abs/2307.16895)
- Temporal Conformal Prediction (TCP, 2025) applies rolling-window conformal calibration to financial risk (VaR-type) forecasting. — [F] [arXiv 2507.05470](https://arxiv.org/abs/2507.05470)
- Conformal Predictive Portfolio Selection (2024) uses conformal predictive distributions for portfolio decisions. — [F] [arXiv 2410.16333](https://arxiv.org/abs/2410.16333)
- Bayesian neural SDE calibration (2024) (see §1). — [F] [arXiv 2409.06551](https://arxiv.org/abs/2409.06551)

### Inferences
- Why chosen: with 34-170 events, point estimates of win probability have standard errors of about 4-8 percentage points. Bayesian or conformal layers make the decision rule "trade only when the lower bound clears the hurdle" principled.
- Assumptions: exchangeability (split conformal) or bounded drift (ACI). A slide regime that appears in only 2-3 training events breaks exchangeability, so the rolling or adaptive variants are needed.
- CPU feasibility: excellent. An exact GP on a few hundred event rows, or DKL with a small MLP, is trivial. NPs on daily data are small. Conformal calibration is close to free.
- Gap / new hybrid: a conformal risk control gate on a deep-kernel GP. The loss is a monotone function of the realised maximum adverse excursion over days 1-6, and the threshold is calibrated on pooled six-stock events (about 170) with adaptive updating. A second use is a Bayesian prior from the project's existing Kalman/OU estimates, for example a GP mean function equal to the OU-implied reversion, so the DL part only learns deviations.

### Gaps
- No paper was found applying conformal risk control to per-trade drawdown in equities.
- With about 170 calibration points and few slides, finite-sample guarantees on the slide-loss tail are weak. No source quantifies this for trading.

---

## 5. DL + symbolic / logic / causal (neuro-symbolic, deep symbolic regression, causal representation learning, IRM)

### Takeaway
Symbolic and causal hybrids are motivated by robustness to distribution shift and by interpretability. In finance the evidence is early-stage: InvariantStock (2024) and causal-perspective papers report gains over baselines on CN/US data with few details, and the 2026 neuro-symbolic system ARTEMIS shows internal inconsistencies. The most defensible use for CNQ is an environment-invariance penalty with environments defined as oil regimes, plus symbolic distillation of a DL gate into a compact, auditable rule.

### Cited Findings
- Deep symbolic regression (Petersen et al., ICLR 2021) uses an RNN policy trained with risk-seeking policy gradients to generate expressions. AI Feynman (Udrescu & Tegmark, 2020) and PySR (Cranmer, 2023) are related. — [C] [1912.04871](https://arxiv.org/abs/1912.04871); [1905.11481](https://arxiv.org/abs/1905.11481); [2305.01582](https://arxiv.org/abs/2305.01582)
- Invariant risk minimisation (Arjovsky et al., 2019) learns a representation whose optimal classifier is the same across training environments, targeting spurious correlations. — [C] [arXiv 1907.02893](https://arxiv.org/abs/1907.02893)
- Causal representation learning: the framing and its assumptions are set out by Schölkopf et al. (Proc. IEEE 2021). — [C] [arXiv 2102.11107](https://arxiv.org/abs/2102.11107)
- InvariantStock (Cao et al., 2024) has environment-aware and environment-agnostic modules for learning features invariant across market environments. Tested on Chinese and US markets, it is reported to beat baselines in prediction and backtests; the abstract gives no metrics. — [F] [arXiv 2409.00671](https://arxiv.org/abs/2409.00671)
- Related 2024-2025 work: "Causality-Inspired Models for Financial Time Series Forecasting" (2024) and "A Causal Perspective of Stock Prediction Models" (2025). — [F] [2408.09960](https://arxiv.org/html/2408.09960v1); [2503.20987](https://arxiv.org/html/2503.20987v1)
- ARTEMIS's differentiable symbolic bottleneck distils neural-SDE dynamics into sparse closed-form basis functions. The author lists accuracy loss from distillation as a limitation, and the reported results are inconsistent (see §1). — [F] [arXiv 2603.18107](https://arxiv.org/pdf/2603.18107)

### Inferences
- Why chosen: finance has strong regime shift, and IRM-type methods try to keep only the predictors that hold across regimes. For CNQ, natural environments are the oil-price regimes (2020 recovery, 2021 reflation, 2022 spike, 2023 range), each with too few buy events alone but enough daily data.
- Known weakness: IRM's practical gains over ERM are contested in the general ML literature, and it needs several distinct environments. Here there are only 4 years. That literature was not re-fetched this session; flag it as a caveat.
- Gap / new hybrid: (i) an invariance-penalised sequence encoder over the cross-asset panel with year or oil-regime environments, then a GBM or logistic head; (ii) PySR distillation of a DL "slide-risk" score into a 3-5-term formula, giving the project an auditable exit rule that can be stress-tested on July 2021 and May 2024.
- CPU feasibility: IRM penalties add negligible cost. PySR runs on CPU (Julia backend) in minutes to hours for small feature sets.

### Gaps
- No finance paper was found that reports IRM-style or causal methods on a single-stock, event-driven strategy.
- No independent replication of InvariantStock was found.

---

## 6. DL + RL / planning / control (world models, model-based RL, differentiable MPC, deep hedging in learned simulators)

### Takeaway
The project's RL attempts failed largely because the decision data are tiny. The hybrid lesson from the literature is to train the policy in a learned or calibrated simulator (deep hedging, world models, LOB world agents) and to make the policy differentiable through a known structure (differentiable MPC). For CNQ, the simulator has to be able to produce sector slides at a controllable rate, which pure data-fitted generators trained on 2020-2023 will under-represent.

### Cited Findings
- DreamerV3 (Hafner et al., 2023; Nature 2025) learns a recurrent state-space world model and trains actor-critic policies in imagination. It was pitched as robust across domains with fixed hyperparameters. — [C] [arXiv 2301.04104](https://arxiv.org/abs/2301.04104)
- Differentiable MPC (Amos et al., NeurIPS 2018) makes the MPC solver a differentiable layer, so cost or dynamics can be learned end to end with the control structure kept. — [C] [arXiv 1810.13400](https://arxiv.org/abs/1810.13400)
- Deep hedging (Buehler, Gonon, Teichmann & Wood, Quant. Finance 2019) trains hedging policies by gradient descent on a convex risk measure (e.g. CVaR) of terminal P&L over simulated paths. Follow-ups use learned market generators: Wiese et al. on simulating equity option markets (2019) and Quant GANs (2020). — [C] [1802.03042](https://arxiv.org/abs/1802.03042); [1911.01700](https://arxiv.org/abs/1911.01700); [1907.06673](https://arxiv.org/abs/1907.06673)
- Learned market simulators:
  - "World Agent" LOB simulators (Coletta et al., 2022). — [F] [arXiv 2210.09897](https://arxiv.org/abs/2210.09897)
  - Model-based RL for limit order books (2019). — [F] [arXiv 1910.03743](https://arxiv.org/abs/1910.03743)
  - Model-based gym environments for LOB trading (2022). — [F] [arXiv 2209.07823](https://arxiv.org/abs/2209.07823)
  - MarS, a generative-foundation-model market simulation engine (Microsoft, 2024). — [F] [arXiv 2409.07486](https://arxiv.org/abs/2409.07486)
  - All of these are order-book or intraday-microstructure focused.
- Regime-aware DL + RL control (Al Ridhawi et al., 2026): an autoencoder flags anomalous days by reconstruction error and routes them to an "event" transformer, and an SAC controller adapts the routing threshold and blend weights. On 20 S&P 500 stocks (1982-2025) it reports one-day MAPE of 0.59% against 0.80% for the base model and directional accuracy of 72% against 65%. Ablations: removing autoencoder routing raises MAPE by 36%, removing SAC by 15%. Directional accuracy at 72% is unusually high and unreplicated; treat it with caution. — [F] [arXiv 2603.19136](https://arxiv.org/html/2603.19136v2)

### Inferences
- Why chosen: model-free RL needs far more decisions than 34-170. A simulator turns the dense 5-min/daily history (about 100k bars) into unlimited synthetic episodes, and a risk-measure objective such as CVaR of trade P&L directly encodes "no month below -10%".
- Assumption and weakness: the policy is only as good as the simulator's tails. With 2-3 slide episodes in training, a learned generator will reproduce slides rarely. The hybrid therefore needs a structural regime layer (an HMM or jump process from the project's existing work) that can be oversampled or stress-scaled. This is "deep hedging with a regime-switching market generator".
- CPU feasibility: DreamerV3 at default size is GPU-oriented. A small RSSM (latent 32, GRU 128) on daily cross-asset data is feasible on CPU in hours. Deep-hedging-style policy training over 10^4-10^5 simulated 6-day episodes with a small MLP is feasible on CPU. Differentiable MPC with a short horizon (exit timing over 1-6 days) is cheap.
- Gap / new hybrid: an exit and hold policy trained deep-hedging style on CVaR of per-trade return. The simulator is a regime-switching (HMM/jump) model with neural-SDE within-regime dynamics fitted on 2020-2023 sector data, with the slide regime's frequency stressed during training. The entry signal stays with the GBM. No found paper does this for equity swing-trade exits.

### Gaps
- No found finance paper shows world-model RL beating simple baselines at daily or multi-day horizons, out of sample, with costs.
- MarS and World Agent are microstructure simulators; I found none calibrated for multi-day sector co-movement.

---

## 7. DL + extreme value theory and regime models for tail events

### Takeaway
EVT-DL hybrids use a network to output the parameters of a generalised Pareto or GEV distribution, or tail-index-informed quantiles, so the model can extrapolate beyond the observed tail where plain quantile networks plateau. Most evidence is from environmental and insurance data, plus an IMF tail-risk paper. Regime-routing DL (the autoencoder-gated "event" path) is the closest finance analogue to detecting an abnormal sector slide.

### Cited Findings
- Richards & Huser, "Extreme quantile regression with deep learning" (handbook chapter, 2024): empirical quantiles become strongly biased beyond τ = 1 − 1/n, while GPD-based tail estimates have much smaller bias. Neural networks are used to make GPD or GEV parameters depend on high-dimensional covariates. The worked application is European precipitation. — [F] [arXiv 2404.09154](https://arxiv.org/abs/2404.09154)
- IMF Working Paper (May 2024), "Forecasting Tail Risk via Neural Networks with Asymptotic Expansions", combines neural networks with asymptotic tail expansions for financial tail risk; content not read in detail. — [F] [IMF WP 2024](https://www.imf.org/en/publications/wp/issues/2024/05/10/forecasting-tail-risk-via-neural-networks-with-asymptotic-expansions-548841)
- EQRN (Pasche & Engelke, 2022/2024) does neural-network extrapolation of extreme conditional quantiles with GPD tails. — [C] [arXiv 2208.07590](https://arxiv.org/abs/2208.07590)
- Deep learning combined with EVT for multivariate cyber-risk (2021) is an analogous noisy, rare-event domain. — [F] [arXiv 2103.08450](https://arxiv.org/abs/2103.08450)
- "Deep catastrophic-risk-aware reinforcement learning" (arXiv, Oct 2026) was found but not read. — [F] [arXiv 2610.27214](https://arxiv.org/abs/2610.27214)
- Autoencoder-routed regime detection plus an "event" model (2026), see §6. — [F] [arXiv 2603.19136](https://arxiv.org/html/2603.19136v2)

### Inferences
- Why chosen: the CNQ failure is a tail event in multi-day sector return, conditional on a buy having just occurred. EVT gives a principled extrapolation from a threshold such as the 90th percentile of daily sector-drawdown observations, of which there are hundreds in 2020-2023, rather than from the 2-3 labelled slide trades.
- Hybrid design implied: a small network maps the cross-asset state at entry and on day 1-2 to GPD scale and shape for the next-5-day sector maximum drawdown, trained on all days (dense), not only on buy days. It then feeds a conformal-risk-control exit rule (§4).
- Weakness: GPD shape estimation is high-variance. Pooling across XLE, XOP, the six stocks and the oil funds is needed, and the shape should probably be held constant while only the scale is conditioned.
- CPU feasibility: trivial (a small MLP with a GPD likelihood).

### Gaps
- No found paper applies DL-EVT to post-entry sector drawdown in equities or energy.
- I did not find evaluated results for the IMF paper.

---

## 8. Cross-cutting: documented finance successes and gaps relevant to rare multi-day sector slides and few decision events

### Takeaway
Across families, the well-documented successes are large-panel asset pricing (Gu-Kelly-Xiu; Chen-Pelger-Zhu), probabilistic forecasting with global models (DeepAR, ES-RNN, M4), and calibration and hedging in simulators (deep hedging, Bayesian neural SDEs). Single-stock, few-event trading evidence for any hybrid is weak, mostly self-reported abstracts. Three hybrid designs are clearly not yet in the literature and fit the CNQ constraints and CPU budget:
- (A) structure-preserving filters with learned corrections (KalmanNet or a differentiable particle filter) on a CNQ-vs-sector equilibrium plus a slide state;
- (B) dense-trained DL-EVT plus conformal risk control as an exit and abstention gate;
- (C) a CVaR policy trained in a regime-stressed neural-SDE simulator for hold/exit decisions.

### Cited Findings
- GBDTs remain the default winner on small tabular data; cross-family ensembles beat either family. — [F] [TabArena 2506.16791](https://arxiv.org/abs/2506.16791); [C] [Grinsztajn 2207.08815](https://arxiv.org/abs/2207.08815)
- Structure-kept learning (KalmanNet) is explicitly motivated by data efficiency under partial model knowledge. — [F] [2107.10043](https://arxiv.org/abs/2107.10043)
- The deep-kernel GP's advantage concentrated in volatile periods. — [F] [2105.12293](https://arxiv.org/abs/2105.12293)
- EVT is needed beyond the empirical-quantile range. — [F] [2404.09154](https://arxiv.org/abs/2404.09154)
- 2026 regime-routing and neuro-symbolic papers report large gains, but with inconsistencies (ARTEMIS) or unusually high directional accuracy (72%), which calls for skepticism. — [F] [2603.18107](https://arxiv.org/pdf/2603.18107); [2603.19136](https://arxiv.org/html/2603.19136v2)

### Inferences
- The key design principle for the CNQ hybrids is to separate dense learning from sparse decisions. Train the DL or structural component on all days and bars, with targets such as next-k-day sector drawdown, equilibrium residual and regime posterior. Fit only a low-dimensional gate (logistic, a GP, or a conformal threshold) on the 34-170 buy events. This matches every family's success conditions and avoids the failure mode of the project's earlier deep forecasters, which were trained end to end on scarce labels.
- Early slide detection should rely on cross-sectional and sector state (breadth across the 6 stocks, XLE/XOP vs oil-fund divergence, absorption ratio, macro), not on CNQ's own day-2 price. The failure case looks normal in CNQ alone by construction.
- Validation: with 2-3 slide examples, results on July 2021 (in sample) and May 2024 (out of sample) are anecdotes. Simulator-based stress tests (§6) and conformal guarantees (§4) are the only ways to say anything quantitative.
- CPU ranking (most to least feasible): conformal / GP / DL-EVT / TabPFN inference, then KalmanNet / DeepState / small particle filter, then small neural CDE/SDE and a CVaR policy on daily data, then small RSSM world models, then full-size DreamerV3 / TACTiS / neural SDE on 5-min data (impractical).

### Gaps
- I found no study of any hybrid DL model that reports per-trade win rate, monthly hit rates or drawdown-bounded monthly P&L comparable to the project's goals.
- I found no source that quantifies how many slide-type events a model needs to learn early detection.
- Several canonical references [C] were not re-fetched this session (tool budget). Their links are standard, but the numeric details (the M4 margin, the CPZ Sharpe of about 2.6) are from memory and should be checked before quoting.
