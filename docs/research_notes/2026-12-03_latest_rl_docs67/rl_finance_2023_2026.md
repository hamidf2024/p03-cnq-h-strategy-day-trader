# Latest RL and Agentic-AI Methods in Finance/Trading (2023-2026), and Their Fit to a CNQ 5-min, One-Signal-a-Month Strategy

Scope note: 17 tool calls were used. Items marked "VERIFIED" were confirmed from a primary source fetched in this session. Items marked "RECALL (unverified)" come from background knowledge and are listed only in Gaps or Inferences so the report writer can decide whether to re-verify. Peer-review status is stated for each paper.

Project recap used for the adaptation ideas: one stock (CNQ), about 1 buy signal a month, about 34 training months (2021-2023), 5 oil peers plus sector ETFs from 2020-07, 5-min bars. Stake 1 at signal close (+3% target, 10-15% stop), optional stake 2, fixed $1,000 per trade. The goals are monthly and per-trade. The only crash month (July 2021, a four-day sector slide) could not be told apart from recoverable dips by day 2. Already tried: PPO, bandits, ADP stopping, constrained RL, safety guards, Saute planner, adversarial certification.

---

## Q1. FinRL Contests (2023-2025) and the FinRL-Meta / TradeMaster benchmarks: what they are and what they show

### Takeaway
The FinRL contests have moved from pure DRL stock trading (2023) to hybrids: LLM-generated news signals fed into RL (2024-2025), plus factor engineering and ensembles for crypto. The main lesson the organizers stress is that RL policies are unstable across seeds and hyperparameters, so ensembles are needed. The overview paper is a preprint, and the copy fetched here does not report winners' out-of-sample numbers.

