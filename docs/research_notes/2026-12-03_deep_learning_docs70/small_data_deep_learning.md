# Deep-Learning Methods for Small, Noisy Datasets and Few Decision Events — and Their Use in Finance (2015–2026)

Scope note for the report writer: the setting is CNQ 5-min trading with ~34 CNQ buy signals (~170 pooled over six oil stocks) in the 2020–2023 training window, ~1,000 daily rows per stock, ~120k 5-min bars per stock, 2 CPU cores, no GPU. Earlier deep models (LSTM, TCN, N-BEATS, N-HiTS, PatchTST, TFT, chart CNNs, TimeGAN) lost to gradient-boosted trees (GBDT). The failure that matters most: a sector crash slide over 2–6 days after a buy, which looks like an ordinary dip on day 2. Only one example of this is in training (July 2021).

Source verification: links marked (verified this session) were opened and read during this research. Other links point to canonical papers (arXiv IDs or proceedings) that are well known in the literature. For those, the method descriptions are standard, but specific numbers were NOT re-checked here and appear only where noted.

---

## Q1. Self-supervised / contrastive pretraining for time series, and pretraining on many related series before fine-tuning on few events

### Takeaway
Self-supervised pretraining (SSL) gives its clearest gains when labels are very scarce and the unlabeled pool is large and similar to the target. That fits this case: about 120k unlabeled 5-min bars per stock times six stocks, against about 170 labeled events. The finance evidence is thin, though. Gains are small (under 1–2 accuracy points), almost always measured as accuracy rather than P&L, and they shrink as labeled data grows. The best large-scale finance study finds that generic pretraining does not transfer, and that what helps is finance-native pretraining built from scratch without look-ahead.

