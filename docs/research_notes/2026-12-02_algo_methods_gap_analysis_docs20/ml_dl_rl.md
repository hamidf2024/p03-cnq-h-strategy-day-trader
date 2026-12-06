# ML / DL / RL / Foundation-Model Methods for Single-Stock Trading (CNQ, 5-min bars): Catalogue, Evidence and Gap Analysis

Note on sourcing: items marked [fetched] were read during this session (Dec 2026). Items marked [bg] are standard references cited from background knowledge with their canonical URLs; they were not re-fetched this session, and the report writer should treat their numbers as approximate. Project facts (IC 0.15-0.3, ~1,000 daily rows, test 2024-2026) come from the assignment brief.

---

## Q1. Time-series and tabular foundation models (2024-2026), including finance-specific ones: what is the evidence on return forecasting?

### Takeaway
Generic time-series foundation models (TSFMs: TimesFM, Chronos, Moirai and others) do not forecast stock returns well "off the shelf". The largest test so far (about 2 billion daily observations) finds zero-shot TSFMs worse than OLS and CatBoost. Small per-ticker studies find occasional gains over a random walk, but these are small and mostly not statistically significant. Finance-pretrained models (Kronos, FinCast, Chronos pretrained from scratch on returns) do better but still do not clearly beat tuned tree models. For this project the realistic use is as extra features for, or a cross-check on, the existing LightGBM, not as a standalone signal. TabPFN fits the small-data regime best of the pending models.

### Cited Findings
**Large-scale finance evaluation: "Re(Visiting) Time Series Foundation Models in Finance" (arXiv 2511.18578, Nov 2025)** [fetched]
- Data: daily excess returns, 1990-2023, 94 countries (about 2 billion observations). The US out-of-sample test covers 2001-2023, 18.1M observations and about 10,171 securities. Windows expand with yearly retraining. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- Baselines: OLS out-of-sample R² −0.47%, CatBoost −0.10%, directional accuracy just above 51%. CatBoost on a 252-day window earns 46.5% a year with Sharpe 6.79 on a daily long-short decile portfolio *before costs*. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- Zero-shot results: Chronos-large (512-day window) R² −1.37%, about 51% direction, 20.17% a year. TimesFM-500M (TimesFM 2.0) R² −2.80%, direction below 50%, −1.47% a year. The authors' words: "Off-the-shelf TSFMs perform poorly." — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- Fine-tuning made most models *worse*. Chronos-large was the exception, and its gain "does not translate into economic gains." — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- Pretraining from scratch on financial returns helps. Chronos-small (512 window) reaches R² −0.59%, 36.84% a year and Sharpe 5.42. With scaled data, factors and synthetic augmentation it reaches 51.74% direction (CatBoost 51.16%) and Sharpe 6.78 (CatBoost 6.46), but its annual return is lower (41.89% vs 47.25%). The authors conclude that "generic time series pre-training does not directly transfer to financial domains." — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)

**Small per-ticker evaluation, the setting closest to this project: Noguer i Alonso & Franklin, "Pretrained Time-Series Foundation Models for Financial Return Forecasting" (arXiv 2606.27100, June 2026)** [fetched]
- Setup: daily returns for GOOG, AAPL, AMZN, JPM and META from 2014 to Feb 2026, with the test from Aug 2024. Horizon H = 20 business days, context 512, 10 rolling origins. Models: TimeGPT, TimesFM-2.5, Moirai-2.0, Chronos v1, Chronos-2, compared with per-ticker NBEATS, NHITS, PatchTST, iTransformer, KAN, AR(1) and EWMA. — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)
- Pretrained TSFMs took 8 of 10 task wins. Average ranks: Moirai-2.0 2.9, TimesFM-2.5 3.1. — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)
- Only 2 of the model-ticker cases beat a zero-return random walk at p < 0.05 on a one-sided Diebold-Mariano test (Chronos v1 on AMZN and Moirai-2.0 on GOOG, both p = 0.042), with no correction for multiple comparisons. TimesFM-2.5 on AAPL and JPM: p = 0.9999. Moirai-2.0 on META had skill −0.45. — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)
- The authors conclude that TSFMs are "the strongest practical default" in low-data per-asset settings but "do not solve the fundamental difficulty of financial return prediction." The paper reports no IC, Sharpe or trading results, and its tables are internally inconsistent in places. — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)

