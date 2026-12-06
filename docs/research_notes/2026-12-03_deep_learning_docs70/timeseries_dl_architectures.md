# Deep-Learning Architectures for Time-Series Forecasting and Their Evidence in Finance (2017-2026)

Scope note: the facts below come from primary papers (arXiv / journal / official repos) located in this research session, plus well-known primary papers cited by their canonical arXiv/DOI links. Numbers marked "reported" are the authors' own claims. Lines under "Inferences" are my reasoning about the CNQ project (one stock, 5-min bars + daily peers/macro, ~34 monthly signals in 2020-2023, crash months as the binding problem), not sourced facts.

---

## 1. Transformers for time series (Informer, Autoformer, FEDformer, PatchTST, iTransformer, Crossformer, TimesNet) and the DLinear critique

### Takeaway
The 2020-2022 "long-sequence" Transformers (Informer, Autoformer, FEDformer) were built for smooth, strongly periodic data (electricity, traffic, weather) and were beaten by a one-layer linear model (DLinear, 2022); the designs that survived (PatchTST, iTransformer, TSMixer-style MLPs) did so by adding patching, per-series normalization and channel handling rather than better attention. None of them were designed for, or shown to work on, near-white-noise return series. On the one financial dataset in the standard benchmark (Exchange-Rate), a "repeat the last value" baseline beat the Transformers.