### Cited Findings
**Method origins and design rationale**
- **TS2Vec (Yue et al., AAAI 2022).** It learns a representation for every timestamp. It contrasts hierarchically, at several time scales (by max-pooling), over both time and instance dimensions. Positive pairs come from "contextual consistency": the same timestamp seen in two overlapping random crops with random masking. The authors chose this because jitter, scaling or permutation can break time-series semantics. The encoder is a dilated CNN, small and CPU-friendly. — [arXiv:2106.10466](https://arxiv.org/abs/2106.10466)
- **TS-TCC (Eldele et al., IJCAI 2021).** Two views are made: a weak one (jitter and scale) and a strong one (permutation and jitter). A "temporal contrasting" module predicts one view's future latents from the other view's context, and a "contextual contrasting" loss is added on top. The authors report strong few-label performance. — [arXiv:2106.14112](https://arxiv.org/abs/2106.14112)
- **TNC (Tonekaboni et al., ICLR 2021).** Positives are windows in the same temporal neighborhood, where the neighborhood is defined by an ADF stationarity test. Distant windows are treated as unlabeled, not as negatives (positive-unlabeled learning), because a distant window may share the same regime. The assumption is that the signal is locally stationary, which maps naturally onto regime representations. — [arXiv:2106.00750](https://arxiv.org/abs/2106.00750)
- **CoST (Woo et al., ICLR 2022).** It separates trend and seasonal representations, with a time-domain contrastive loss for trend and a frequency-domain loss for seasonality. The design target is forecasting, not classification. — [arXiv:2202.01575](https://arxiv.org/abs/2202.01575)
- **TF-C (Zhang et al., NeurIPS 2022).** It enforces time–frequency consistency: time-based and frequency-based embeddings of the same sample should lie close together. It was designed explicitly for pretraining on one domain and fine-tuning on another small one. — [arXiv:2206.08496](https://arxiv.org/abs/2206.08496)
- **SimMTM (Dong et al., NeurIPS 2023).** This is masked modeling. Each series is reconstructed from a similarity-weighted combination of several masked copies of itself, which the authors frame as manifold learning. They argue that plain masking destroys temporal semantics. — [arXiv:2302.00861](https://arxiv.org/abs/2302.00861)
- **PatchTST self-supervised mode (Nie et al., ICLR 2023).** It pretrains with masked-patch reconstruction and then fine-tunes. The project already tested supervised PatchTST; the self-supervised variant is a separate design. — [arXiv:2211.14730](https://arxiv.org/abs/2211.14730)
- **Survey.** Zhang et al., "Self-Supervised Learning for Time Series Analysis: Taxonomy, Progress, and Prospects" (TPAMI 2024) sorts methods into generative, contrastive and adversarial families. — [arXiv:2306.10125](https://arxiv.org/abs/2306.10125)

**Contrastive vs. generative when labels are scarce**
- In a controlled comparison of SimCLR and a masked autoencoder (MAE) on HAR wearable data, both with transformer encoders and matched hyperparameters, MAE was much better with 1% labels (F1 0.777 vs 0.618) and with 10% labels (0.879 vs 0.843). SimCLR was slightly better with 100% labels (0.892 vs 0.878). MAE pretraining was also about 25% faster (754 s vs 1,016 s for 200 epochs). On ECG the pattern was inconsistent: SimCLR pretraining gave no boost, while MAE improved F1 by 10.7% at 1% labels. The authors call the results inconsistent and say they need more validation. — [Self-Supervised Learning for Time Series: Contrastive or Generative?, arXiv:2403.09809](https://arxiv.org/pdf/2403.09809) (verified this session)

**Finance evidence on event-conditioned contrastive pretraining (the closest analogue to signal-day decisions)**
- **Contrastive Earnings Transformer (CET), 2024.** It applies CPC/InfoNCE pretraining to minute bars (denoised with a discrete wavelet transform, then an MLP and a Transformer) and fuses an autoencoder embedding of 38 earnings metrics. It then fine-tunes and classifies up/down/hold for the days after an earnings release. The data are 90 S&P 500 stocks (10 per sector), Q4 2020–Q1 2023, about 900 event-days on Day 1. Negatives are drawn from windows at least 5 days before any earnings release, to avoid leakage. — [arXiv:2409.17392](https://arxiv.org/html/2409.17392v1) (verified this session)
  - Results: with 20% of labels, CET reaches 57.74% accuracy against 56.37% for SimCLR. At 50% and 80% of labels, the supervised raw-feature model wins (59.35% and 59.72%). CET degrades less over Days 2–5 (58.52% to 58.04%, while supervised models fall to about 54–55%). — same source.
  - Limitations: only accuracy is reported (no P&L, costs or drawdowns), margins are often under one point with no significance tests, and the sample is small. — same source.
- **"Re(Visiting) Time Series Foundation Models in Finance" (2025).** This study uses daily excess returns for about 94 countries, 1990–2023 (about 2 billion observations), with an expanding window retrained yearly and out-of-sample tests 2001–2023.
  - Off-the-shelf Chronos and TimesFM underperform CatBoost, XGBoost and LightGBM. CatBoost's out-of-sample R² is about −0.10%, against about −1.37% for Chronos-large and −2.80% for TimesFM-500M.
  - Fine-tuning generic checkpoints mostly made models worse.
  - Pretraining from scratch on finance-only data, with no look-ahead, gave the largest gains. Chronos-small trained from scratch, plus financial factors and synthetic data, reached a long-short Sharpe of 6.78 against 6.46 for CatBoost in the same window (no transaction costs).
  - The authors conclude that "generic time-series pre-training doesn't transfer directly to finance" and that finance-native pretraining plus data scaling are essential. — [arXiv:2511.18578](https://arxiv.org/html/2511.18578v1) (verified this session)
- **Other 2026 evaluations found but not read:**
  - "Pretrained Time-Series Foundation Models for Financial Return Forecasting" — [arXiv:2606.27100](https://arxiv.org/pdf/2606.27100)
  - "Do Time-Series Foundation Models Forecast Index-Futures Returns? A Preregistered Evaluation" — [arXiv:2611.12141](https://arxiv.org/pdf/2611.12141)
  - "Kronos: A Foundation Model for the Language of Financial Markets," pretrained on tokenized OHLCV K-lines — [arXiv:2508.02739](https://arxiv.org/pdf/2508.02739)
- **Cross-asset contrastive embeddings.** "Contrastive Learning of Asset Embeddings" (2024) learns asset embeddings from return similarity. It is relevant for pooling peers (the six oil stocks, XLE, XOP). — [arXiv:2407.18645](https://arxiv.org/html/2407.18645v1) (search result only, not read)

**CPU feasibility**
- TS2Vec, TS-TCC and CET-style encoders are small: dilated CNNs or 1–2-layer transformers. Pretraining on about 720k 5-min bars (6 stocks × 120k) in windows of 64–128 bars is plausible on 2 cores in hours. This is inferred from the architecture sizes, not benchmarked here. The MAE vs SimCLR timing above (about 750–1,000 s for 200 epochs on HAR) shows the order of magnitude.

### Inferences
- **The label/unlabel ratio suits SSL.** 170 labels against about 720k unlabeled 5-min bars is the "1% labels" regime where SSL helps most in the literature. The generative/masked flavour (MAE, SimMTM) has the best small-label evidence.
- **CET is the closest published template.** It does event-anchored contrastive pretraining with a frozen encoder and a small head. A CNQ version would anchor on signal days and fuse daily peer, ETF and macro context, the way CET fuses earnings metrics. But CET's edge over supervised models disappears once labels exceed a few hundred, so with about 170 labels any edge will be small.
- **Why the July-2021 problem is out of SSL's reach.** SSL learns typical structure. A 2–6-day sector slide that looks like a normal dip on day 2 is, by construction, hard to separate in a representation trained mostly on normal days. SSL embeddings are better used as inputs to a novelty or density score (see Q6) than as direct classifiers.
- **Where the transfer gain comes from.** The finance foundation-model study says gains come from finance-native pretraining with look-ahead control. For CNQ, that points to pretraining on pooled oil, energy and macro intraday data before 2024 rather than on generic Chronos/TimesFM weights.

### Gaps
- No published study found that evaluates TS2Vec, TS-TCC, TNC, CoST, TF-C or SimMTM on intraday single-stock trading P&L with fewer than 200 labeled events.
- No public evidence found on whether SSL embeddings separate crash-onset days from recoverable-dip days in commodity equities.
- The two 2026 foundation-model evaluations (2606.27100, 2611.12141) and Kronos were not read, so their conclusions are not reported.

---

## Q2. Meta-learning and few-shot forecasting

### Takeaway
Meta-learning assumes many related tasks drawn from one distribution. In finance, the documented gains are modest and inconsistent, and no paper found tests them on crisis or rare regimes. The most useful idea for CNQ is the conditional/attentive neural process, which treats a set of past signal events as context and conditions on it, along with episodic training over the six stocks × months. This is more promising than MAML as such.

### Cited Findings
**Method origins**
- **MAML (Finn et al., ICML 2017).** It learns an initialization from which a few gradient steps adapt the model to a new task. It is model-agnostic, but needs second-order gradients (or a first-order approximation) and many training tasks. — [arXiv:1703.03400](https://arxiv.org/abs/1703.03400)
- **Reptile (Nichol et al., 2018).** A first-order alternative to MAML that moves the initialization toward weights adapted per task. It is cheaper and CPU-friendly. — [arXiv:1803.02999](https://arxiv.org/abs/1803.02999)
- **Prototypical Networks (Snell et al., NeurIPS 2017).** They classify by distance to the mean embedding of each class in a support set. The inductive bias is simple and works well when examples are very few. — [arXiv:1703.05175](https://arxiv.org/abs/1703.05175)
- **Neural process family:**
  - Conditional Neural Processes (Garnelo et al., ICML 2018) — [arXiv:1807.01613](https://arxiv.org/abs/1807.01613)
  - Neural Processes (Garnelo et al., 2018) — [arXiv:1807.01622](https://arxiv.org/abs/1807.01622)
  - Attentive Neural Processes (Kim et al., ICLR 2019) — [arXiv:1901.05761](https://arxiv.org/abs/1901.05761)
  - Together they learn a map from a context set to a predictive distribution, so the predictions carry uncertainty.
- **Meta-learning for zero-shot forecasting (Oreshkin et al., AAAI 2021).** N-BEATS trained on a large source set (M4) transfers zero-shot to other datasets. The authors frame N-BEATS' residual stacks as performing meta-learning. — [arXiv:2002.02887](https://arxiv.org/abs/2002.02887)

**Finance evidence**
- **"Adapting to the Unknown: Robust Meta-Learning for Zero-Shot Financial Time Series Forecasting" (2025).** It uses MAML with a GRU, LSTM or TCN encoder. Tasks are built by clustering embeddings (random projections then k-means), giving intra-cluster tasks, inter-cluster tasks, and "hard" tasks from the two most distant clusters. Data are S&P 500 stocks with a 60/20/20 ticker split. Results:
  - The method was best on all metrics only with GRU. With LSTM and TCN, baselines (DTW or Euclidean clustering) sometimes won.
  - The authors concede it "may not consistently outperform all baselines across every metric and architecture."
  - The crisis-robustness motivation (Black Monday, LTCM, COVID) is never tested; the 2023 test year was a calm bull market.
  — [arXiv:2504.09664](https://arxiv.org/html/2504.09664v2) (verified this session)
- **Earlier work.** "Short-Term Stock Price-Trend Prediction Using Meta-Learning" (2021) applies meta-learning to stock trend classification. — [arXiv:2105.13599](https://arxiv.org/pdf/2105.13599) (search result only, not read)

### Inferences
- **Few-shot fine-tuning of foundation models carries risk.** In the finance study above (Q1), fine-tuning generic checkpoints usually hurt. That is direct evidence of overfitting when adapting large models on small finance data.
- **Task construction is the key design choice and the gap.** The 2025 paper builds tasks by unsupervised clustering, not by the decision event. An event-episodic setup fits CNQ better: each episode is a support set of past signal days (pooled over six stocks) and a query of new signal days. The "hard task" idea (most distant clusters) is a natural way to simulate regime shift, for example 2020 COVID recovery days as support and 2022 commodity-peak days as query.
- **Neural processes on CPU.** With a context of about 170 events × tens of features, CNP/ANP models are tiny and trainable in minutes on 2 cores. Their predictive variance is a built-in abstention signal.

### Gaps
- No study found that applies neural processes or ProtoNets to signal-day trade outcomes in equities.
- No meta-learning paper in finance found that evaluates performance in crash or regime-shift months.
- "Few-shot TSFM fine-tuning" evidence specific to finance was found only as the negative result in 2511.18578. Studies of parameter-efficient fine-tuning (LoRA, linear probing) of TSFMs on financial data were not found or read.

---

## Q3. Tabular deep learning for small data: TabPFN v1/v2/2.5, FT-Transformer, SAINT, TabM, TabR, and benchmarks against GBDT

### Takeaway
This is the strongest documented case where deep learning beats GBDT on small data. TabPFN v2 (Nature, January 2025) and its successors win on datasets up to about 10k rows (2.5: up to 50k) in a single forward pass, and TabArena (2025) confirms TabPFNv2 leads its small-data subset "by a large margin." For roughly 170–1,000 rows of event features, TabPFN is the most evidence-backed deep model to try. Caveats: the 2.5 license is non-commercial, CPU inference is feasible at this size, and its prior assumes i.i.d. rows, which financial time series violate.

### Cited Findings
**Benchmarks: deep learning vs GBDT**
- **Grinsztajn et al., NeurIPS 2022.** Tree models beat deep learning on medium tabular data (about 10k rows). Reasons given: NNs are biased toward overly smooth functions, are hurt by uninformative features, and are rotation-invariant where the data are not. — [arXiv:2207.08815](https://arxiv.org/abs/2207.08815)
- **McElfresh et al., NeurIPS 2023.** Across 176 datasets, the GBDT-vs-NN gap is often smaller than the gain from light hyperparameter tuning. TabPFN did especially well on small datasets. — [arXiv:2305.02997](https://arxiv.org/abs/2305.02997)
- **TabArena (2025, living benchmark):**
  - Under conventional tuning, CatBoost ranks first.
  - With post-hoc ensembling, the top three are TabM, LightGBM and RealMLP. Each would rank below CatBoost without ensembling.
  - On the TabPFNv2-compatible subset (33 datasets, ≤10k rows, ≤500 features), TabPFNv2 "outperforms related approaches by a large margin" and, tuned and ensembled, beats AutoGluon.
  - RealMLP beats GBDTs only after an ensemble of 25 or more configurations. ModernNCA and RealMLP are flagged as likely to overfit the validation set.
  - The authors call GBDT-versus-deep-learning a "false dichotomy": cross-family ensembles beat every single model.
  — [arXiv:2506.16791](https://arxiv.org/html/2506.16791v4) (verified this session)

**TabPFN line**
- **TabPFN v1 (Hollmann et al., ICLR 2023).** A prior-fitted transformer meta-trained on synthetic datasets from a prior over structural causal models and Bayesian NNs. It does Bayesian inference in context in one forward pass. Classification only, ≤1,000 rows, ≤100 features. — [arXiv:2207.01848](https://arxiv.org/abs/2207.01848)
- **TabPFN v2 (Hollmann et al., Nature 2025, "Accurate predictions on small data with a tabular foundation model").** Trained purely on synthetic data and applied by in-context learning. Designed for up to about 10k rows and 500 features. Handles categorical features, missing values and outliers. — [PubMed 39780007](https://pubmed.ncbi.nlm.nih.gov/39780007/); details via [TabPFN-2.5 report, arXiv:2511.08667](https://arxiv.org/html/2511.08667v2) (verified this session)
- **TabPFN-2.5 (November 2025).**
  - Scale: recommended limits of 50k rows and 2k features.
  - Wins: the default model won 100% of small-to-medium classification datasets against default XGBoost. On TabArena-Lite it beats tuned XGBoost and CatBoost, and matches AutoGluon 1.4 on classification.
  - CPU route: a proprietary distillation engine turns it into a dataset-specific MLP or tree ensemble for fast inference.
  - License: TABPFN-2.5 License v1.0 is **non-commercial**. Production or revenue use needs an enterprise license or the API.
  - Finance: only 3 public finance use cases (actuarial pricing, insurance cross-selling).
  — [arXiv:2511.08667](https://arxiv.org/html/2511.08667v2) (verified this session)
- **Later reports found but not read:** TabPFN-3 — [arXiv:2605.13986](https://arxiv.org/pdf/2605.13986); TabPFN-3.5 — [arXiv:2609.17895](https://arxiv.org/pdf/2609.17895).
- **Analysis paper:** "A Closer Look at TabPFN v2: Strength, Limitation, and Extension" (2025). — [arXiv:2502.17361](https://arxiv.org/html/2502.17361v1) (search result only, not read)

**TabPFN in time series and imbalanced finance**
- **TabPFN-TS (2025).** It recasts forecasting as tabular regression with TabPFN-v2, using a time index, calendar features and FFT-derived seasonal sine/cosine features. Lags are deliberately excluded. The model has about 11M parameters.
  - Results: it ranks close behind TiRex, Toto and Moirai-2 on GIFT-Eval and matches TimesFM-2.0 and Chronos-Bolt. It is best overall on fev-bench tasks with known future covariates.
  - Limitations: it cannot extrapolate trends beyond the observed range and needs future covariate values.
  — [arXiv:2501.02945](https://arxiv.org/html/2501.02945v4) (verified this session); repo [PriorLabs/tabpfn-time-series](https://github.com/PriorLabs/tabpfn-time-series)
- **V4FinBench (2026), corporate distress prediction.** About 1.1M firm-years with 0.19–0.36% positives.
  - TabPFN v2, fine-tuned with prototype undersampling to build the context, matched or beat gradient boosting on ROC-AUC at every horizon and on F1 from h=2 onward. Prototype undersampling beat random undersampling and no resampling.
  - A QLoRA Llama-3-8B trailed XGBoost badly (ROC-AUC 0.825 vs 0.995 at h=0).
  - Fine-tuning TabPFN on V4 data then transferring raised ROC-AUC on an American bankruptcy dataset from 0.818 to 0.842.
  — [arXiv:2605.10896](https://arxiv.org/html/2605.10896v1) (verified this session)
- **Credit risk.** "Tabular Foundation Models for Credit Risk Prediction: A Dedicated Review and Empirical Comparison" (2026). — [arXiv:2605.18147](https://arxiv.org/pdf/2605.18147) (search result only, not read)

**Other tabular deep-learning architectures**
- **FT-Transformer (Gorishniy et al., NeurIPS 2021).** Tokenizes each feature and applies a transformer. It is a strong deep baseline but usually does not beat GBDT. — [arXiv:2106.11959](https://arxiv.org/abs/2106.11959)
- **SAINT (Somepalli et al., 2021).** Attends both across features and across rows (intersample attention), with contrastive pretraining. — [arXiv:2106.01342](https://arxiv.org/abs/2106.01342)
- **TabR (Gorishniy et al., ICLR 2024).** A retrieval-augmented MLP that attends to labeled nearest neighbours from the training set. — [arXiv:2307.14338](https://arxiv.org/abs/2307.14338)
- **TabM (Gorishniy et al., ICLR 2025).** One MLP efficiently imitates an ensemble of MLPs (BatchEnsemble-style shared weights with per-member adapters). Top-3 in TabArena with ensembling. — [arXiv:2410.24210](https://arxiv.org/abs/2410.24210); TabArena result as above.
- **TabICL (Qu et al., 2025).** An in-context tabular foundation model in the spirit of TabPFN, built to scale to more rows; evaluated in TabArena on 36 classification datasets. — [arXiv:2502.05564](https://arxiv.org/abs/2502.05564); TabArena mention verified.

### Inferences
- **Why TabPFN fits the CNQ data shape.** About 170 pooled signal events × 20–200 engineered features is squarely in TabPFN v1/v2's sweet spot, where its Bayesian-averaging prior regularizes better than tuned GBDT. CPU inference at about 170–1,000 context rows is light. This is inferred from the model sizes and the 2.5 report's CPU distillation note; no CPU timings were checked here.
- **The i.i.d. mismatch.** TabPFN's synthetic prior produces i.i.d. rows from a structural causal model (SCM). Event rows from overlapping weeks and correlated peers are not i.i.d., and the test distribution shifts (2024–2026). A research gap a new design could exploit is a finance-specific prior: synthetic event datasets with regime switches and sector-crash clusters, the way Real-TabPFN-2.5 fine-tuned on real data and V4FinBench fine-tuned on domain data.
- **Context construction matters for rare events.** V4FinBench found that how the in-context set is built (prototype undersampling) mattered for rare positives. For CNQ, the context set could be curated to keep the July-2021 slide and nearby-dip examples.
- **Ensembling is the dominant lesson from TabArena.** TabM (an implicit ensemble) and cross-family ensembles beat single models. A GBDT + TabPFN + TabM blend is the documented best practice, not deep learning replacing GBDT.

### Gaps
- No peer-reviewed study found that evaluates TabPFN on stock-level trade-signal classification with about 100–500 events and reports P&L.
- Licensing for TabPFN v2 (as opposed to 2.5) was not verified this session.
- TabPFN-3 and 3.5 claims were not read.

---

## Q4. Uncertainty-aware deep learning and calibration on small data

### Takeaway
On small data, uncertainty methods are most useful for abstention: skip trades the model is unsure about. Deep ensembles are the most robust under dataset shift. Conformal methods give distribution-free coverage but rely on exchangeability, which crash months violate, so adaptive or rolling conformal variants are needed. None of these methods will flag a novel crash it has never seen unless the inputs themselves look out-of-distribution (see Q6).

### Cited Findings
- **Deep Ensembles (Lakshminarayanan et al., NeurIPS 2017).** Train several randomly initialized networks, optionally with adversarial training and a proper scoring rule. Simple, parallelizable, good calibration. — [arXiv:1612.01474](https://arxiv.org/abs/1612.01474)
- **MC Dropout (Gal & Ghahramani, ICML 2016).** Dropout at test time approximates variational Bayesian inference. Almost free, but often under-estimates uncertainty. — [arXiv:1506.02142](https://arxiv.org/abs/1506.02142)
- **SWAG (Maddox et al., NeurIPS 2019).** Fits a Gaussian over SGD iterates, giving a cheap approximate posterior. — [arXiv:1902.02476](https://arxiv.org/abs/1902.02476)
- **Calibration under shift (Ovadia et al., NeurIPS 2019).** A large benchmark showing calibration of all methods degrades under dataset shift, with deep ensembles the most robust. — [arXiv:1906.02530](https://arxiv.org/abs/1906.02530)
- **Temperature scaling (Guo et al., ICML 2017).** Modern NNs are overconfident; one-parameter temperature scaling fixes much of this on a held-out set. — [arXiv:1706.04599](https://arxiv.org/abs/1706.04599)
- **Evidential deep learning:**
  - Evidential classification (Sensoy et al., NeurIPS 2018): predicts Dirichlet parameters, giving uncertainty in one pass. — [arXiv:1806.01768](https://arxiv.org/abs/1806.01768)
  - Deep Evidential Regression (Amini et al., NeurIPS 2020): predicts Normal-Inverse-Gamma parameters. — [arXiv:1910.02600](https://arxiv.org/abs/1910.02600)
  - Critique (Meinert et al., AAAI 2023): the uncertainty in evidential regression is not well-founded theoretically and works better as a heuristic. — [arXiv:2205.10060](https://arxiv.org/abs/2205.10060)
- **Conformal methods for time series:**
  - Adaptive Conformal Inference (ACI, Gibbs & Candès, NeurIPS 2021): updates the miscoverage level online to hold long-run coverage under shift. — [arXiv:2106.00170](https://arxiv.org/abs/2106.00170)
  - EnbPI (Xu & Xie, ICML 2021): ensemble-based conformal intervals for time series. — [arXiv:2010.09107](https://arxiv.org/abs/2010.09107)
- **Temporal Conformal Prediction (2025), finance.** Rolling-window split-conformal on quantile regressors plus a Robbins-Monro threshold update, tested on daily S&P 500, Bitcoin and gold.
  - TCP reaches near-nominal 95% coverage, while ACI stays under-covered in full-sample backtests. Raw quantile regression is materially under-calibrated.
  - Intervals widen during March 2020.
  - No trading or abstention results.
  — [arXiv:2507.05470](https://arxiv.org/html/2507.05470v5) (verified this session)
- **Selective/abstaining forecasting.** "FinAbstain: Uncertainty-Calibrated Multimodal RAG for Selective Financial Forecasting" (2026) exists — [arXiv:2607.24875](https://arxiv.org/pdf/2607.24875) (search result only, not read).

### Inferences
- **Calibration data are too few for a split.** With about 34 CNQ events per window, a separate calibration split is tiny. Cross-conformal or jackknife+ over pooled events (about 170), or ensemble out-of-bag residuals (EnbPI-style), are better uses of the data.
- **Ensembles are cheap enough on CPU.** Ensembles of 5–20 small MLPs, or a TabM implicit ensemble, train in minutes on 2 cores. Ensemble disagreement plus a conformal filter is a reasonable trade/no-trade gate to lift win rate toward the 75% goal at the cost of fewer trades. That trade-off has to be checked against the monthly-trade goals.
- **No method foresees an unseen crash.** For the July-2021-type slide, these methods widen intervals only if the day-2 inputs differ from the calibration distribution. Pairing them with explicit sector/macro shift features or OOD scores is necessary.

### Gaps
- No paper found that evaluates deep ensembles, SWAG or conformal abstention on an event-driven equity strategy with fewer than 200 trades, reporting win rate and monthly P&L.
- No evidence found on calibration quality with fewer than 50 calibration points in financial classification.

---

## Q5. Data augmentation and simulation for financial deep learning

### Takeaway
Simple augmentation (window slicing, jitter, magnitude warping, mixup, block bootstrap) is cheap and standard. Generative augmentation (TimeGAN, Quant GANs, Sig-W GANs, diffusion) mostly targets realism of stylized facts. Little evidence shows it improves downstream predictors, and plain GANs badly misrepresent tails and drawdowns. Synthetic-prior pretraining (TabPFN, ForecastPFN, Chronos's KernelSynth) is the most successful "simulation" idea. In finance, the 2025 foundation-model study found synthetic data plus factors helped a finance-pretrained Chronos close the gap with CatBoost.

### Cited Findings
- **Surveys:**
  - Iwana & Uchida, "An empirical survey of data augmentation for time series classification with neural networks" (PLOS ONE 2021). Benchmarks jitter, scaling, rotation, permutation, magnitude/time warping, window slicing/warping, and pattern-mixing methods; gains vary strongly by dataset. — [arXiv:2007.15951](https://arxiv.org/abs/2007.15951)
  - Wen et al., "Time Series Data Augmentation for Deep Learning: A Survey" (IJCAI 2021). — [arXiv:2002.12478](https://arxiv.org/abs/2002.12478)
- **Mixup (Zhang et al., ICLR 2018).** Convex combinations of inputs and labels; a regularizer that can be applied to time series. — [arXiv:1710.09412](https://arxiv.org/abs/1710.09412)
- **TimeGAN (Yoon et al., NeurIPS 2019).** Combines adversarial and supervised step-ahead losses in a learned embedding space. — [NeurIPS proceedings](https://papers.nips.cc/paper/2019/hash/c9efe5f26cd17ba6216bbe2a7d26d490-Abstract.html)
- **Quant GANs (Wiese et al., Quantitative Finance 2020).** Temporal-convolution generators designed to reproduce heavy tails, volatility clustering and the leverage effect of S&P 500 returns. — [arXiv:1907.06673](https://arxiv.org/abs/1907.06673)
- **Sig-Wasserstein GANs (Ni et al., 2021).** Replace the discriminator with a signature-based Wasserstein metric, making training more stable and cheaper. — [arXiv:2111.01207](https://arxiv.org/abs/2111.01207)
- **Stylized-facts evaluation (2026).**
  - A standard GAN and WGAN-GP "often appear visually consistent while failing to preserve structural statistics." On synthetic Shanghai-index paths they give momentum backtests with annualized returns above 2000% and max drawdowns of 110–148%, against 9.5% max drawdown on real data.
  - The tail-index gap was 0.26 for the standard GAN, against 0.015 for the stylized-facts-aligned GAN.
  - No test of training predictors on synthetic data.
  — [Beyond Visual Realism, arXiv:2601.12990](https://arxiv.org/html/2601.12990v1) (verified this session)
- **Related evaluations (not read):** "Can GANs Learn the Stylized Facts of Financial Time Series?" (2024) — [arXiv:2410.09850](https://arxiv.org/html/2410.09850v1); "Evaluating generative models for synthetic financial data" (2025) — [arXiv:2512.21791](https://arxiv.org/html/2512.21791v1).
- **Synthetic pretraining:**
  - ForecastPFN (Dooley et al., NeurIPS 2023): a zero-shot forecaster trained only on synthetic series from a designed prior (trend, seasonality, noise). — [arXiv:2311.01933](https://arxiv.org/abs/2311.01933)
  - Chronos (Ansari et al., 2024): augments pretraining with TSMixup and synthetic KernelSynth (Gaussian-process) series. — [arXiv:2403.07815](https://arxiv.org/abs/2403.07815)
  - The TabPFN family is trained entirely on synthetic SCM data (Q3).
- **In finance:** Chronos-small pretrained from scratch with financial factors and synthetic data reached a Sharpe of 6.78 against 6.46 for CatBoost. — [arXiv:2511.18578](https://arxiv.org/html/2511.18578v1) (verified this session)

### Inferences
- **The project's TimeGAN failure fits the literature.** Generators fit to 2020–2023 cannot produce crash structures they have seen once. Augmenting rare crash events works better by explicit scenario simulation: regime-switching or jump-diffusion paths for the sector factor, with CNQ driven via beta to XLE/XOP and oil. The result is a family of "slide after buy" episodes with known labels.
- **A synthetic event prior for TabPFN.** Simulate many small event datasets where crash months are generated by a known mechanism (oil shock, sector de-risking, macro move), meta-train or fine-tune a PFN on them, then apply it in-context to the CNQ events. This is ForecastPFN/TabPFN logic aimed at the specific failure.
- **Block bootstrap of whole months/weeks.** It preserves cross-asset dependence and is the cheapest augmentation for pooled-stock event sets. It cannot create new crash types.

### Gaps
- No study found showing generative augmentation (diffusion, Quant GAN, Sig-W GAN) improves out-of-sample trading P&L of a downstream classifier on equity data.
- No published finance-specific PFN prior for event classification was found.

---

## Q6. Rare-event / imbalanced-learning deep learning and anomaly/novelty detection for unusual regimes

### Takeaway
Re-weighting losses (focal, class-balanced, LDAM) helps when there are dozens or more minority examples, not one. With one labeled crash slide, the realistic options are (a) semi-supervised anomaly detection that uses mostly normal data plus one or a few labeled anomalies (Deep SAD), and (b) cross-asset co-movement or reconstruction indicators that flag when sector structure departs from normal. The latter has finance evidence at 5-min to 1-hour horizons. Density-based OOD with normalizing flows is known to be unreliable.

### Cited Findings
- **Focal loss (Lin et al., ICCV 2017).** Down-weights easy examples so training focuses on hard ones; built for extreme foreground/background imbalance in detection. — [arXiv:1708.02002](https://arxiv.org/abs/1708.02002)
- **Class-balanced loss (Cui et al., CVPR 2019).** Re-weights classes by an "effective number of samples." — [arXiv:1901.05555](https://arxiv.org/abs/1901.05555)
- **LDAM (Cao et al., NeurIPS 2019).** Label-distribution-aware margins with deferred re-weighting. — [arXiv:1906.07413](https://arxiv.org/abs/1906.07413)
- **Deep SVDD (Ruff et al., ICML 2018).** Maps normal data into a minimal hypersphere; distance from the centre is the anomaly score. Assumes the training data are mostly normal. — [PMLR v80](https://proceedings.mlr.press/v80/ruff18a.html)
- **Deep SAD (Ruff et al., ICLR 2020).** Extends Deep SVDD to use a few labeled anomalies, pushing them away from the centre. Directly suited to "one known crash plus many normal days." — [arXiv:1906.02694](https://arxiv.org/abs/1906.02694)
- **ADBench (Han et al., NeurIPS 2022).** Across 57 datasets, no unsupervised detector dominates, and semi-supervised methods with even a few labels beat unsupervised ones. — [arXiv:2206.09426](https://arxiv.org/abs/2206.09426)
- **Limits of deep generative OOD:**
  - Nalisnick et al., "Do Deep Generative Models Know What They Don't Know?" (ICLR 2019): flows and VAEs can assign higher likelihood to OOD data. — [arXiv:1810.09136](https://arxiv.org/abs/1810.09136)
  - Kirichenko et al., "Why Normalizing Flows Fail to Detect Out-of-Distribution Data" (NeurIPS 2020). — [arXiv:2006.08545](https://arxiv.org/abs/2006.08545)
- **Finance evidence: Autoencoder Reconstruction Ratio (ARR).**
  - Method: a sparse denoising autoencoder on 11 US sector indices (intraday CRSP, 2012–2019), with the latent size set to one-fifth of the number of assets. The ARR is the normalized reconstruction error; under linear Gaussian assumptions it equals 1 minus the PCA Absorption Ratio.
  - Out of sample (2016–2019), the autoencoder reconstructed better than PCA (R² 0.461 vs 0.340).
  - Low ARR coincided with higher volatility and larger drawdowns, and the 5-min ARR dipped shortly before large drawdowns (August 2015, early 2018).
  - Adding ARR improved crash-prediction AUROC at short horizons (linear model at 1 hour: 0.570 to 0.629, significant at 99%), but hurt at 1-day and 1-week horizons.
  - The drawdown analysis is described as largely exploratory and in-sample.
  — [arXiv:2002.02008](https://arxiv.org/pdf/2002.02008) (verified this session)
- **Regime-gating example (not read).** "Adaptive Regime-Aware Stock Price Prediction Using Autoencoder-Gated Dual Node Transformers with RL Control" (2026) uses autoencoder reconstruction to gate regimes. — [arXiv:2603.19136](https://arxiv.org/html/2603.19136v2)
- **Imbalance via context construction in a foundation model** (V4FinBench prototype undersampling): see Q3. — [arXiv:2605.10896](https://arxiv.org/html/2605.10896v1) (verified this session)

### Inferences
- **The ARR maps naturally onto the July-2021 failure mode.** A sector crash is a co-movement event (peers, XLE/XOP and oil all falling together). An autoencoder or cross-asset reconstruction score on the 6 peers + 2 ETFs + oil funds, computed on 5-min bars during days 1–2 after a buy, is a direct, CPU-cheap "this dip is not idiosyncratic" signal. The ARR evidence is strongest at intraday horizons, which matches the 5-min setting.
- **Deep SAD with one labeled anomaly.** Train Deep SAD on pooled post-buy windows, using the July-2021 slide (and possibly the 2020 COVID crash, if it falls in the July-2020 start window) as labeled anomalies. This is the documented route for very few labels. Treat the score as an exit/stop-tightening trigger, not an entry filter.
- **Avoid flow likelihoods as the sole regime detector.** Given the documented OOD failures, prefer reconstruction-, distance- or co-movement-based scores, ideally on SSL embeddings (Q1).

### Gaps
- No study found that evaluates Deep SVDD, Deep SAD or flow-based detectors as early-exit triggers for long equity trades in commodity sectors.
- No public paper found that measures day-2 separability of crash-onset vs recoverable dips.

---

## Q7. Which methods have documented success in finance with small samples, and what gaps remain for event-conditioned (signal-day) decisions

### Takeaway
Documented finance successes with small or rare-label data are few. The best supported are:
1. Tabular foundation models (TabPFN) on imbalanced finance tables, matching or beating GBDT.
2. Finance-native pretraining with synthetic data, matching CatBoost on large daily panels.
3. Event-anchored contrastive pretraining (CET), which gives small accuracy gains at low label counts.
4. Autoencoder co-movement indicators that improve short-horizon crash prediction.

Nothing found tests any deep method on fewer than 200 signal-day trades with P&L, win rate or monthly-consistency metrics. That is the main open gap.

### Cited Findings
- GBDT remains the default to beat on finance panels. CatBoost had the best out-of-sample R² among all models in the 94-country study; tree ensembles beat linear models and NNs. — [arXiv:2511.18578](https://arxiv.org/html/2511.18578v1) (verified this session)
- TabPFN v2, fine-tuned with good context construction, matched or beat GBDT on rare-positive distress prediction and transferred across countries. — [arXiv:2605.10896](https://arxiv.org/html/2605.10896v1) (verified this session)
- TabArena: deep models win only with heavy ensembling; TabPFNv2 dominates the ≤10k-row subset. — [arXiv:2506.16791](https://arxiv.org/html/2506.16791v4) (verified this session)
- Event-conditioned contrastive pretraining (CET) beats other SSL methods at 20% labels, but loses to supervised models at larger label fractions. Reported as accuracy only. — [arXiv:2409.17392](https://arxiv.org/html/2409.17392v1) (verified this session)
- Meta-learning in finance: inconsistent gains; crisis claims untested. — [arXiv:2504.09664](https://arxiv.org/html/2504.09664v2) (verified this session)
- ARR improved short-horizon crash AUROC; benefits do not extend to day or week horizons. — [arXiv:2002.02008](https://arxiv.org/pdf/2002.02008) (verified this session)
- Generative GAN augmentation can badly distort tails and drawdowns. — [arXiv:2601.12990](https://arxiv.org/html/2601.12990v1) (verified this session)

### Inferences (design gaps a new CNQ model could exploit)
1. **Event-episodic in-context learner.** A TabPFN, neural process or ProtoNet whose context is past signal-day events pooled over six oil stocks, with features from the day-0 to day-2 path plus peer, ETF and macro state. Documented: TabPFN on small imbalanced finance tables. Not documented: signal-day trade outcomes.
2. **Finance-specific synthetic prior.** Meta-train a small PFN on simulated event datasets that include sector-crash regimes (regime-switching or jump processes for the oil sector factor). This targets the "only one crash in training" problem, which real data cannot fix. ForecastPFN, TabPFN and the 94-country study (where synthetic data helped) support the principle.
3. **SSL encoder on pooled 5-min bars plus a tiny head.** Masked/MAE-style pretraining is better with few labels. Event-anchored negatives follow CET. Pretrain only on data before 2024 to avoid look-ahead, the lesson of 2511.18578.
4. **Cross-asset reconstruction / Deep SAD exit gate.** A co-movement anomaly score over peers, ETFs and oil on 5-min bars during days 1–2 after a buy. It aims at the main failure and has intraday finance evidence (ARR).
5. **Ensemble plus conformal abstention.** A TabM or deep-ensemble disagreement gate with adaptive conformal thresholds, to trade fewer but better signals toward the 75% win-rate goal. Ovadia et al. support ensembles under shift; ACI/TCP support adaptive coverage.
6. **Blend with GBDT, not replace it.** TabArena shows cross-family ensembles beat every single model, so the deep models should be judged by what they add to GBDT.
- **CPU summary.** All six ideas above are feasible on 2 cores:
  - TabPFN inference at fewer than 1,000 rows
  - CNP/ANP, ProtoNets and TabM: minutes
  - Small dilated-CNN or 2-layer transformer SSL encoders on about 720k bars: hours
  - Autoencoders on about 10–15 series: minutes
  - Large foundation-model fine-tuning (Chronos-large, TimesFM-500M) is impractical, and evidence says it hurts anyway.
  These are estimates from model sizes, not benchmarked.

### Gaps
- No study found that reports P&L, win rate or monthly-consistency metrics for any deep method on fewer than 200 event-conditioned trades in a single stock or sector.
- No study found on deep models detecting multi-day sector slides that look normal on day 2. Evidence is limited to short-horizon (≤1 hour) crash AUROC from co-movement indicators.
- Finance-specific evidence for TabM, TabR, SAINT and FT-Transformer was not found.
- The 2026 papers found but not read (TabPFN-3/3.5, 2606.27100, 2611.12141, Kronos, FinAbstain, credit-risk TFM review) may change the picture and should be checked if time permits.