**Finance-specific foundation models**
- **Kronos** (AAAI and NeurIPS 2025). A decoder-only transformer over tokenized OHLCV "K-lines". It was pretrained on more than 12 billion K-line records from 45 exchanges at 7 frequencies, in three sizes: small 24.7M, base 102.3M, large about 499M parameters, all with a 512-token context. The paper claims price-series forecasting RankIC 93% higher than the leading TSFM and 87% higher than the best non-pretrained baseline, 9% lower volatility-forecast MAE and 22% better synthetic-data fidelity. Open weights exist on Hugging Face and GitHub. — [arXiv 2508.02739](https://arxiv.org/html/2508.02739v1); [HF model](https://huggingface.co/Terom/Kronos-base); [AAAI](https://ojs.aaai.org/index.php/AAAI/article/view/39730)
  - Caveat: the excerpt reviewed did not show absolute RankIC values, the pretraining data cutoff or the leakage controls. If the pretraining data include 2024-2026 bars of CNQ or its peers, a test on 2024-2026 is contaminated. — [arXiv 2508.02739](https://arxiv.org/html/2508.02739v1)
- **FinCast** (arXiv 2508.19609, Aug 2025) is a foundation model built for financial time-series forecasting. Its numbers were not reviewed this session. — [arXiv 2508.19609](https://arxiv.org/html/2508.19609v1)
- A multivariate TSFM finance study (Marconi, arXiv 2507.07296) exists but was not reviewed. — [arXiv 2507.07296](https://arxiv.org/abs/2507.07296)

**Tabular foundation models**
- **TabPFN-v2 for time series** ("From Tables to Time", arXiv 2501.02945) turns TabPFN-v2 into a forecaster through lag and calendar features and reports results competitive with specialized TSFMs on general benchmarks. These are not finance benchmarks. — [arXiv 2501.02945](https://arxiv.org/html/2501.02945v3)
- **TabPFN-3** (Prior Labs, May 12, 2026) is validated up to 1M rows by 200 features. Its TabPFN-TS-3 checkpoint, trained only on synthetic data, ranks 2nd among foundation models on fev-bench, with up to 32k context steps. Commercial use needs an enterprise licence. — [TabPFN-3 report, arXiv 2605.13986](https://arxiv.org/pdf/2605.13986)
- I found no peer-reviewed evaluation of TabPFN on stock-return prediction. Search results showed TabPFN work on credit risk and bankruptcy, not returns. — [V4FinBench arXiv 2605.10896](https://arxiv.org/pdf/2605.10896); [Credit-risk TFM review arXiv 2605.18147](https://arxiv.org/pdf/2605.18147)

**Original model papers** [bg]
- TimesFM (decoder-only, Google) — [arXiv 2310.10688](https://arxiv.org/abs/2310.10688)
- Chronos (T5 over quantized values, Amazon) — [arXiv 2403.07815](https://arxiv.org/abs/2403.07815)
- Moirai (masked encoder, any-variate, Salesforce) — [arXiv 2402.02592](https://arxiv.org/abs/2402.02592)
- Tiny Time Mixers (TTM, IBM, under 1M parameters, fast to fine-tune) — [arXiv 2401.03955](https://arxiv.org/abs/2401.03955)
- Lag-Llama — [arXiv 2310.08278](https://arxiv.org/abs/2310.08278)
- MOMENT — [arXiv 2402.03885](https://arxiv.org/abs/2402.03885)
- Timer — [arXiv 2402.02368](https://arxiv.org/abs/2402.02368)
- TabPFN (Nature 2025) — [Nature](https://www.nature.com/articles/s41586-024-08328-6)

### Inferences
- The pending TimesFM, Chronos, Moirai and Lag-Llama tests are likely to give near-zero or negative IC as standalone return forecasters on CNQ. The 2025 and 2026 evidence agrees on this. A null result there would be expected, not a sign of a pipeline bug.
- More promising ways to use these models:
  - Use them to forecast **volatility or range** rather than direction. Kronos reports a 9% MAE gain on volatility, and volatility is far more forecastable than returns.
  - Feed their forecast quantiles or embeddings into the existing LightGBM as extra features.
  - Run them on peer, oil or ETF series and use those outputs as features.
- Kronos is the most relevant untested model. It works on OHLCV candles natively, which matches 5-minute bars, and its weights are open. Check its data cutoff for leakage before using it.
- TabPFN (v2, 2.5 or 3) is the best fit of the pending models. About 1,000 daily rows by 30-110 features is its sweet spot, it needs no hyperparameter tuning (fewer researcher degrees of freedom), and it gives predictive distributions. Use it as a drop-in replacement for LightGBM on the same purged folds.

### Gaps
- I found no study of TSFMs on *intraday* (5-minute) single-stock returns with trading P&L after costs.
- Kronos's absolute IC values, cutoff date and contamination controls were not visible in the material reviewed.
- Moirai-2 and TTM were not part of the 2511.18578 main text reviewed. TTM has no finance-specific evidence that I found.
- No direct evidence on TabPFN for return prediction.

---

## Q2. LLM-based trading (agents, sentiment on news, filings and calls, LLM-generated alpha factors): is there real out-of-sample value?

### Takeaway
LLM trading *agents* (FinMem, FinAgent and similar) lose their reported edge when tested over long periods on many symbols (FINSABER, 2025). LLM *news scoring* has the best evidence: Lopez-Lira and Tang find real post-news drift, strongest in small stocks and on negative news, and shrinking as LLM use spreads. LLM *factor mining* (AlphaAgent and similar) shows modest cross-sectional ICs of about 0.02, which do not carry over to a single-stock time series. For CNQ, the only plausibly useful LLM output is event and news features (oil, OPEC, earnings, Canadian policy), and that depends on obtaining time-stamped news.

### Cited Findings
- **FINSABER** (arXiv 2505.07078) backtests LLM timing strategies over 2000-2024 on 100+ symbols, including delisted ones. It compares them with buy-and-hold, SMA, WMA, ATR and Bollinger rules, ARIMA, XGBoost, and the RL methods A2C, PPO, SAC and TD3. — [arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)
  - On FinMem's original window (Oct 2022 to Apr 2023, 4 stocks), FinMem beat the benchmarks only on TSLA. Its GPT-4o-mini Sharpe on TSLA was 0.927 against 2.679 in the original paper. Extending the window by two months caused large swings. — [arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)
  - The previously reported LLM advantages "deteriorate significantly" with a broader universe and a longer horizon. LLM strategies are "overly conservative in bull markets" and "overly aggressive" in bear markets. The authors' conclusion: regime-aware trend detection and risk control matter more than adding complexity. — [arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)
- **Lopez-Lira and Tang** ("Can ChatGPT forecast stock price movements?", arXiv 2304.07619, v6 Oct 2025) use headlines from after GPT-4's knowledge cutoff. Hit rates for the *initial* reaction are about 90% (portfolio-day level), which the authors call non-tradable. GPT-4 scores significantly predict the *subsequent drift*, "especially for small stocks and negative news." Ability rises with model size, and strategy returns decline as LLM adoption rises. — [arXiv 2304.07619](https://arxiv.org/abs/2304.07619v6)
- **AlphaAgent** (arXiv 2502.16789, KDD 2025) has idea, factor and evaluation agents with originality and complexity regularization. Training covers 2015-2019, validation 2020, test 2021-2024, on OHLCV data only. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
  - Results (CSI500 / S&P500): IC 0.0212 / 0.0056, annualized excess return 11.0% / 8.74%, IR 1.49 / 1.05. RD-Agent scored IC 0.0113 / 0.0019. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
  - On decay: Alpha158, GP and RSI factors saw IC fall from about 0.022-0.036 to near zero. LSTM and Transformer models had negative S&P returns from 2023, and LightGBM with Alpha158 hovered around zero. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
- Newer agent factor-mining papers exist but were not reviewed: AlphaCrafter (2605.05580) and AlphaPilot (2610.15488). — [AlphaCrafter](https://arxiv.org/pdf/2605.05580); [AlphaPilot](https://arxiv.org/pdf/2610.15488)
- Alpha-GPT (human-AI interactive alpha mining) [bg] — [arXiv 2308.00016](https://arxiv.org/abs/2308.00016)
- AlphaGen (RL-generated formulaic alpha sets, KDD 2023) [bg] — [arXiv 2306.12964](https://arxiv.org/abs/2306.12964)
- BloombergGPT [bg] — [arXiv 2303.17564](https://arxiv.org/abs/2303.17564)
- FinGPT [bg] — [arXiv 2306.06031](https://arxiv.org/abs/2306.06031)

### Inferences
- **Look-ahead bias.** Any LLM whose training data overlap the test period (2024-2026) can "know" outcomes. Lopez-Lira and Tang control for this by using only post-cutoff headlines. For CNQ, any LLM sentiment or agent test must use a model whose cutoff is before the test window. Otherwise results are inflated.
- **Fit for CNQ.** CNQ is a large cap, which is where Lopez-Lira and Tang find drift weakest. Oil-macro headlines (OPEC, EIA inventories, WCS differentials, Alberta and Canadian policy) are probably more informative than company headlines. FinBERT (pending) is a cheap first test, and a GPT-class headline scorer is the stronger variant.
- **Single stock vs cross-section.** LLM factor-mining frameworks rely on hundreds of stocks to estimate IC. On one stock with about 1,000 rows, generated formulas will overfit as badly as gplearn did. Treat them as a source of feature ideas, not an automated search.
- **Agents.** FINSABER's finding that regime awareness and risk control dominate points toward regime gating of existing signals, rather than LLM agents.

### Gaps
- No news or transcript dataset for CNQ is mentioned in the brief. Feasibility depends on the data source (for example GDELT, a news API or SEC/SEDAR filings).
- I found no LLM-sentiment study specific to energy or oil stocks with intraday trading P&L.
- The magnitude of decline in Lopez-Lira and Tang's returns was not in the abstract reviewed.

---

## Q3. Other architectures (Mamba/SSMs, xLSTM, iTransformer, TimesNet, GNNs, MoE, KAN, diffusion): do they add anything for one stock?

### Takeaway
None of these has credible evidence of beating simple baselines on single-stock returns. In the one recent per-ticker study, iTransformer and KAN were mostly at or below the random walk. Linear models often match transformers on general forecasting benchmarks. These architectures belong to the same model family as the already-tested LSTM, TCN, N-BEATS, PatchTST and TFT, which did not deliver. Low priority.

### Cited Findings
- In the 20-day per-ticker test, iTransformer won only on META, and with negative skill against the random walk (−0.0519). KAN and the other trained baselines were "mixed or negative". — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)
- In 2511.18578, ensemble and tree baselines (CatBoost) beat or matched every neural TSFM in forecast fit. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- On S&P 500 from 2023 onward, LSTM and Transformer models had consistently negative returns. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
- Zeng et al. (AAAI 2023): a one-layer linear model (DLinear) beat transformer forecasters on long-horizon benchmarks. [bg] — [arXiv 2205.13504](https://arxiv.org/abs/2205.13504)
- Architecture papers [bg]:
  - Mamba — [arXiv 2312.00752](https://arxiv.org/abs/2312.00752)
  - xLSTM — [arXiv 2405.04517](https://arxiv.org/abs/2405.04517)
  - iTransformer — [arXiv 2310.06625](https://arxiv.org/abs/2310.06625)
  - TimesNet — [arXiv 2210.02186](https://arxiv.org/abs/2210.02186)
  - KAN — [arXiv 2404.19756](https://arxiv.org/abs/2404.19756)

### Inferences
- **GNNs** get their reported gains from message passing over hundreds or thousands of related stocks. With one target and 25 peers, a GNN reduces to a learned weighting of peer features, which LightGBM on peer features already approximates. The pooling test also showed no gain.
- **Mixture-of-experts** only helps if regimes are distinct and each expert has enough data. With about 3.5 years of training data, a simple regime-gated ensemble (Q6) is the low-parameter version.
- **Diffusion models** produce scenario distributions. They could serve as a data augmenter, but synthetic data (TimeGAN, jitter) was already tested. Low expected value.
- **Mamba and xLSTM** mainly add efficiency on long contexts. With 5-minute bars, a long context is available (about 78 bars per day × 1,000 days ≈ 78k bars), but the signal-to-noise problem, not context length, is the binding constraint.

### Gaps
- I found no rigorous single-stock or intraday out-of-sample test of Mamba, xLSTM, TimesNet or diffusion models with after-cost P&L in this session.

---

## Q4. RL variants beyond PPO (DQN/DDQN, SAC, offline RL, decision transformer, inverse RL, RL for exits and execution): what is the evidence for single-asset trading?

### Takeaway
Long-horizon, survivorship-controlled testing (FINSABER) includes A2C, PPO, SAC and TD3 among the baselines, and LLM and RL methods do not beat simple rules. Single-stock DRL studies are mostly small-sample and cost-light. The most defensible RL use here is narrow: offline RL or optimal stopping for the *exit* decision on entries generated by the existing signals. Learning entries and exits end to end from about 1,000 days is not defensible.

### Cited Findings
- FINSABER includes A2C, PPO, SAC and TD3 as baselines across 2000-2024 and 100+ symbols. Its overall conclusion is that complexity does not beat regime-aware simple strategies. — [arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)
- Zhang, Zohren and Roberts (2019, "Deep RL for Trading") applied DQN, policy gradients and A2C to futures with volatility scaling and costs. Gains came largely from trend-following behaviour. [bg] — [SignalTrace summary](https://www.signaltrace.wiki/markov-model/Papers/Zhang-Zohren-Roberts-2019)
- Other DRL single-stock and portfolio comparisons exist, but they are low-evidence (student journals, short tests). — [NHSJS 2025](https://nhsjs.com/2025/comparative-analysis-of-the-effectiveness-of-deep-reinforcement-learning-models-for-trading-in-the-stock-market/); [Springer 2026](https://link.springer.com/article/10.1186/s43093-026-01048-5)
- Offline RL methods [bg]:
  - CQL — [arXiv 2006.04779](https://arxiv.org/abs/2006.04779)
  - IQL — [arXiv 2110.06169](https://arxiv.org/abs/2110.06169)
  - Decision Transformer — [arXiv 2106.01345](https://arxiv.org/abs/2106.01345)

### Inferences
- **Why RL struggles here.** About 1,000 daily episodes, or 78k 5-minute steps that are highly autocorrelated, give very little effective data for estimating a value function. Policies overfit to the 2020-2023 path: the post-COVID oil rally and the 2022 energy spike.
- **A better-posed version: exit and stop management as optimal stopping.** Given an entry signal, learn when to exit within N sessions to maximize "trade return ≥ 1%" subject to drawdown. This can be framed as supervised triple-barrier labelling (Q5) or as fitted-Q / IQL on a small state (unrealized P&L, time in trade, volatility, peer moves). It aligns directly with the per-trade ≥1% goal.
- **Inverse RL from the user's discretionary trades.** The project is based on the user's screenshots, so a behaviour-cloning or inverse-RL model of the user's own entries could codify the strategy. Behaviour cloning (supervised classification of "user took a trade here") is the simpler and better-posed version. It depends on having labelled trade logs.
- Double DQN and SAC are not materially different from PPO for this problem. Expect the same overfitting.

### Gaps
- I found no high-quality study of offline RL (CQL, IQL, DT) on single-stock intraday trading with realistic costs.
- I found no evidence specific to RL-learned exits versus fixed barriers.

---

## Q5. Lopez de Prado toolkit (triple-barrier and trend-scanning labels, uniqueness weights, purged/embargoed CV, CPCV, fractional differentiation, meta-labelling): which are covered and which are gaps?

### Takeaway
Of this toolkit, only meta-labelling appears on the already-tested list. Triple-barrier labelling, trend-scanning labels, uniqueness and return-attribution sample weights, purged and embargoed walk-forward CV, combinatorial purged CV (CPCV) with the probability of backtest overfitting (PBO), the deflated Sharpe ratio (DSR) and fractional differentiation are *not listed*. These are cheap to add and target the project's real risks: overlapping 20-session labels, a single test path and many tried models. They are the highest-value gap.

### Cited Findings
- López de Prado, *Advances in Financial Machine Learning* (Wiley 2018) [bg]:
  - Triple-barrier labels: profit-take, stop-loss and vertical time barriers.
  - Meta-labelling.
  - Sample uniqueness: average uniqueness of overlapping labels, with sequential bootstrap.
  - Purging and embargo in CV.
  - CPCV.
  - Fractional differentiation to keep memory while making series stationary.
  - [Wiley](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086)
- Bailey and López de Prado, "The Deflated Sharpe Ratio", which corrects for selection bias across many trials and non-normality. [bg] — [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551)
- Bailey, Borwein, López de Prado and Zhu, "The Probability of Backtest Overfitting" (CSCV/PBO). [bg] — [SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253)
- Trend-scanning labels: label each point by the sign of the most significant OLS-trend t-statistic over a range of forward windows (López de Prado, *ML for Asset Managers*, Cambridge 2020). [bg] — [Cambridge](https://www.cambridge.org/core/elements/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545)

### Inferences
- **Effective sample size.** With 20-session forward returns, consecutive daily labels overlap about 95%. 1,000 training days hold about 50 non-overlapping 20-day periods. The 2024-2026 test (about 550-600 trading days) holds only about 28-30.
  - The standard error of an IC estimated on N independent observations is roughly 1/√N. That gives about 0.14 for training (N ≈ 50) and about 0.18-0.19 for test (N ≈ 28-30).
  - **An IC of 0.15-0.3 on the test window is therefore within about 1-1.5 standard errors of zero.** This follows directly from the brief's numbers and should shape how results are judged.
- **Triple-barrier labels match the goals.** Set the profit-take near +1% to +2% (or volatility-scaled), the stop near −1% to −2% and the vertical barrier at the holding limit. The classifier then predicts "this trade will hit +1% before −X%". That is the per-trade goal (average ≥1%, win rate ≥50%) rather than a 20-session rank correlation. Then size or filter by predicted probability, which is meta-labelling (already done).
- **Uniqueness weights.** Uniqueness weights or the sequential bootstrap reduce the effective overweighting of trending periods. That overweighting is the likely reason "more history" did not help: old overlapping samples dominate.
- **Fractional differentiation** (d ≈ 0.3-0.5) of price, oil and peer *levels* keeps level information, such as the oil price level and the WCS differential, which plain returns discard. It applies to the 51 macro features.
- **CPCV plus PBO and DSR** give a distribution of out-of-sample paths instead of one 2020-23 / 2024-26 split. With dozens of models already tried, the DSR haircut on any winner's Sharpe will be large. Applying it is the honest way to rank candidates before touching the 2024-26 test again.

### Gaps
- The brief does not say whether purging or embargo was used in the existing LightGBM folds. If not, reported in-sample ICs are likely inflated by label overlap.
- I found no published single-stock study quantifying the gain from triple-barrier over fixed-horizon labels. The evidence is mostly practitioner and book-based.

---

## Q6. Online/continual learning and concept drift, transfer learning from many stocks, contrastive/self-supervised representations, AutoML/GP alpha search

### Takeaway
Alpha decay and regime dependence are the dominant empirical facts. Classic factors lost their IC after 2021-2023, and LLM and RL strategies fail across bull/bear regimes. That makes drift-aware retraining and regime gating more promising than new model classes. Transfer from many stocks and self-supervised probes were already tested without clear gains. GP and AutoML alpha search overfit on a single series.

### Cited Findings
- Alpha158, GP-mined and RSI factor ICs on CSI500 decayed from about 0.022-0.036 to near zero over 2021-2024. LightGBM with Alpha158 was flat on S&P 500 from 2023. — [arXiv 2502.16789](https://arxiv.org/html/2502.16789v2)
- LLM and RL strategies fail asymmetrically across regimes: too conservative in bull markets and too aggressive in bear markets. — [arXiv 2505.07078](https://arxiv.org/html/2505.07078v5)
- Expanding to global data helped linear models (+0.43 to +0.60 R² points) but slightly hurt tree ensembles. This mirrors the project's finding that pooling did not clearly help. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- ADWIN adaptive-window drift detection (Bifet and Gavaldà 2007) and streaming-ML tooling such as the `river` library [bg]. — [ADWIN paper](https://doi.org/10.1137/1.9781611972771.42); [river](https://riverml.xyz)

### Inferences
- **Cheap, promising tests (not on the tested list):**
  - Rolling or exponentially-decayed training windows. Train on the last 12-24 months with sample decay and compare against an expanding window.
  - Drift detectors (ADWIN, Page-Hinkley) on the model's rolling IC or calibration error, used to trigger retraining or *switch the strategy off*.
  - A Hidden Markov or Markov-switching regime model (volatility, oil trend) used to gate long/short/flat. This is the minimal mixture-of-experts.
- **The monthly goal and drift.** "At most two losing months, each no worse than −10%" is a risk constraint. A drift-triggered flat position does more for it than a better point forecast.
- **Transfer learning** beyond the pooling already tried is mainly available through finance-pretrained foundation models (Kronos, finance-pretrained Chronos), which are the "many stocks → one" route with the best evidence (Q1).
- **Contrastive learning** (TS2Vec, TS-TCC) would be materially different from the PatchTST masked-SSL probe already done only in objective, not in data. Low expected value.
- **GP and AutoML** (gplearn already tested) are high-risk because of multiple-testing inflation. If used at all, use them only with the DSR/PBO correction from Q5.

### Gaps
- I found no rigorous study on single-stock intraday drift-triggered retraining with after-cost results.
- No quantitative evidence on optimal retraining frequency for 5-minute equity models.

---

## Q7. What does careful evidence (Gu-Kelly-Xiu, "virtue of complexity", critiques, replications) imply about realistic gains for a single stock?

### Takeaway
The careful literature shows that ML gains in asset pricing come from *cross-sectional* prediction over thousands of stocks with monthly R² below 1%, often concentrated in small, illiquid names. Single-stock time-series timing is the hardest case. Kelly-Malamud-Zhou's "virtue of complexity" in market timing was shown by Nagel (2025) to be essentially volatility-timed momentum produced mechanically by the method. Expect true single-stock ICs in the low single digits to about 0.1. The project's 0.15-0.3 should be treated as noisy until confirmed by purged, deflated tests.

### Cited Findings
- Gu, Kelly and Xiu (RFS 2020): monthly out-of-sample R² for individual stocks is about 0.3-0.4% for the best models (neural nets and trees). Dominant predictors are momentum, liquidity and volatility. [bg] — [RFS](https://academic.oup.com/rfs/article/33/5/2223/5758276)
- Kelly, Malamud and Zhou, "The Virtue of Complexity in Return Prediction" (JF 2024, vol 79(1), pp. 459-503) argue that heavily over-parameterized models (random Fourier features) improve *market* timing. — [EconPapers](https://econpapers.repec.org/RePEc:bla:jfinan:v:79:y:2024:i:1:p:459-503); [JF PDF](https://economics.yale.edu/sites/default/files/2024-01/The%20Journal%20of%20Finance%20-%202023%20-%20KELLY%20-%20The%20Virtue%20of%20Complexity%20in%20Return%20Prediction%20%281%29.pdf)
- Nagel (NBER w34104, 2025), "Seemingly Virtuous Complexity in Return Prediction":
  - When features greatly outnumber observations, the random-Fourier-feature forecast becomes a similarity-weighted average of past returns. In short windows similarity tracks recency, so the forecast is a recency-weighted average of returns, i.e. *volatility-timed momentum*.
  - On artificial mean-reverting data the method still builds momentum and does poorly. Historical success therefore reflects "the strategy happening to fit past data", not extracted signal.
  - [NBER](https://www.nber.org/papers/w34104); [BFI WP](https://bfi.uchicago.edu/wp-content/uploads/2025/08/BFI_WP_2025-104.pdf)
- At daily frequency across 18M observations, the best models reach directional accuracy of only about 51-52% and out-of-sample R² of zero or below. — [arXiv 2511.18578](https://arxiv.org/html/2511.18578)
- In the per-ticker 20-day test, the best gains over the random walk were mostly insignificant (2 of the cases at p < 0.05, uncorrected). — [arXiv 2606.27100](https://arxiv.org/html/2606.27100)
- Jiang, Kelly and Xiu, "(Re-)Imag(in)ing Price Trends" (JF 2023): CNN-on-chart signals are profitable mostly in the cross-section, and weaker for large caps. [bg] — [SSRN 3756587](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3756587)

### Inferences
- **The headline Sharpe ratios are not achievable here.** The 5-7 Sharpes in 2511.18578 come from daily-rebalanced long-short deciles over about 10,000 stocks before costs. They do not translate to one large-cap stock.
- **A pessimistic but realistic prior** for a CNQ timing signal: directional hit rate 52-55% and a true IC of about 0.05-0.10. The goals (average trade ≥1%, win rate ≥50%, 8 of 12 good months) then require *selectivity*, meaning few high-conviction trades held for days rather than minutes. CNQ's daily volatility of about 2% means a 1% average intraday edge is implausible.
- **Volatility-timed momentum is the null to beat.** Given Nagel, a simple volatility-scaled momentum or trend rule on CNQ, oil and the XLE energy ETF should be the baseline that every ML model must beat on the same purged folds.

### Gaps
- I found no published replication of ML timing on a single energy large cap at 5-minute frequency.
- Gu-Kelly-Xiu and Jiang-Kelly-Xiu numbers are cited from background knowledge, not re-fetched.

---

## Q8. Catalogue summary and ranked list of untested methods (gaps) for this project

### Takeaway
The highest-value untested items are about *evaluation and labelling*, not new models:
- purged/embargoed CV with CPCV, PBO and DSR
- triple-barrier and trend-scanning labels with uniqueness weights
- regime and drift gating

Next come TabPFN and the finance-pretrained Kronos as drop-in learners or feature generators, and LLM news features if news data can be had. New deep architectures, GNNs, diffusion and RL variants rank lowest.

### Cited Findings
Each entry gives: what the method predicts or decides; evidence; data/compute needs; fit for this project.

| # | Method family (status) | Predicts / decides | Key evidence | Data / compute | Fit for CNQ project |
|---|---|---|---|---|---|
| 1 | Purged/embargoed walk-forward CV, CPCV, PBO, Deflated Sharpe (GAP) | Model-selection reliability | [SSRN 2460551](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2460551), [SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253) [bg] | CPU, trivial | Essential: overlapping 20-day labels, about 30 independent test periods |
| 2 | Triple-barrier and trend-scanning labels, uniqueness weights, fractional differentiation (GAP; meta-labelling done) | Probability of hitting +x% before −y% | [AFML](https://www.wiley.com/en-us/Advances+in+Financial+Machine+Learning-p-9781119482086) [bg] | CPU | Directly encodes the ≥1%-per-trade goal |
| 3 | Regime / drift gating: HMM, ADWIN, decayed windows (GAP) | Trade on or off, exposure | Regime failure in [FINSABER](https://arxiv.org/html/2505.07078v5); decay in [AlphaAgent](https://arxiv.org/html/2502.16789v2) | CPU | Targets the losing-month cap |
| 4 | TabPFN v2/2.5/3, TabPFN-TS (PENDING) | Return or label distribution from features | [arXiv 2501.02945](https://arxiv.org/html/2501.02945v3), [TabPFN-3](https://arxiv.org/pdf/2605.13986); no finance-return evidence | GPU helpful; ≤10k rows fine | Best small-data fit; no tuning |
| 5 | Kronos (finance-pretrained OHLCV FM) (GAP) | Next-candle forecasts, volatility, embeddings | [arXiv 2508.02739](https://arxiv.org/html/2508.02739v1) (claims +93% RankIC vs TSFM) | 25M-500M parameters, GPU for large | Native candles, multi-frequency; check cutoff and leakage |
| 6 | Generic TSFMs: TimesFM 2.5, Chronos-2, Moirai 2, TTM, Lag-Llama (PENDING) | Point and quantile forecasts | Poor zero-shot ([2511.18578](https://arxiv.org/html/2511.18578)); small, mostly insignificant per-ticker wins ([2606.27100](https://arxiv.org/html/2606.27100)) | GPU or CPU inference | Use for volatility or as features; low as a return signal |
| 7 | LLM headline / event sentiment, FinBERT (PENDING / GAP) | News-driven drift | Drift predictable, small caps and negative news, decaying ([2304.07619](https://arxiv.org/abs/2304.07619v6)) | News feed plus API | Needs time-stamped news; cutoff leakage risk |
| 8 | Learning-to-rank within month, e.g. LambdaRank over candidate trades (GAP) | Top-k trade selection per month | No single-stock evidence found | CPU | Aligns with the "8 of 12 months" structure; experimental |
| 9 | Offline RL / optimal stopping for exits (IQL, CQL, fitted-Q) (GAP) | Exit timing | No strong evidence; RL baselines weak in [FINSABER](https://arxiv.org/html/2505.07078v5) | CPU or GPU | Only narrow use on fixed entries |
| 10 | Behaviour cloning / inverse RL of the user's own trades (GAP) | Replicates discretionary entries | No evidence found | Needs trade log | Matches the "screenshots" origin of the project |
| 11 | LLM factor mining: AlphaAgent, Alpha-GPT, AlphaGen (GAP) | Formulaic alpha expressions | IC about 0.02 cross-sectional ([2502.16789](https://arxiv.org/html/2502.16789v2)) | LLM API | Overfits one series; idea source only |
| 12 | Mamba, xLSTM, iTransformer, TimesNet, KAN (GAP) | Forecasts | iTransformer and KAN mostly negative skill ([2606.27100](https://arxiv.org/html/2606.27100)) | GPU | Same family as failed DL |
| 13 | GNN over peers, MoE (GAP) | Peer-aware forecasts | Gains need large cross-sections | GPU | Low; pooling already null |
| 14 | Diffusion forecasting / generation (GAP) | Scenario distributions | No finance OOS evidence found | GPU | Low; synthetic data already tested |
| 15 | LLM trading agents: FinMem, FinAgent (GAP) | End-to-end decisions | Edge deteriorates over long horizons ([2505.07078](https://arxiv.org/html/2505.07078v5)) | LLM API, costly | Not recommended |
| 16 | Random-Fourier-feature "complex" models (GAP) | Timing | Equivalent to volatility-timed momentum ([NBER w34104](https://www.nber.org/papers/w34104)) | CPU | Use volatility-timed momentum as the baseline instead |

### Inferences
**Ranked by expected promise for this project:**
1. Purged and embargoed walk-forward CV plus CPCV/PBO/DSR on all existing models.
2. Triple-barrier and trend-scanning relabelling with uniqueness weights. Retrain LightGBM and TabPFN on these labels.
3. Regime and drift gating: HMM on volatility and oil trend, drift-triggered flat periods, decayed training windows.
4. TabPFN (v2, 2.5 or 3) on the existing feature sets.
5. Kronos embeddings, volatility forecasts and 5-minute candle forecasts as features.
6. Generic TSFMs (pending) used as volatility and quantile feature generators, not as return signals.
7. LLM or FinBERT oil and company news features, if news data and post-cutoff models are available.
8. Within-month learning-to-rank for trade selection.
9. Exit-timing via optimal stopping or offline RL.
10. Behaviour cloning of the user's own trades.

Everything else (new DL architectures, GNN, MoE, diffusion, LLM agents, LLM factor mining, GP) is low priority.

**Pitfalls to flag:**
- **Leakage from label overlap.** Purge any training sample whose 20-session label window overlaps the validation or test window, and embargo about 1-2 label lengths after it.
- **Pretraining contamination.** Kronos, TSFMs and LLMs may have seen 2024-2026 data. Verify cutoffs or restrict the test to post-cutoff data.
- **Test reuse.** The 2024-26 test has about 30 independent 20-day periods. Each extra peek inflates false discovery, so apply DSR with the full count of trials.
- **Feature timing at 5 minutes.** Peer and ETF bars must be aligned to the bar close. Macro releases must use release timestamps, not reference dates.
- **Costs and the goal structure.** A ≥1% average trade implies multi-day holds or highly selective intraday trades. Evaluate monthly goals on after-cost, after-slippage P&L.

### Gaps
- No single source evaluates any of these methods on a single energy stock at 5-minute frequency with monthly-goal metrics. The ranking above is inference from the cross-sectional and per-ticker daily evidence cited, plus the project's own small-sample constraints.