### Cited Findings
**Development line and design rationale**
- **Informer (Zhou et al., AAAI 2021 best paper)**: targets "long sequence time-series forecasting" with ProbSparse self-attention (O(L log L)), self-attention distilling, and a generative one-shot decoder, so that long horizons are predicted without step-by-step error build-up. Evaluated on ETT (electricity transformer), electricity, weather. — [arXiv 2012.07436](https://arxiv.org/abs/2012.07436)
- **Autoformer (Wu et al., NeurIPS 2021)**: builds series decomposition (trend + seasonal) into every block and replaces dot-product attention with an FFT-based "Auto-Correlation" mechanism that aggregates sub-series at detected periods. The design assumes the series has periodic structure. — [arXiv 2106.13008](https://arxiv.org/abs/2106.13008)
- **FEDformer (Zhou et al., ICML 2022)**: frequency-enhanced attention over a random subset of Fourier/wavelet modes plus seasonal-trend decomposition, giving linear complexity. It assumes a compact frequency representation. — [arXiv 2201.12740](https://arxiv.org/abs/2201.12740)
- **"Are Transformers Effective for Time Series Forecasting?" (Zeng et al., AAAI 2023)**: a one-layer linear model (LTSF-Linear; DLinear = trend/remainder decomposition + linear, NLinear = last-value normalisation + linear) beat Informer, Autoformer, FEDformer and others on 9 long-horizon benchmarks. The authors argue that permutation-invariant self-attention loses temporal ordering; they show that the Transformers barely change when the input order is shuffled and do not improve with longer look-back windows. On the Exchange-Rate dataset, a naive "repeat last value" baseline beat the Transformers. — [arXiv 2205.13504](https://arxiv.org/abs/2205.13504)
- **Follow-up: RLinear / "Revisiting Long-term Time Series Forecasting: An Investigation on Linear Mapping" (Li et al., 2023)**: a linear map plus reversible normalisation is competitive with the state of the art. The authors attribute much of the reported progress to normalisation and channel independence rather than architecture. — [arXiv 2305.10721](https://arxiv.org/abs/2305.10721)
- **RevIN (Kim et al., ICLR 2022)**: reversible instance normalisation (normalise each input window, de-normalise the output) handles distribution shift and is now standard in PatchTST, iTransformer and the foundation models. — [OpenReview](https://openreview.net/forum?id=cGDAkQo1C0p)
- **PatchTST (Nie et al., ICLR 2023)**: splits each univariate series into patches (e.g., length 16, stride 8) that act as tokens, and runs channels independently with shared weights. It beat DLinear, and masked-patch self-supervised pretraining helped further. Rationale: patches keep local semantics and cut the attention cost. Channel independence is a regulariser: it ignores cross-series information. — [arXiv 2211.14730](https://arxiv.org/abs/2211.14730)
- **Crossformer (Zhang & Yan, ICLR 2023)**: dimension-segment-wise embedding plus two-stage attention (across time, then across variables) to capture cross-variable dependence explicitly. — [OpenReview](https://openreview.net/forum?id=vSVLM2j9eie)
- **TimesNet (Wu et al., ICLR 2023)**: finds dominant periods with an FFT, reshapes the 1-D series into 2-D (period by cycle), and applies 2-D Inception convolutions. It is a general backbone for forecasting, classification, imputation and anomaly detection. Its core assumption is multi-periodicity. — [arXiv 2210.02186](https://arxiv.org/abs/2210.02186)
- **iTransformer (Liu et al., ICLR 2024)**: "inverts" the Transformer: each variate's whole look-back window is one token, attention runs across variates and the feed-forward network runs over time. It works best with many correlated variates. — [arXiv 2310.06625](https://arxiv.org/abs/2310.06625)
- **All-MLP alternatives**: TSMixer (Google, Chen et al., TMLR 2023) mixes along time and feature axes and can take auxiliary covariates; it was reported strong on the M5 retail data. — [arXiv 2303.06053](https://arxiv.org/abs/2303.06053). TiDE (Das et al., 2023) is an MLP encoder-decoder with covariates that matches or beats Transformers at much lower cost. — [arXiv 2304.08424](https://arxiv.org/abs/2304.08424). IBM's TSMixer (Ekambaram et al., KDD 2023) is the backbone later used for TTM. — [arXiv 2306.09364](https://arxiv.org/abs/2306.09364)
- **2026 finance check**: in a zero-shot comparison on 5 large-cap US stocks (daily, 20-day horizon, evaluation from Aug 2024), train-from-scratch iTransformer won both META tasks, while N-BEATS, N-HiTS and PatchTST did not lead on any asset. Gains over a random walk were "small and sparse": only 2 of the model-asset cases were significant by Diebold-Mariano at p<0.05. — [Noguer i Alonso & Pereira Franklin, arXiv 2606.27100 (June 2026)](https://arxiv.org/html/2606.27100v1)

**Shared assumptions and failure modes**
- All of the LTSF Transformers were tuned and evaluated on ETT, Electricity, Traffic, Weather, ILI and Exchange-Rate. Only Exchange-Rate is financial, and there a naive baseline wins. — [arXiv 2205.13504](https://arxiv.org/abs/2205.13504)
- Autoformer, FEDformer and TimesNet hard-code a periodicity or frequency-sparsity prior. — [Autoformer](https://arxiv.org/abs/2106.13008); [FEDformer](https://arxiv.org/abs/2201.12740); [TimesNet](https://arxiv.org/abs/2210.02186)

### Inferences
- **Why these fail on CNQ campaign returns**: daily and multi-day returns have no stable period and a very low signal-to-noise ratio. A large attention model is then mostly fitting noise. That is consistent with the project's PatchTST and TFT failures.
- **The one place a periodic prior fits**: the 5-minute intraday seasonality (open/close volatility and volume U-shape). Patch- or period-based encoders belong at the intraday level, normalised by the time-of-day profile, not at the monthly decision level.
- **iTransformer's design matches the cross-asset panel** (CNQ + 5 peers + ETFs + oil funds + macro, about 30 variates as tokens). But with about 1,000 daily rows, attention across 30 tokens is still heavily over-parameterised, and the project's cross-asset and stocks-as-tokens transformers already failed.
- **The DLinear lesson for the project**: report any new DL design against a linear/ridge baseline and GBM on the same features. Normalisation and target design matter more than the backbone.

### Gaps
- I found no peer-reviewed study testing Informer, Autoformer, FEDformer, Crossformer or TimesNet on single-stock trade-level (event) P&L. The financial evidence is limited to forecasting-error metrics on indices, FX or a handful of large caps.

---

## 2. The state-space and recurrent revival (S4, Mamba, xLSTM, RWKV, linear RNNs, TSMixer) and evidence in finance

### Takeaway
SSMs and modern RNNs (S4 in 2021, Mamba in 2023, xLSTM in 2024) give linear-time sequence modelling with good long-memory inductive biases. The strongest 2025 product of this line is TiRex (an xLSTM forecaster), which ranks near the top of general zero-shot benchmarks. The finance evidence for Mamba-style models is mostly small, single-author or conference papers on Chinese or US index and stock price-level prediction, with weak baselines. No rigorous trade-level evidence beats GBM.

### Cited Findings
- **S4 (Gu, Goel, Ré, ICLR 2022)**: a structured state-space layer with HiPPO initialisation for long-range memory. It can be computed as a convolution (parallel training) or a recurrence (cheap inference), and set the state of the art on Long Range Arena. — [arXiv 2111.00396](https://arxiv.org/abs/2111.00396)
- **Linear RNN revival, "Resurrecting Recurrent Neural Networks for Long Sequences" (Orvieto et al., ICML 2023)**: a deep linear recurrent unit (LRU) with diagonal complex recurrence and careful initialisation and normalisation matches S4 on long-range tasks. This shows that the state-space structure, not the continuous-time theory, is what matters. — [arXiv 2303.06349](https://arxiv.org/abs/2303.06349)
- **Mamba (Gu & Dao, 2023)**: a selective SSM whose step size and B/C matrices depend on the input, so the model can decide what to remember or forget per token. It uses a hardware-aware parallel scan for linear time. — [arXiv 2312.00752](https://arxiv.org/abs/2312.00752)
- **"Is Mamba Effective for Time Series Forecasting?" (S-Mamba, Wang et al., 2024)**: Mamba over variate tokens (iTransformer-style) gives competitive LTSF accuracy with lower memory and compute. — [arXiv 2403.11144](https://arxiv.org/abs/2403.11144)
- **RWKV (Peng et al., 2023)**: a linear-attention model trainable like a Transformer and run like an RNN at constant memory per step. — [arXiv 2305.13048](https://arxiv.org/abs/2305.13048)
- **xLSTM (Beck et al., NeurIPS 2024)**: exponential gating with normaliser states, a scalar-memory sLSTM and a matrix-memory, parallelisable mLSTM. — [arXiv 2405.04517](https://arxiv.org/abs/2405.04517)
- **TiRex (NXAI, 2025)**: an xLSTM-based zero-shot forecasting foundation model. — [arXiv 2505.23719](https://arxiv.org/abs/2505.23719). In the Chronos-2 paper's fev-bench table, TiRex scores an 80.8% average win rate and 42.6% skill score with a 1.4 s median runtime, versus 90.7% / 47.3% for Chronos-2 and 75.9% / 42.3% for TimesFM-2.5. TiRex is the fastest of the three. — [Chronos-2, arXiv 2510.15821](https://arxiv.org/html/2510.15821v1)
- **TempoPFN (2025)**: a linear-RNN forecaster pretrained only on synthetic data for zero-shot forecasting. It shows the linear-RNN line merging with "prior-fitted" synthetic pretraining. — [arXiv 2510.25502](https://arxiv.org/html/2510.25502v2)
- **Finance applications of Mamba**:
  - MambaStock (2024) applies a selective SSM to stock price prediction. — [arXiv 2402.18959](https://arxiv.org/abs/2402.18959v1)
  - Graph-Mamba / SAMBA (2024) combines Mamba with graph modelling of feature dependencies for stock price prediction. — [arXiv 2410.03707](https://arxiv.org/html/2410.03707v2)
  - FinMamba (2025) adds market-aware dynamic graphs and multi-level Mamba for stock movement prediction. — [arXiv 2502.06707](https://arxiv.org/html/2502.06707v1)
  - These papers mostly report price-level regression errors or movement accuracy against other DL baselines, not costs-included trading results against tuned GBMs. (This is my reading of their abstracts and setups as listed.)
- **LSTM in finance (pre-SSM baseline)**: Fischer & Krauss (EJOR 2018) found LSTMs beat random forests, DNNs and logistic regression for next-day S&P 500 constituent direction over 1992-2015. Profitability declined sharply after 2010, which the authors attribute to arbitrage. — [EJOR, doi 10.1016/j.ejor.2017.11.054](https://doi.org/10.1016/j.ejor.2017.11.054)
- **Earlier GBM/RF comparison**: in a similar S&P 500 statistical-arbitrage setup, Krauss, Do & Huck (EJOR 2017) found random forests beat deep neural nets and gradient-boosted trees, and an equal-weighted ensemble did best. — [EJOR, doi 10.1016/j.ejor.2016.10.031](https://doi.org/10.1016/j.ejor.2016.10.031)

### Inferences
- **CPU feasibility**:
  - The official Mamba package relies on CUDA kernels. On 2 CPU cores you would use a slow reference scan or a pure-PyTorch implementation, which is fine for small models and about 1,000 rows. (Inference from the paper's hardware-aware design; verify in practice.)
  - S4D, LRU and xLSTM small configurations are cheap on CPU at these data sizes.
- **Where SSMs could actually help CNQ**: their advantage is long memory over long input streams. Applied to the 5-minute stream (about 78 bars per day, and thousands of bars across a multi-day window), an SSM or linear-RNN encoder could summarise intraday flow features into a daily embedding. That is a reasonable "new" component, but the decision-level sample size (34 signals) is unchanged.

### Gaps
- I found no study comparing Mamba, xLSTM or RWKV against tuned LightGBM/XGBoost on single-stock event-based trading returns with transaction costs.
- I found no evidence on SSMs for crash or drawdown detection specifically.

---

## 3. Time-series foundation models (2023-2026): Chronos/Chronos-Bolt/Chronos-2, TimesFM, Moirai, Lag-Llama, MOMENT, Timer, TTM, Kronos, TabPFN-TS

### Takeaway
General time-series foundation models (TSFMs) lead general benchmarks (fev-bench, GIFT-Eval), but on stock returns the most rigorous study to date (Rahimikia, Ni & Wang, 2025/2026; 94 markets, 1990-2023) finds:
- off-the-shelf zero-shot TSFMs are very poor;
- fine-tuning does not close the gap;
- only finance-native pretraining on very large corpora approaches or occasionally beats CatBoost.

Kronos (2025), pretrained on more than 12B K-lines, is the main finance-specific foundation model, with a 24.7M-parameter "small" variant that runs on CPU. The most CPU-friendly and small-data-friendly options are TTM (about 1M parameters), Chronos-Bolt tiny/mini, TiRex, and TabPFN-TS (11M parameters, in-context learning with covariates).

### Cited Findings
**General TSFMs: design and rationale**
- **Chronos (Ansari et al., Amazon, TMLR 2024)**:
  - mean-scales each series, quantises values into 4,096 bins, and trains T5 language models (8M-710M parameters) with cross-entropy, i.e., "language modelling of time series";
  - pretraining uses public datasets plus KernelSynth (Gaussian-process synthetic series) and TSMixup augmentation;
  - output is a probabilistic forecast from sampled trajectories.
  - [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- **Chronos-Bolt**: a patch-based, direct multi-step quantile version (sizes tiny to base). Amazon reports it is much faster and more memory-efficient than the original Chronos. It is distributed via the official repo and AutoGluon. — [GitHub amazon-science/chronos-forecasting](https://github.com/amazon-science/chronos-forecasting)
- **Chronos-2 (Ansari, Shchur et al., AWS, Oct 2025)**:
  - 120M-parameter T5-encoder-style model with patching, RoPE time attention and a **group attention** layer that shares information across related series, variates and covariates at each patch index;
  - supports past-only covariates, known-future covariates and categorical covariates through **in-context learning**, with a 21-quantile output head;
  - multivariate and covariate training relies entirely on synthetic data;
  - context length up to 8,192;
  - fev-bench average win rate 90.7%, skill 47.3%, the highest in the paper's table;
  - throughput reported as 300 series/s on one A10G GPU; no CPU numbers were found.
  - [arXiv 2510.15821](https://arxiv.org/html/2510.15821v1)
- **TimesFM (Das et al., Google, ICML 2024)**: a decoder-only patched Transformer (about 200M parameters in v1) pretrained on about 100B real and synthetic time points (Google Trends, Wikipedia page views and others). Output patches are longer than input patches to reduce autoregressive steps. — [arXiv 2310.10688](https://arxiv.org/abs/2310.10688). Later versions (2.0, 2.5) are released at [GitHub google-research/timesfm](https://github.com/google-research/timesfm).
- **Moirai (Woo et al., Salesforce, ICML 2024)**:
  - masked-encoder Transformer with multiple patch sizes per frequency, "any-variate" attention (flattens multivariate series with variate IDs) and a mixture-distribution output;
  - trained on LOTSA (about 27B observations).
  - [arXiv 2402.02592](https://arxiv.org/abs/2402.02592)
- **Moirai 2.0 ("When Less Is More", Nov 2025)**: a smaller decoder-only redesign. — [arXiv 2511.11698](https://arxiv.org/pdf/2511.11698)
- **Lag-Llama (Rasul et al., 2023)**: a LLaMA-style decoder-only model using lagged values as covariates and a Student-t output head; univariate probabilistic forecasting. — [arXiv 2310.08278](https://arxiv.org/abs/2310.08278)
- **MOMENT (Goswami et al., ICML 2024)**: a T5-encoder masked-reconstruction model pretrained on the "Time Series Pile". It is designed for forecasting, classification, anomaly detection and imputation, and its embeddings can be used for linear probing. — [arXiv 2402.03885](https://arxiv.org/abs/2402.03885)
- **Timer (Liu et al., ICML 2024)**: a GPT-style generative pretrained decoder on a unified single-series format, with large-scale UTSD pretraining. — [arXiv 2402.02368](https://arxiv.org/abs/2402.02368)
- **Tiny Time Mixers, TTM (Ekambaram et al., IBM, NeurIPS 2024)**: a TSMixer-based model with about 1M parameters, adaptive patching and resolution prefix tuning. It is designed for fast CPU-friendly zero-shot or few-shot fine-tuning and is reported competitive with much larger TSFMs. — [arXiv 2401.03955](https://arxiv.org/abs/2401.03955)
- **GIFT-Eval (Aksu et al., Salesforce, 2024)**: the general benchmark and leaderboard used to rank these models. — [arXiv 2410.10393](https://pdf.arxiv.org/pdf/2410.10393)
- **TabPFN-TS (Hoo, Müller, Salinas, Hutter; v1 Jan 2025, v5 Nov 2026)**: casts forecasting as tabular regression on the pretrained TabPFN-v2 (11M parameters) with light temporal features. It needs no time-series pretraining and reports state-of-the-art results on covariate-informed forecasting, with competitive univariate accuracy on GIFT-Eval and fev-bench. — [arXiv 2501.02945](https://arxiv.org/abs/2501.02945)

**Finance-specific foundation model: Kronos**
- **Kronos (Shi et al., 2025)**:
  - a two-stage design: a Transformer autoencoder tokenizer using Binary Spherical Quantization turns each OHLCVA K-line into a 20-bit code, split into coarse and fine 10-bit subtokens; then a decoder-only Transformer predicts the coarse subtoken, then the fine one;
  - context is capped at 512 tokens;
  - pretraining covers more than 12B K-line records from 45 exchanges at 7 frequencies;
  - sizes: Kronos-small 24.7M, Kronos-base 102.3M, Kronos-large 499.2M parameters;
  - reported zero-shot gains: price-forecasting RankIC 93% higher than the leading general TSFM and 87% higher than the best non-pretrained baseline (relative figures), 9% lower volatility MAE, and 22% better synthetic K-line generation fidelity;
  - weights are public.
  - [arXiv 2508.02739](https://arxiv.org/html/2508.02739v1). The paper appears in [AAAI proceedings](https://ojs.aaai.org/index.php/AAAI/article/view/39730) and is also listed on the [NeurIPS 2025 virtual site](https://neurips.cc/virtual/2025/132504); the exact venue status (main track vs workshop) was not resolved here.

**Evidence on stock and financial returns**
- **Re(Visiting) TSFMs in Finance (Rahimikia, Ni & Wang, Nov 2025, revised Nov 2026)**:
  - **Data**: daily excess returns for 94 countries, 1990-2023, with 23 out-of-sample years (US test sample: about 18.1M observations, 10.17K securities); input windows of 5, 21, 252 and 512 days.
  - **Benchmark, CatBoost**: R²_OOS from -0.25% (5-day window) to -0.03%, directional accuracy about 51%, gross long-short Sharpe 5.70-6.72.
  - **Zero-shot Chronos-Large**: R²_OOS of -46.86%, -23.84%, -2.49% and -1.37% across the four windows; best gross Sharpe 2.92 at 512 days.
  - **Fine-tuned Chronos-Large**: R²_OOS between -17.02% and -1.85%; best Sharpe only 0.07.
  - **Chronos pretrained only on finance data**: accuracy 51.36%, Sharpe 4.89-5.42.
  - **TimesFM-20M pretrained on global returns plus JKP characteristics** (about 1.7B scalar observations): Sharpe 7.62 at 512 days, above the US CatBoost benchmark.
  - **Costs**: all specifications turn negative at 40 bps.
  - **Authors' conclusion**: off-the-shelf TSFMs perform poorly, fine-tuning does not fix it, and finance-native pretraining narrows but does not consistently close the gap.
  - [arXiv 2511.18578](https://arxiv.org/pdf/2511.18578)
- **Pretrained TSFMs for Financial Return Forecasting (Noguer i Alonso & Pereira Franklin, June 2026)**:
  - **Setup**: zero-shot TimesFM-2.5, Moirai-2.0, Chronos v1, Chronos-2 and TimeGPT on 5 US large caps, H=20 days, context 512.
  - **Ranking**: Moirai-2.0 average rank 2.9, TimesFM-2.5 3.1, Chronos v1 3.4, Chronos-2 3.9, iTransformer 4.3.
  - **Significance**: only 2 cases were significant by DM test.
  - **Scope limits**: no trading evaluation; the authors explicitly say no exploitable alpha is shown.
  - [arXiv 2606.27100](https://arxiv.org/html/2606.27100v1)
- **TSFMs for multivariate financial forecasting (Marconi, Imperial, July 2025)**:
  - **Tasks**: Treasury yield changes, EUR/USD realised volatility, and the EWA-EWC ETF spread.
  - **TTM**: fine-tuning gave 25-50% better performance on limited data and needed 3-10 fewer years of data than training from scratch; zero-shot TTM transfer gain on bond yields was -74%.
  - **Chronos-Bolt**: stayed below the naive benchmark.
  - **Specialised models**: matched or beat TTM in 2 of 3 tasks.
  - [arXiv 2507.07296](https://arxiv.org/pdf/2507.07296)
- **Volatility**: a 2026 paper compares TSFMs against econometric realised-volatility benchmarks. Volatility is a more forecastable target than returns. — [arXiv 2607.05291](https://arxiv.org/html/2607.05291v1). I did not read its results.

### Inferences
- **CPU feasibility on 2 cores, no GPU**:
  - **Zero-shot inference** for TTM (about 1M), Chronos-Bolt tiny/mini/small, TiRex (small xLSTM), Kronos-small (24.7M), TabPFN-TS (11M) and TimesFM-2.5 is feasible for about 1,000 daily windows × 30 series. Expect seconds to minutes; Chronos-2 (120M) is slower but workable.
  - **Fine-tuning** is realistic on CPU only for TTM, Chronos-Bolt tiny/mini, and possibly Kronos-small with few epochs.
  - These are inferences from parameter counts; no source gave CPU benchmarks.
- **The most promising use is as feature generators, not end-to-end replacements**: feed GBM or a small head with Kronos or Chronos-2 quantile forecasts or embeddings of the next 2-6 day path (e.g., P(cumulative return < -3%), forecast spread, skew). The Rahimikia et al. results imply that point-return forecasts from zero-shot TSFMs are unreliable; their distributional and volatility outputs are more defensible.
- **Kronos's generative ability (synthetic K-lines) offers scenario augmentation for crash months.** It is an alternative to TimeGAN, which already failed in the project, conditioned on a real context.
- **Chronos-2 and TabPFN-TS in-context learning with covariates fits the CNQ problem shape** (target plus peers, oil funds, macro as covariates, small n) better than models that need large fine-tuning sets.

### Gaps
- I found no study of TSFMs on 5-minute single-stock data for energy equities, and none on event-conditioned or monthly-campaign trade outcomes.
- I found no published CPU latency benchmarks for Chronos-2, TimesFM-2.5 or Kronos.
- I did not verify a "Kronos-mini" variant (I recall one listed on the GitHub repo); the paper excerpt lists Kronos-small as the smallest.
- The Rahimikia et al. paper tests Chronos and TimesFM most thoroughly; its results for Moirai, TTM and Kronos were not extracted here.

---

## 4. Large empirical studies of deep learning for stock-return prediction and what drove success

### Takeaway
DL's documented successes in asset pricing come from **cross-sectional pooling over thousands of stocks and decades** (millions of stock-month observations), modest-depth networks and heavy regularisation. Even there, shallow networks and trees are competitive, and the out-of-sample R² is tiny (fractions of a percent monthly). The "virtue of complexity" result has been strongly challenged (Nagel 2025). None of these conditions holds for a single stock with 34 decision events.

### Cited Findings
- **Gu, Kelly & Xiu, "Empirical Asset Pricing via Machine Learning" (RFS 2020)**: compares linear models, PCR/PLS, elastic net, random forests, gradient-boosted trees and neural networks of 1-5 layers on about 30,000 US stocks from 1957-2016, using about 900 predictors (firm characteristics interacted with macro variables). Trees and neural networks performed best. Shallow networks did as well as or better than deep ones, and monthly out-of-sample R² was well under 1%. The dominant predictors were price trends (momentum, reversal), liquidity and volatility. — [RFS, doi 10.1093/rfs/hhaa009](https://doi.org/10.1093/rfs/hhaa009)
- **Chen, Pelger & Zhu, "Deep Learning in Asset Pricing" (Management Science 2024)**: uses a GAN/no-arbitrage moment objective with an LSTM over macro states. Economic structure in the loss improved the stochastic discount factor's Sharpe ratio versus plain prediction networks. — [arXiv 1904.00745](https://arxiv.org/abs/1904.00745)
- **Jiang, Kelly & Xiu, "(Re-)Imag(in)ing Price Trends" (JF 2023)**: CNNs on stock price-chart images learn patterns "largely distinct" from standard trend signals. They give more accurate predictions and more profitable strategies, patterns estimated on daily data predict at monthly horizons, and patterns learned on US stocks transfer to international markets. — [SSRN 3756587](https://papers.ssrn.com/abstract=3756587); [JF PDF](https://economics.yale.edu/sites/default/files/2023-11/The%20Journal%20of%20Finance%20-%202023%20-%20JIANG%20-%20Re%25E2%2580%2590%20Imag%20in%20ing%20Price%20Trends_0.pdf). Success relied on training on a very large US stock panel (pooled images), not on a single ticker. — [Chicago Booth Review summary](https://www.chicagobooth.edu/review/how-self-driving-car-technology-can-help-machines-trade-stocks)
- **Kelly, Malamud & Zhou, "The Virtue of Complexity in Return Prediction" (JF 2024)**: argues that heavily over-parameterised models (random Fourier features, number of parameters much greater than observations) with ridge shrinkage improve market-timing performance even with 12-month training windows. — [JF PDF](https://economics.yale.edu/sites/default/files/2024-01/The%20Journal%20of%20Finance%20-%202023%20-%20KELLY%20-%20The%20Virtue%20of%20Complexity%20in%20Return%20Prediction%20%281%29.pdf); [NBER w30217](https://nber.org/system/files/working_papers/w30217/w30217.pdf)
- **Critique: Nagel, "Seemingly Virtuous Complexity in Return Prediction" (NBER w34104, Aug 2025)**: with many more features than observations and short windows, the RFF forecast collapses to a similarity-weighted average of past returns. Because similarity is mostly closeness in time, this amounts to volatility-timed momentum. Its historical success comes from that pattern happening to work, and on synthetic data with reversals the method still builds momentum and performs poorly. — [NBER w34104](https://www.nber.org/papers/w34104). Another critique exists from the Federal Reserve (FEDS 2025-089). — [FEDS paper](https://www.federalreserve.gov/econres/feds/files/2025089r1pap.pdf) (not read in detail).
- **Kelly, Kuznetsov, Malamud & Xu, "Artificial Intelligence Asset Pricing Models" (NBER w33351, 2025)**: puts transformer-style attention across stocks inside the stochastic discount factor ("cross-asset information sharing"). It again pools a large cross-section. — [NBER w33351](https://www.nber.org/papers/w33351); [VoxEU column](https://cepr.org/index%2ephp/voxeu/columns/artificial-intelligence-and-asset-pricing-power-transformers)
- **Pooling and pretraining scale in the TSFM study**: TimesFM-20M pretrained on global returns plus firm characteristics gained 12-13.5 points of R²_OOS and 3.2-4.0 Sharpe points over US-only pretraining. Scale and heterogeneity of financial data were the drivers. — [arXiv 2511.18578](https://arxiv.org/pdf/2511.18578)

### Inferences
- **What drove DL success in these studies**:
  - pooling across thousands of assets (sample sizes in the millions);
  - standardised, rank-normalised cross-sectional features;
  - predicting cross-sectional relative returns (long-short), which removes the market and sector factor;
  - ensembles of shallow nets.
- **The CNQ project's single-asset, absolute-return, market-timing setup is the regime where these studies show the least DL advantage.** The closest lever is to pool training across the 5 oil peers, ETFs and other energy names, giving the model many more "signal-day" events, then apply it to CNQ.
- **Nagel's critique is directly relevant**: with about 34 events, any high-capacity model is likely to reduce to a recency/volatility-weighted momentum rule. A new design should be tested against exactly that simple rule as a baseline.

### Gaps
- I found no large study of DL versus GBM for single-name energy stocks or for monthly-campaign rules.
- The specific out-of-sample R² and Sharpe numbers in Gu-Kelly-Xiu are quoted from memory at the qualitative level only (shallow ≥ deep, R² below 1% monthly); exact table values were not re-verified in this session.

---

## 5. Why DL underperforms trees on small, tabular or noisy data, and the remedies

### Takeaway
Tree ensembles win on medium-sized tabular data because neural nets are biased toward smooth functions, are hurt by uninformative features, and are rotation-invariant while tabular features carry axis-aligned meaning. The remedies with the strongest evidence for small n are prior-fitted / in-context foundation models (TabPFN), strong regularisation and ensembling, and putting known structure into the inputs and loss.

### Cited Findings
- **Grinsztajn, Oyallon & Varoquaux, "Why do tree-based models still outperform deep learning on typical tabular data?" (NeurIPS 2022 Datasets & Benchmarks)**: on 45 medium-sized datasets (about 10K samples), XGBoost and random forests beat neural nets. The three mechanisms identified are:
  1. neural nets are biased toward overly smooth solutions, whereas targets are irregular;
  2. uninformative features hurt MLP-like models much more;
  3. neural nets are rotation-invariant, but tabular data is not.
  - [arXiv 2207.08815](https://arxiv.org/abs/2207.08815)
- **Shwartz-Ziv & Armon, "Tabular Data: Deep Learning Is Not All You Need" (Information Fusion 2022)**: XGBoost beat recent deep tabular models on datasets those models had not been tuned on, and an XGBoost + DL ensemble was best. — [arXiv 2106.03253](https://arxiv.org/abs/2106.03253)
- **McElfresh et al., "When Do Neural Nets Outperform Boosted Trees on Tabular Data?" (NeurIPS 2023)**: across 176 datasets, the NN-versus-GBDT gap is often negligible compared with light hyperparameter tuning. GBDTs do better on irregular, skewed or heavy-tailed feature distributions, and TabPFN does very well on small datasets. — [arXiv 2305.02997](https://arxiv.org/abs/2305.02997)
- **TabPFN (Hollmann et al., Nature 2025)**: a Transformer pretrained on millions of synthetic tabular tasks performs Bayesian-style in-context prediction on small datasets (up to about 10K samples). It is reported to beat tuned GBM ensembles in seconds. — [Nature, doi 10.1038/s41586-024-08328-6](https://doi.org/10.1038/s41586-024-08328-6). Its time-series extension is TabPFN-TS. — [arXiv 2501.02945](https://arxiv.org/abs/2501.02945)
- **M5 forecasting competition (Makridakis et al., IJF 2022)**: winning entries were dominated by LightGBM-based global models trained across many series. Cross-learning across series was a key success factor. — [IJF, doi 10.1016/j.ijforecast.2021.11.013](https://doi.org/10.1016/j.ijforecast.2021.11.013)
- **Financial-return evidence**: CatBoost was the hardest benchmark for TSFMs on daily excess returns. — [arXiv 2511.18578](https://arxiv.org/pdf/2511.18578)
- **Financial-ML labelling remedies (López de Prado, *Advances in Financial Machine Learning*, 2018)**: triple-barrier labels (profit target, stop, time limit) match labels to how a trade actually exits; meta-labeling uses a secondary model to decide whether to act on a primary signal and how large to size it; purged/embargoed cross-validation prevents leakage from overlapping labels. — [Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)

### Inferences
- **The project's history fits the literature**: GBM beat about 11 DL families on about 1,000 rows with engineered features.
- **Remedies a new DL design could use**:
  1. **In-context or prior-fitted models** (TabPFN, TabPFN-TS, Chronos-2 with covariates). These "borrow" a prior from synthetic pretraining instead of fitting millions of weights to 34 events.
  2. **Hybrid models**: DL encoders produce a handful of embedding or forecast features consumed by GBM, or GBM leaf/score features feed a tiny NN.
  3. **Triple-barrier labels that match the +3% target / stop / month-end exit** rather than next-day return.
  4. **Pooled training across peer oil names** to multiply events.
  5. **Heavy ensembling and monotone or sign constraints.**

### Gaps
- I found no published head-to-head of TabPFN or TabPFN-TS against GBM on financial trade-event labels.

---

## 6. Research gaps relevant to event-conditioned (signal-day) prediction, multi-day crash/slide detection, and very few decision events

### Takeaway
The literature almost entirely studies (a) next-step or fixed-horizon forecasting error over all days or (b) cross-sectional portfolio sorts. I found essentially no DL work that conditions on a strategy's own entry event and predicts the conditional path (hit +3% before stop, or a 2-6 day sector slide), and no work designed for tens of decision events. Those are the openings a new design can use.

### Cited Findings (building blocks that exist)
- **Probabilistic multi-step path forecasts** (quantiles or sample paths) are native to Chronos, Chronos-2, Moirai, Lag-Llama and Kronos. They give P(cumulative drawdown > x over the next k days) directly, rather than a point forecast. — [Chronos](https://arxiv.org/abs/2403.07815); [Chronos-2](https://arxiv.org/html/2510.15821v1); [Moirai](https://arxiv.org/abs/2402.02592); [Lag-Llama](https://arxiv.org/abs/2310.08278); [Kronos](https://arxiv.org/html/2508.02739v1)
- **Kronos reports better volatility forecasting (-9% MAE) than general TSFMs.** Volatility is the most forecastable precursor of slides. — [arXiv 2508.02739](https://arxiv.org/html/2508.02739v1)
- **MOMENT and TimesNet support anomaly detection as a first-class task.** "This window looks unlike normal dips" can be framed as reconstruction-error anomaly scoring. — [MOMENT](https://arxiv.org/abs/2402.03885); [TimesNet](https://arxiv.org/abs/2210.02186)
- **In-context learners** (TabPFN, TabPFN-TS, Chronos-2 group attention) are designed for small n with covariates. — [TabPFN Nature](https://doi.org/10.1038/s41586-024-08328-6); [TabPFN-TS](https://arxiv.org/abs/2501.02945); [Chronos-2](https://arxiv.org/html/2510.15821v1)
- **Finance-native pretraining and larger heterogeneous corpora help TSFMs on returns, and synthetic augmentation gave gains comparable to adding real firm-characteristic data.** — [arXiv 2511.18578](https://arxiv.org/pdf/2511.18578)
- **Meta-labeling and triple-barrier labelling** give an event-conditioned framing: a primary signal plus a secondary model for P(success | event). — [López de Prado 2018](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)
- **Pooled image CNNs transfer across markets.** This supports pretraining pattern encoders on many tickers and applying them to one. — [Jiang, Kelly & Xiu](https://papers.ssrn.com/abstract=3756587)
- **High-capacity models on short samples collapse to volatility-timed momentum.** This is a warning and a baseline for any small-sample design. — [Nagel 2025](https://www.nber.org/papers/w34104)

### Inferences (candidate gaps a new design could exploit)
1. **Event-conditioned path models**: train only on "signal-day" contexts, pooled across CNQ + SU, CVE, IMO, XOM, CVX + XLE/XOP, and possibly more energy names, to raise the event count from about 34 to several hundred. Predict the joint outcome (hit +3% first / hit stop first / timeout) with a triple-barrier head. No DL architecture paper targets this.
2. **Sector-slide detector as a separate veto head**: a model whose label is "sector (XLE/XOP/peers median) falls more than X% over days 1-6 after the signal". It is trained on all days, not just signal days, so it has thousands of examples, and is then applied as a filter at signal time or on day 2. This decouples the rare-crash problem from the rare-signal problem. Inputs that plausibly separate a slide from an ordinary dip include:
   - cross-asset breadth (all peers down together versus CNQ-specific);
   - oil-fund term-structure proxies (USO vs USL, BNO vs USO);
   - credit and volatility (HYG, VIXY);
   - intraday 5-minute selling pressure late in the day.
3. **Day-2 re-evaluation (sequential decision)**: the binding failure is "looks like an ordinary dip on day 2". A model conditioned on (entry context, day 1-2 path) predicting continuation is a small conditional-sequence problem. Kronos or Chronos sample paths conditioned on the realised day 1-2 bars are a cheap test, using zero-shot P(further -X%).
4. **Distributional or TSFM features into GBM**: zero-shot quantiles and volatility from Kronos-small, Chronos-Bolt or TiRex on CNQ, peers and oil funds become features. This is CPU-feasible, adds an outside prior trained on billions of points, and avoids fine-tuning on 34 events.
5. **Scenario augmentation by conditional generation**: Kronos-generated K-line continuations from real pre-crash contexts, or block-bootstrapped sector slides, to enlarge the crash class. This differs from unconditional TimeGAN.
6. **Evaluation**: with about 34 events, any model needs purged/embargoed walk-forward evaluation, comparison against a volatility-timed momentum rule (Nagel) and a linear baseline (DLinear lesson), and reporting of per-month outcomes matching the four project goals.

### Gaps
- I found no paper on DL for multi-day sector-wide drawdown prediction in energy equities, and no paper evaluating TSFMs as crash or veto filters.
- I found no study quantifying how many events a DL classifier needs on financial data before beating GBM. The small-n evidence (TabPFN, McElfresh) is from generic tabular benchmarks, not finance.
- Evidence on TSFM performance specifically in oil-price shock periods (e.g., March 2020, mid-2022) was not found.