### Cited Findings
- Overview paper: "FinRL Contests: Benchmarking Data-driven Financial Reinforcement Learning Agents," Keyi Wang, Nikolaus Holzer, Ziyi Xia, Yupeng Cao, Jiechao Gao, Anwar Walid, Kairong Xiao, Xiao-Yang Liu Yang (Columbia, Stevens, Stanford, Columbia Business School). arXiv:2504.02281 (v4, July 2025). **Preprint.** — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **2023 (ACM ICAIF 2023):** "Data-Centric Stock Trading" on the 30 Dow constituents, with the focus on data and feature engineering. — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **2024 (ACM ICAIF 2024)** had two tasks:
  - "LLM-Engineered Signals with RLMF" (reinforcement learning from market feedback: LLMs produce trading signals from news, and market returns provide the reward).
  - "Crypto Trading with Ensemble Learning," trading BTC at the second level.
  - [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **2025 (IEEE IDS and IEEE CSCloud)** had three tasks:
  - "FinRL-DeepSeek for Stock Trading" (FinRL agents plus DeepSeek-derived sentiment and risk scores from news).
  - "FinRL-AlphaSeek for Crypto," a two-stage pipeline of factor engineering/selection followed by ensemble learning.
  - FinAI Contest 2025 crypto task.
  - Sources: [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4); [FinRL 2025 contest docs](https://finrl-contest.readthedocs.io/en/latest/finrl2025/overview.html); [Task 1 FinRL-DeepSeek](https://finrl-contest.readthedocs.io/en/latest/finrl2025/task1.html); [FinAI Contest 2025](https://open-finance-lab.github.io/FinAI_Contest_2025)
- **Data:**
  - Daily stock OHLCV for 1999-2023 and second-level crypto LOB data.
  - About 15M FNSPID news articles on S&P 500 names.
  - Ten indicators: MACD, Bollinger, RSI, CCI, DX, moving averages, VIX, turbulence.
  - For LOB data, 101 alpha factors were built, and an RNN distilled them to 8 factors.
  - The stock state has dimension K(I+2)+1, which is 181 for 30 stocks and 4 indicators.
  - [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **Participation:** 200+ participants from 100+ institutions. Team counts were 46 (2023), 21 (2024) and 85 (2025). — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **Ensembles:** the organizers state that "Ensemble methods have shown effectiveness in mitigating policy instability." They motivate this by RL sensitivity to hyperparameters, market noise and random seeds. They also promote GPU massively parallel environments to remove the sampling bottleneck. — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **Missing results:** the fetched v4 HTML has section headings, but no body text, for the evaluation protocol (5.2) and performance results (6). Winner methods and out-of-sample numbers could not be extracted. — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **Related paper:** arXiv:2505.06408 appears in the contest search results as a related contest paper. Its content was not fetched. — [arXiv 2505.06408](https://arxiv.org/html/2505.06408v2)

### Inferences
- **What the contest data needs:** contest tasks assume many assets, many years of daily bars, or very high-frequency crypto with millions of samples. None of them looks like a regime of about 34 decision events. The headline lesson that transfers to CNQ is "ensemble to reduce policy variance," not any particular agent.
- **Failure modes visible in the design:** turbulence and VIX features plus ensembles respond to regime shifts. These are similar in spirit to the project's safety guards, which already failed to separate July 2021 by day 2.
- **Adaptation idea (CNQ):**
  - Replace a single learned policy with a vote across rule variants and seeds, such as 5-15 stop/target/second-stake variants selected on different leave-one-month-out folds.
  - Deploy stake 2 only when a supermajority agrees.
  - This is the FinRL-AlphaSeek "factor selection then ensemble" pattern scaled down to rules. Its value is lower variance across months, which matches the monthly-consistency goals (8 of 12 months positive, no month below -10%).

### Gaps
- Winning teams' methods and their test-period results for 2023, 2024 and 2025 were not obtained. The PDF sections were empty in the HTML copy.
- RECALL (unverified):
  - FinRL-Meta (Liu et al.) was a NeurIPS 2022 Datasets & Benchmarks paper offering "market environments" plus a DataOps pipeline.
  - TradeMaster (Sun et al., NTU) was a NeurIPS 2023 Datasets & Benchmarks paper with 13 RL-for-trading algorithms across 4 market types and a PRUDEX evaluation toolkit.
  - Neither was re-fetched this session.

---

## Q2. LLM-based trading agents (FinMem, FinAgent, FinCon, TradingAgents): mechanisms and whether the results hold out of sample

### Takeaway
LLM agents add memory, reflection and multi-agent debate on top of a frozen LLM (GPT-4-class). Their headline results come from short test windows of about 6-9 months on a handful of tech or meme stocks. When tested over 2000-2024 on 100+ symbols, including delisted ones (FINSABER, KDD 2026), their edge largely disappears. They are too conservative in bull markets and too aggressive in bear markets, and replicated FinMem numbers are far below those originally reported.

### Cited Findings
- **FinCon** ("A Synthesized LLM Multi-Agent System with Conceptual Verbal Reinforcement for Enhanced Financial Decision Making"):
  - **Authors:** Yangyang Yu, Zhiyuan Yao, Haohang Li, et al. (Stevens Institute of Technology, Harvard, The Fin AI), with Qianqian Xie as corresponding author. arXiv:2407.06567.
  - **Venue:** **peer-reviewed at NeurIPS 2024** (Main Conference proceedings).
  - [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3); [NeurIPS 2024 proceedings](https://proceedings.neurips.cc/paper/2024/hash/f7ae4fe91d96f50abc2211f09b6a7e49-Abstract-Conference.html)
- **FinCon mechanism:**
  - Seven analyst agents, each handling one data source, feed a single manager agent that decides trades.
  - Within an episode, a sharp drop in daily CVaR triggers a risk alert, and the manager turns risk-averse for that day.
  - Across episodes, "conceptual verbal reinforcement" compares trajectories and updates prompts by textual gradient descent. The "learning rate" is the overlap of decisions between consecutive episodes.
  - Backbone is GPT-4-Turbo at temperature 0.3.
  - [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3)
- **FinCon periods:**
  - LLM training ran 2022-01-03 to 2022-10-04, and testing ran **2022-10-05 to 2023-06-10**.
  - DRL baselines trained on 2018-01-01 to 2022-10-04.
  - Results are the median of 5 runs.
  - [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3)
- **FinCon reported results** (CR % / Sharpe / MDD %) on the test window:

  | Ticker | FinCon | Comparison |
  |---|---|---|
  | TSLA | 82.9 / 1.97 / 29.7 | FinMem CR 34.6; best DRL 1.4 |
  | NFLX | 69.2 / 2.37 / 20.8 | |
  | AMZN | 24.8 / 0.90 / 25.9 | |
  | NIO | 17.5 / 0.34 / 40.6 | |
  | MSFT | 31.6 / 1.54 / 15.0 | |
  | AAPL | 27.4 / 1.60 / 15.3 | |
  | GOOG | 25.1 / 1.05 / 17.5 | |
  | COIN | 57.0 / 0.83 / 42.7 | |

  - Portfolio 1 (TSLA/MSFT/PFE) reports CR 113.8, Sharpe 3.27.
  - MDD is not always the lowest. For example, GA has a lower MDD on NIO and GOOG.
  - [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3)
- **FinCon leakage and selection risks (not discussed by the authors):**
  - A stock-selection agent picked tickers using news volume "during the combined training and testing periods."
  - DRL baselines used a different data history.
  - GPT-4-Turbo's pretraining data overlaps the 2022-2023 test window.
  - [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3)
- **FINSABER** ("Can LLM-based Financial Investing Strategies Outperform the Market in Long Run?"):
  - **Authors:** Weixian Waylon Li, Hyeonjun Kim, Mihai Cucuringu, Tiejun Ma (Edinburgh, SKKU, UCLA/Oxford). arXiv:2505.07078.
  - **Venue:** **peer-reviewed, KDD 2026.**
  - The framework uses prices, news and 10-K/10-Q filings over 2000-2024 on 100+ symbols, includes delisted stocks, and backtests on rolling windows.
  - [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **FINSABER replication of the original window** (TSLA, NFLX, AMZN, MSFT, 2022-10-06 to 2023-04-10):
  - FinMem consistently beat benchmarks only on TSLA. FinAgent showed no consistent improvement.
  - A two-month extension of the window changed LLM results substantially.
  - Replicated FinMem on TSLA with GPT-4o-mini gave Sharpe 0.93 and CR 19.9%. The original paper reported Sharpe 2.68 and CR 61.8%.
  - [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **FINSABER regime finding:** "LLM strategies are overly conservative in bull markets... and overly aggressive in bear markets, incurring heavy losses." — [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **FINSABER bias taxonomy:**
  - Survivorship bias, including "preinclusion bias," with cited annual distortion of 0.1-0.9%.
  - Look-ahead from choosing symbols or parameters on full-period outcomes.
  - Data snooping.
  - The mitigations are rolling windows and window-start-aligned data.
  - [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **FinAgent** is a KDD 2024 paper (NTU, Bo An group), per the hosted KDD24 PDF. Its content was not fetched. — [KDD24 FinAgent PDF](https://personal.ntu.edu.sg/boan/papers/KDD24_FinAgent.pdf)

### Inferences
- **Out-of-sample quality is weak:**
  - Every headline LLM-agent result checked here uses one window of 6-9 months in 2022-2023.
  - That window sits inside the backbone LLM's pretraining period.
  - The tickers are high-attention names that the LLM has memorized heavily (see Q4).
  - The only large-scale, bias-aware, peer-reviewed re-test (FINSABER) does not support a durable edge.
- **Pros:**
  - They can read unstructured text such as news, filings and OPEC headlines.
  - Their decisions are interpretable.
- **Cons:**
  - API cost.
  - Non-determinism, which shows up in median-of-5 reporting.
  - Results are heavily window-dependent.
  - Behavior is pro-cyclical in exactly the wrong direction for a dip-buying strategy: "too aggressive in bear markets."
- **Data needs:** a news feed with timestamps, filings, and prices. Their own learning step (verbal reflection) needs very few episodes. That is why they look attractive for a 34-episode problem, but it is also why they overfit narratives.
- **Adaptation idea (CNQ):**
  - Do not use an LLM agent as the trader.
  - At most, use an LLM as a frozen, timestamp-restricted feature extractor. For example, classify whether the sector-wide 5-min slide on day 1-2 coincides with a macro/oil-supply news shock (OPEC+, inventory surprise, demand scare) or is idiosyncratic or technical.
  - Feed that as a single binary feature into the existing stake-2 gate.
  - It must be validated only on post-cutoff months (see Q4). Because July 2021 is inside every modern LLM's training data, the LLM "knows" it was a crash month, so any 2021-2023 backtest of such a feature is contaminated.

### Gaps
- RECALL (unverified):
  - FinMem: Yangyang Yu et al., arXiv:2311.13743. A layered-memory agent with character profiles. Published at an AAAI 2024 spring symposium/ICLR workshop (venue uncertain).
  - TradingAgents: Yijia Xiao, Edward Sun, Di Luo, Wei Wang, arXiv:2412.20138. A multi-agent firm with fundamental, sentiment, news and technical analysts, bull/bear researcher debate, a trader and a risk team. Tested on roughly Jan-Mar 2024 on AAPL/GOOGL/AMZN. Preprint.
  - FinGPT: AI4Finance, arXiv:2306.06031. Open-source LoRA fine-tuning; "RLSP" (RL on stock prices) was proposed as a direction.
  - None of these were fetched this session, and their exact numbers are not reported here.
- FINSABER's per-window aggregate numbers for the 20-year test were in the truncated portion of the page and were not extracted.

---

## Q3. RL fine-tuning of LLMs for trading (Trading-R1, Trade-R1, RLMF / FinRL-DeepSeek)

### Takeaway
Since DeepSeek-R1 (2025), groups have applied GRPO-style RL with verifiable rewards to small LLMs (around 4B parameters), using labels derived from forward returns. Trading-R1 reports Sharpe of about 0.9-2.7 on six large-cap tickers. That result comes from a single 3-month window (Jun-Aug 2024) that lies inside its own stated training-data span. This is a textbook look-ahead and contamination risk, so the result should not be treated as out-of-sample evidence.

### Cited Findings
- **Trading-R1** ("Trading-R1: Financial Trading with LLM Reasoning via Reinforcement Learning"):
  - Authors: Yijia Xiao, Edward Sun, Tong Chen, Fang Wu, Di Luo, Wei Wang (UCLA, UW, Stanford). arXiv:2509.11420 (Sept 2025). **Preprint.**
  - [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420); [IDEAS listing](https://ideas.repec.org/p/arx/papers/2509.11420.html)
- **Trading-R1 mechanism:**
  - Base model is Qwen3-4B.
  - SFT with LoRA on "reverse-reasoning-distilled" investment theses, with traces recovered from o3-mini and o4-mini.
  - Then GRPO reinforcement fine-tuning, with a three-stage easy-to-hard curriculum (Structure, Claims, Decision) and self-distillation at each stage.
  - Compute: 8xH100 for SFT, 8xH200 for RL.
  - [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420)
- **Trading-R1 data (Tauric-TR1-DB):**
  - About 100k samples, 14 tickers, 5 data sources, covering **2024-01-01 to 2025-05-31**.
  - Labels are 5 classes (Strong Sell to Strong Buy) from volatility-adjusted forward returns over 3, 7 and 15 days.
  - [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420)
- **Trading-R1 test and results:**
  - Test window is **2024-06-01 to 2024-08-31**.
  - Reported CR / Sharpe / hit rate / MDD:

    | Ticker | CR % | Sharpe | Hit rate % | MDD % |
    |---|---|---|---|---|
    | NVDA | 8.08 | 2.72 | 70.0 | 3.80 |
    | AAPL | 5.82 | 1.80 | 63.6 | 3.68 |
    | MSFT | 2.38 | 0.87 | 60.4 | 1.90 |
    | AMZN | 5.39 | 1.72 | 63.0 | 3.20 |
    | META | 5.12 | 0.86 | 50.0 | 4.65 |
    | SPY | 3.34 | 1.60 | 64.0 | 1.52 |

  - Small and reasoning models (o3-mini, o4-mini, DeepSeek) often had negative returns. GPT-4.1 was the strongest baseline.
  - The SFT-only variant matched the full model's NVDA Sharpe (2.72) with lower MDD.
  - [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420)
- **Trading-R1 leakage red flags:**
  - The paper calls Jun-Aug 2024 "held-out" and "excluded from the training data," but its stated data span (Jan 2024 to May 2025) contains that window.
  - The test tickers are in the training universe.
  - The distillation teachers (o3/o4-mini) have undisclosed pretraining cutoffs.
  - There is only one 3-month window.
  - The text and table disagree: the text gives NVDA Sharpe 1.88 and the table gives 2.72.
  - [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420)
- **Trade-R1** ("Bridging Verifiable Rewards to Stochastic Environments via Process-Level Reasoning Verification"), arXiv:2601.03948 (Jan 2026), is a follow-up that addresses the problem that market rewards are noisy rather than verifiable. **Preprint.** Its content was not fetched. — [arXiv 2601.03948](https://arxiv.org/pdf/2601.03948)
- **RLMF in the contests:** the FinRL Contest 2024 formalized "LLM-Engineered Signals with RLMF," which fine-tunes an LLM's news signals using market returns as feedback. The 2025 version feeds DeepSeek sentiment and risk scores into PPO/CPPO-style FinRL agents. — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4); [Task 1 FinRL-DeepSeek](https://finrl-contest.readthedocs.io/en/latest/finrl2025/task1.html)

### Inferences
- **Why these were developed:** they borrow the R1 recipe (SFT warm start, then GRPO on verifiable rewards). Market returns are not truly verifiable because they are stochastic, which is the problem Trade-R1 targets. Small models are used so the result is deployable.
- **Data needs:** around 100k labeled text-plus-price samples, many tickers, and multi-GPU training. That is orders of magnitude beyond one stock with about 34 events.
- **Failure modes:**
  - Forward-return labels plus overlapping train and test calendars give look-ahead.
  - Teacher-model contamination.
  - Single-window evaluation.
  - Reward hacking on noisy labels.
- **Adaptation idea (CNQ):**
  - What transfers is the *curriculum and label design*, not the LLM.
  - Build volatility-adjusted forward-return labels for every 5-min bar after a signal (does price reach +3% before -X% within N days?).
  - Use these to train a small, conventional classifier on the peers/ETF panel. That multiplies 34 events into thousands of bar-level samples.
  - Purge and embargo the folds by month, so labels never cross into the test month. This is exactly the bug Trading-R1 appears to have.

### Gaps
- No independent replication of Trading-R1 or Trade-R1 was found.
- No RL-fine-tuned trading LLM evaluated on a strictly post-cutoff, multi-year window was found.

---

## Q4. LLM look-ahead and memorization leakage: evidence and tests

### Takeaway
Strong 2025 evidence, with authors at the University of Florida and CUHK, shows that LLMs memorize index levels, stock prices and macro prints before their cutoff. Neither instructions nor entity masking removes this. Any LLM backtest on pre-cutoff data, including all of 2021-2023 for CNQ, should be presumed inflated.

### Cited Findings
- **"The Memorization Problem: Can We Trust LLMs' Economic Forecasts?"**, Alejandro Lopez-Lira, Yuehua Tang, Mingyin Zhu (University of Florida). arXiv:2504.14765. **Preprint.** — [arXiv 2504.14765v2](https://arxiv.org/html/2504.14765v2)
- **What GPT-4o (cutoff Oct 2023) recalls:**
  - S&P 500 levels on specific dates.
  - Unemployment to within 0.1 point.
  - Quarterly GDP.
  - Dow and Nasdaq levels, and individual stock prices (stronger for prominent stocks and recent periods).
  - There is no comparable recall after the cutoff.
  - [arXiv 2504.14765v2](https://arxiv.org/html/2504.14765v2)
- **Magnitude:**
  - GDP threshold accuracy was 97.6-98.0% even under a prompted "pretend cutoff 2010" instruction, versus about 40% on real post-cutoff data.
  - Anonymized earnings calls were re-identified at 100% for Apple, Meta and Microsoft, and above 85% for all of the Magnificent Seven.
  - [arXiv 2504.14765v2](https://arxiv.org/html/2504.14765v2)
- **Mitigations that fail:**
  - Instructions to ignore later data fail.
  - Entity and date masking fails because the model reconstructs the firm and date.
  - "Unlearning" by fine-tuning cannot be verified.
  - The authors recommend post-cutoff evaluation and caution against small post-cutoff samples as robustness checks.
  - [arXiv 2504.14765v2](https://arxiv.org/html/2504.14765v2)
- **"Detecting Lookahead Bias in LLM Forecasts"**, Zhenyu Gao, Wenxi Jiang, Yutong Yan (CUHK Business School). arXiv:2512.23847 (Dec 2025). **Preprint.** — [arXiv 2512.23847](https://arxiv.org/html/2512.23847v1)
- **The LAP statistic:**
  - It proposes "Lookahead Propensity" (LAP), a Min-K% token-probability membership score (K = 20%).
  - It regresses outcomes on prediction × LAP.
  - With Llama-3.3 on news headlines, a 1-SD prediction is associated with about +0.197% next-day return. A 1-SD increase in LAP adds about +0.077%, roughly 37% of the base effect.
  - Small-cap predictability is largely LAP-driven.
  - A Llama-2 placebo on post-release data (Sept 2023 to Dec 2024) is insignificant.
  - [arXiv 2512.23847](https://arxiv.org/html/2512.23847v1)
- **Further 2026 preprints in the same thread** (titles from search, content not fetched):
  - arXiv:2601.13770.
  - arXiv:2603.26797.
  - "Summoning the Oracle to Slay It: Mitigating Look-Ahead Bias in Financial Backtesting with LLMs," arXiv:2605.24564.
  - [arXiv 2601.13770](https://arxiv.org/pdf/2601.13770); [arXiv 2603.26797](https://arxiv.org/pdf/2603.26797.pdf); [arXiv 2605.24564](https://arxiv.org/pdf/2605.24564)
- **Window selection is also look-ahead:** FINSABER separately flags choosing symbols or parameters using full-period outcomes as a form of look-ahead bias. — [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)

### Inferences
- **For CNQ, leakage is near-certain:**
  - CNQ is a large TSX/NYSE name.
  - Oil events of July 2021, the 2022 energy spike, and OPEC+ decisions are all in the pretraining of any 2024-2026 LLM.
  - Every published LLM-agent result checked here (FinCon, FinMem replications, Trading-R1) tested on windows inside the backbone's pretraining period.
- **Practical rules for this project:**
  1. Any LLM-derived feature may be evaluated only on months after the model's documented cutoff, so with current models realistically 2025-2026 forward months.
  2. Report the LAP-style interaction test if historical text is used.
  3. Prefer fixed open-weight checkpoints with known cutoffs so results can be reproduced.
  4. Treat 12 post-cutoff months as low-power. They can falsify a feature but not confirm it.

### Gaps
- No study specific to oil or energy equities, or to intraday 5-min data, was found.
- The contents of the three 2026 look-ahead papers were not reviewed.

---

## Q5. Transformer and diffusion-based trading policies (Decision Transformer, diffusion policies)

### Takeaway
Transformer and diffusion sequence-modeling policies (Decision Transformer and its variants) mostly come from generic offline-RL work evaluated on robotics benchmarks (D4RL). Trading uses are preprints with short tests. They need large offline datasets of trajectories and do not fit a 34-episode problem.

### Cited Findings
- **"Pretrained LLM Adapted with LoRA as a Decision Transformer for Offline RL in Quantitative Trading"**, arXiv:2411.17900 (Nov 2024), q-fin.CP. **Preprint.** It uses a pretrained LLM backbone (LoRA-adapted) as a return-conditioned Decision Transformer trained on offline trading trajectories. Content was not fetched. — [arXiv 2411.17900](https://arxiv.org/html/2411.17900v1)
- **DRDT3** ("Diffusion-Refined Decision Test-Time Training Model"), Xingshuai Huang, Di Wu, Benoit Boulet (McGill), arXiv:2501.06718.
  - **Mechanism:** a Decision-TTT transformer predicts a coarse action, then a 5-step DDPM diffusion model refines it.
  - **Domain:** it is **not a trading paper**. It is evaluated only on D4RL MuJoCo and AntMaze.
  - **Results:** 83.6 normalized score on Gym locomotion vs 74.7 for DT; 79.6 vs 56.1 on AntMaze.
  - [arXiv 2501.06718](https://arxiv.org/html/2501.06718v1)
- **"Factor-Based Conditional Diffusion Model for Portfolio Optimization,"** arXiv:2509.22088 (Sept 2025). **Preprint.** It applies diffusion as a generative model of returns conditioned on factors for portfolio construction. Content was not fetched. — [arXiv 2509.22088](https://arxiv.org/html/2509.22088v1)

### Inferences
- **Why developed:**
  - DT reframes RL as sequence modeling conditioned on a target return, which avoids bootstrapping instability.
  - Diffusion models capture multimodal action or return distributions.
  - In finance, diffusion has been more useful as a *market or scenario generator* than as a policy.
- **Data needs:** thousands to millions of trajectories. With 34 signal months, a DT would essentially memorize them.
- **Adaptation idea (CNQ):**
  - Use a conditional generative model (diffusion or simpler block bootstrap) of *joint 5-min paths of CNQ, peers and ETFs over the 4 days after a signal*, conditioned on day-1/day-2 features.
  - Use it only for stress-testing rules. Example question: how often do synthetic July-2021-like four-day sector slides arise, and what does each stop/stake-2 rule lose in them?
  - Do not train a policy on it. Generator overfitting to one crash episode is the obvious failure mode.

### Gaps
- No peer-reviewed diffusion *policy* for equity trading with a multi-year out-of-sample test was found in this session.
- Details of 2411.17900 and 2509.22088 (test periods, metrics) were not obtained.

---

## Q6. Deep hedging advances (2023-2026)

### Takeaway
Deep hedging (Buehler et al. 2019) is still being extended toward tail-risk (CVaR) objectives, robustness to distribution shift and adversarial perturbation, time-consistent dynamic risk measures, and frictions. These are mostly preprints. Its main idea is to optimize a convex risk measure of terminal P&L under frictions over simulated paths. That idea fits the project's "no month below -10%" goal more naturally than reward-maximizing RL does.

### Cited Findings
- **"Deep Hedging to Manage Tail Risk,"** Yuming Ma, arXiv:2506.22611 (June 2025). **Preprint.**
  - It extends Buehler et al. 2019 by optimizing CVaR/ES with neural networks.
  - It is tested on *crisis-period bootstrap* simulators with transaction costs, risk budgets, liquidity limits and market impact.
  - It reports a significant reduction in one-day 99% CVaR.
  - [arXiv 2506.22611](https://arxiv.org/abs/2506.22611)
- **Other preprints in this line** (from search, contents not fetched except as noted):
  - "Distributional Adversarial Attacks and Training in Deep Hedging," arXiv:2508.14757.
  - "Robust Hedging Valuation Adjustment for Deep Hedging Policies under Market Frictions," arXiv:2607.25258.
  - "Insights on Time-consistent Deep Hedging under Elicitable Dynamic Risk Measures," arXiv:2609.02014.
  - arXiv:2307.02310 and arXiv:2504.06208 also appeared.
  - [arXiv 2508.14757](https://arxiv.org/html/2508.14757v2); [arXiv 2607.25258](https://arxiv.org/pdf/2607.25258); [arXiv 2609.02014](https://arxiv.org/pdf/2609.02014); [arXiv 2307.02310](https://arxiv.org/abs/2307.02310v1); [arXiv 2504.06208](https://arxiv.org/html/2504.06208v2)

### Inferences
- **Pros:**
  - The objective is a risk measure (CVaR, entropic) rather than mean return, so tail control is built in.
  - It handles frictions.
  - It is model-agnostic given a path simulator.
- **Cons:** quality is bounded by the simulator. Crisis-bootstrap simulators include only crises that already happened, which here means one: July 2021.
- **Adaptation idea (CNQ):**
  - Recast "stake 2 or not, and where to put the stop" as a *hedging problem*.
  - The control is the stake-2 size, from 0 to 1, as a function of the intraday state.
  - The objective is to minimize CVaR at 90-95% of *monthly* P&L minus λ × mean monthly P&L, under a block bootstrap of 4-day peer/ETF 5-min paths that oversamples sector-wide slides.
  - This targets the "no month below -10%" constraint directly and gives a smooth, monotone sizing rule instead of a binary gate.
  - The adversarial-training variant (2508.14757) matches the project's earlier adversarial certification and could reuse that tooling.

### Gaps
- Peer-reviewed status of the 2025-2026 deep-hedging preprints is unknown.
- RECALL (unverified):
  - Buehler, Gonon, Teichmann, Wood, "Deep Hedging," Quantitative Finance 2019, is the peer-reviewed origin.
  - Lütkebohmert and colleagues, and Buehler's "Deep Bellman Hedging" (2022), extended it.

---

## Q7. Drawdown, CVaR-constrained and Kelly/growth-optimal RL with drawdown limits

### Takeaway
There is a steady stream of preprints on risk-aware DRL portfolios: CVaR penalties, control barrier functions, and drawdown-aware rewards. They mostly use daily multi-asset data and short tests. The classical theory of Kelly with a stop-loss, and the documented limits of Kelly, is more directly useful for sizing a second $1,000 stake than any new deep RL method.

### Cited Findings
- **"Combining Reinforcement Learning and Barrier Functions for Adaptive Risk Management in Portfolio Optimization,"** arXiv:2306.07013 (2023). **Preprint.** It applies control barrier functions to keep the RL portfolio in a safe set. — [arXiv 2306.07013](https://arxiv.org/html/2306.07013v1)
- **"Risk-Aware Deep Reinforcement Learning for Dynamic Portfolio Optimization,"** arXiv:2511.11481 (Nov 2025). **Preprint.** Content was not fetched. — [arXiv 2511.11481](https://arxiv.org/html/2511.11481v1)
- **Other 2024-2025 risk-constrained portfolio RL preprints** surfaced in search, contents not fetched: arXiv:2408.05382, arXiv:2502.02619 and arXiv:2508.01173. — [arXiv 2408.05382](https://www.arxiv.org/pdf/2408.05382); [arXiv 2502.02619](https://arxiv.org/html/2502.02619v1); [arXiv 2508.01173](https://arxiv.org/pdf/2508.01173v1)
- **Classical Kelly results:**
  - "The Kelly growth optimal strategy with a stop-loss rule," arXiv:1311.2550.
  - "On Kelly Betting: Some Limitations," arXiv:1710.01787.
  - Both are older but remain the theoretical basis for growth-optimal sizing under stop-loss and drawdown.
  - [arXiv 1311.2550](https://arxiv.org/pdf/1311.2550); [arXiv 1710.01787](https://arxiv.org/pdf/1710.01787)
- **FinCon's in-episode CVaR alert** (a sudden CVaR drop makes the agent risk-averse) is an example of CVaR used as a regime trigger rather than an optimization target. — [arXiv 2407.06567v3](https://arxiv.org/html/2407.06567v3)

### Inferences
- **Why they exist:** reward-maximizing PPO ignores tails. CVaR penalties, Lagrangian constraints, barrier functions and Saute-style state augmentation are the standard fixes. The project has already tried constrained RL, a Saute planner and safety guards, which covers this family.
- **Kelly framing for CNQ:**
  - With fixed $1,000 stakes the "bet size" is discrete (0, 1 or 2 stakes).
  - Fractional Kelly with a drawdown cap says to take stake 2 only when the conditional win probability p and payoff ratio b satisfy f* = p − (1−p)/b > threshold.
  - With a +3% target and a 10-15% stop, b is about 0.2-0.3, so f* > 0 requires p > about 0.77-0.83.
  - This gives an explicit, data-light rule: estimate p for stake 2 by conditioning on day-1/2 state with a shrinkage (Beta prior) estimate pooled across peers, and add stake 2 only when the posterior lower bound clears the Kelly break-even.
  - This is more transparent than RL and directly tied to the ">=50% winners" and "no month below -10%" goals.
- **Failure mode for all of these:** the constraint is estimated from about 1 crash in 34 months, so any CVaR estimate is dominated by July 2021. Pooling across the 5 peers' own dip events, using each peer as its own "signal" stream, is the only way to get more tail samples.

### Gaps
- No paper was found that applies drawdown- or CVaR-constrained RL to a single-stock, low-frequency (about monthly) event strategy.
- Results and test periods of the 2024-2025 risk-aware DRL preprints were not extracted.

---

## Q8. Multi-agent market simulators (ABIDES, ABIDES-Gym, JAX-LOB)

### Takeaway
JAX-LOB (Oxford, ICAIF 2023) moved limit-order-book simulation onto GPU so RL can run on thousands of parallel books. ABIDES and ABIDES-Gym provide agent-based markets. Both target market microstructure (execution, market making) at tick or LOB level, not 5-min swing signals in one stock with no LOB data.

### Cited Findings
- **JAX-LOB** ("A GPU-Accelerated limit order book simulator to unlock large scale reinforcement learning for trading"), arXiv:2308.13289 (Aug 2023), University of Oxford.
  - **Venue:** it appears in the Oxford Research Archive as a published conference/journal item. Its ACM ICAIF 2023 publication matches the search context, but the venue string was not fetched.
  - [arXiv 2308.13289](https://arxiv.org/abs/2308.13289v1); [ORA record](https://ora.ox.ac.uk/objects/uuid:eafe039c-38eb-4845-8252-05def202b71a); [Oxford Intelligent Earth page](https://intelligent-earth.ox.ac.uk/node/3645051)

### Inferences
- **Fit for CNQ:**
  - Building a LOB simulator for CNQ would require level-2 data the project does not have.
  - Calibrating an agent-based model so it reproduces a July-2021-type sector slide is unidentifiable from one event.
  - Simulators help most when the agent's own orders move the market (execution) or when you need millions of episodes for deep RL. Neither applies to $1,000 tickets.
- **Adaptation idea (CNQ):** keep only the idea of *massively parallel cheap simulation*. A vectorized (JAX or NumPy) block-bootstrap simulator over historical 5-min peer/ETF paths, including "stitched" crash segments, allows millions of Monte Carlo evaluations of each candidate rule's monthly P&L distribution. That supports the Q6 CVaR sizing and the Q1 ensemble selection.

### Gaps
- RECALL (unverified):
  - ABIDES: Byrd, Hybinette, Balch, 2019/2020 ACM SIGSIM-PADS.
  - ABIDES-Gym: Amrouni et al., ICAIF 2021.
  - Follow-up 2024-2025 JAX-LOB work: generative LOB models such as "LOBS5," and "JaxMARL-HFT."
  - None were fetched this session.
- No reported out-of-sample *trading* performance of agents trained purely in these simulators and deployed on real data was found.

---

## Q9. What holds out of sample, and synthesis for the CNQ project

### Takeaway
Across 2023-2026 the robust, peer-reviewed evidence is mostly *negative or cautionary*:
- LLM-agent edges shrink or vanish in long, bias-aware backtests (FINSABER, KDD 2026).
- LLMs memorize pre-cutoff market data, and masking does not fix it (Lopez-Lira et al.; Gao et al.).
- RL policies are seed- and hyperparameter-unstable, so ensembles are needed (FinRL contest organizers).
- Headline results such as Trading-R1 and FinCon rest on single short windows inside model pretraining periods.

For a 34-event single-stock problem, the transferable ideas are tail-risk objectives (deep hedging and CVaR), Kelly-style sizing, ensembles, and cheap massive simulation. New learners are not among them.

### Cited Findings
- **LLM agents:** too conservative in bull markets, too aggressive in bear markets, with results sensitive to a two-month window change. — [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **FinMem replication:** original TSLA Sharpe 2.68 vs replicated 0.93. — [arXiv 2505.07078v5](https://arxiv.org/html/2505.07078v5)
- **Memorization:** LLMs recall pre-cutoff prices, and instructions and masking fail. — [arXiv 2504.14765v2](https://arxiv.org/html/2504.14765v2)
- **Lookahead propensity:** accounts for about 37% of the headline news-return predictability in Llama-3.3. — [arXiv 2512.23847](https://arxiv.org/html/2512.23847v1)
- **Trading-R1:** the test window overlaps its stated training data span. — [arXiv 2509.11420](https://ar5iv.labs.arxiv.org/html/2509.11420)
- **Ensembles:** recommended against RL policy instability. — [arXiv 2504.02281v4](https://arxiv.org/html/2504.02281v4)
- **CVaR deep hedging:** CVaR objectives on crisis-bootstrap simulators reduce tail loss. This is a preprint with no live test. — [arXiv 2506.22611](https://arxiv.org/abs/2506.22611)

### Inferences
**Ranked adaptation ideas for CNQ.** Each targets the stated yearly goals and avoids methods already tried.

1. **Kelly/Bayesian stake-2 gate (Q7):**
   - The posterior lower bound of P(hit +3% before stop | day-1/2 state) must clear a break-even of about 0.77-0.83, implied by b ≈ 0.2-0.3.
   - Use a Beta prior pooled across CNQ and the 5 peers' own analogous dip events.
   - Data-light and transparent; directly protects the monthly-loss constraint.
2. **CVaR "deep-hedging-style" sizing (Q6 plus Q8):**
   - Optimize continuous stake-2 size and stop level to minimize monthly CVaR at 90-95% minus λ × mean.
   - Run it over a vectorized block-bootstrap simulator of 4-day post-signal 5-min paths that oversamples sector-wide slides.
   - Reuse the existing adversarial-certification code as the "distributional adversarial training" step (arXiv 2508.14757).
3. **Rule-variant ensemble (Q1):**
   - 5-15 rule variants, each chosen on a different leave-one-month-out fold. Stake 2 requires a supermajority.
   - Purpose: reduce month-to-month variance, which targets the 8-of-12 consistency goals.
4. **Bar-level relabeling with purged and embargoed month folds (Q3 lesson):**
   - Turns about 34 events into thousands of labeled 5-min states, for any classifier, while avoiding the train/test calendar overlap seen in Trading-R1.
5. **LLM news-shock flag (Q2/Q4), lowest priority:**
   - Only as a frozen feature, only evaluated on post-cutoff months (2025-2026).
   - Report a LAP-style leakage test.
   - Expect low statistical power: 12 months can falsify but not confirm.

**Honest expectation:** none of the 2023-2026 literature offers a method that would separate the July 2021 crash month from recoverable dips by day 2 with one example. The realistic lever is *sizing and stop design* that makes such a month survivable (under -10%), rather than predicting it.

### Gaps
- No 2023-2026 study was found on RL or LLM methods for single-stock, event-driven intraday energy-equity strategies with fewer than 50 training events. The applicability judgments above are inference.
- FinRL contest winners' out-of-sample results, TradeMaster and FinRL-Meta details, TradingAgents, FinMem and FinGPT specifics, ABIDES follow-ups, and the 2026 look-ahead-mitigation papers were not verified in this session. They are listed as RECALL items in the relevant Gaps above.
