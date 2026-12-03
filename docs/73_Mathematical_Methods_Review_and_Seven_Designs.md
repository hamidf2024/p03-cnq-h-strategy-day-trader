# Mathematics reframes CNQ's monthly slide problem

> **Stage 78 status (2026-12-03):** all seven designs were implemented and run on the training years on the owner's
> Mac (Apple M3 Pro, CPU + GPU). None passed gates A–F; 2024–2026 was not used. Results per model are under heading 13
> and in the comparison table; full results in `docs/74_Stage78_Mathematical_Designs_Results.md`.


The seven models below were specified before Stage 78 ran; the results were added afterwards under heading 13 and in the comparison table. The literature and the project's own arithmetic point to one conclusion: CNQ's goals are limited less by forecasting than by four mathematical facts that no detector can remove. **First, two $1,000 stakes that share a 10% stop over overlapping 60-session windows are effectively one bet.** A sector slide stops both, the month lands near −20%, and a hard −10% monthly floor can therefore allow only one unprotected 10% stake at a time. **Second, a +3% target caps profit per trade.** The driftless "fair" win rate of a +3%/−10% bracket is 76.9%, the cost-adjusted break-even is 77.3%, 1% per trade needs an 85.0% win rate, and the 3% tier of goal G cannot be reached by any action on the bench menu. **Third, drift-based detection is too slow.** The Lorden-type bound for a −2%/day slide at 2.5% daily volatility gives a worst-case detection delay of about 9 trading days at one false alarm a month, but the decision window closes at the session-2 close. **Fourth, 34 development months cannot certify a monthly breach probability below 8.4%** at 95% confidence, even with a one-parameter rule and zero observed breaches. From these facts the report builds seven models, labelled M1–M7. Models 1–2 (KELLY-LEDGER and BUDGETED TWO-ENTRY STOPPING) treat the month as a sequential decision under a loss budget. Models 3–4 (SIGNATURE DIP TYPICALITY and ENERGY-BLOCK GEOMETRY) drop drift estimation and read the shape and co-movement structure of the 26-series path. Models 5–7 (FAIR-WIN-RATE CERTIFICATE, SECTOR CO-EXCEEDANCE HAWKES and ROBUST-SATISFICING STAKE ALLOCATOR) are hybrids. Each model combines published, verified parts, and none of the seven combinations was found in a dated novelty search on 2026-12-03. That search was limited: the arXiv API, Semantic Scholar and Crossref APIs were blocked and Google Scholar could not be queried, so "novel" here means "not found with the tools available". The verified ledger in Appendix A lists **216 distinct papers**. Results came from Stage 78 (src/stage78_math_designs.py) and are reported in docs/74. The prior written before the runs was that the floor-holding designs (M1, M7) will hold the −10% floor but lose +5% months, and that the information designs (M3, M4, M6) are worth building mainly because they test the last unexamined information channels: path shape, co-movement geometry and sector event clustering.

## Four arithmetic facts bound every design before any data are used

This section collects the facts every model must respect. Each claim carries a label. **[P]** marks a published result with a citation. **[E]** marks a project record, taken from the brief or the project's earlier stage documents. **[D]** marks a result newly derived for this report from published formulas; these are checkable by hand. **[H]** marks a hypothesis that the evaluation is designed to test.

### Two stakes sharing one stop are one bet, so the −10% floor admits one unprotected stake

Model Z places two $1,000 stakes on the same signal, one at the signal close and one at 10:00 the next session. Each has a +3% target, a 10% stop (the reference variant, Z10) and a 60-session limit **[E]**. The stakes are entered about 17 trading hours apart and share the same barriers, so the event "stake 1 is stopped" almost implies "stake 2 is stopped". The rare-event literature notes that large-deviation results for independent stakes are then the wrong model, because P(both stop) is close to P(one stops), not its square **[D]**, following the factor logic of Glasserman–Li-type importance sampling (round-1 note, [K]). The July 2021 staircase (CNQ 17.70 to 15.37 over 14–19 July, daily moves −2.7%, −1.9%, −4.2%, −5.3%) stopped both stakes and produced a −20% to −30% month **[E]**.

Define the month ledger in stake units: W_t = 1 + Σ r_i, where r_i is the realised return of stake i as a fraction of $1,000, summed over the month (the goals sum per-trade percentages; they do not compound). The GM floor requires W_month-end ≥ α = 0.9. A stake with stop s puts at most s of the ledger at risk, so a **floor-gap check** (admit a stake only if W_t − Σ_open stop distances − s ≥ α) holds the floor pathwise, apart from gaps through the stop. At the start of a month W = 1, so the check admits exactly one unprotected 10% stake: 1 − 0.10 = 0.90 = α. A second unprotected stake would need W ≥ 1.10 **[D]**. A second stake therefore becomes admissible only after stake 1 is protected (for example by the A2 breakeven stop) or has already won (W = 1.03). This is why every floor-holding design on the bench so far has traded less. The sequential one-trade engine (AI) held the floor in 20 of 24 settings but made only 2–5 +5% months a year. The bandit and conformal designs (BU, BV) held the floor with one stake and made 0–4 +5% months a year **[E]**.

Costs make the edge case worse. At 1 cent per share, a $1,000 stake in CNQ at $35 is about 28 shares, so a round trip costs about $0.57, or 0.057% of the stake **[D]**. A stake stopped at exactly 10% therefore closes at about −10.06%. That is worse than −10% if the scorer compares it strictly. If the project scorer reads it that way, the 10% stop must sit at about 9.9% for the floor-gap check to be exact **[D]**. Stage 78 should confirm the scorer convention once and record it.

### The bracket's fair win rate is 76.9%, and goal G's 3% tier is unreachable

By optional stopping, a driftless martingale price that exits at +t or −s has P(win) = s/(t + s), whatever the barriers ([Lipton & López de Prado](https://arxiv.org/abs/2003.10502v1) and the round-1 first-passage notes **[P]**). For +3%/−10% this is 10/13 = 0.769. Under driftless log-Brownian motion it is ln(1/0.9)/(ln 1.03 + ln(1/0.9)) = 0.781. With 12% and 15% stops the log-Brownian values are 0.812 and 0.846 **[D]**. A high win rate alone therefore says nothing about edge. Model Z's roughly 90% win rate corresponds to a real but thin edge of 7–13 percentage points.

With a round-trip cost c (in percent of the stake), the expected profit per trade is (t + s)·p − s − c, so the win rate needed for average profit G is p ≥ (s + c + G)/(t + s) **[D]**. With c = 0.05%:

| Target / stop | Break-even | G ≥ 1% | G ≥ 2% | G ≥ 3% |
|---|---|---|---|---|
| +3% / −10% (A0, A1) | 0.773 | 0.850 | 0.927 | 1.004 (impossible) |
| +2.6% / −10% (A4) | 0.798 | 0.877 | 0.956 | 1.036 (impossible) |

**The 3% tier of goal G cannot be reached by any action on the bench menu**, because no stake can earn more than its target **[D]**. G's 2% tier needs a sustained win rate of at least 92.7%. The WR goal (50/65/75%) is never binding when G is met. The expected profit is very sensitive to a few extra stops: at +3%/−10% it is +1.65% at p = 0.90, +1.00% at 0.85 and +0.35% at 0.80 **[D]**.

### The signal rate caps S and GM before any model acts

A +5% month needs at least two winning stakes, since one +3% stake cannot reach +5% and two give about +5.9% after costs. Under A4 the two give 5.2% − 0.11% = 5.09% (the project scorer reads 2 × 2.5% as below 5%, which is why A4 uses 2.6%) **[E]**. Z had 28 signal months in 2021–2023, about 9.3 a year **[E]**. **In a typical year the tier-10 and tier-12 levels of S and GM are therefore out of reach for any model that trades only on Z's signals** **[D]**. The realistic aim is G1, WR75, S8 and GM8. GM8 itself is demanding. If each signal month independently becomes a +5% month with probability q, the chance of at least 8 such months is:

| Signal months n | q = 0.75 | q = 0.80 | q = 0.85 | q = 0.90 | q = 0.95 |
|---|---|---|---|---|---|
| 9 | 0.30 | 0.44 | 0.60 | 0.78 | 0.93 |
| 10 | 0.53 | 0.68 | 0.82 | 0.93 | 0.99 |

**[D]** (binomial). A design that turns even one in ten +5% months into a +3% month to protect the floor gives up 15–20 points of P(GM8) in a nine-signal year. The losing-month condition has a similar binomial shape. If each month independently loses with probability q, then P(at least 3 losing months in 12) is 0.020 at q = 0.05, 0.073 at 0.084, 0.111 at 0.10, 0.323 at 1/6 and 0.442 at 0.20 **[D]**. Lowering the slide-month rate is worth more than raising the average gain.

### Drift cannot be detected inside the two-session window

The decision window is narrow. Exiting both stakes at the session-2 close of the July 2021 staircase would have held the month near −9%, and one session later it would have been about −17% **[E]**. Quickest-detection theory bounds how fast a drift change can be seen. For a change in Brownian drift δ at volatility σ, the Kullback–Leibler information is I = δ²/(2σ²) per unit time. CUSUM is exactly optimal for Lorden's worst-case delay, and the delay at average run length ARL satisfies delay ≳ ln(ARL)/I (Page, Lorden, Moustakides; standard results **[K]**, summarised in round-1 notes). The multi-stream e-detector literature gives the same first-order minimax delay, about 2·ln(1/α)/μ² for Gaussian streams with known shift ([Dandapanthula & Ramdas](https://arxiv.org/pdf/2501.04130) **[P]**). Take CNQ daily σ = 2.5% (assumed) and a slide drift of δ = −2%/day, roughly a 4-day staircase totalling −8% **[H]**. Then I = 0.32 nats/day. At ARL = 20 trading days (about one false alarm a month while monitoring), the best possible delay is about 9.4 days. At ARL = 5 days it is about 5.0 days **[D]**. **Sampling every 5 minutes does not help**, because drift information grows with calendar time, not with the number of bars. This is the theoretical counterpart of the project's dip audit. In that audit, July 2021's two-session XLE move (−2.01 SD) was indistinguishable from that of the October 2023 winner (−1.89 SD), and all five peers were down on both days in four winning months **[E]**.

Information about variance or correlation, by contrast, does accumulate per bar. For a variance ratio r the KL divergence per observation is ½(r − 1 − ln r). At 13 thirty-minute bars per session this is 0.61 nats/day for r = 1.5, 2.0 for r = 2 and 5.9 for r = 3. The corresponding CUSUM delays at ARL = 260 bars (20 days) are about 9.0, 2.8 and 0.95 sessions **[D]**. **Whether slides change intraday variance, correlation or path shape strongly enough is an empirical question** **[H]**. That question is the premise of Perspective 2.

### The Busseti–Ryu–Boyd condition refuses Z's two-stake structure at every β

Busseti, Ryu and Boyd prove that for IID returns and a **constant bet vector b** (a fixed fraction of wealth every period, with cash as the last asset), with α, β ∈ (0, 1) and λ = log β / log α, the condition E[(rᵀb)^(−λ)] ≤ 1 implies Prob(W_min < α) < β. The resulting risk-constrained Kelly problem is convex ([Busseti, Ryu & Boyd](https://web.stanford.edu/~boyd/papers/pdf/kelly.pdf) **[P]**). Their proof does not use martingale language. It uses the stopping time τ = inf{t: w_t < α} and a stopped-random-walk identity under a tilted measure, described as a modification of Wald's identity (ledger M1/M2, entry 1 **[P]**). The Ville-inequality reading is an extension made here. If every admitted stake satisfies the conditional condition E_t[(W_next/W_t)^(−λ)] ≤ 1, then (W_t/W_0)^(−λ) is a nonnegative supermartingale started at 1, and Ville's inequality ([Ramdas et al.](https://arxiv.org/abs/2210.01948) **[P]**) gives P(min_t W_t ≤ αW_0) ≤ α^λ = β at any stopping time **[D]**.

With α = 0.9 the worked numbers are exact, because a single 10% stop lands precisely on the floor, so 0.9^(−λ) = 1/β. The condition for one stake at +3%/−10% with win probability p becomes p·1.03^(−λ) + (1 − p)/β ≤ 1, which gives p ≥ (1/β − 1)/(1/β − 1.03^(−λ)) **[D]**:

| β (tolerated P(touch floor) per month) | λ | Check at p = 0.90 | Minimum p, target 3% | Minimum p, target 2.6% | Z pair (0.9 both win, 0.1 both stop) |
|---|---|---|---|---|---|
| 1/3 | 10.43 | 0.961 (passes) | 0.883 | 0.895 | 1.52 (fails) |
| 1/4 | 13.16 | 1.010 (fails narrowly) | 0.903 | 0.913 | 2.30 (fails) |
| 1/6 | 17.01 | 1.144 (fails) | 0.927 | 0.934 | 4.78 (fails) |
| 1/12 | 23.59 | 1.648 (fails) | 0.956 | 0.960 | 19.5 (fails) |

Three lessons follow **[D]**. First, the condition is conservative. At β = 1/6 it refuses a single stake whose true touch probability is 0.10 < 1/6, because the bound passes through Markov's inequality on one step. Second, any outcome below α is penalised as a power law: 0.8^(−λ) is 10 at β = 1/3 and 44.5 at β = 1/6. Z's both-stop outcome therefore breaks the condition at every β, so the ledger refuses Z's structure whenever both stakes are unprotected. Third, β is a per-month budget. A union bound over 12 months gives ≤ 12β per year, which is vacuous at β = 1/3, so the yearly losing-month count must be handled with the binomial table above, not with Ville alone. Two further cautions apply. Wang, Pérez-Ortiz, Koolen and Ramdas show that when bets can exceed current wealth, a rejection threshold that depends only on outstanding debt must exceed 1/α even on paths with no borrowing, whereas a threshold that depends on past leverage ratios avoids this cost ([Wang et al.](https://arxiv.org/html/2407.11465v4) **[P]**). A fixed $1,000 stake on a depleted ledger is exactly such a bet. And the round-1 two-outcome calculation (−12% stop, p = 0.9) put the largest admissible stake multiple at about 0.55 of the reference capital at β = 1/6, so two same-signal stakes are about 3.6 times too aggressive for that floor **[D]**.

### Thirty-four months cannot certify a breach rate below 8.4%

The scenario approach bounds the probability that a data-driven decision violates its constraint: P^N{V(x*_N) > ε} ≤ Σ_{i<d} C(N,i) ε^i (1 − ε)^(N−i), with equality for fully supported convex problems ([Campi & Garatti 2008](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf) **[P]**). Solving at confidence 1 − β = 95% gives **[D]**:

| N independent scenarios | 1 support scenario | 2 | 3 | 5 |
|---|---|---|---|---|
| 34 (development signal months) | 8.4% | 13.2% | 17.4% | 24.9% |
| 68 | 4.3% | 6.8% | 9.0% | 13.0% |
| 100 | 3.0% | 4.7% | 6.2% | 8.9% |
| 150 | 2.0% | 3.1% | 4.1% | 6.0% |
| 500 | 0.6% | 1.0% | 1.3% | 1.8% |

The one-support case equals the exact Clopper–Pearson bound for zero events, 1 − 0.05^(1/N) **[D]**. On about 30 hold-out months, even a perfect record bounds the monthly breach rate only below 9.5% **[D]**, so the hold-out cannot statistically confirm a "two bad months a year" rate (16.7% per month) unless the improvement is large. M7's discrete action menu is non-convex. The correct a-posteriori theorem for it is the non-convex scenario theory of [Garatti & Campi (2025)](https://academicnewsletter.sufe.edu.cn/info/395920) **[P]**, or an exact binomial bound per action with Holm correction. The convex wait-and-judge theorem ([Campi & Garatti 2018](https://academicnewsletter.sufe.edu.cn/info/397778)) does not apply directly.

### Summary of facts and their status

| Fact | Status | Consequence for the designs |
|---|---|---|
| Two same-signal stakes behave as one bet in slides | [D], [E] | Diversifying by timing does not work. Only protection, withholding or exit changes the slide month |
| A hard −10% floor admits one unprotected 10% stake | [D] | Stake 2 needs protection (A2), a prior win, or acceptance of breach risk |
| Fair win rate 0.769; break-even 0.773; G1 needs 0.850; G3 impossible | [P] + [D] | Models aim at G1 and treat G2 as a stretch |
| Signal rate about 9.3 per year caps S and GM at tier 8 | [E] + [D] | Every +5% month lost to protection is costly |
| Drift detection delay about 9 days at ARL 20 | [P] + [D] + [H] | Perspective 1 cannot rely on detecting slides early |
| Variance or correlation changes could be detectable within one session | [D] + [H] | Motivates Perspective 2 and M6 |
| The BRB condition refuses Z's two-stake pair at all β | [P] + [D] | M1 effectively reshapes Z into protected pyramids |
| A 34-month certificate cannot go below 8.4% | [P] + [D] | M7's certificate is honest but weak; pooled scenarios make it model-conditional |
| Reference: Z10 training P(year passes all four goals) = 0.645; BM 0.618 | [E] | Gate E threshold |

## Nine mathematical traditions each solve part of the problem and none solves the month

The review below is organised by mathematical category. For each family it records what the method does, why it was developed, its key assumptions and equations, the guarantee it offers, and how those properties bear on a single-stock campaign with about 34 signal months. Every finding cited here is in the verified ledger (Appendix A) unless marked [K]. The gaps listed at the end of each category are the openings the seven designs use.

### Probability and stochastic processes: exit probabilities are explicit only in simpler settings than CNQ's

**First passage.** For Brownian motion with drift μ and volatility σ between barriers +a and −b, P(hit +a first) = (1 − e^{2μb/σ²})/(e^{−2μa/σ²} − e^{2μb/σ²}). This reduces to b/(a+b) when μ = 0 (standard scale-function result, [K]). Jumps break most closed forms because the process overshoots the barrier. The double-exponential jump diffusion is the exception: Kou and Wang derive explicit Laplace transforms of first-passage times and of the joint law with the running maximum, using the memoryless overshoot ([Kou & Wang 2003](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D)). Belkaid and Utzet extend these transforms to the complex plane so that Fourier-series inversion is fast and accurate ([Belkaid & Utzet](https://www.arxiv.org/abs/1604.06028)). Jiang and Pistorius handle regime-switching Lévy models with phase-type jumps through a matrix Wiener–Hopf factorisation, but only for **one-sided, infinite-horizon** crossing ([Jiang & Pistorius](https://ideas.repec.org/a/spr/finsto/v12y2008i3p331-355.html)). The target-and-stop literature is built almost entirely on Ornstein–Uhlenbeck mean reversion:
- Bertram derives the mean and variance of trade length from first-passage times ([Bertram 2010](https://econpapers.repec.org/RePEc:eee:phsmap:v:389:y:2010:i:11:p:2234-2243)).
- Lipton and López de Prado obtain Sharpe-optimal profit-take and stop levels on a finite horizon through heat potentials ([Lipton & López de Prado](https://arxiv.org/abs/2003.10502v1)).
- Leung and Li prove that the optimal take-profit strictly falls as the stop-loss level rises ([Leung & Li](https://arxiv.org/pdf/1411.5062.pdf)).
- Baviera and Santagostino Baldi apply stop-loss first-exit analysis to an energy futures spread ([Baviera & Santagostino Baldi](https://arxiv.org/pdf/1706.07021)).

A 2026 paper trains spiking networks to approximate Kou-model barrier probabilities, with a mean absolute error of 0.0018. There the machine learning is a fast solver, not a competing forecaster ([Huang & Kudryavtsev](https://link.springer.com/article/10.1007/s10958-026-08653-3)).

**Filtering.** Dai, Zhang and Zhu model bull and bear phases through the conditional probability of a bull market given prices, and show that optimal buy and sell times are threshold rules in that probability ([Dai, Zhang & Zhu](https://scholarworks.wmich.edu/math_pubs/38)). Ekström and Vaicenavicius prove the analogous result for the posterior mean of an unknown drift ([Ekström & Vaicenavicius](https://arxiv.org/abs/1509.00686)). Adding regime-switching volatility already gives a 4-dimensional stopping problem ([Vaicenavicius](https://arxiv.org/abs/1701.08579)). Confortola and Fuhrman justify the "filter as state" separation for partially observed chains in Brownian noise ([Confortola & Fuhrman](https://arxiv.org/abs/2602.16392)). Ludkovski pairs particle filtering of a Wiener-plus-Poisson observation channel with regression Monte Carlo for disorder problems ([Ludkovski](https://ludkovski.pstat.ucsb.edu/sites/default/files/2023-01/nmfLudkovski.pdf)). This is close to the numerical recipe M2 needs.

| Method | Strength | Weakness for CNQ | Data and cost | Gap used by |
|---|---|---|---|---|
| Kou–Wang / Belkaid–Utzet transforms | Exact single-regime one-barrier law | No two-sided 60-session result, no regimes | Seconds per evaluation on CPU | M5 accuracy check |
| Jiang–Pistorius matrix Wiener–Hopf | Regimes plus jumps | One-sided, infinite horizon | Heavy algebra | M5, M2 (structure) |
| OU target/stop (Bertram, Lipton–LdP, Leung–Li) | Optimal bracket structure | Mean reversion over 60 sessions is untested for CNQ | Cheap | M5 by-product |
| Wonham/Hamilton filter thresholds | Provably threshold-type exits | Drift-only channel is too slow (Lorden) | Cheap | M2 filter, M5 state |

### Optimal stopping and control: budget-as-state has a rigorous basis, but no paper adds a second concurrent stake

Q. Zhang's 2001 selling rule is model Z's published counterpart. Prices are GBMs coupled by a finite-state Markov chain, the optimal sale uses a target and a stop-loss, and the thresholds come from two-point boundary-value ODEs, along with expected time to target and the probabilities of profit and loss ([Zhang 2001](https://iaorifors.com/paper/38299)). Guan, Peng and Xu prove that the four switching free boundaries of a multi-state regime-switching trading model are monotone and C^∞ ([Guan, Peng & Xu](https://arxiv.org/abs/2008.07082)). Rodosthenous and Zhang let drawdowns build continuously or through jumps and charge a random discount for time spent beyond a tolerance. Depending on the anxiety regime, the optimal sale can include take-profit, stop-loss and trailing stops, and the stop-loss parts come from the drawdown penalty, not from risk aversion alone ([Rodosthenous & Zhang](https://ideas.repec.org/a/bla/mathfi/v30y2020i4p1422-1460.html)).

The key result for budgeted decisions is Bayraktar and Yao's. They study optimal stopping with expectation constraints in a non-Markovian setting, show that the strong and weak formulations agree, and obtain a dynamic programming principle in which **conditional expected constraint costs become extra state variables** ([Bayraktar & Yao](https://arxiv.org/abs/2011.04886v3)). A constraint such as "P(month < −10%) ≤ ε" is an expectation of an indicator, so the theory covers it. Chow, Ghavamzadeh, Janson and Pavone solve chance- and CVaR-constrained MDPs by Lagrangian actor-critic methods and test them on an optimal stopping problem ([Chow et al.](https://arxiv.org/abs/1512.01629)).

Several papers cover multiple entries:
- Carmona and Touzi extend the Snell envelope to several exercise rights ([Carmona & Touzi](https://ideas.repec.org/a/bla/mathfi/v18y2008i2p239-268.html)).
- Leung and Zhang solve exit first and entry second ([Leung & Zhang](https://ar5iv.arxiv.org/html/1701.03960)).
- Leung, Li and Wang show that the optimal entry region can be disconnected ([Leung, Li & Wang](https://arxiv.org/abs/1504.04682)).
- Lempa adds catastrophe risk that ends re-entry ([Lempa](https://arxiv.org/abs/1610.02877)).

Robustness to the regime model comes from max-min stopping with regime switching ([Lv et al.](https://arxiv.org/abs/2411.06522v2)) and from Riedel's multiple-priors Snell envelope ([Riedel 2009](https://econpapers.repec.org/RePEc:ecm:emetrp:v:77:y:2009:i:3:p:857-908)). Pedersen and Peskir show that mean-variance selling is time-inconsistent and must be solved dynamically ([Pedersen & Peskir](https://personalpages.manchester.ac.uk/staff/goran.peskir/markowitz.pdf)). Several methods suit numerical work:
- Longstaff–Schwartz regression for continuation values ([Longstaff & Schwartz](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p113-47.html)).
- Deep optimal stopping ([Becker, Cheridito & Jentzen](https://arxiv.org/abs/1804.05394)).
- Signature stopping rules, which need no Markov or semimartingale assumption ([Bayer et al.](https://arxiv.org/abs/2105.00778)).

| Method | Guarantee | Weakness for CNQ | Cost | Gap used by |
|---|---|---|---|---|
| Zhang 2001 two-threshold rule | Optimal under a known regime-switching GBM | Single position, observed regime | ODE solve | M2 baseline (Z is a feasible policy) |
| Bayraktar–Yao constrained DPP | Constraint level as a state variable | Expectation constraints, abstract setting | — | M2 budget state |
| Carmona–Touzi multiple stopping | Recursive Snell envelopes | No shared loss budget | Monte Carlo | M2 two exercise rights |
| Chow et al. percentile-risk MDP | Local convergence | Needs many episodes | RL | M2 Lagrangian variant |
| Longstaff–Schwartz / deep stopping | Consistent continuation estimates | Simulator misspecification dominates at N = 34 | GPU-friendly | M2, M5 numerics |

**Gap.** No verified paper places a second concurrent stake under a hard per-period loss floor with a filtered regime state (ledger M1/M2, novelty queries 5–7, 10).

### Sequential testing, e-processes and conformal calibration: anytime validity exists only for monitoring, not for gating exposure

Game-theoretic statistics treats evidence as a bettor's wealth. A test supermartingale M with M_0 = 1 satisfies Ville's inequality P(∃t: M_t ≥ 1/α) ≤ α, which stays valid under optional stopping and continuous monitoring ([Ramdas, Grünwald, Vovk & Shafer](https://arxiv.org/abs/2210.01948); [Shafer 2021](https://econpapers.repec.org/RePEc:bla:jorssa:v:184:y:2021:i:2:p:407-431)). The surrounding toolkit includes:
- safe testing, with growth-rate optimality as the analogue of power ([Grünwald, de Heide & Koolen](https://arxiv.org/abs/1906.07801));
- e-values that can be combined by averaging ([Vovk & Wang](https://arxiv.org/abs/1912.06116));
- betting confidence sequences for bounded means ([Waudby-Smith & Ramdas](https://arxiv.org/abs/2010.09686)) and time-uniform confidence sequences ([Howard et al.](https://arxiv.org/abs/1810.08240v3));
- a composite Ville theorem ([Ruf et al.](https://arxiv.org/abs/2203.04485));
- log-optimal portfolio e-processes ([Waudby-Smith, Sandoval & Jordan](https://arxiv.org/abs/2504.02818)).

Shin, Ramdas and Rinaldo build CUSUM- and Shiryaev–Roberts-type e-detectors with nonasymptotic average-run-length bounds and no IID requirement ([Shin et al.](https://arxiv.org/abs/2203.03532)). Dandapanthula and Ramdas show that any multi-stream procedure with finite global-null ARL has worst-case FDR and FWER equal to 1 at data-dependent stopping times. They introduce error over patience as the remedy ([Dandapanthula & Ramdas](https://arxiv.org/pdf/2501.04130)).

The finance uses are all forms of monitoring:
- e-backtesting of VaR and ES forecasts ([Wang, Wang & Ziegel](https://arxiv.org/abs/2209.00991));
- monthly-restarted e-processes that monitor deployed credit models ([Xu 2026](https://arxiv.org/abs/2611.28342));
- anytime-valid conformal risk control ([Hultberg et al.](https://arxiv.org/html/2602.04364)).

Two clinical designs give the closest analogues to a budgeted month. Lan–DeMets spending functions spend an error budget across interim looks without fixing their number ([Lan & DeMets](https://academicnewsletter.sufe.edu.cn/info/449838)). Simon's two-stage design commits stage 2 only if stage 1 clears a futility bound ([Simon 1989](https://eclass-b.uoa.gr/modules/document/file.php/MATH301/PracticalSession1/Simon_PhaseII.pdf)).

On the conformal side, conformal p-values are marginally valid under exchangeability, and positive dependence among them gives FDR control ([Bates et al.](https://arxiv.org/abs/2104.08279)). Inductive conformal anomaly detection has been applied to sub-trajectories sequentially ([Laxhammar & Falkman](https://api.crossref.org/works/10.1007%2FS10472-013-9381-7), record only) and to functional data with elastic distances ([Adams et al.](https://arxiv.org/pdf/2504.01172)). Venn–Abers predictors return a pair of probabilities, at least one of which is perfectly calibrated under exchangeability ([Vovk & Petej](https://ar5iv.arxiv.org/html/1211.0025)). A cautionary 2026 study found that a conformal Kelly rule met its 0.75 coverage target overall (0.745 realised), yet ranked last of 11 on Sharpe and Calmar, and its coverage fell to 0.592 in 2022 ([Ryan 2026](https://arxiv.org/abs/2608.01494)).

| Method | Guarantee | Weakness for CNQ | Gap used by |
|---|---|---|---|
| Ville / test supermartingales | Time-uniform, holds at any stopping time | Valid only under the true conditional law | M1 ledger |
| Borrowing-aware thresholds (Wang et al.) | Correct thresholds when stakes can exceed wealth | Not written for trading | M1 floor-gap design |
| E-detectors, multi-stream e-d-BH | ARL bounds; dependence-robust | Drift-only detection is still slow | M6 diagnostics |
| Conformal p-values | Finite-sample false-alarm control | Minimum p = 1/(n+1); exchangeability across 2020–2023 is doubtful | M3, M4 thresholds |
| Venn–Abers | Calibrated interval | Wide at about 34 events | M5 lower probability |

**Gap.** No verified paper uses a test supermartingale as a trading loss budget that admits or refuses discrete stakes (ledger M1/M2, queries 4, 9, 11, 12).

### Point processes and extremes: contagion is real at the sector level, but estimates are fragile

The linear Hawkes intensity λ(t) = μ + Σ_{t_i<t} φ(t − t_i) is stationary when the branching ratio n = ∫φ < 1, and n is then the fraction of endogenous events ([Bacry, Mastromatteo & Muzy](https://arxiv.org/abs/1502.04592)). The main finance applications are:
- Aït-Sahalia, Cacho-Diaz and Laeven find self- and cross-excitation of jumps across equity markets, with US shocks spreading abroad faster than the reverse ([NBER w15850](https://www.nber.org/papers/w15850)).
- Embrechts, Liniger and Lin fit marked multivariate Hawkes models to extreme index declines ([Embrechts et al.](https://www.cambridge.org/core/journals/journal-of-applied-probability/article/multivariate-hawkes-processes-an-application-to-financial-data/6B92AF7568A19E9DD7528EEF6745BB07)).
- Ogata's ETAS adds magnitude-dependent productivity, λ(t) = μ + Σ K₀ e^{α(M_i − M_0)} (t − t_i + c)^{−p} ([Ogata, Katsura & Tanemura](https://www.ism.ac.jp/~ogata/RM779/as_it_is/main_double.pdf)).
- Gresnigt, Kole and Franses fit ETAS to extreme negative S&P 500 days and beat GARCH- and ACD-based early warning on hit rate ([Gresnigt et al.](https://www.sciencedirect.com/science/article/abs/pii/S0378426615000643)).
- Adelfio, Agosto, Chiodi and Giudici run a space-time ETAS on CDS shocks of about 54 European financials ([Adelfio et al.](https://d-nb.info/1217191690/34)).

Energy-specific evidence exists at three points:
- Intraday energy-ETF jumps self-excite more strongly when negative, and S&P 500 jump effects outlast crude-oil jump effects ([Yang et al. 2022](https://researchwith.stevens.edu/en/publications/energy-etf-return-jump-contagion-a-multivariate-hawkes-process-ap/)).
- WTI jumps are self-exciting ([Gonzato & Sgarra](https://www.sciencedirect.com/science/article/abs/pii/S0140988321001845)).
- Brent–CSI300 cross-excitation is significant but weaker than self-excitation ([Wang, Yao & Wang](https://www.zgglkx.com/EN/10.16381/j.cnki.issn1003-207x.2019.1889)).

Three warnings matter for M6. Bormetti et al. find that neither multivariate Poisson nor multivariate Hawkes models reproduce cojump synchronisation across 20 stocks, while a **one-factor Hawkes model** does ([Bormetti et al.](https://arxiv.org/abs/1301.6141)). Filimonov and Sornette show that outliers, kernel choice, intraday seasonality and regime shifts bias the branching ratio upward and can create spurious criticality ([Filimonov & Sornette 2015](https://ideas.repec.org/a/taf/quantf/v15y2015i8p1293-1314.html)). Published branching ratios range from about 0.3–0.8 ([Filimonov & Sornette 2012](https://arxiv.org/abs/1201.3572)) to about 1 ([Hardiman et al.](https://arxiv.org/abs/1302.1405)) on similar data.

Estimation tools: EM on the latent branching structure converged from 8 of 8 starts against 2 of 8 for direct maximum likelihood ([Veen & Schoenberg](https://econpapers.repec.org/RePEc:bes:jnlasa:v:103:y:2008:m:june:p:614-624)). Time-varying backgrounds work in crime modelling ([Mohler et al.](https://mshort9.math.gatech.edu/papers/crime3.pdf)). Exogenous news enters as a separate kernel ([Rambaldi et al.](https://www.arxiv.org/abs/1405.6047)). Inhibition can be estimated by maximum likelihood ([Bonnet et al.](https://arxiv.org/abs/2103.05299)).

On the extreme-value side:
- Self-exciting peaks-over-threshold models ([Chavez-Demoulin et al.](https://ideas.repec.org/a/taf/quantf/v5y2005i2p227-234.html); [Grothe et al.](https://econpapers.repec.org/RePEc:eee:econom:v:182:y:2014:i:2:p:269-289); [Tomlinson et al.](https://arxiv.org/html/2202.01043)) join clustering and tail size in one likelihood.
- The extremal index θ, with mean cluster size about 1/θ, has automatic declustering ([Ferro & Segers](https://ideas.repec.org/a/bla/jorssb/v65y2003i2p545-556.html)) and likelihood estimators ([Süveges](https://link.springer.com/doi/10.1007/s10687-007-0034-2)).
- Tail-dependence diagnostics separate asymptotic dependence from independence ([Ledford & Tawn](https://scilit.com/publications/85d3b29c0e6aaf168fce1a3d821a3a4b); [Poon, Rockinger & Tawn](https://econpapers.repec.org/RePEc:oup:rfinst:v:17:y:2004:i:2:p:581-610)).
- Bae, Karolyi and Stulz introduced co-exceedance counts as a contagion measure ([BKS 2003](https://ideas.repec.org/a/oup/rfinst/v16y2003i3p717-763.html)).

| Method | Strength | Weakness for CNQ | Gap used by |
|---|---|---|---|
| Factor / co-exceedance Hawkes | Captures cross-name synchronisation (Bormetti) | Few slide clusters in 2020–2023; flat likelihood | M6 |
| ETAS marks | Larger shocks have more offspring | Magnitude definition is a design choice | M6 marks |
| Exogenous baseline | Separates oil-driven from self-excited events | Oil is not scheduled news; it must enter as a covariate | M6 baseline |
| Extremal index | Cheap clustering diagnostic | Does not make overlapping stakes independent | M6 diagnostic only |

**Gap.** No verified paper fits a Hawkes or ETAS model to intraday sector co-exceedance events with an oil driver and uses the intensity to gate a position (ledger M5/M6, queries N3, N4, N6, N8).

### Dynamical systems and early warning: theory fits bifurcations, while markets show noise-driven transitions

Early-warning signals rest on critical slowing down. Near a fold bifurcation the linearised restoring rate λ approaches 0, so for dx = λx dt + σ dW the lag-1 autocorrelation e^{λΔt} approaches 1 and the variance σ²/(2|λ|) diverges (Scheffer et al. 2009, Kuehn 2011, [K]). The market evidence is negative for raw returns. Guttal et al. found no rising lag-1 autocorrelation before major crashes, only rising variance, with 7 false alarms over 115 years on the Dow ([Guttal et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4711996)). Diks, Hommes and Wang found a significant autocorrelation rise only before 1987 (bootstrap p = 4.5%) ([Diks, Hommes & Wang](https://link.springer.com/article/10.1007/s00181-018-1527-3)). Cross-sectional versions do better in ecology. Spatial correlation rises earlier than temporal autocorrelation in coupled cells ([Dakos et al. 2010](https://link.springer.com/article/10.1007/s12080-009-0060-6)), and spatial variance, skewness and Moran's I are reviewed by [Kéfi et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3962379). A 2026 assessment insists on finite-horizon skill, proper scoring rules and net benefit, and warns that testing only systems that tipped inflates skill ([Du Plessis et al.](https://arxiv.org/pdf/2610.01677)). Other relevant results:
- Intraday drawdowns follow power laws with dragon-king outliers, so extreme staircases are dependent sequences, not strings of independent bad days ([Filimonov & Sornette 2015, CSF](https://arxiv.org/abs/1407.5037v1)).
- LPPLS parameters are often unstable out of sample ([Bree & Joseph](https://arxiv.org/abs/1002.1010v2)).
- Dynamic mode decomposition gave pre-cost trading signals on sector baskets ([Mann & Kutz](https://arxiv.org/pdf/1508.04487)).

| Method | Weakness for CNQ | Use here |
|---|---|---|
| Critical slowing down on returns | Returns have no restoring force; noise-induced transitions give no warning | Not used |
| Cross-sectional or network early warning | Evidence comes from ecology and medicine | Motivates M4's block statistics |
| Dragon-king drawdowns | Diagnostic only | Supports the M6 clustering premise |
| LPPLS, DMD | Wrong horizon, or in-sample only | Not used |

### Geometry, topology and graph theory: path signatures and network curvature describe shape without drift

**Signatures.** For a path X: [0,T] → ℝ^d, the signature is S(X) = (1, ∫dX, ∫∫dX⊗dX, …). Its level-2 antisymmetric part (the Lévy areas) records lead–lag between channels ([Chevyrev & Kormilitzin](https://arxiv.org/abs/1603.03788); [Lyons 2014](https://arxiv.org/abs/1405.4537)). With time augmentation the signature is faithful up to tree-like equivalence. Normalised signature moments characterise the laws of stochastic processes and give a characteristic MMD ([Chevyrev & Oberhauser](https://arxiv.org/abs/1810.10971)). The signature kernel solves a Goursat PDE, so it can be computed on a GPU without truncation ([Salvi et al.](https://arxiv.org/abs/2006.14794); [Király & Oberhauser](https://arxiv.org/abs/1601.08169)). For novelty scoring, the variance norm generalises the Mahalanobis distance to singular covariances in signature space and makes the score unit-free ([Shao et al.](https://arxiv.org/abs/2006.03487); [Zozoulenko, Cass & Gonon](https://arxiv.org/pdf/2407.11873)). Gasteratos et al. bound the false-positive rates of path novelty tests through transport-cost inequalities, under an RDE reference law ([Gasteratos et al.](https://arxiv.org/html/2512.03243v1)). Issa and Horvath detect market regimes online with a signature-MMD two-sample test, but describe their tools as ex-ante analysis with no trading rules ([Issa & Horvath](https://arxiv.org/abs/2306.15835)). Their Wasserstein predecessor ignores order within a segment ([Horvath, Issa & Muguruza](https://arxiv.org/abs/2110.11848)). In trading, signatures have so far been used for:
- reward-optimal entry and exit stopping ([Ning, Chakraborty & Lee](https://arxiv.org/abs/2309.16008));
- mean-variance sizing ([Futter, Horvath & Wiese](https://arxiv.org/abs/2308.15135); [Futter, Muça Cirone & Horvath](https://arxiv.org/html/2507.10701v1), on 5-minute MSFT bars);
- fixed-threshold pair-trade filters ([Guo et al.](https://arxiv.org/abs/2505.05332));
- manipulation detection ([Akyildirim et al.](https://arxiv.org/abs/2201.02441)).

**Curvature.** Ollivier–Ricci curvature κ(x,y) = 1 − W₁(m_x, m_y)/d(x,y) compares random-walk measures through optimal transport ([Ollivier](https://arxiv.org/abs/math/0701886)). Forman curvature is combinatorial and costs O(|E|) to compute ([Sreejith et al.](https://arxiv.org/abs/1603.00386)). Sandhu, Georgiou and Tannenbaum treat changes in curvature as a "crash hallmark" on 15 years of daily S&P 500 data ([Sandhu et al., *Science Advances*](https://pmc.ncbi.nlm.nih.gov/articles/PMC4928924)). Samal et al. find crisis networks "more homogeneous, more connected, less modular", with Forman curvature most correlated with standard risk indicators, using 22-day daily windows ([Samal et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8074692/)). The ORC fragility indicator is sensitive to its parameters, which argues for fixing them in advance ([Sánchez García & Gherghe](https://arxiv.org/abs/2405.07134)). Sector-level Forman curvature has been studied only descriptively, on daily data ([Akgüller et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11941537/)). Inter-community edges carry strongly negative curvature ([Ni et al.](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6620345/)).

**Other geometric tools.** Persistent homology gave landscape-norm growth before 2000 and 2008 crashes, but on two episodes with no false-positive analysis ([Gidea & Katz](https://ar5iv.labs.arxiv.org/html/1703.04385)). The growth is explained heuristically by LPPLS bubbles ([Akingbade et al.](https://arxiv.org/abs/2304.06877)). Fisher–Rao distances cluster return distributions ([Taylor 2019](https://mdpi.com/1099-4300/21/2/110)). For random-matrix cleaning, the Marchenko–Pastur bulk edge is λ± = (1 ± √(N/T))² ([Laloux et al.](https://arxiv.org/abs/cond-mat/9810255)), and rotationally invariant estimators improve on clipping ([Bun, Bouchaud & Potters](https://arxiv.org/abs/1610.08104)).

| Method | Guarantee | Weakness for CNQ | Cost | Gap used by |
|---|---|---|---|---|
| Truncated log-signature, 6–8 channels | Faithful, universal features | Library of about 30–100 winners; heterogeneous regimes | Level 3, d = 9: 819 terms | M3 |
| Signature kernel / variance norm | Characteristic, unit-free | Bandwidth and normalisation choices | PDE on GPU | M3 |
| Forman / Ollivier curvature | Local where whole-matrix measures are global | Threshold sensitivity; daily-only evidence | Trivial at N = 26 | M4 |
| RMT cleaning | Removes noise eigenvalues | Assumes IID within the window | Trivial | M4 |
| TDA landscapes | Stability theorem | Two-episode evidence; H0 duplicates the MST | Cheap | Not used |

**Gaps.** No verified paper scores a live trade path against a library of the strategy's own winning paths with conformal calibration, and none computes intraday curvature contrasts between a sector block and its macro links (ledger M3/M4, queries 1–10).

### Information theory: redundancy is the signature of one shared driver

O-information Ω(X) = TC(X) − DTC(X) separates redundancy-dominated systems (Ω > 0) from synergy-dominated ones (Ω < 0) ([Rosas et al.](https://arxiv.org/abs/1902.11239)). The sign convention is confirmed in the aging-brain study ([Gatica et al.](https://scienceportal.tecnalia.com/en/publications/high-order-interdependencies-in-the-aging-brain/)). For Gaussian variables with correlation matrix R, the definition reduces to log-determinants: Ω = ½[(n − 2) log det R − Σ_i log det R_{(−i)}], where R_{(−i)} drops variable i (**[D]** from the definition and Gaussian entropy). For an equicorrelated block (a one-factor model with correlation ρ), Ω rises monotonically. With n = 6, Ω = 0.18, 0.60, 1.41 and 3.44 nats at ρ = 0.3, 0.5, 0.7 and 0.9 **[D]**. Finance uses so far cover:
- crypto networks on 1-minute bars in weekly windows, where pairwise and high-order measures proved complementary ([Scagliarini et al. 2022](https://ar5iv.arxiv.org/html/2207.04004));
- O-information gradients that localise redundancy, applied to US macro data ([Scagliarini et al., gradients](https://arxiv.org/abs/2207.03581));
- synergistic transfer among daily indices ([Scagliarini et al. 2020](https://www.mdpi.com/1099-4300/22/9/1000)).

The Gaussian-copula estimator gives a rank-based lower bound on mutual information ([Ince et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5324576)). Two related findings: information flow among FTSE stocks becomes strong and persistent around crises ([Rocchi, Tsui & Saad](https://arxiv.org/html/1611.02549)), and visibility-graph irreversibility carries stress information beyond volatility ([Lacasa & Flanagan](https://arxiv.org/abs/1601.01980)). A pairwise maximum-entropy model captures switches between ordered and disordered market states ([Bury 2013](https://arxiv.org/abs/1210.8380)).

**Gap.** No verified paper applies O-information to an equity sector block intraday or as a trading state (ledger M3/M4, query 5).

### Optimization and operations research: satisficing and scenario certificates fit the goals, but only at the scale the data allow

**Wasserstein DRO** turns worst-case expectations over a ball around the empirical distribution into finite convex programs and gives finite-sample guarantees ([Mohajerin Esfahani & Kuhn](https://arxiv.org/abs/1505.05116v2)). Worst-case distributions are supported on a few shifted atoms ([Gao & Kleywegt](https://arxiv.org/abs/1604.02199v3)), the reason a stop-heavy payoff with a large left jump gives very pessimistic worst cases. A survey is [Kuhn, Shafiee & Wiesemann](https://arxiv.org/abs/2411.02549). Data-driven variants that use covariates include:
- residuals of a fitted regression added to the current prediction, wrapped in Wasserstein or φ-divergence balls, with gains in limited-data regimes even under misspecification ([Kannan, Bayraksan & Luedtke](https://arxiv.org/abs/2012.01088v2));
- weighted nearest-neighbour prescriptions with a "coefficient of prescriptiveness" ([Bertsimas & Kallus](https://arxiv.org/abs/1402.5481));
- optimal-transport conditional portfolio DRO ([Nguyen et al.](https://arxiv.org/abs/2103.16451));
- Bayesian DRO ([Shapiro, Zhou & Lin](https://optimization-online.org/2021/12/8729/)).

Wasserstein chance constraints are exactly CVaR constraints and become big-M mixed-integer programs, or submodular knapsacks for binary decisions ([Xie 2021](https://academicnewsletter.sufe.edu.cn/info/397181); [Chen, Kuhn & Wiesemann](https://arxiv.org/abs/1809.00210v3)). Integer trading rules with target-return chance constraints were solved exactly for up to 200 assets ([Bonami & Lejeune](https://ideas.repec.org/a/inm/oropre/v57y2009i3p650-670.html)).

**Robust satisficing** inverts the DRO question: fix a target and minimise the fragility k such that E_P[f(x, ξ)] ≥ τ − k·Δ(P, P̂) for all P ([Long, Sim & Zhou](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html)). Sim, Tang, Zhou and Zhu add residual-based prediction and an estimation-fortified second step, with the largest gains in small data ([Sim et al. 2025](https://ideas.repec.org/a/inm/oropre/v73y2025i5p2708-2728.html)). Its roots are satisficing measures ([Brown & Sim](https://ideas.repec.org/a/inm/ormnsc/v55y2009i1p71-84.html)) and goal-driven optimisation that balances the probability of meeting a target against **shortfall size** ([Chen & Sim](https://ideas.repec.org/a/inm/oropre/v57y2009i2p342-357.html)). It has since been extended to discrete requirement-violation problems ([Jaillet, Qi & Sim](https://ideas.repec.org/a/inm/oropre/v64y2016i1p186-200.html)), conic problems ([Ramachandra et al.](https://arxiv.org/abs/2107.06714)), MDPs ([Ruan et al.](https://proceedings.mlr.press/v202/ruan23a/ruan23a.pdf)) and benchmark targets ([Xue et al.](https://isca.dufe.edu.cn/content_93850.html)).

**Scenario theory** began with robust control ([Calafiore & Campi](https://iris.polito.it/handle/11583/1398197)) and has an exact convex bound ([Campi & Garatti 2008](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf)). Later results include a-posteriori wait-and-judge assessment ([Campi & Garatti 2018](https://academicnewsletter.sufe.edu.cn/info/397778)), two-sided risk–complexity bounds ([Garatti & Campi 2022](https://academicnewsletter.sufe.edu.cn/info/397035)) and **non-convex** extensions ([Garatti & Campi 2025](https://academicnewsletter.sufe.edu.cn/info/395920)). In finance, Calafiore computes portfolios with a guaranteed shortfall level directly from data ([Calafiore 2013](https://iris.polito.it/handle/11583/2503507); [Calafiore 2017](https://link.springer.com/chapter/10.1007/978-3-319-41613-7_3)).

**Stochastic dominance and decision-focused learning.** Second-order dominance constraints have concave utility functions as their Lagrange multipliers and are LP-representable on scenarios ([Dentcheva & Ruszczyński](https://ideas.repec.org/a/eee/jbfina/v30y2006i2p433-451.html)). Decision-focused learning trains forecasts on decision regret ([Elmachtoub & Grigas](https://ieor.berkeley.edu/publication/smart-predict-then-optimize-2/); [Mandi et al.](https://arxiv.org/abs/2307.13565v4); [Donti, Amos & Kolter](https://arxiv.org/abs/1703.04529)). It is risky at N ≈ 34.

| Method | Guarantee | Weakness for CNQ | Cost | Gap used by |
|---|---|---|---|---|
| Wasserstein DRO certificate | Finite-sample upper bound | Radius at N = 34 makes "both stakes stopped" the worst case (the project's earlier BR "No Solution Found") | LP/MILP | Not used alone |
| Residual DRO (Kannan) | Asymptotic and finite-sample results | Pooled residuals assume exchangeability across series | Seconds | M7 scenarios |
| Robust satisficing + fortify | Never infeasible when the target is attainable empirically; small-data gains | An expectation target of +5% is unattainable per signal (see M7) | Small MIP or LP | M7 |
| Scenario / Clopper–Pearson | Distribution-free | Floor of 8.4% at N = 34 | Trivial | M7 certificate |
| SSD constraints | Control the whole lower tail | Needs a benchmark distribution | LP | M7 option |

**Gap.** No verified paper applies robust satisficing with a scenario certificate to a discrete, fixed-stake, single-stock monthly allocation, and no academic paper applies the scenario approach to a trading strategy's loss probability (ledger M7, queries 1–11).

### Mathematical finance: probability-of-goal objectives produce digital payoffs, and drawdown floors produce smaller positions

Browne's policy for maximising the probability of reaching a target by a deadline is equivalent to buying a digital option ([Browne 1999](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)). Quantile hedging maximises the probability of a successful hedge for limited capital through a Neyman–Pearson success set ([Föllmer & Leukert](https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html)). Mental accounts turn goals into threshold-probability constraints ([Das et al.](https://ideas.repec.org/a/cup/jfinqa/v45y2010i02p311-334_00.html)). **The common lesson is that probability-of-goal objectives produce digital, short-tail payoffs, which is exactly model Z's profile.** The protection side has its own literature:
- Drawdown floors at a fraction of running maximum give exposure proportional to the cushion ([Grossman & Zhou](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html); [Cvitanić & Karatzas](https://scispace.com/pdf/on-portfolio-optimization-under-drawdown-constraints-36ds75vqlb.pdf)).
- Non-linear drawdown limits can be handled through a utility transform ([Cherny & Obłój](https://arxiv.org/abs/1110.6289)) or through numeraire transformations ([Kardaras, Obłój & Platen](https://arxiv.org/abs/1206.2305)).
- Drawdown limits can be enforced almost surely ([Hsieh & Barmish](https://arxiv.org/abs/1710.01503)).
- Nielsen computes the Kelly strategy under a periodically reset stop-loss, the closest verified analogue of a monthly reset ([Nielsen 2013](https://arxiv.org/abs/1311.2550)).

Kelly sizing under estimation error needs shrinkage ([Baker & McHale](https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html)) or robust uncertainty sets ([Sun & Boyd](https://arxiv.org/abs/1812.10371)). Fractional Kelly matches negative-power utility ([MacLean, Thorp & Ziemba](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)), the same algebra as E[(1 + R)^(−λ)]. Boosted-tree scores are sigmoid-distorted and must be calibrated before they can be compared with any structural probability ([Niculescu-Mizil & Caruana](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting)).

### Evaluation methodology: the bar rises with every logged trial

Several tools adjust for search and selection:
- The deflated Sharpe ratio corrects for selection across many trials and for non-normality ([Bailey & López de Prado](https://papers.ssrn.com/abstract=2460551)).
- The probability of backtest overfitting is estimated by combinatorially symmetric cross-validation ([Bailey et al.](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting)).
- White's Reality Check tests whether the best of a specification search beats a benchmark ([White 2000](https://www.econometricsociety.org/publications/econometrica/2000/09/01/reality-check-data-snooping)).
- Hansen's SPA test is less sensitive to poor and irrelevant alternatives ([Hansen 2005](https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc)).
- The Romano–Wolf stepdown identifies which strategies beat the benchmark while controlling the family-wise error rate ([Romano & Wolf](https://www.econometricsociety.org/publications/econometrica/browse/2005/07/01/stepwise-multiple-testing-formalized-data-snooping)).

Resampling uses the stationary bootstrap ([Politis & Romano](https://gnosis.library.ucy.ac.cy/handle/7/57533)). Harvey, Liu and Zhu argue for t > 3 when hundreds of factors have been tried ([HLZ 2016](https://nber.org/papers/w20592)). False-discovery methods separate luck from skill ([Barras, Scaillet & Wermers](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html)), and Holm's procedure needs no dependence assumption ([Holm 1979](https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979)). Decision curves replace AUC with net benefit at the decision threshold ([Vickers & Elkin](https://pmc.ncbi.nlm.nih.gov/articles/PMC2577036)).

## Two perspectives and three hybrids follow from the four facts

### Design strategy

The four facts set the strategy. Detection by drift cannot work inside the window, so no design here tries to "predict the slide" from returns alone. That leaves two honest routes.

**Perspective 1, "the month as a sequential decision under a loss budget" (Models 1–2).** This route accepts that slides cannot be seen early and asks a different question: given whatever the current state says, which stakes may be admitted and when should open stakes be exited so that the month's loss stays within budget? Its strength is that it always holds the floor or prices its breach probability. Its weakness is that it needs a **calibrated outcome model**: a per-action outcome distribution for M1, a regime-switching jump diffusion for M2. Both are estimated from very few slide events.

**Perspective 2, "the geometry of the joint multi-asset path" (Models 3–4).** The change of perspective is justified on information-theoretic grounds. A drift change carries I = δ²/(2σ²) nats per day however finely it is sampled. Changes in co-movement structure and path shape (who leads whom, how tightly the energy block moves together, how it decouples from macro assets) accumulate information per bar **[D]**. Models in this perspective use **shape and structure rather than size**: no drift is estimated, signs are fixed in advance, and thresholds come from the empirical distribution of the same statistic over past good dips. They therefore need no outcome model. Their weakness is the reverse: they give no direct handle on the budget, and their power is unknown **[H]**.

**Hybrids (Models 5–7).** Each joins one structural object to one statistical one: a first-passage "fair" probability with a calibrated machine-learning probability (M5), a self-exciting sector event process with a trading delay rule (M6), and robust satisficing over analogue scenarios with a distribution-free certificate (M7).

### Shared setting for all seven models

All seven models use the existing bench and differ only in mechanism.

| Component | Specification |
|---|---|
| Signals | Frozen model-Z forecast; the signal close starts a campaign **[E]** |
| Menu | A0 = Z with 10% stops (stake 1 at the signal close, stake 2 at 10:00 next session); A1 = one stake only; A2 = guarded (breakeven stop after +1.5%); A3 = dip ladder (extra stakes 3% and 6% below entry); A4 = target 2.6%. Levers: **W** = withhold stake 2; **X** = exit all open stakes at a checkpoint |
| Checkpoints | c0 = signal close; c1 = 10:00 of session 1 (stake-2 decision); c2 = session-1 close; c3 = session-2 close. M2 and M6 may also place stake 2 at c2 or c3 (a delayed stake 2) |
| Data | CNQ plus 25 peer and fund series (SU, CVE, IMO, XOM, CVX; XLE, XOP, OIH; USO, BNO, USL, UNG; VLO, MPC, PSX, ENB, TRP; SPY, TLT, HYG, GLD, UUP, FXC, EWC, VIXY), regular-session 5-minute bars aggregated to 30-minute bars (13 per session), returns divided by a trailing 20-session time-of-day volatility profile **[E]** |
| Event bank and pseudo-entries | Z's signal rule applied to the six producers (CNQ, SU, CVE, IMO, XOM, CVX), and pseudo-entries at every producer close with full counterfactual outcomes for every menu action, from the Stage 75 library (src/stage75_dl_lib.py: 4,632 producer and 5,404 related pseudo-entries) **[E]** |
| Refits | Chronological, semi-annual (1 January and 1 July) or yearly, using only data and outcomes known before each refit; 2020 H2 is burn-in; July 2021 is a strict test (refit at 2021-07-01 on data through 30 June 2021) |
| Good-dip reference set | Pooled real events resolved before the decision whose hold outcome was +5% or better; pseudo-entries where both stakes won are used until 30 real ones exist **[E]**. False-alarm budgets b ∈ {4%, 8%} encode the earlier frontier: beating BM's 0.62 needs at least half of slides caught at about 4% false alarms **[E]** |
| Hold-out | 2024–2026 untouched unless a model passes gates A–F |
| Trial ledger | 568 in the loop; each model adds exactly 8 pre-registered configurations (56 in total, giving 624) |

## Perspective 1: the month as a sequential decision under a loss budget

### Model 1: KELLY-LEDGER

#### 1. Proposed name
**KELLY-LEDGER**: a monthly-reset, conditional test-supermartingale admission rule for fixed $1,000 stakes.

#### 2. Research motivation
Z breaks the floor because it commits two unprotected stakes to one bet. Earlier floor controls on the bench were either blunt or costly. The month kill switch (BC) held the floor at L8/L6 but fired in 11–19 of 34 months. The sequential one-trade engines (AI, AN) held the floor but made only 2–5 +5% months a year **[E]**. KELLY-LEDGER replaces these heuristics with one inequality that has a time-uniform meaning. Every stake must keep the month's ledger, raised to the power −λ, a supermartingale. The tolerated probability β of a month touching −10% is then the only risk parameter, and the guarantee survives adaptive, state-dependent decisions within the month.

#### 3. Related work
- The direct parent is risk-constrained Kelly ([Busseti, Ryu & Boyd](https://arxiv.org/abs/1603.06183)). It covers IID returns and a constant fraction, with a Wald-type proof. Its 2026 descendant remains fractional sizing ([Long 2026](https://arxiv.org/abs/2604.11577)).
- The machinery is Ville's inequality and test supermartingales ([Ramdas et al.](https://arxiv.org/abs/2210.01948); [Shafer](https://econpapers.repec.org/RePEc:bla:jorssa:v:184:y:2021:i:2:p:407-431)), plus the composite Ville theorem for families of laws ([Ruf et al.](https://arxiv.org/abs/2203.04485)).
- The caution for stakes that can exceed wealth is [Wang, Pérez-Ortiz, Koolen & Ramdas](https://arxiv.org/html/2407.11465v4).
- The closest "reset" analogue is Kelly under a periodically reset stop-loss ([Nielsen 2013](https://arxiv.org/abs/1311.2550)). The closest monthly-restarted e-process monitors credit models ([Xu 2026](https://arxiv.org/abs/2611.28342)).
- Floor-proportional exposure is the Grossman–Zhou family ([Grossman & Zhou](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html)), and almost-sure drawdown modulation is [Hsieh & Barmish](https://arxiv.org/abs/1710.01503).
- Estimation-error remedies are shrinkage ([Baker & McHale](https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html)) and robust uncertainty sets ([Sun & Boyd](https://arxiv.org/abs/1812.10371)).
- The out-of-finance analogue is the Lan–DeMets spending function ([Lan & DeMets](https://academicnewsletter.sufe.edu.cn/info/449838)).
- The cautionary contrast is [Ryan 2026](https://arxiv.org/abs/2608.01494): a statistically valid sizing rule can still lose economically.

#### 4. Core innovation
The BRB inequality becomes a **conditional, monthly-resetting yes/no admission test for discrete, fixed-size stakes** on the bench menu. It is paired with a pathwise floor-gap check and evaluated with outcome distributions conditioned on the current state. The conditional/Ville version, the reset and the floor-gap handling of the Wang et al. caution are this report's extensions. None is stated in BRB.

#### 5. Technical design
*Ledger.* At the start of each calendar month set W_0 = 1. After each realised stake outcome, W ← W + r, with r in stake units net of costs. Let S_t be the sum of the stop distances of open stakes, set to 0 for a stake whose stop has moved to breakeven under A2.

*Admission at a decision epoch e ∈ {c0, c1, c2, c3}.* A candidate action a (add stake 1; add stake 2; add a ladder stake under A3; hold; exit) is admitted only if both tests pass.

1. **Floor-gap check:** W_t − S_t − s_a ≥ α, with α = 0.9 and s_a the stop distance a would add (0.10, or 0.099 if the scorer counts costs strictly). This is the design's answer to the borrowing caution. Every admitted stake satisfies W_t ≥ 1 + S_t, so the stake fraction 1/W_t never exceeds 1: no stake is ever larger than the ledger's current wealth, and W stays positive.
2. **Conditional ledger test:** Ê_t[(W_{t+}/W_t)^(−λ) | z_t, a] ≤ 1, with λ = log β / log α. Here W_{t+} is the ledger after the action's outcomes resolve, and z_t is the state.

*Outcome model.* For each action a and state bin z, Q̂_a(·|z) is a discrete distribution over the outcome atoms {target, stop, protected breakeven, time-out bucketed into 5 bins}. It is estimated from pooled pre-refit events of the six producers, with returns rescaled to CNQ volatility by trailing ATR as in the earlier BT2 design **[E]**. The state z is either "none" (unconditional) or a pre-registered session-1 state: the tercile of XLE's session-1 standardised return crossed with whether CNQ is above or below entry. Counts are shrunk with a Dirichlet prior centred on the unconditional distribution, with a prior weight of 20 pseudo-events, following Baker–McHale-style shrinkage.

*Holding test.* At c2 and c3 the open position is held only if the conditional test for "hold" passes under the updated state. Otherwise the action is exit, which has ratio 1 and always passes.

*Priority order (pre-registered).* At c0: A1 stake 1 if it passes, else no trade. At c1: stake 2 if admissible. At c2/c3: stake 2 if admissible and not yet placed, then hold or exit. The A2 breakeven conversion is always on, so stake 2 becomes floor-admissible once stake 1 is protected.

*Configurations (8).* β ∈ {1/3, 1/4, 1/6} × z ∈ {none, session-1 state} gives 6. Two ablations make 8: β = 1/4 with session-1 state using the upper 80% posterior quantile of the ledger expectation instead of the posterior mean; and a "soft" variant at β = 1/4 that drops the floor-gap check and uses a leverage-history threshold in the spirit of Wang et al. This ablation is expected to refuse Z's pair in practice (see the BRB table).

#### 6. Theoretical analysis
*Proposition 1 (this report's extension of BRB; not in the source).* Let decisions occur at stopping times τ_0 < τ_1 < … within a month. Suppose W changes only through admitted actions and each satisfies E[(W_{τ_{k+1}}/W_{τ_k})^(−λ) | F_{τ_k}] ≤ 1 under the true law. Then M_k = (W_{τ_k}/W_0)^(−λ) is a nonnegative supermartingale with M_0 = 1, and by Ville's inequality P(∃k: W_{τ_k} ≤ αW_0) ≤ β. Proof: the supermartingale property follows from the tower rule. Ville's inequality applies at any stopping time, so adaptive stake addition, delays and exits are allowed **[D]**.

*Proposition 2.* Under the floor-gap check, W_{τ_k} ≥ α pathwise apart from gaps through a stop and cost rounding, and every admitted stake has fraction 1/W ≤ 1 **[D]**.

*Proposition 3.* For one stake (+t/−s with s = 1 − α = 10%), the test reduces to p ≥ (1/β − 1)/(1/β − (1+t)^(−λ)), giving minimum win rates of 0.883 / 0.903 / 0.927 at β = 1/3, 1/4, 1/6. For Z's unprotected pair, the both-stop atom alone contributes (1 − p_pair)·0.8^(−λ), which exceeds 1 unless P(both stop) is below 0.098 at β = 1/3 and below 0.022 at β = 1/6 **[D]**. With p_pair = 0.9 the pair fails at every β.

*Remarks.* The guarantee holds under Q̂, not the true law. With about 170 pooled events and 3–6 slide-like ones it is **model-conditional**. A robust version takes the supremum of the test over a credible set ([Sun & Boyd](https://arxiv.org/abs/1812.10371)), and the composite Ville theorem ([Ruf et al.](https://arxiv.org/abs/2203.04485)) applies when Q̂ is known only to lie in a family. Because the floor-gap check already holds the −10% floor, the ledger's role is to ration the probability of **reaching** −10%, which uses one of the year's two allowed losing months. It does not control shallower losing months, which the binomial table in the facts section handles. The test is conservative (Markov slack on single steps), so realised touch rates should sit well below β. Stage 78 should report the realised rate as a calibration check.

#### 7. Connection to the four goals
- **G:** only stakes with conditional p̂ ≥ 0.883–0.927 are admitted, so the model-implied expected profit is at least +1.43% to +2.0% per trade (G1 met if calibration holds; G2 needs p ≥ 0.927, i.e. β = 1/6).
- **WR:** the admitted win rate equals the threshold, comfortably above 75%.
- **S:** most months hold one stake, so a month's average exceeds 1% when that stake wins. S8 needs eight winning signal months.
- **GM:** this is the weak goal. A +5% month needs stake 2, which is admissible only once stake 1 has reached +1.5% (protection) or has won, so +5% months require a confirmation path. The floor holds by construction apart from gaps. The July 2021 record contains a gap open on 2021-07-19 that turned a −10% kill level into −14.9% **[E]**, so "by construction" is pathwise only up to gaps. The model's purpose is to measure what a near-guaranteed floor costs in +5% months.

#### 8. Expected advantages
One interpretable parameter (β) with a time-uniform meaning; a pathwise floor apart from gaps; no slide detector needed; it uses the session-1 state when that state is informative and ignores it otherwise; trivial computation; and a clean ablation ladder (unconditional versus conditional; mean versus upper quantile).

#### 9. Limitations and risks
The design may reduce to a protected pyramid like AA, AI or AN, all of which held the floor and failed GM **[E]**. The novelty would then be in the guarantee, not the outcome. The outcome model rests on few slides and on exchangeability across 2020–2023 (the Covid rebound versus the 2022 energy rally). Gaps through stops break the pathwise claim. The test's conservatism can refuse good stakes at β ≤ 1/6. The union bound over months is vacuous at β = 1/3.

#### 10. Applications
Fixed-unit staking under periodic loss limits: proprietary-trading daily loss limits, fixed-unit sports or prediction-market betting, and clinical-style error spending where each "look" is a stake.

#### 11. Evaluation plan
- Gates A–F, the strict July 2021 month, the paired month-category comparison against Z10 and BM, and the false-alarm ledger, as for every model.
- Model-specific diagnostics: realised P(touch −10%) per month against β; the fraction of months where stake 2 was admitted and how (protection versus prior win); the GM cost relative to Z10; and a comparison with the nearest bench analogues (AI, AN, BU) on the same months.
- Kill rule: if no configuration reaches GM ≥ 6 in every training year, stop and record the floor-cost map.

#### 12. Novelty assessment
Closest prior work: BRB (the exact inequality, but a constant fraction, IID returns and an infinite horizon), Nielsen 2013 (a reset stop-loss, but continuous sizing), Wang et al. (thresholds when bets exceed wealth), Xu 2026 (monthly restarts, used in monitoring) and Lan–DeMets (spending). Queries 1–4, 8, 9, 11 and 12 of the M1/M2 log (2026-12-03) found no conditional, monthly-reset ledger used as an admission test for fixed stakes. **Assessment: combinational novelty in formulation and application; the mathematics is a one-line generalisation of BRB via Ville.** This is "not found with tools available" (no Scholar or Semantic Scholar forward-citation search of BRB was possible).

#### 13. Implementation and results
Implemented in Stage 78 as design DA (`src/stage78_math_designs.py`, class `KellyLedger`; results docs/74). Eight settings: β ∈ {1/2, 1/3} × scenario pool {all signal-like pseudo-entries, 400 nearest} × stop menu {wide, tight} (β = 1/4 of the smoke run replaced by 1/2). **Result: the ledger admitted a stake only twice in 34 months** (empirical BRB value of one 10%-stop stake on 2022–2023 signal-like days 1.01 at β = 1/2; two-stake menus 1.12). Floor held trivially, G/WR not measurable, S and GM at level 0. **No goal reached; gates A–F not passed.** The floor-gap check ruled out Z's unprotected pair in every month, as Proposition 2 predicts; the conditional BRB bound is too loose for one large bet to be usable.

### Model 2: BUDGETED TWO-ENTRY STOPPING

#### 1. Proposed name
**BUDGETED TWO-ENTRY STOPPING (B2ES)**: a backward-induction / regression Monte Carlo dynamic program over price, filtered slide probability, remaining monthly budget, stakes held and session.

#### 2. Research motivation
In Z the second stake is unconditional and the exits are fixed. The decisions that actually move a slide month are whether and when to add stake 2, and whether to exit at the session-1 or session-2 close. A dynamic program can choose these from the full state, and Z is one of its feasible policies, so under the model the DP cannot do worse. Model Z is essentially Q. Zhang's 2001 target/stop rule with a heuristic second entry ([Zhang 2001](https://iaorifors.com/paper/38299)). B2ES adds the missing states.

#### 3. Related work
- Regime-switching target/stop selling ([Zhang 2001](https://iaorifors.com/paper/38299); [Zhang 2013](https://arxiv.org/abs/1309.7507); [Guan, Peng & Xu](https://arxiv.org/abs/2008.07082)).
- Filtered-probability thresholds ([Dai, Zhang & Zhu](https://scholarworks.wmich.edu/math_pubs/38); [Ekström & Vaicenavicius](https://arxiv.org/abs/1509.00686); [Vaicenavicius](https://arxiv.org/abs/1701.08579)).
- Budget as state ([Bayraktar & Yao](https://arxiv.org/abs/2011.04886v3)) and percentile-risk MDPs ([Chow et al.](https://arxiv.org/abs/1512.01629)).
- Multiple and double stopping ([Carmona & Touzi](https://ideas.repec.org/a/bla/mathfi/v18y2008i2p239-268.html); [Leung & Zhang](https://ar5iv.arxiv.org/html/1701.03960); [Leung, Li & Wang](https://arxiv.org/abs/1504.04682); [Lempa](https://arxiv.org/abs/1610.02877)).
- Drawdown with jumps ([Rodosthenous & Zhang](https://ideas.repec.org/a/bla/mathfi/v30y2020i4p1422-1460.html)) and robust regime stopping ([Lv et al.](https://arxiv.org/abs/2411.06522v2)).
- The filter-as-state separation ([Confortola & Fuhrman](https://arxiv.org/abs/2602.16392)) and filter-plus-regression-MC recipes ([Ludkovski](https://ludkovski.pstat.ucsb.edu/sites/default/files/2023-01/nmfLudkovski.pdf); [Longstaff & Schwartz](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p113-47.html); [Becker et al.](https://arxiv.org/abs/1804.05394)).
- The two-stage clinical analogue ([Simon 1989](https://eclass-b.uoa.gr/modules/document/file.php/MATH301/PracticalSession1/Simon_PhaseII.pdf)).

#### 4. Core innovation
A **joint DP over (x, π, B, k, e)** with a shared monthly budget and a concurrent second-entry decision. The transitions come from a two-regime jump diffusion calibrated on 30-minute sector returns, and the floor is either a hard state constraint or a Lagrangian penalty on P(month < −10%). No verified paper combines a scale-in decision, a hard per-period floor and a filtered slide state.

#### 5. Technical design
*Market model (refitted each half-year on pre-refit data).* Let y_u be the 30-minute return of the equal-weight energy basket (SU, CVE, IMO, XOM, CVX, XLE, XOP), standardised by its time-of-day profile. The regime R_u ∈ {N (normal), D (slide)} follows a Markov chain with per-bar transition probabilities p_ND, p_DN. Given R_u = j:

y_u = μ_j + σ_j ε_u + ξ_u J_u,  ε_u ~ N(0,1), J_u ~ Bernoulli(ν_j), ξ_u ~ N(m_ξ, s_ξ²).

CNQ follows r_u = β_C y_u + η_u, with η_u Student-t with ν fixed at 5. Parameters come from EM (Baum–Welch with a two-component jump mixture) in float64 on the CPU, with Beta priors on p_ND and p_DN (pseudo-counts equal to 2 slide episodes a year) because 2020–2023 contains few slides.

*Filter.* π_u = P(R_u = D | F_u) by the Hamilton recursion: π_u ∝ f_D(y_u)[π_{u−1}(1 − p_DN) + (1 − π_{u−1})p_ND], normalised against the N term. Here f_j is the regime-j density, including the jump mixture. This is the discrete-time Wonham filter with a jump channel.

*State at epoch e ∈ {c1, c2, c3}.* x = log(P/P_1) (price relative to stake-1 entry), x_2 (relative to stake-2 entry, if held), π, B = W − α − S (remaining budget net of open stop distances), and k ∈ {1, 2} (stakes held).

*Actions.* At c1: {add stake 2, wait, exit}. At c2 and c3: {add stake 2 (if not yet held), hold, exit all}. After c3 the barrier and time rules run automatically.

*Floor variants.* **H (hard):** an action is admissible only if B − s_a ≥ 0, which reproduces the floor-gap structure of M1. **L (Lagrangian):** maximise E[U(g)] − η·P(g < −10%), where g is the month P&L from the campaign. η is set on the simulator so that the model-implied P(g < −10%) ≤ 1/12 per signal month.

*Objective.* U(g) = g/10% + w·1{g ≥ 5%}, with w ∈ {0, 1} pre-registered. The case w = 1 rewards +5% months explicitly.

*Solution.* Simulate M = 262,144 paths of 780 thirty-minute bars (60 sessions) from the fitted model, starting from the empirical distribution of signal-time states, and run the filter along each path.
1. At c3, regress realised payoffs (barriers and time limit applied on the simulated bars) on a cubic polynomial basis in (x, x_2, π) separately for each (k, B-bin).
2. Step back to c2 and then c1, comparing immediate values with regressed continuation values.
3. Evaluate the resulting policy on an independent set of paths, which gives a low-biased value as in Longstaff–Schwartz.
4. Evaluate Z (A0 with no exits) on the same paths. Under the fitted model the DP value must be at least Z's within Monte Carlo error. This is a built-in sanity check.

On real data, the policy is applied with the real filter at each checkpoint.

*Configurations (8).* Floor {H, L} × objective weight w {0, 1} × filter channels {drift + volatility only; + jump channel}.

#### 6. Theoretical analysis
- Z is feasible in both variants: it is admissible in L, and in H it is the policy "never add stake 2" plus default exits. So V*_model ≥ V_Z,model exactly, and on independent paths the estimate is low-biased **[D]**.
- Variant H holds W ≥ α pathwise apart from gaps.
- For variant L, a policy optimal for the penalised objective at multiplier η is optimal for the constrained problem at the breach level it attains (the standard Lagrangian argument, [K]). Bayraktar–Yao justify carrying the conditional constraint level as a state, and Chow et al. give the stochastic-approximation alternative.
- By analogy with Dai–Zhang–Zhu, the add-stake region is expected to be a threshold in π for fixed (x, B). This is conjectured, not proved, and Leung–Li–Wang's disconnected entry regions are the reason not to impose a monotone shape.
- **The Lorden bound limits what the filter can add**. In the drift channel π moves slowly, so the DP's gains must come from the volatility and jump channels and from budget logic. The DP is expected to discover "wait for confirmation", i.e. a delayed stake 2 at c2 when x > 0 **[H]**. The bench's confirm-buy test (BG) found such second stakes earned +0.66% to +1.21% per trade **[E]**.
- Probability-type objectives are time-inconsistent ([Pedersen & Peskir](https://personalpages.manchester.ac.uk/staff/goran.peskir/markowitz.pdf)). B2ES pre-commits within each campaign, which is consistent because the campaign horizon is fixed.

#### 7. Connection to the four goals
- **G and WR:** exits at c2/c3 replace a share of −10% stops with checkpoint losses (about −3% to −9%), which raises G. But they also sell recoverable dips: 16 of Z's 53 winning stakes dipped more than 5% before winning, and none dipped more than 10% **[E]**. The DP prices this trade-off.
- **S:** follows G month by month.
- **GM:** variant L keeps two stakes in most months (good for GM8) and is the only Perspective-1 variant that can reach GM8 in a nine-signal year. Variant H behaves like M1 with optimal exits. July 2021 in strict mode is the decisive single observation for both.

#### 8. Expected advantages
It nests Z, so improvement is measured cleanly. Every lever is chosen jointly from the full state. The value of information is measurable by re-solving with π frozen at its prior. The GPU does the heavy simulation. The policy maps (add region and exit region in (x, π)) are interpretable.

#### 9. Limitations and risks
Calibrating a two-regime jump diffusion on a handful of slides is fragile, and the DP will exploit the simulator's mistakes (optimiser's curse). Mitigations are the Beta priors, the robust-regime option of Lv et al. and policy evaluation on real events. Regression Monte Carlo adds approximation error in the 5-dimensional state. The drift channel of the filter is information-poor. The Lagrangian variant accepts some breach probability, which GM does not tolerate in a counted year.

#### 10. Applications
Scaling into positions under daily or monthly loss limits; staged capital commitment (venture tranches, Simon-type two-stage trials); inventory replenishment under a spending budget.

#### 11. Evaluation plan
1. Simulator check: DP ≥ Z on independent simulated paths.
2. Real-data walk-forward with semi-annual refits; strict July 2021.
3. Value-of-information ablation (π frozen) and channel ablation (jump channel on or off).
4. Policy maps archived per refit.
5. Gates A–F, the paired comparison against Z10 and BM, and the false-alarm ledger of checkpoint exits (recoverable dips sold versus slides cut).
6. Kill rule: if the DP's real-data exits are no better than the dip audit's XLE two-session rule at the same exit frequency, stop.

#### 12. Novelty assessment
Closest prior work: Zhang 2001 (model Z's exit), Dai–Zhang–Zhu (filtered thresholds), Leung–Zhang and Leung–Li–Wang (double stopping), Carmona–Touzi (multiple stopping), Bayraktar–Yao (constraint as state), Chow et al. (percentile-risk MDP on stopping) and Ludkovski (jump-channel filter with regression MC). Queries 5, 6, 7, 10 and 14 of the M1/M2 log (2026-12-03) found no paper with the full product state, a second concurrent entry and a hard floor. Query 10 returned only practitioner and prop-firm pages, so unpublished industry practice probably exists. **Assessment: combinational novelty; new composition of verified components.**

#### 13. Implementation and results
Implemented in Stage 78 as design DB (class `BudgetDP`; GPU least-squares Monte Carlo, 60,000 paths × 780 thirty-minute steps per stock and refit). Eight settings: κ ∈ {1, 4} × factor {energy block, energy + oil} × stake 2 {DP decides, always}. **Best P4 0.597** (energy + oil, κ 1, stake 2 always: 54 trades, +2.04%, 88.9%, S 7/9/8, GM 7/9/7, July 2021 −20%). With κ = 4 the DP withholds stake 2 in 22 of 27 months (incl. July 2021, P(slide) 0.87) and holds the floor, but GM falls to 1/1/0. **No goal set reached in every year; gates A–D and F not passed (E in one setting).** The HMM 'slide' regime is a high-volatility state (≈38% of the time).

## Perspective 2: the geometry of the joint multi-asset path

This perspective drops drift estimation. Both models compute a statistic of the **shape** or **co-movement structure** of the 26-series path, compare it with the distribution of the same statistic over past good dips, and act through the same two levers (withhold stake 2; exit at a checkpoint) when the observation is atypical at a pre-set false-alarm budget. Neither needs a calibrated outcome model, and neither can be undone by a slow drift channel. Both share one weakness: the literature gives no evidence that sector slides differ from good dips in these respects. That is precisely what Stage 78 tests **[H]**.

### Model 3: SIGNATURE DIP TYPICALITY

#### 1. Proposed name
**SIGNATURE DIP TYPICALITY (SIG-TYPE)**: conformal one-class typicality of the session-0-to-2 multi-channel path against a library of the strategy's own winning entries.

#### 2. Research motivation
The dip audit compared closing levels and two-session z-scores, and July 2021 sat inside the cloud of winners **[E]**. Those statistics discard the order of moves, the lead–lag between oil, the sector and CNQ, and the intraday staircase pattern of lower closes with partial rebounds. The signature keeps exactly that information. Its level-2 Lévy areas record who led whom, and its level-3 terms record ordering and convexity. A staircase and a V-shaped dip with the same endpoints have different signatures. SIG-TYPE asks whether the current entry's path looks like the paths of past entries that won, and calibrates the answer so that the false-veto rate on winner-like paths is bounded in advance.

#### 3. Related work
- Foundations: [Lyons 2014](https://arxiv.org/abs/1405.4537); [Chevyrev & Kormilitzin](https://arxiv.org/abs/1603.03788); the signature kernel ([Király & Oberhauser](https://arxiv.org/abs/1601.08169); [Salvi et al.](https://arxiv.org/abs/2006.14794)); characteristic signature MMD ([Chevyrev & Oberhauser](https://arxiv.org/abs/1810.10971)).
- Novelty scoring: variance-norm and signature anomaly scores ([Shao et al.](https://arxiv.org/abs/2006.03487); [Zozoulenko, Cass & Gonon](https://arxiv.org/pdf/2407.11873)); path novelty tests with false-positive bounds ([Gasteratos et al.](https://arxiv.org/html/2512.03243v1)).
- Finance: online signature-MMD regime detection ([Issa & Horvath](https://arxiv.org/abs/2306.15835)); signature anomaly detection for pump-and-dumps ([Akyildirim et al.](https://arxiv.org/abs/2201.02441)); signature stopping and filters in trading ([Ning et al.](https://arxiv.org/abs/2309.16008); [Guo et al.](https://arxiv.org/abs/2505.05332); [Futter et al.](https://arxiv.org/abs/2308.15135); [Futter, Muça Cirone & Horvath](https://arxiv.org/html/2507.10701v1)).
- Calibration: conformal p-values ([Bates et al.](https://arxiv.org/abs/2104.08279)); sequential conformal trajectory anomalies ([Laxhammar & Falkman](https://api.crossref.org/works/10.1007%2FS10472-013-9381-7), record only); conformal shape outliers ([Adams et al.](https://arxiv.org/pdf/2504.01172)).
- Medical analogue: log-signatures of 6 hours of ICU vitals feeding a sepsis predictor ([Morrill & Kormilitzin](https://www.cinc.org/2019/Program/accepted/14.html)).

#### 4. Core innovation
The reference law is **the set of winning entries of this strategy itself**, not a recent market window. Typicality relative to that library becomes a **split-conformal p-value with a fixed false-alarm budget**, and the p-value triggers a stake veto or an early exit. The literature has each ingredient separately; the combination was not found.

#### 5. Technical design
*Channels (d = 8).* Time t ∈ [0, 1], plus seven price channels: CNQ; CAN = mean(SU, CVE, IMO); USM = mean(XOM, CVX); OIL = mean(USO, BNO, USL); ETF = mean(XLE, XOP, OIH); SPY; HYG. Each price channel is the cumulative log return from the window start divided by its trailing 20-session daily volatility, so that typicality does not simply measure the 2020 volatility level. A basepoint is added at the origin.

*Windows (30-minute bars).* The path starts at the signal session's open. At c1 it has 14 increments (the signal session plus the first bar of session 1), at c2 26, and at c3 39.

*Features.* The truncated log-signature at level L ∈ {2, 3} has dimension 8 + 28 = 36 at L = 2 and 8 + 28 + 168 = 204 at L = 3 **[D]**. As an alternative, the untruncated signature kernel K(X, Y) is solved from the Goursat PDE with an RBF static kernel whose bandwidth is the median heuristic on the library.

*Scores.* Two nonconformity scores are pre-registered:
- (a) Variance-norm k-NN: s(x) is the k-th smallest (k = 3) variance-norm distance between the log-signature of x and the library log-signatures, following SigMahaKNN.
- (b) Signature-kernel k-NN: s(x) is the k-th smallest d_K(x, y) = √(K(x,x) + K(y,y) − 2K(x,y)).

*Library and calibration split.* The pool is the winning events (both stakes hit +3%) of the six producers that resolved before the refit. The chronologically earlier two-thirds form the library L. The later third forms the calibration set C, each scored against L only. For a new path, p(x) = (1 + #{c ∈ C : s(c) ≥ s(x)})/(n_C + 1). **The smallest attainable p is 1/(n_C + 1)**. With n_C = 30 that is 0.032, so b = 4% fires only when the score exceeds every calibration score, and with n_C < 24 the 4% rule cannot fire at all (logged, not fudged). A cross-conformal variant that rotates the split is a diagnostic only.

*Decision.* At c1, withhold stake 2 if p < b. At c2 or c3, exit all open stakes if p < b. The budget is b ∈ {4%, 8%}.

*Configurations (8).* Score {variance norm, signature kernel} × level {2, 3} (for the kernel, level 2 means a level-2-truncated feature kernel and level 3 means the PDE kernel) × b {4%, 8%}.

#### 6. Theoretical analysis
- **Validity.** If the new path and the calibration winners are exchangeable, P(p(x) ≤ b) ≤ b. The false-veto rate on winner-like entries is then at most b, finite-sample and distribution-free ([Bates et al.](https://arxiv.org/abs/2104.08279)).
- **No power guarantee.** Nothing guarantees that slides receive small p-values. With characteristic kernels, two distinct path laws are separated as samples grow ([Chevyrev & Oberhauser](https://arxiv.org/abs/1810.10971)), but a single new path against about 30–100 winners is a one-sample test with low power.
- **What the features can see.** For two channels, the level-2 Lévy area A_ij = ½∫(X^i dX^j − X^j dX^i) changes sign with lead–lag: oil falling first and CNQ following gives the opposite sign to CNQ falling first **[D]**. Time-augmented terms such as ∫t dX^i separate an early drop with recovery from a late, accelerating one.
- **The frontier.** To beat BM's 0.62, a gate must catch at least half of slides at about 4% false alarms **[E]**. At b = 4% the conformal guarantee covers the false-alarm side, so power is the only open question.
- **Exchangeability caveat.** The winners of 2020 (Covid rebound) and 2022 (energy rally) are unlikely to be exchangeable with 2023 entries. Weighted or regime-restricted calibration is the standard remedy ([K]), at the cost of a smaller n_C.

#### 7. Connection to the four goals
- **GM floor:** each caught slide turns a −20% month into −10% (stake 2 withheld) or about −9% (exit at c3) **[E]**.
- **GM count:** each false veto turns a +5% month into a month of at most +3%, at a rate of no more than b on winner-like paths.
- **G and WR:** rise if catches outnumber false vetoes weighted by 13 percentage points (a stop avoided) against 3 points (a win forgone). An exit at c2/c3 on a recoverable dip is the costly error.
- **S:** follows.

#### 8. Expected advantages
No drift estimate and no outcome model; the false-alarm budget is controlled finite-sample; it uses the path's order and lead–lag, which the failed closing-level audits ignored; the scores are unit-free; and the kernel version runs on the GPU.

#### 9. Limitations and risks
Small libraries (min-p floors); heterogeneous winners; one slide in development (July 2021), with others available only as pooled peer events; sensitivity to channel choice and normalisation; and the possibility that slides look typical in shape too, which would close this route.

#### 10. Applications
Trade-management vetoes for any strategy with a library of past successful paths; maritime and aviation trajectory surveillance ([Laxhammar & Falkman](https://api.crossref.org/works/10.1007%2FS10472-013-9381-7)); clinical early warning from short multichannel vitals.

#### 11. Evaluation plan
1. Step 0 (non-gating probe): score every pooled dense slide episode and every good dip of 2020–2023 at c2 and c3, and report detection at b = 4% and 8%.
2. Walk-forward with semi-annual library and calibration rebuilds; strict July 2021.
3. Decision curves (net benefit at the trader's threshold) instead of AUROC.
4. A false-alarm ledger listing every veto with its counterfactual outcome; gates A–F.
5. Kill rule: if the dense-episode detection at 4% is no better than the dip audit's XLE two-session z-score at the same budget, stop.

#### 12. Novelty assessment
The M3/M4 log (queries 1–3, 8 and 9, 2026-12-03) found online signature-MMD regime detection with no decisions (Issa–Horvath), signature plus variance-norm anomaly scores outside finance (Shao et al.), path novelty with false-positive bounds (Gasteratos et al.), and signature entry/exit rules that optimise reward (Ning et al.) or apply fixed filters (Guo et al.). Nothing combined a strategy-own winners library, conformal calibration and a stake veto. **Assessment: moderate, combinational novelty.**

#### 13. Implementation and results
Implemented in Stage 78 as design DC (class `SigTypicality`; signatures on the GPU, relative error 2.2×10⁻⁷ against CPU float64). Eight settings: depth {2, 3} × checkpoints {session-1, both} × budget {4%, 10%}. **Best: depth 2, both checkpoints, 4% budget — 54 trades, +2.58% a trade, 90.7% wins, S 8/8/9, GM 7/6/9, losing months 1/1/0, worst months −4.4/−3.3/+6.0, P4 0.680 (Z10 0.645), DSR 0.96.** First learned design of the loop that holds the −10% floor in every training year and beats Z10 on P4. Goals: G level 2 and WR level 3 every year; S level 1 every year; GM level 1 fails in 2022 (6 vs need 8). **Gates A, B, C, D, F not passed** (PBO 0.11; 4/18 peer stock-years; other buy pattern 1 year at level 1). It exits five times (July 2021 twice; January, March, May 2022); depth 3 at 4% misses July 2021.

### Model 4: ENERGY-BLOCK GEOMETRY

#### 1. Proposed name
**ENERGY-BLOCK GEOMETRY (EBG)**: an RMT-cleaned Forman–Ricci curvature contrast and Gaussian O-information of the energy block, as a two-dimensional, sign-preregistered state for trade management.

#### 2. Research motivation
A sector slide is, by definition, a move in which the energy block moves together for a reason the macro assets do not share. Network geometry and higher-order information measure exactly that. Curvature tracks how tightly a community is knit relative to its links outward, and O-information tracks whether co-movement is dominated by one shared driver (redundancy). The project's absorption-ratio filter failed, but it is global and uses eigenvalues only **[E]**. EBG is block-local, edge-level and higher-order.

#### 3. Related work
- Curvature foundations ([Ollivier](https://arxiv.org/abs/math/0701886); [Sreejith et al.](https://arxiv.org/abs/1603.00386)).
- Market curvature ([Sandhu et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC4928924); [Samal et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8074692/); [Sánchez García & Gherghe](https://arxiv.org/abs/2405.07134); [Akgüller et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11941537/); [Srinivasan](https://arxiv.org/abs/2510.15942v2)).
- Communities and curvature ([Ni et al.](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6620345/)); the brain-network robustness analogue ([Farooq et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC6821808)).
- O-information ([Rosas et al.](https://arxiv.org/abs/1902.11239); [Gatica et al.](https://scienceportal.tecnalia.com/en/publications/high-order-interdependencies-in-the-aging-brain/); [Scagliarini et al., gradients](https://arxiv.org/abs/2207.03581); [Scagliarini et al., crypto](https://ar5iv.arxiv.org/html/2207.04004)) and the Gaussian-copula estimator ([Ince et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC5324576)).
- RMT cleaning ([Laloux et al.](https://arxiv.org/abs/cond-mat/9810255); [Bun, Bouchaud & Potters](https://arxiv.org/abs/1610.08104)).
- Ecological spatial early warning as the conceptual precedent ([Dakos et al. 2010](https://link.springer.com/article/10.1007/s12080-009-0060-6)).

#### 4. Core innovation
The design takes the **change**, from a pre-entry baseline to the checkpoints, in an intraday sector-block-versus-macro curvature contrast and in block O-information, with signs fixed in advance, and uses it as a trade-management state with a conformal false-alarm threshold. Published curvature work uses daily data and whole-market averages. Published O-information work in finance covers crypto and macro data.

#### 5. Technical design
*Windows.* The 26 series are standardised 30-minute returns. A rolling window of T = 130 bars (10 sessions) ends at each evaluation point: c₋₁ (the close before the signal session, the baseline), c0, c2 and c3. Changes are Δ_e = statistic(window ending at e) − statistic(window ending at c₋₁). The c0 change, measured over the signal session, decides stake 2 at c1, because only one new bar exists by 10:00. The c2 and c3 changes decide exits. Each 10-session window shares 104–117 of its 130 bars with the baseline, so the changes are attenuated by construction **[D]**. A 5-minute sensitivity variant (sessions 1–2 against the two sessions before the signal, T = 156 each) is logged as a diagnostic.

*Cleaning.* For N = 26, the Marchenko–Pastur bulk is [0.31, 2.09] at T = 130 and [0.35, 1.98] at T = 156 **[D]**. Either eigenvalues below λ+ are replaced by their mean with the trace preserved (MP clipping), or a rotationally invariant estimator is applied (RIE, Bun–Bouchaud–Potters).

*Graph.* Distances d_ij = √(2(1 − ρ̃_ij)). The graph G is the minimum spanning tree plus either all edges with ρ̃ ≥ 0.6 or the top 20% of edges by ρ̃ (a fixed density, which avoids threshold drift; pre-registered alternatives).

*Curvature.* Augmented Forman–Ricci curvature of an unweighted edge: F(e) = 4 − deg(u) − deg(v) + 3·t(e), where t(e) is the number of triangles containing e (standard augmented form, [K]). The block E = {CNQ, SU, CVE, IMO, XOM, CVX, XLE, XOP, OIH, USO, BNO, USL} and the macro set M = {SPY, TLT, HYG, GLD, UUP, FXC, EWC, VIXY} are fixed. The contrast is K = mean_{e ⊂ E} F(e) − mean_{e ∈ E×M} F(e). The second mean falls back to MST bridge edges if no E–M edge passes the rule.

*O-information.* Five block channels (CNQ, CAN, USM, OIL, ETF, as in M3) are transformed to Gaussian-copula normal scores. With correlation matrix R, Ω = ½[(n − 2) log det R − Σ_i log det R_{(−i)}] for n = 5 **[D]**.

*Score.* Pre-registered signs: a slide corresponds to ΔK > 0 (the block tightens relative to its macro links) and ΔΩ > 0 (a redundancy surge, one shared driver). Each component is converted to its upper-tail rank among good-dip reference values at the same checkpoint, and z is the mean of the two ranks. A conformal p-value of z among the calibration good dips is computed as in M3. The model acts when p < b.

*Configurations (8).* Cleaning {MP clip, RIE} × graph rule {threshold 0.6, density 20%} × b {4%, 8%}.

#### 6. Theoretical analysis
- **Curvature closed forms.** In a clique of m nodes, every internal edge has deg = m − 1 at both ends and t = m − 2, so F = 4 − 2(m − 1) + 3(m − 2) = m > 0. A bridge between two communities with no common neighbours has t = 0 and F = 4 − deg(u) − deg(v) < 0 once the degrees exceed 2 **[D]**. A tightening block therefore raises intra-block F and lowers bridge F. The sign of ΔK under the slide hypothesis follows from the formula, not from data, which is what makes pre-registration meaningful.
- **O-information.** For an equicorrelated block, Ω is positive and increasing in ρ (with n = 6: 0.18, 0.60, 1.41 and 3.44 nats at ρ = 0.3, 0.5, 0.7, 0.9) **[D]**. A one-factor surge raises Ω.
- **Estimation.** With n = 5 and T = 130 the log-determinants are well conditioned, but biased in small samples. Stage 78 reports a block-bootstrap interval for each Ω.
- **Validity and power.** The conformal validity argument is as in M3. Power is unknown, and the window overlap makes the post-entry signal smaller than a non-overlapping design would.
- **What is not claimed.** The published curvature evidence is coincident and in-sample (Samal et al. state no out-of-sample test), so EBG has no literature support for prediction.

#### 7. Connection to the four goals
As for M3. A caught slide holds the month near −10% or −9%, and a false alarm costs a +5% month. Because the c0 change uses only the signal session, the stake-2 veto here acts before any post-entry loss, which is the cheapest place to act.

#### 8. Expected advantages
Signs fixed by mathematics; cheap; interpretable (which block tightened and against which assets); robust to volatility level, since correlations and copulas are scale-free; and different in kind from every closing-level test the project has run.

#### 9. Limitations and risks
Curvature is sensitive to graph-construction parameters (Sánchez García & Gherghe). Near-duplicate ETFs (USO/BNO/USL; XLE/XOP) inflate block cohesion. Intraday autocorrelation and asynchronous trading violate RMT's IID null. Window overlap attenuates changes. Market-wide sell-offs also tighten the block, so specificity depends on the macro set staying separate.

#### 10. Applications
Sector-stress monitoring for any concentrated book; ecology's spatial early warning; brain-network robustness maps; systemic-risk dashboards that need local rather than global indicators.

#### 11. Evaluation plan
1. Step 0 probe on all dense slide episodes and good dips of 2020–2023 (diagnostic).
2. Walk-forward; strict July 2021; decision curves; false-alarm ledger; gates A–F.
3. Component ablations (ΔK alone, ΔΩ alone).
4. Kill rule: if neither component beats the dip audit's XLE z-score at a 4% budget on the dense episodes, stop.

#### 12. Novelty assessment
The M3/M4 log (queries 4–7 and 10, 2026-12-03) found daily whole-market curvature (Sandhu, Samal, Sánchez García–Gherghe), daily sector Forman curvature in Istanbul (Akgüller et al.) and O-information in crypto and macro data. No intraday curvature work and no equity-sector O-information work was found, and "O-information stock market" returned no relevant hits. **Assessment: combinational novelty, in frequency, block contrast, the pairing of curvature with O-information, and the use for trade management.**

#### 13. Implementation and results
Implemented in Stage 78 as design DD (class `BlockGeometry`; CPU float64 eigen-decompositions). Eight settings: half-life {13, 26} × score {curvature, O-information, both} × budget. **Best: curvature contrast, h 26 — P4 0.625, July 2021 −20% (score 0.68 vs threshold 1.48).** O-information alone is below Z10 (P4 0.35–0.48). No setting holds the floor; PBO 0.01. **No goal set reached in every year; gates A–D, F not passed (E in four settings).**

## Hybrids: structure supplies what 34 months cannot

### Model 5: FAIR-WIN-RATE CERTIFICATE

#### 1. Proposed name
**FAIR-WIN-RATE CERTIFICATE (FWC)**: first-passage theory sets a state-dependent "fair" win probability, and a calibrated machine-learning win probability must beat it by a margin before a stake is placed.

#### 2. Research motivation
A bracket's win rate means nothing without its fair value. By optional stopping, a driftless price wins a +3%/−10% bracket 76.9% of the time, and the risk of a 10% drawdown within 60 sessions is driven by jumps and slide regimes, not by diffusion volatility. The bracket is short a down-and-in digital. FWC prices that digital from a structural first-passage model at each decision. It trades only when the calibrated ML probability shows a margin of edge over it. The margin translates directly into goal G: under calibration, a margin m above break-even guarantees an expected profit of at least 13·m percentage points per trade **[D]**.

#### 3. Related work
- First passage ([Kou & Wang](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D); [Belkaid & Utzet](https://www.arxiv.org/abs/1604.06028); [Jiang & Pistorius](https://ideas.repec.org/a/spr/finsto/v12y2008i3p331-355.html)).
- Bracket optimisation ([Lipton & López de Prado](https://arxiv.org/abs/2003.10502v1); [Bertram](https://econpapers.repec.org/RePEc:eee:phsmap:v:389:y:2010:i:11:p:2234-2243); [Leung & Li](https://arxiv.org/pdf/1411.5062.pdf); [Baviera & Santagostino Baldi](https://arxiv.org/pdf/1706.07021)) and neural barrier solvers ([Huang & Kudryavtsev](https://link.springer.com/article/10.1007/s10958-026-08653-3)).
- Calibration ([Niculescu-Mizil & Caruana](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting); [Vovk & Petej](https://ar5iv.arxiv.org/html/1211.0025)).
- Risk-neutral alternatives ([Breeden & Litzenberger](https://econpapers.repec.org/RePEc:ucp:jnlbus:v:51:y:1978:i:4:p:621-51)), not usable here because the project has no option quotes **[E]**.
- Self-exciting oil jumps as a candidate jump law ([Gonzato & Sgarra](https://www.sciencedirect.com/science/article/abs/pii/S0140988321001845)).
- The closest prior art reviewers will raise is **meta-labelling** (Joubert 2022, *J. Financial Data Science*; Meyer, Barziy & Joubert 2023, "Meta-labeling: calibration and position sizing"). Both were seen only second-hand ([Wikipedia: Meta-Labeling](https://en.wikipedia.org/wiki/Meta-Labeling)) and are not verified. Meta-labelling filters primary signals with a secondary classifier but uses no structural benchmark.

#### 4. Core innovation
An **edge certificate**: trade (or add stake 2) only if the lower calibrated ML probability exceeds a model-implied, state-dependent fair first-passage probability by a margin. The fair probability comes from a regime-switching jump diffusion with the normal-regime edge removed. The ML layer is a competing forecaster, not a solver for the structural probability.

#### 5. Technical design
*Benchmarks.* (i) The closed-form driftless benchmark P_0 = s/(t + s), which is 0.769 for +3%/−10% and 0.794 for +2.6%/−10% (martingale form). (ii) The state-dependent P_fair(z) = P(τ₊ < τ₋ ∧ 60 sessions | z) under the M2 market model with CNQ's normal-regime drift set to zero, while volatility, jump intensities, the slide regime (with its drift) and the current filtered probability π are kept. This is "no edge, but full risk structure". (iii) The cost-adjusted break-even p_BE = (s + c)/(t + s) = 0.773.

*Monte Carlo.* 2^18 paths per decision batch, 780 thirty-minute steps, with barrier crossings checked on 5-minute sub-steps for the first two sessions (where the stop is most likely to be crossed intrabar) and at 30-minute resolution after. All signals in a refit window are batched together on the GPU.

*ML probability.* The target is that a stake entered at the decision time wins (+3% before −10% within 60 sessions). Two models are pre-registered: a logistic regression and a LightGBM classifier. Inputs are frozen-Z features plus session state. Training uses pooled pre-refit pseudo-entries (dense) and calibration uses pooled real events, with isotonic regression or Venn–Abers. The decision uses p_low: the isotonic value, or the lower Venn–Abers probability p₀.

*Rule.* At c0, place stake 1 if p_low(c0) − max(P_fair(c0), p_BE) ≥ m. At c1, add stake 2 only if p_low(c1) − max(P_fair(c1), p_BE) ≥ m + 0.03, a stricter margin because stake 2 doubles slide exposure. At c2/c3, exit if p_low − P_fair < 0, meaning the certified edge has vanished.

*Configurations (8).* Calibrator {isotonic, Venn–Abers lower} × margin m {0.05, 0.08} × fair benchmark {closed-form P_0, model P_fair(z)}.

#### 6. Theoretical analysis
- **Fair rate.** For a martingale price with exits at +t and −s and no time limit, E[P_τ] = P_0 gives p·(1 + t) + (1 − p)(1 − s) = 1, so p = s/(t + s). Expected profit is (t + s)p − s − c, so break-even is p_BE = (s + c)/(t + s) **[D]**, building on optional stopping as used in [Lipton & López de Prado](https://arxiv.org/abs/2003.10502v1).
- **Edge bound.** If the true win probability is at least p_low and p_low ≥ p_BE + m, the expected profit per trade is at least (t + s)·m = 13m points. That is +0.65% at m = 0.05 and +1.04% at m = 0.08, so m = 0.08 targets G1 in expectation **[D]**.
- **Venn–Abers validity.** Under exchangeability one of (p₀, p₁) is calibrated ([Vovk & Petej](https://ar5iv.arxiv.org/html/1211.0025)), so using p₀ is conservative.
- **Monte Carlo accuracy.** The standard error is √(p(1−p)/M) ≈ 0.0008 at M = 2^18, p = 0.8. Discrete monitoring biases crossing probabilities, which the 5-minute sub-steps and the checks below address.
- **Validation of the simulator.** (a) The no-jump, no-regime limit with a long horizon must reproduce the closed-form drifted Brownian exit probability. (b) The single-regime jump case must match the Kou–Wang one-sided law by Belkaid–Utzet Fourier inversion (float64, CPU). (c) A 2^16-path float64 CPU replication must agree with the float32 GPU run to within 3 standard errors.
- **Power.** With about 34 signals and a base rate near 0.9, a 5-point edge cannot be distinguished statistically. FWC must be judged on whether it removes losing months. If P_ML has little resolution in slide states, which the information wall suggests **[H]**, FWC passes almost every signal and reproduces Z10.

#### 7. Connection to the four goals
- **G and WR:** the margin is set from the G tiers (m = 0.08 targets G1; G2 needs p_low ≥ 0.927, i.e. a margin of about 0.15 over break-even, which few signals will clear).
- **S:** follows G.
- **GM:** depends on the stricter stake-2 margin. It helps only if the session-1 state lowers p_low in slide months.
- **Floor:** improves only through stake-2 refusals and c2/c3 exits.

#### 8. Expected advantages
A principled, interpretable entry filter tied to the goals' arithmetic; the structural model absorbs the jump and slide risk that the tree model cannot see in 34 months; an explicit separation of "edge" from "risk"; a closed-form fallback (P_0) that cannot overfit; and a by-product fair target/stop pair per state.

#### 9. Limitations and risks
Model risk: if the jump diffusion leaves out the peer-driven slide mechanism, P_fair is too high or too low. Calibration on few real events is unstable (isotonic overfits; Venn–Abers intervals are wide). Exchangeability across regimes is doubtful. Meta-labelling may be judged close prior art.

#### 10. Applications
Any bracket or barrier strategy (options-free physical-measure pricing of stop risk), sports and prediction-market betting against "fair odds" from structural models, and credit (default before recovery) decisions.

#### 11. Evaluation plan
1. Simulator validation checks (a)–(c) above, logged before any trading run.
2. Reliability diagrams and Brier scores of P_ML on pooled events.
3. Walk-forward with the standard gates; strict July 2021.
4. Decision curves at the trader's threshold.
5. An ablation with the margin set to 0, to separate the certificate from the calibration effect.
6. Kill rule: if p_low has no resolution (its interquartile range below 0.03 across signals), stop.

#### 12. Novelty assessment
Queries N1, N2 and N7 (2026-12-03) found ML used to approximate barrier probabilities (Huang–Kudryavtsev), practitioner filters, and meta-labelling blogs. None compared a calibrated ML probability against a structural first-passage probability to gate trades. **Assessment: combinational; meta-labelling with calibration is the likely objection and must be checked before any public claim.**

#### 13. Implementation and results
Implemented in Stage 78 as design DE (class `FairWinRate`; GPU Monte Carlo of P_fair, 20,000 paths per signal; isotonic-calibrated gradient boosting for P_ML). Eight settings: margin {0, 0.05} × drift {none, fitted} × low action {skip, one stake}. **Mean P_ML 0.767 vs P_fair 0.754 (no drift) and 0.842 (fitted drift)**: the certificate rarely allows two stakes. Best P4 0.067 (38 trades, +2.77%, 97.4%, GM 0/9/2). Floor held in all eight settings; GM fails. **Gates not passed.** The 2021 HMM (108 sessions) was degenerate.

### Model 6: SECTOR CO-EXCEEDANCE HAWKES

#### 1. Proposed name
**SECTOR CO-EXCEEDANCE HAWKES (SCX-HAWKES)**: a marked self-exciting process on 30-minute sector co-exceedance events, with an exogenous oil and market baseline and a hazard-decay delay rule for stake 2.

#### 2. Research motivation
The project's univariate Hawkes fit on CNQ's own daily jumps found no self-excitation (α ≈ 0) **[E]**. That does not rule out clustering at the **sector** level. Bormetti et al. found that cross-asset synchronisation, not single-name self-excitation, dominates jump dynamics ([Bormetti et al.](https://arxiv.org/abs/1301.6141)). Energy-ETF negative jumps self-excite, driven by both oil and the S&P 500 ([Yang et al. 2022](https://researchwith.stevens.edu/en/publications/energy-etf-return-jump-contagion-a-multivariate-hawkes-process-ap/)). Extreme drawdowns are dependent sequences ([Filimonov & Sornette 2015, CSF](https://arxiv.org/abs/1407.5037v1)). A staircase is a cluster of sector-wide down bars, and intensity is information that accrues per event, not with the square of a drift.

#### 3. Related work
- Contagion Hawkes ([Aït-Sahalia et al.](https://www.nber.org/papers/w15850); [Embrechts et al.](https://www.cambridge.org/core/journals/journal-of-applied-probability/article/multivariate-hawkes-processes-an-application-to-financial-data/6B92AF7568A19E9DD7528EEF6745BB07); [Bacry et al.](https://arxiv.org/abs/1502.04592)).
- ETAS and its estimation ([Ogata et al.](https://www.ism.ac.jp/~ogata/RM779/as_it_is/main_double.pdf); [Veen & Schoenberg](https://econpapers.repec.org/RePEc:bes:jnlasa:v:103:y:2008:m:june:p:614-624); [Mohler et al.](https://mshort9.math.gatech.edu/papers/crime3.pdf)).
- Finance ETAS ([Gresnigt et al.](https://www.sciencedirect.com/science/article/abs/pii/S0378426615000643); [Adelfio et al.](https://d-nb.info/1217191690/34)).
- Exogenous drivers and inhibition ([Rambaldi et al.](https://www.arxiv.org/abs/1405.6047); [Bonnet et al.](https://arxiv.org/abs/2103.05299)).
- Peaks-over-threshold Hawkes ([Chavez-Demoulin et al.](https://ideas.repec.org/a/taf/quantf/v5y2005i2p227-234.html); [Grothe et al.](https://econpapers.repec.org/RePEc:eee:econom:v:182:y:2014:i:2:p:269-289); [Tomlinson et al.](https://arxiv.org/html/2202.01043)).
- Co-exceedances ([Bae, Karolyi & Stulz](https://ideas.repec.org/a/oup/rfinst/v16y2003i3p717-763.html)).
- Bias warnings ([Filimonov & Sornette 2015](https://ideas.repec.org/a/taf/quantf/v15y2015i8p1293-1314.html); [Hardiman et al.](https://arxiv.org/abs/1302.1405)).
- Extremal index ([Ferro & Segers](https://ideas.repec.org/a/bla/jorssb/v65y2003i2p545-556.html); [Süveges](https://link.springer.com/doi/10.1007/s10687-007-0034-2)).
- Credit contagion analogue ([Giesecke et al.](https://arxiv.org/pdf/1104.1773v3)).

#### 4. Core innovation
A one-factor, marked, ETAS-style process on **cross-sectional co-exceedance counts** at intraday frequency, with a log-linear exogenous baseline driven by oil and the market. Its fitted intensity drives a **hazard-decay delay rule**: stake 2 waits until the excitation has decayed to within a multiple of baseline.

#### 5. Technical design
*Events.* For each 30-minute bar u, K_u = #{i ∈ E₉ : z_{i,u} ≤ q_i}, where E₉ = {CNQ, SU, CVE, IMO, XOM, CVX, XLE, XOP, OIH}, z is the time-of-day-standardised return, and q_i is name i's pre-refit 5% quantile. The overnight-plus-first-bar return gets its own quantile. Bar u is an event if K_u ≥ k, with mark m_u = K_u.

*Clock.* Trading bars, with each overnight counted as one bar.

*Intensity (discrete-time ETAS).* N_u ~ Poisson(λ_u), with

λ_u = μ_u + Σ_{v<u, N_v=1} K₀ e^{α(m_v − k)} β e^{−β(u − v)},
μ_u = exp(γ₀ + γ₁(−r_OIL,u−1)₊ + γ₂(−r_SPY,u−1)₊ + γ₃ Δlog VIXY_{u−1} + s(tod_u)).

This is a time-varying baseline, as the Filimonov–Sornette caution requires, with oil and SPY/VIXY as exogenous drivers. The branching ratio n = K₀·E[e^{α(m − k)}] < 1 is enforced.

*Estimation.* EM on the latent branching structure in float64 on the CPU:
1. E-step: probability that each event is background or offspring of each earlier event.
2. M-step: closed form for K₀, a one-dimensional solve for β, weighted Poisson regression (IRLS) for γ, and a one-dimensional solve for α.

A coarse profile-likelihood grid over (β, α) is evaluated in float32 on the GPU to choose EM starting points, which addresses the flat likelihood noted by Veen–Schoenberg. Goodness of fit uses the time-rescaling theorem: the compensator increments between events should be IID Exp(1), checked with a Kolmogorov–Smirnov test. Refits are semi-annual on all pre-refit bars (about 3,250 bars a year).

*Decision: the hazard-decay delay rule (replacing the round-1 spacing rule).* At c1 compute the excitation E_u = λ_u − μ_u. If λ_u ≤ c·μ_u, place stake 2 at c1 as usual. Otherwise, with no new events, the excitation decays as E_u e^{−βΔ}, so the expected wait until λ ≤ cμ is

Δ* = (1/β)·ln(E_u / ((c − 1)μ_u)) bars **[D]**.

Stake 2 is placed at the first of c2 or c3 at which λ ≤ c·μ holds, and withheld if neither qualifies. Exit rule: at c2/c3, exit all open stakes if λ ≥ 4μ and CNQ is below entry.

*Diagnostics.* The extremal index θ of the co-exceedance indicator series (Ferro–Segers intervals estimator and Süveges likelihood with its D⁽²⁾ check) and the mean cluster size 1/θ, both reported per refit. These are not decision inputs.

*Configurations (8).* Threshold k ∈ {4, 5} × delay multiple c ∈ {1.5, 2} × baseline {oil only; oil + SPY + VIXY}.

#### 6. Theoretical analysis
- **Why spacing does not work** (the round-2 correction). Both stakes share the same stop logic over overlapping 60-session windows. If a slide cluster begins after both stakes are open, both are exposed, so P(both stop) ≥ P(a slide starts after stake 2 enters and before either exits). Spacing entries by a cluster length 1/θ removes only the slides already under way at entry **[D]**. The extremal index is therefore a diagnostic.
- **What the delay rule protects against.** It targets "stake 2 entered inside an active cluster", and the decay formula follows from the exponential kernel. The protection is worth something only if a material share of past double stops began with a cluster active before c1. Step 0 measures this share on pooled producer events. If it is small, M6 cannot help and the kill rule applies.
- **Estimation.** Stationarity requires n < 1. Non-stationary baselines bias n̂ upward ([Filimonov & Sornette 2015](https://ideas.repec.org/a/taf/quantf/v15y2015i8p1293-1314.html)), so n̂ is used only relatively, never as an absolute "criticality" level. EM is more stable than direct maximum likelihood on flat surfaces ([Veen & Schoenberg](https://econpapers.repec.org/RePEc:bes:jnlasa:v:103:y:2008:m:june:p:614-624)).
- **Information.** Unlike a drift, an intensity change is learned per event. A burst of three breadth-5 events in two sessions carries information that a two-session return z-score averages away **[H]**.

#### 7. Connection to the four goals
- **Floor (GM):** stake 2 is not added inside active sector clusters, so a slide month that begins with a cluster becomes a one-stake month (about −10%) or is exited at c2/c3.
- **GM count:** delayed stake 2 still makes +5% months possible, because the stake is postponed rather than cancelled. The delayed entry price can be better (after a dip) or worse.
- **G and WR:** small gains from avoiding second stakes in clusters.
- **S:** follows.

#### 8. Expected advantages
It uses the one information channel that plausibly accrues fast (sector event clustering); it is a factor-level model consistent with Bormetti's evidence; the exogenous baseline separates oil-driven from self-excited activity; the delay rule postpones rather than cancels, so it costs fewer +5% months than a veto; and the parameters are interpretable.

#### 9. Limitations and risks
Few slide clusters in 2020–2023 (weak identification). Event definitions (k, q) are arbitrary, and near-duplicate names inflate breadth. A Covid-era structural break needs the time-varying baseline. Slides that start after both stakes are open are untouched. Oil cross-excitation may add little ([Wang, Yao & Wang](https://www.zgglkx.com/EN/10.16381/j.cnki.issn1003-207x.2019.1889)).

#### 10. Applications
Sector-stress monitoring; aftershock-style hazard for any clustered adverse events (crime hot spots, CDS shocks, operational incidents); delaying commitments until a hazard decays.

#### 11. Evaluation plan
1. Step 0: the share of pooled double stops preceded by an active cluster at c1.
2. Goodness-of-fit (time-rescaling) per refit.
3. Walk-forward with the gates; strict July 2021.
4. A delay ledger (every delayed or withheld stake 2 with its counterfactual).
5. Comparison with the static baselines CNQ-MES and CoVaR given an XLE slide ([Acharya et al.](https://econpapers.repec.org/RePEc:oup:rfinst:v:30:y:2017:i:1:p:2-47.); [Adrian & Brunnermeier](https://econpapers.repec.org/RePEc:aea:aecrev:v:106:y:2016:i:7:p:1705-41)).
6. Kill rule: Step-0 share below 25%, or a time-rescaling KS test rejecting at 1% in every refit.

#### 12. Novelty assessment
Queries N3, N4, N6 and N8 (2026-12-03) found energy-ETF jump contagion (Yang et al. 2022), factor Hawkes cojumps (Bormetti), POT-Hawkes (Grothe; Tomlinson, which has no exogenous drivers), daily index ETAS warnings (Gresnigt) and hobby code using Hawkes as a filter. No intraday co-exceedance ETAS with an oil baseline used to gate a stake was found. One possibly close paper, *Applied Economics* (2025), "Extreme jump risk contagion across oil and stock markets: evidence from a Hawkes process", could not be fetched and must be checked. **Assessment: modest but genuine combinational novelty.**

#### 13. Implementation and results
Implemented in Stage 78 as design DF (class `HawkesGate`; Bernoulli-slot likelihood, L-BFGS in float64). Eight settings: q {1.5, 2.0} × k {3, 5} × rule {veto + exit, hazard-decay delay}. **Branching ratio of sector co-exceedances 0.39–0.57** (CNQ's own jumps: none). **Best: q 1.5, k 3, delay — P4 0.630, 94.3% wins, July 2021 −20%** (hazard ratio 1.6 vs threshold 3.1). Gates B and E passed; A, C, D, F not.

### Model 7: ROBUST-SATISFICING STAKE ALLOCATOR

#### 1. Proposed name
**ROBUST-SATISFICING STAKE ALLOCATOR (RS-ALLOC)**: per signal, choose the menu action that minimises fragility for a monthly goal score built from residual-based analogue scenarios, fortify it against forecast estimation error, and certify P(month < −10%) per discrete action.

#### 2. Research motivation
The goals are targets, not utilities. The earlier Wasserstein "adversary certificate" (BR) returned "No Solution Found" because, at N = 34, the worst case is "both stakes stopped" **[E]**, consistent with the few-atom structure of Wasserstein worst cases ([Gao & Kleywegt](https://arxiv.org/abs/1604.02199v3)). Robust satisficing inverts the question. It fixes the target and asks how much distributional error the decision can absorb, and it stays feasible whenever the target is attainable under the empirical distribution ([Long, Sim & Zhou](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html)).

#### 3. Related work
- Robust satisficing and its predict-then-satisfice-then-fortify pipeline ([Long, Sim & Zhou](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html); [Sim, Tang, Zhou & Zhu](https://ideas.repec.org/a/inm/oropre/v73y2025i5p2708-2728.html)).
- Satisficing and goal-driven foundations ([Brown & Sim](https://ideas.repec.org/a/inm/ormnsc/v55y2009i1p71-84.html); [Chen & Sim](https://ideas.repec.org/a/inm/oropre/v57y2009i2p342-357.html); [Jaillet, Qi & Sim](https://ideas.repec.org/a/inm/oropre/v64y2016i1p186-200.html)).
- Residual DRO ([Kannan, Bayraksan & Luedtke](https://arxiv.org/abs/2012.01088v2)) and kNN prescriptions ([Bertsimas & Kallus](https://arxiv.org/abs/1402.5481)).
- Integer target-return chance constraints ([Bonami & Lejeune](https://ideas.repec.org/a/inm/oropre/v57y2009i3p650-670.html)).
- Scenario certificates ([Campi & Garatti 2008](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf); [Garatti & Campi 2025, non-convex](https://academicnewsletter.sufe.edu.cn/info/395920); [Calafiore 2013](https://iris.polito.it/handle/11583/2503507)).
- Holm's procedure ([Holm](https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979)).
- The digital-payoff warning ([Browne](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A); [Föllmer & Leukert](https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html)).

#### 4. Core innovation
Robust satisficing applied to a **discrete, fixed-stake monthly menu for one stock**, with a goal score that penalises shortfall size, residual-based analogue scenarios, the fortify step, and a **per-action distribution-free certificate** using exact binomial bounds with Holm correction, or non-convex scenario theory. It is not the convex wait-and-judge theorem.

#### 5. Technical design
*Menu 𝒜 (10 actions).* No trade; A1; A2; A4; A0; A3; A1 + X at c2; A0 + X at c2; A0 + X at c3; A2 + X at c3. Here "X at c_e" means exit all open stakes at c_e if the position is below entry.

*Scenarios.* For signal i with frozen forecast f̂_i (the predicted 20-day return) and state z_i (session-0 sector return, CNQ 20-day volatility rank), take the N = 60 nearest pre-refit pseudo-entries of the six producers in standardised (f̂, z) space, with at most one per calendar week (Bertsimas–Kallus kNN). Each analogue's path is shifted by the forecast difference (f̂_i − f̂_j)/260 per 30-minute bar, a residual-based transfer in the spirit of Kannan et al. Every action is then simulated on every shifted path, giving month P&L g_{a,j} net of costs and the stake count n_a.

*Goal score.* φ(g, n) = 1{g ≥ 5%} + ω·1{g/n > 1%} − κ·(−g)₊/10%, with ω = 0.5. The first term is GM, the second is S, and the third is the Chen–Sim shortfall-size penalty. A two-stake win scores 1.5, a one-stake win 0.5, a one-stake stop −κ and a double stop −2κ.

*Fragility.* k*(a) = min{k ≥ 0 : E_P[φ(g_a)] ≥ τ − k·W₁(P, P̂_a) for all P on the support [L_a, U_a]}, where P̂_a is the scenario distribution of g_a and L_a is the action's worst case (for example −20.1% for A0). The value is computed as a small linear-fractional program over a 0.1%-grid of destination points, made linear by the Charnes–Cooper transformation. If E_P̂[φ] < τ, then k* = ∞.

*Fortify.* Refit the scenario selection on B = 20 bootstrap resamples of the pre-refit pseudo-entries. Among actions whose fragility at τ is within 10% of the minimum, choose the one with the smallest maximum fragility across resamples at the less ambitious target τ − 0.1. This is our operationalisation of the Sim et al. (2025) estimation-fortified step.

*Certificate.* For each action, count months with g < −10% among the pre-refit calendar months of the six producers' real events, then compute the one-sided Clopper–Pearson upper bound at level 0.05 with Holm correction across the 10 actions. An action is admissible only if its bound is ≤ ε_max = 2/12. The CNQ-only bound, the only distribution-free one, is reported alongside, and the pooled bound is labelled model-conditional. The alternative pre-registered certificate is the non-convex scenario bound of Garatti–Campi 2025 based on the observed complexity. At N = 34 the attainable levels are 8.4%, 13.2%, 17.4% and 24.9% for 1, 2, 3 and 5 support scenarios.

*Decision.* a* = the fortified minimiser of k* over certified actions. If no action reaches the target (all k* = ∞), the model does not trade.

*Configurations (8).* τ ∈ {0.6, 0.8} × κ ∈ {0.5, 1} × certificate {pooled Clopper–Pearson with Holm; non-convex scenario complexity}.

#### 6. Theoretical analysis
- **An expectation target of +5% is unattainable for every action** **[D]**. Per signal, A1 earns at most +3%, and A0 at p_pair = 0.9 has mean month P&L 0.9·5.9 − 0.1·20.1 ≈ 3.3%. Robust satisficing with E[g] ≥ 5% would therefore always return "no trade". The goal score φ is necessary, not cosmetic.
- **Fragility of a linear payoff reduces to a ratio** **[D]**. For f(g) = g, W₁ on g and support bounded below by L_a, the Kantorovich–Rubinstein bound gives the worst case E_P[g] = m_a − D at transport cost D ≤ m_a − L_a. Hence k*(a) = (τ − L_a)/(m_a − L_a) when m_a ≥ τ. Linear targets thus rank actions only by mean and worst case, and the step terms of φ are what make the model sensitive to the shape of the distribution.
- **Feasibility.** Robust satisficing is feasible whenever some action attains τ empirically ([Long, Sim & Zhou](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html)), so infeasibility is a meaningful "do not trade" signal rather than a solver failure.
- **Certificate.** Under independence of calendar months, P(true breach rate of action a > U_a) ≤ 0.05/Holm-adjusted level. Pooled producer months are not independent (sector slides are common shocks), so the pooled certificate holds for the pooled-scenario model, not for CNQ's true law. The distribution-free CNQ-only bound cannot go below 8.4% at N = 34.
- **Digital payoffs.** Probability-of-goal objectives push towards digital payoffs ([Browne](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A)), which is why the shortfall-size term (Chen–Sim) is included.

#### 7. Connection to the four goals
φ encodes GM (+5%) and S (average above 1%) directly, and penalises the size of a loss. The certificate handles the −10% floor per action. G and WR follow from choosing one-stake or protected actions in fragile states. The expected behaviour is two-stake actions in states whose analogues rarely double-stop, protected or one-stake actions elsewhere, and no trade when nothing reaches τ.

#### 8. Expected advantages
The decision is aligned with the goals as stated; it never fails with "no solution" when the target is attainable; it is honest about what 34 months can certify; it uses the dense panel through analogues; the computation is cheap (10 actions × 60 scenarios × 20 resamples); and the fortify step targets the optimiser's curse.

#### 9. Limitations and risks
Analogue scenarios inherit the information wall: if slide entries look like winners in (f̂, z), the scenarios contain few double stops and RS-ALLOC picks A0 in July 2021. Pooled certificates are model-conditional. The CNQ-only certificate is too weak to bind early (at the 2021-07 refit only about 12 CNQ months exist, so even zero breaches give an upper bound near 22%). The goal-score weights (ω, κ, τ) are value judgements and are pre-registered.

#### 10. Applications
Target-based allocation for any discrete menu of risky actions: project or tranche selection, staffing levels against service targets, and inventory with stockout limits.

#### 11. Evaluation plan
1. Coefficient of prescriptiveness against the unconditional Z decision ([Bertsimas & Kallus](https://arxiv.org/abs/1402.5481)).
2. Walk-forward with the gates; strict July 2021.
3. The share of months choosing each action.
4. Certificate calibration: the realised breach frequency per action against its bound.
5. Kill rule: if RS-ALLOC chooses A0 in every training month, it equals Z10 and is stopped.

#### 12. Novelty assessment
The M7 log (queries 1–11, 2026-12-03) found robust satisficing in portfolios (Long–Sim–Zhou; Ramachandra et al.; Xue et al.), the residual-based satisficing pipeline (Sim et al. 2025), scenario shortfall guarantees for portfolios (Calafiore 2013/2017) and non-convex scenario theory (Garatti–Campi 2025). No trading application of wait-and-judge or of a scenario certificate on a strategy's monthly loss was found. **Assessment: integration and application novelty; not a new optimisation method.**

#### 13. Implementation and results
Implemented in Stage 78 as design DG (class `RobustSatisficing`). Eight settings: τ {0.4, 0.6} × η {1, 3} × fallback {skip, one stake}; the smoke run's utility min(y,5)/5 − … was replaced (a −20% month counted −4, making every action infeasible). **The least fragile certified action is one stake (18) or the 2.6% target (9), never Z10**; floor held, GM 0/4/5 at best, P4 ≈ 0. **Gates not passed.**

## The Mac's GPU takes the path simulations; float64 work stays on the CPU

The owner's Mac was measured on 2026-12-03: Apple M3 Pro (Mac15,6), 11 CPU cores (5 performance and 6 efficiency), 18 GB unified memory (19,327,352,832 bytes), a 14-core GPU with Metal 3, macOS 15.7.9, Python 3.14.7, PyTorch 2.15.0 with MPS, NumPy 2.5.5 (Accelerate BLAS), pandas 3.1.2 and scikit-learn 1.9.1 **[E]**. scikit-learn depends on SciPy, so SciPy's HiGHS linear-programming solver is also available. On MPS, float16, bfloat16 and float32 work but **float64 does not**. Cholesky, solve, sort, quantile, searchsorted, FFT, cdist and matrix_exp work. eigh and SVD run but warn at 512×512. Measured speed-ups were 3.2× for a 4096² matrix multiply (0.105 s on CPU against 0.033 s on MPS) and **18× for Monte Carlo** (200k paths × 390 steps with cumsum and cummin: 0.376 s against 0.021 s). The float32-on-MPS against float64-on-CPU relative error was 1.7 × 10⁻⁷ **[E]**. The project's worker rules apply: seed every random number generator including torch.mps, include no prices in job outputs, log every configuration in the trial ledger, and run the frozen and blind versions of a model on the same device **[E]**.

| Model | On the MPS GPU (float32) | On the CPU (float64) | Size of the main job | Accuracy checks |
|---|---|---|---|---|
| M1 KELLY-LEDGER | — | Dirichlet-shrunk outcome tables, ledger tests | Thousands of small table look-ups; seconds | Exact rational check of λ and the p* formula |
| M2 B2ES | Path simulation (2^18 paths × 780 bars, chunked in 65,536-path blocks of about 0.2 GB per channel), the filter run along paths, batched least-squares regressions (Cholesky solve) | Baum–Welch / jump-mixture EM calibration; final policy tables | About 10–30 s of GPU time per refit; under 10 minutes for all configurations | DP ≥ Z on independent paths; a 2^16-path float64 CPU replication within 3 standard errors |
| M3 SIG-TYPE | Batched truncated signatures (Chen's identity as tensor products, level 3, d = 8); Goursat-PDE signature kernel Gram matrices; cdist for k-NN | Variance-norm pseudo-inverse (eigendecomposition of a matrix of at most 204 × 204); conformal ranks | Gram matrices of at most 300 × 300 paths × 39 × 39 PDE cells; seconds | Kernel values against a float64 CPU solve on 50 pairs (relative error < 10⁻⁴); paths rescaled so kernel values stay O(1) |
| M4 EBG | (Optional) block-bootstrap surrogates | RMT cleaning (26 × 26 eigh), Forman curvature, Gaussian-copula transform, log-determinants | About 1,000 windows × trivial algebra; seconds | Trace preservation after cleaning; O-information against the n = 3 closed form |
| M5 FWC | First-passage Monte Carlo for every signal in a refit window (2^18 paths, 5-minute sub-steps in sessions 1–2) | Venn–Abers / isotonic calibration; Belkaid–Utzet Fourier inversion of the Kou–Wang transform | About 200 signals × 1–2 s; minutes per refit | (a) closed-form Brownian limit; (b) Kou–Wang single-regime match; (c) float64 CPU replication |
| M6 SCX-HAWKES | Profile log-likelihood grid over (β, α), 50 × 50, to choose EM starts | EM (E-step responsibilities, IRLS for the baseline), time-rescaling KS test, extremal-index estimators | About 3,250 bars a year × hundreds of events; seconds per fit | Grid optimum against CPU EM optimum; log-likelihood differences recomputed in float64 |
| M7 RS-ALLOC | Scenario evaluation (10 actions × 60 analogues × 20 bootstrap resamples, simulated on 5-minute paths) | kNN selection; Charnes–Cooper LP via SciPy HiGHS; Clopper–Pearson with Holm; scenario-complexity count | About 12,000 path simulations per signal; LPs of a few thousand variables; seconds | LP fragility against the closed form for the linear-payoff special case |

Two rules keep the GPU honest. First, any quantity that enters a gate decision (log-likelihoods, regression coefficients, p-values) is recomputed in float64 on the CPU from the GPU's float32 inputs whenever a difference of 10⁻⁶ could change a ranking. Second, random seeds and device are part of each configuration's ledger entry. The project already learned that an unseeded GPU mask changed a model's July 2021 outcome from −2.1% to −20% (Stage 76, CB) **[E]**.

## Evaluation protocol: gates A–F, a 624-trial ledger and paired comparisons against Z10

**Order of work.** Step 0 comes first. It consists of non-gating diagnostics that add no trials:
- (a) count the dense slide episodes in 2020–2023 and the share of pooled double stops that began inside an active co-exceedance cluster (for M6);
- (b) run cross-fitted separability probes of the M3, M4 and M6 statistics on the dense episodes against good dips at a 4% budget;
- (c) validate the M5 simulator.

The models then run in order of cost and independence: M1 and M7 (cheap, floor-oriented), M2, then M3, M4, M6 and M5. Detection-heavy models stop at their kill rules.

**Gates (unchanged from the bench).**
- **A:** the target level in every training year, with a margin.
- **B:** beats "any day, same exit" in each year.
- **C:** works on peers.
- **D:** robust to shifts of the entry time.
- **E:** beats the reference Z10, whose training P(a year passes all four goals) is 0.645.
- **F:** P(year passes) beats the best previous model, PBO ≤ 0.05 and DSR ≥ 0.95.

A model must pass all six on 2020–2023 with chronological refits before the 2024–2026 hold-out is touched. The hold-out then gets one logged run.

**Multiple testing.** The trial ledger stands at 568 and rises to 624 with the 56 pre-registered configurations here. The deflated Sharpe ratio uses this count, or the effective count after clustering correlated configurations ([Bailey & López de Prado](https://papers.ssrn.com/abstract=2460551)). PBO comes from CSCV on 8 blocks of the development months ([Bailey et al.](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting)). Against Z10, Hansen's SPA test ([Hansen 2005](https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc)) asks whether the best configuration beats the benchmark, and the Romano–Wolf stepdown ([Romano & Wolf](https://www.econometricsociety.org/publications/econometrica/browse/2005/07/01/stepwise-multiple-testing-formalized-data-snooping)) asks which ones do. Both use stationary-bootstrap resamples of monthly P&L with a mean block length of 3 months ([Politis & Romano](https://gnosis.library.ucy.ac.cy/handle/7/57533)). Holm's procedure corrects across the four goal metrics within each model ([Holm](https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979)). The t > 3 hurdle on mean per-trade return applies as a sanity check ([HLZ](https://nber.org/papers/w20592)), and the configuration population is summarised with a false-discovery view ([Barras et al.](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html)).

**Decision-relevant scoring.** Every detector-driven lever (M3, M4, M6, and M5's exits) is reported with decision curves: net benefit at the trader's threshold, where a skipped +5% month is weighed against a −20% double stop ([Vickers & Elkin](https://pmc.ncbi.nlm.nih.gov/articles/PMC2577036)). Each also gets a false-alarm ledger listing every fired month with its counterfactual. The early-warning literature's warning about testing only systems that tipped ([Du Plessis et al.](https://arxiv.org/pdf/2610.01677)) is met by scoring every good dip as well as every slide. Conditional-decision models (M1, M2, M7) report the coefficient of prescriptiveness against the unconditional Z decision ([Bertsimas & Kallus](https://arxiv.org/abs/1402.5481)).

**Robustness.**
- Block-bootstrap intervals for P(year passes).
- Period sensitivity: each statistic reported separately for 2021, 2022 and 2023, plus leave-one-year-out refits.
- Costs at 1 cent per share on every fill, with the scorer's convention on exact −10% stops applied.
- Loss controls: the floor-gap check where a model uses it, and logged gap events through stops (for example 2021-07-19).
- The strict July 2021 month.
- Paired month categories (+5%, flat, losing, breach) against both BM and Z10, requiring no worsened +5% months on a non-adverse sign test.

**Power, stated in advance.** Development data contain about 34 signal months and essentially one CNQ slide. A perfect 30-month hold-out bounds the monthly breach rate only below 9.5%. None of the tests above can confirm a small improvement; they can only reject large failures and keep the search honest.

## Novelty searches on 2026-12-03 found the components, never the combinations

**Search set-up.** All searches ran on 2026-12-03 (UTC) in four ledger sessions plus four round-1 review sessions. The main engine was the WebSearch tool, a general web search engine that indexes arXiv, RePEc/IDEAS, publishers, PubMed Central and conference sites, used in standard and "extended" modes. Records were then opened with WebFetch on arXiv /abs/ and /html/ pages, RePEc/IDEAS/EconPapers, publisher pages, PMC, MDPI, institutional repositories, NSF-PAR, eCommons, iaorifors, SciSpace, BibBase/Scilit and Crossref record pages.

**Access limits reported by the researchers.** The arXiv API and arXiv search pages were blocked by robots.txt. Direct curl calls to export.arxiv.org, arxiv.org, api.semanticscholar.org and api.crossref.org returned proxy 403, as did OpenAlex. Google Scholar and Semantic Scholar could not be queried. The SSRN page for Xue et al. did not load (its talk abstract was used instead). PubMed blocked automated access to Simon (1989), so a course-hosted PDF was used. No forward-citation traversal was possible. **Every novelty statement below therefore means "not found with the tools available on 2026-12-03".** The most valuable follow-up is a manual Scholar or Semantic Scholar forward-citation check of BRB (arXiv:1603.06183), Q. Zhang (2001), Issa–Horvath (2306.15835), Sim et al. (2025) and Garatti–Campi (2025).

| ID | Query (2026-12-03) | Engine / mode | Closest hits | Verdict |
|---|---|---|---|---|
| K1 | risk-constrained Kelly drawdown constraint arXiv | WebSearch | BRB; Long 2026; Nielsen 2013; Hsieh–Barmish; Kardaras–Obłój–Platen (all opened) | Fractional sizing only; no admission rule (M1 not found) |
| K2 | risk-constrained Kelly monthly drawdown reset | extended | BRB; Nielsen (reset stop-loss); practitioner blogs | Nielsen closest, continuous sizing (M1 not found) |
| K3 | Kelly admission rule discrete bets fixed stake | WebSearch | "The action gambler and equal-sized wagering" (seen, not opened) | M1 not found |
| K4 | e-process trading loss budget test supermartingale position sizing | extended | Waudby-Smith–Sandoval–Jordan (opened); e-backtesting variants (seen) | E-processes used for monitoring, not gating (M1 not found) |
| K5 | optimal second entry pyramiding stopping problem scaling in position | WebSearch | Leung–Li–Wang; Lempa (opened) | Sequential round trips, not concurrent scale-in (M2 not found) |
| K6 | averaging down optimal stopping budget constraint stock | WebSearch | Glover–Hulley; Polson–Witte (opened) | M2 not found |
| K7 | two-stage entry optimal stopping regime switching buy sell hidden Markov | WebSearch | Zhao–Tse–Zheng; Lv et al.; Zhang 2013 (opened) | No budget state, no concurrent stake (M2 not found) |
| K8 | drawdown constrained Kelly criterion arXiv 2023 2024 2025 growth optimal | extended | Ryan 2026; Hakobyan–Lototsky; Lillo et al. (opened) | M1 not found |
| K9 | anytime-valid risk control e-values sequential risk monitoring | WebSearch | Hultberg et al.; Xu 2026 (opened) | Monitoring only; monthly restarts in Xu (M1 not found) |
| K10 | daily loss limit trader optimal stopping dynamic programming drawdown constraint intraday | extended | Only practitioner and prop-firm pages | No academic hit; industry practice likely (M2 weakly supported) |
| K11 | Ville inequality bet sizing fixed stakes nonnegative supermartingale ruin probability gambling | WebSearch | Wang–Pérez-Ortiz–Koolen–Ramdas; Ruf et al. (opened) | Nearest theory for stakes exceeding wealth (M1 not found) |
| K12 | extension of risk-constrained Kelly gambling Busseti Ryu Boyd … E[r^-λ] | extended | Copies of BRB; an AMPL notebook | No follow-up applying BRB to discrete or conditional stakes |
| K13 | newsvendor inventory budget constraint dynamic programming multiperiod | WebSearch | Budget-constrained newsvendor papers (seen, not opened) | Analogue unverified |
| K14 | Wonham filter regime switching with jumps / Markov-modulated jump diffusion | WebSearch | Confortola–Fuhrman; Ludkovski; Guan–Peng–Xu (opened) | Components only |
| K15 | Targeted look-ups of named M1/M2 papers | WebSearch + WebFetch | All opened except Guo–Zhang (record only) | — |
| G1 | signature kernel trading entry typicality | WebSearch | Futter–Muça Cirone–Horvath; Issa–Horvath; Springer chapters | No entry-typicality work (M3 not found) |
| G2 | path signature conformal anomaly detection finance | WebSearch | Gasteratos et al.; Shao et al.; Signature Isolation Forest; Akyildirim et al. | No conformal + trading combination (M3 not found) |
| G3 | signature MMD regime detection trading decision | WebSearch | Issa–Horvath; McIndoe thesis (not opened) | Regime detection, no decision rule |
| G4 | Ricci curvature sector decoupling intraday | WebSearch | Akgüller et al.; Sánchez García–Gherghe; Srinivasan; Samal et al. | No intraday sector curvature (M4 not found) |
| G5 | O-information stock market / O-information financial markets redundancy synergy stocks crisis | WebSearch, extended | First: irrelevant pages; second: Scagliarini 2020; Rocchi et al. | No equity-sector O-information (M4 not found) |
| G6 | higher-order interactions financial crash early warning | WebSearch | Computational Economics article, TDA papers (not opened) | No curvature + O-information pairing |
| G7 | Ollivier-Ricci curvature high-frequency intraday correlation network stocks | WebSearch | Daily-data curvature papers only | No intraday curvature paper |
| G8 | signature kernel conformal prediction time series anomaly | WebSearch | Signature Isolation Forest; Rahimzadeh Arashloo; Zozoulenko et al.; Gasteratos; Shao | No conformal signature scorer |
| G9 | path signature trade exit stop-loss decision intraday | WebSearch | Ning et al.; Futter et al.; Guo et al. | Reward-optimal stopping and fixed filters, not typicality vetoes |
| G10 | energy sector network curvature oil stocks correlation crash | WebSearch | Energy Journal spillover papers (not opened); Sánchez García–Gherghe | No energy-sector curvature paper |
| H1 | fair win probability barrier jump diffusion machine learning edge | extended | Huang–Kudryavtsev 2026; arXiv 1302.6964; 2510.15205 | ML approximates barrier probabilities; it does not compete with them (M5 not found) |
| H2 | first passage probability versus classifier probability trading filter | extended | Redner textbook chapter; MQL5 / TradingView pages | Practitioner material only (M5 not found) |
| H3 | co-exceedance Hawkes oil exogenous | extended | Tomlinson 2T-POT; Wang–Yao–Wang; Gonzato–Sgarra | Components only (M6 not found) |
| H4 | Hawkes sector contagion energy stocks | extended | Yang et al. 2022; Applied Economics 2025 (fetch failed); arXiv 2512.08000 | Closest to M6: per-asset jumps, no gating |
| H5 | extremal index position spacing trading cluster length independent bets | extended | arXiv 2108.00754; θ-estimator papers | Spacing idea not found (and shown flawed) |
| H6 | ETAS financial contagion intraday | extended | Gresnigt et al.; Adelfio et al.; J. Financial Markets 2015 (not opened) | No intraday co-exceedance ETAS veto |
| H7 | meta-labeling secondary model compared with structural model-implied probability of hitting take-profit barrier | extended | Blogs; Wikipedia: Meta-Labeling | No structural benchmark in meta-labelling (M5 not found) |
| H8 | Hawkes intensity as trading filter avoid entries during extreme event clustering stop-loss | extended | arXiv 2503.14814; GitHub repository; tutorials | No peer-reviewed Hawkes veto |
| R1 | robust satisficing trading strategy | extended | Long–Sim–Zhou; Ma–Lu–Long; Schwartz et al. 2010 (a different concept) | No trading application (M7 not found) |
| R2 | robust satisficing portfolio target return | extended | Long–Sim–Zhou; Sim et al.; Ramachandra et al.; Ruan et al.; Swain–Ojha | Portfolio applications exist; no discrete stake menu |
| R3 | "robust satisficing" portfolio Xue 2025 | extended | Xue–Rujeerapaiboon–Sim (talk abstract) | Benchmark satisficing for portfolios |
| R4 | robust satisficing portfolio optimization 2025 Wang | extended | Ma–Lu–Long; Nguyen et al. | "Wang et al. 2025" not located |
| R5 | scenario approach certificate trading strategy loss probability | extended | Practitioner pages; Wikipedia | No academic hit |
| R6 | wait-and-judge scenario approach portfolio finance | extended | Campi–Garatti PDFs; Carè et al.; Scen-Opt toolbox (not opened) | No finance use of wait-and-judge |
| R7 | scenario optimization portfolio selection probabilistic guarantee Campi Garatti finance application | extended | Calafiore 2017; case study (fetch failed); arXiv 2604.00553 (not opened) | Portfolio shortfall guarantees exist (a priori, convex) |
| R8 | Calafiore direct data-driven portfolio optimization with guaranteed shortfall probability Automatica 2013 | WebSearch | Calafiore 2013 | Closest certificate precedent |
| R9 | mixed integer stake allocation monthly target loss constraint trading | extended | Bonami–Lejeune; arXiv 2107.07339 (not opened) | No monthly stake-ladder MIP with certificate |
| R10 | residual-based distributionally robust optimization trading portfolio covariate | extended | Kannan et al.; Nguyen et al.; AAAI 2021 (a different concept) | No residual-DRO trading-rule paper |
| R11 | scenario approach intraday trading strategy violation probability guarantee support scenarios | extended | Electricity scenario generation (not opened); constraint sieving (not opened) | No equity application |

The four round-1 reviews (stochastic control, dynamics and extremes, geometry and information, optimisation and finance) ran about 20 searches each on the same date with the same tools. They were not logged query by query, and they produced the round-1 [V] items included in Appendix A. They also recommended two targeted checks: "dynamical network biomarker finance" (not run; DNB is not used in any final model) and "sector Hawkes oil exogenous" (covered by H3 and H4).

## Seven models side by side (measured on 2020–2023 in Stage 78; best setting of each, CNQ)

| Model | Perspective | Core innovation | Closest prior work | Theoretical support | CPU / GPU use | Compute requirement | Measured performance per goal (G / WR / S / GM) | Main limitations | Novelty assessment |
|---|---|---|---|---|---|---|---|---|---|
| M1 KELLY-LEDGER | 1: budgeted sequential decision | Conditional, monthly-reset BRB/Ville admission test for fixed stakes, plus a floor-gap check | BRB 2016; Nielsen 2013; Wang et al. 2026; Xu 2026; Lan–DeMets | Ville bound under the estimated law (Prop. 1); pathwise floor up to gaps (Prop. 2); closed-form p* (Prop. 3) | CPU only | Seconds | 2 trades; S 0/1/1, GM 0; P4 0; floor held (no trading) | Model-conditional guarantee; likely GM loss (protected pyramid); gaps through stops | Combinational (formulation and application) |
| M2 B2ES | 1 | Joint DP over price, filtered slide probability, budget, stakes and session, with a second-entry decision under a hard or Lagrangian floor | Zhang 2001; Dai–Zhang–Zhu; Bayraktar–Yao; Carmona–Touzi; Chow et al.; Ludkovski | Z feasible ⇒ V* ≥ V_Z under the model; low-biased out-of-sample policy value; Lagrangian duality [K] | GPU paths and regressions; CPU EM | Minutes per refit | G 2.04, WR 88.9, S 7/9/8, GM 7/9/7; P4 0.597; July 2021 −20 | Calibration on few slides; optimiser exploits simulator errors; slow drift channel | Combinational |
| M3 SIG-TYPE | 2: path geometry | Strategy-own winners library + signature typicality + split-conformal veto or exit | Issa–Horvath; Shao et al.; Gasteratos et al.; Ning et al.; Guo et al. | Conformal false-veto ≤ b under exchangeability; characteristic signature kernels | GPU signatures and kernels; CPU conformal | Seconds | **G 2.58 (L2), WR 90.7 (L3), S 8/8/9 (L1), GM 7/6/9 (fails 2022); P4 0.680 > Z10 0.645; floor held; DSR 0.96** | Min p = 1/(n+1); heterogeneous winners; no power guarantee | Moderate, combinational |
| M4 EBG | 2 | Intraday RMT-cleaned Forman curvature contrast (block against macro) + block O-information, sign-preregistered | Sandhu et al.; Samal et al.; Sánchez García–Gherghe; Scagliarini et al. | Closed-form curvature signs; O-information monotone in a one-factor block; MP edge | CPU (GPU optional) | Seconds | G 2.21, WR 90.7, S 7/8/9, GM 7/8/9; P4 0.625; July 2021 −20 | Parameter sensitivity; window overlap; duplicate ETFs | Combinational |
| M5 FWC | Hybrid: first passage + calibrated ML | Edge certificate: p_low − max(P_fair, p_BE) ≥ m | Kou–Wang; Jiang–Pistorius; Lipton–LdP; Vovk–Petej; meta-labelling (unverified) | Optional-stopping fair rate; expected profit ≥ 13m; Venn–Abers validity | GPU first-passage MC; CPU calibration and Laplace inversion | Minutes per refit | G 2.77, WR 97.4, S 8/9/9, GM 0/9/2; P4 0.067; floor held | Model risk; low ML resolution; meta-labelling objection | Combinational |
| M6 SCX-HAWKES | Hybrid: point process + trading rule | Co-exceedance ETAS with oil/SPY baseline; hazard-decay delay of stake 2 | Yang et al. 2022; Bormetti et al.; Grothe et al.; Gresnigt et al.; BKS | Stationarity n < 1; decay-time formula; time-rescaling GOF; spacing flaw shown | CPU EM; GPU likelihood grid | Seconds per fit | G 2.37, WR 94.3, S 7/9/9, GM 7/8/9; P4 0.630; July 2021 −20 | Few clusters; event-definition arbitrariness; late slides untouched | Modest, genuine combinational |
| M7 RS-ALLOC | Hybrid: satisficing + certificate | Fragility-minimising discrete action for a goal score, fortified, with per-action Clopper–Pearson/Holm or non-convex scenario certificate | Long–Sim–Zhou; Sim et al. 2025; Kannan et al.; Calafiore 2013; Garatti–Campi 2025 | Feasible whenever the target is attainable; closed-form fragility for linear payoffs; exact binomial bounds | GPU scenario simulation; CPU LP and certificates | Seconds per signal | G 2.53, WR 97.2, S 8/9/9, GM 0/4/5; P4 0.001; floor held | Analogues inherit the information wall; pooled certificate model-conditional; CNQ-only certificate ≥ 8.4% | Integration and application |

## Conclusion

The search for a slide detector has, in effect, been the search for information that the Lorden bound says the drift channel cannot provide by the session-2 close. Mathematics changes the question rather than the answer. For Perspective 1 the binding object is the shared loss budget: once the month is written as a supermartingale ledger, the Busseti–Ryu–Boyd condition shows that Z's unprotected pair is inadmissible at every tolerance, and that the only floor-safe second stake is a protected or post-win one. The cost of the floor in +5% months is then a measurable, mathematically forced quantity, not a tuning failure. For Perspective 2 the open question has narrowed to whether sector slides differ from good dips in **co-movement structure or event clustering**. These are the two channels whose information grows with every bar, and none of the project's closing-level audits examined them.

Two implications follow for what Stage 78 should be expected to deliver. If M3, M4 and M6 all fail their Step-0 probes on the dense 2020–2023 episodes, the slide wall is not a defect of the project's features. It is a property of this sector at this horizon, established across four independent mathematical lenses. The rational responses would then be structural: change the goal's floor or tier definitions, add independent signals, or accept M1/M7-type protected campaigns and their lower +5% month counts. If one of them passes, it will be the first evidence that the energy block's geometry or clustering carries decision-grade information inside two sessions, and the M1 ledger and M7 certificate supply the safe way to use it.

**After the runs (Stage 78, 2026-12-03).** The prior held for M1, M5 and M7: they kept the floor and lost the +5% months. Of
the information designs, M4 (co-movement geometry) and M6 (sector event clustering) did not flag July 2021. M3
(signature typicality of the joint path) did: it is the first learned design that held the −10% floor in every
training year with a chance of a passing year above Z10 (0.680 against 0.645). It failed gate A in 2022 and gates C, D
and F, so it is a lead, not a rule (docs/74).

## Appendix A: verified paper ledger (216 distinct papers)

This appendix merges, deduplicated, every paper marked [V] or [V-record]/[V-rec] in the four ledger files (ledger_M1_M2.md: 51; ledger_M3_M4.md: 41; ledger_M5_M6.md: 40; ledger_M7_evaluation.md: 46). It adds every item marked [V] or "[V, listing]" in the four round-1 notes that does not already appear in a ledger (38). Duplicates were removed by arXiv identifier and URL. No paper appears in more than one ledger, and round-1 items already in a ledger (for example Q. Zhang 2001, Busseti–Ryu–Boyd, Rodosthenous–Zhang, Samal et al., Issa–Horvath) are listed once, under their ledger entry. **Total: 216 papers: 205 [V] (abstract or record opened and read), 3 [V-rec] (bibliographic record only, no abstract) and 8 [V-listing] (round-1 items verified from a listing or search record).** Verification for all entries took place on 2026-12-03. Venues the visiting researcher could not confirm on the fetched page are marked as unverified. Titles not recorded in the notes are given as descriptions in plain text, without quotation marks. Model codes: M1–M7, "facts" (problem facts section), "eval" (evaluation protocol) and "background" (literature review only).

**Ledger M1/M2 (51 entries)**

| # | Citation | Year | Venue | URL | Model(s) | One-line relevance | Tag |
|---|---|---|---|---|---|---|---|
| 1 | Busseti, Ryu & Boyd, "Risk-Constrained Kelly Gambling" | 2016 | arXiv:1603.06183 (J. Investing DOI seen in search only) | [link](https://arxiv.org/abs/1603.06183) | M1 | Exact drawdown-probability condition E[(r'b)^-λ]≤1; IID, constant fraction, Wald-type proof | V |
| 2 | Long, C. D., "Risk-Constrained Kelly for Mutually Exclusive Outcomes: CRRA Support Invariance and Logarithmic One-Dimensional Calibration" | 2026 | arXiv:2604.11577 | [link](https://arxiv.org/abs/2604.11577) | M1 | Newest BRB descendant; still fractional sizing | V |
| 3 | Nielsen, M., "The Kelly growth optimal strategy with a stop-loss rule" | 2013 | arXiv:1311.2550 | [link](https://arxiv.org/abs/1311.2550) | M1 | Kelly under a periodically reset stop-loss; closest "reset" analogue | V |
| 4 | Hsieh & Barmish, "On Drawdown-Modulated Feedback Control in Stock Trading" | 2017 | IFAC-PapersOnLine; arXiv:1710.01503 | [link](https://arxiv.org/abs/1710.01503) | M1 | Almost-sure drawdown bound; hard-floor contrast | V |
| 5 | Grossman & Zhou, "Optimal Investment Strategies for Controlling Drawdowns" | 1993 | Mathematical Finance 3(3) | [link](https://ideas.repec.org/a/bla/mathfi/v3y1993i3p241-276.html) | M1 | Exposure proportional to cushion over a running-max floor | V |
| 6 | Cvitanić & Karatzas, "On Portfolio Optimization under 'Drawdown' Constraints" | 1994 | IMA/Columbia preprint (venue unverified) | [link](https://scispace.com/pdf/on-portfolio-optimization-under-drawdown-constraints-36ds75vqlb.pdf) | M1 | Multi-asset extension of Grossman–Zhou | V |
| 7 | Cherny & Obłój, "Portfolio optimisation under non-linear drawdown constraints in a semimartingale financial model" | 2011 | arXiv:1110.6289 | [link](https://arxiv.org/abs/1110.6289) | M1 | Drawdown constraint via utility transform (contrast) | V |
| 8 | Kardaras, Obłój & Platen, "The numeraire property and long-term growth optimality for drawdown-constrained investments" | 2012 | arXiv:1206.2305 | [link](https://arxiv.org/abs/1206.2305) | M1 | Growth optimality under drawdown floors | V |
| 9 | MacLean, Thorp & Ziemba, "Good and bad properties of the Kelly criterion" | 2010 | PDF (venue unverified) | [link](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf) | M1 | Fractional Kelly ↔ negative-power utility; baseline M1 avoids | V |
| 10 | Baker & McHale, "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion" | 2013 | Decision Analysis 10(3) | [link](https://ideas.repec.org/a/inm/ordeca/v10y2013i3p189-199.html) | M1 | Shrinkage of estimated bets; used in M1's Dirichlet shrinkage | V |
| 11 | Sun & Boyd, "Distributional Robust Kelly Gambling" | 2018 | arXiv:1812.10371 | [link](https://arxiv.org/abs/1812.10371) | M1 | Robust Kelly over uncertainty sets; robust M1 variant | V |
| 12 | Lillo, Mazzarisi & Tsaknaki, "Tackling estimation risk in Kelly investing using options" | 2025 | arXiv:2508.18868 | [link](https://arxiv.org/html/2508.18868v2) | M1 | Estimation risk in Kelly (background) | V |
| 13 | Hakobyan & Lototsky, "Optimal Betting: Beyond the Long-Term Growth" | 2025 | arXiv:2503.17927 | [link](https://arxiv.org/abs/2503.17927) | M1 | Alternative Kelly risk measures | V |
| 14 | Ryan, R. J., "Conformal Kelly: When Marginal Coverage Transfers and the Economics Do Not" | 2026 | arXiv:2608.01494 | [link](https://arxiv.org/abs/2608.01494) | M1, eval | Valid coverage yet poor economics; regime coverage failure (caution) | V |
| 15 | Shafer, G., "Testing by betting: A strategy for statistical and scientific communication" | 2021 | JRSS A 184(2) | [link](https://econpapers.repec.org/RePEc:bla:jorssa:v:184:y:2021:i:2:p:407-431) | M1 | Wealth-as-evidence foundation | V |
| 16 | Waudby-Smith & Ramdas, "Estimating means of bounded random variables by betting" | 2024 | JRSS B 86(1); arXiv:2010.09686 | [link](https://arxiv.org/abs/2010.09686) | M1 | Betting confidence sequences for ledger inputs | V |
| 17 | Ramdas, Grünwald, Vovk & Shafer, "Game-theoretic statistics and safe anytime-valid inference" | 2023 | arXiv:2210.01948 (Stat. Sci. per brief) | [link](https://arxiv.org/abs/2210.01948) | M1 | Ville's inequality; SAVI framework | V |
| 18 | Grünwald, de Heide & Koolen, "Safe Testing" | 2019 | arXiv:1906.07801 | [link](https://arxiv.org/abs/1906.07801) | M1 | E-values under optional continuation; GRO ≈ Kelly | V |
| 19 | Vovk & Wang, "E-values: Calibration, combination, and applications" | 2021 | Annals of Statistics; arXiv:1912.06116 | [link](https://arxiv.org/abs/1912.06116) | M1 | Averaging e-values | V |
| 20 | Wang, Wang & Ziegel, "E-backtesting" | 2022 | arXiv:2209.00991 | [link](https://arxiv.org/abs/2209.00991) | M1, eval | E-processes for VaR/ES backtests (monitoring, not gating) | V |
| 21 | Shin, Ramdas & Rinaldo, "E-detectors: a nonparametric framework for sequential change detection" | 2022 | arXiv:2203.03532 | [link](https://arxiv.org/abs/2203.03532) | M1, M2, M6 | CUSUM/SR e-detectors with ARL bounds | V |
| 22 | Ruf, Larsson, Koolen & Ramdas, "A composite generalization of Ville's martingale theorem using e-processes" | 2022 | arXiv:2203.04485 | [link](https://arxiv.org/abs/2203.04485) | M1 | Ville for composite families (robust ledger) | V |
| 23 | Wang, Pérez-Ortiz, Koolen & Ramdas, "Testing by betting while borrowing and bargaining" | 2026 | arXiv:2407.11465 (v4) | [link](https://arxiv.org/html/2407.11465v4) | M1 | Threshold correction when bets exceed wealth; motivates floor-gap check | V |
| 24 | Waudby-Smith, Sandoval & Jordan, "Instance-Log-Optimality of Portfolio-Based E-Processes and their Sequential Hypothesis Tests" | 2025 | arXiv:2504.02818 | [link](https://arxiv.org/abs/2504.02818) | M1 | Kelly ↔ log-optimal e-process link | V |
| 25 | Hultberg, Zachariah & Ribeiro, "Anytime-Valid Conformal Risk Control" | 2026 | arXiv:2602.04364 | [link](https://arxiv.org/html/2602.04364) | M1, M3 | Anytime-valid risk control (monitoring) | V |
| 26 | Xu, X., "Which Loans, Not How Many: Exactly Level-Invariant, Anytime-Valid Monitoring of Deployed Risk Models" | 2026 | arXiv:2611.28342 | [link](https://arxiv.org/abs/2611.28342) | M1 | Monthly-restarted e-processes in finance monitoring | V |
| 27 | Lan & DeMets, "Discrete Sequential Boundaries for Clinical Trials" | 1983 | Biometrika | [link](https://academicnewsletter.sufe.edu.cn/info/449838) | M1 | Error-spending functions ↔ monthly loss budget | V |
| 28 | Simon, R., "Optimal Two-Stage Designs for Phase II Clinical Trials" | 1989 | Controlled Clinical Trials 10 | [link](https://eclass-b.uoa.gr/modules/document/file.php/MATH301/PracticalSession1/Simon_PhaseII.pdf) | M2 | Stage 2 only after interim success ↔ conditional stake 2 | V |
| 29 | Zhang, Q., "Stock trading: An optimal selling rule" | 2001 | SIAM J. Control Optim. 40(1) | [link](https://iaorifors.com/paper/38299) | M2, M5 | Regime-switching target/stop rule; model Z's counterpart | V |
| 30 | Guo & Zhang, "Optimal selling rules in a regime switching model" | 2003 | Cornell ORIE Tech. Report 1390 | [link](https://ecommons.cornell.edu/entities/publication/202a16db-eb3c-4edd-ad37-7dbef35c19f8) | M2 | Regime-switching selling (record only) | V-rec |
| 31 | Zhang, Q., "When to sell a Markov chain asset?" | 2013 | arXiv:1309.7507 | [link](https://arxiv.org/abs/1309.7507) | M2 | Discrete-state selling thresholds | V |
| 32 | Dai, Zhang & Zhu, "Trend Following Trading Under a Regime Switching Model" | 2010 | SIAM J. Financial Math. 1(1) | [link](https://scholarworks.wmich.edu/math_pubs/38) | M2 | Threshold rules in filtered bull probability | V |
| 33 | Ekström & Vaicenavicius, "Optimal liquidation of an asset under drift uncertainty" | 2015 | arXiv:1509.00686 | [link](https://arxiv.org/abs/1509.00686) | M2 | Exit boundary in posterior mean drift | V |
| 34 | Vaicenavicius, J., "Asset liquidation under drift uncertainty and regime-switching volatility" | 2017 | arXiv:1701.08579; Springer DOI 10.1007/s00245-018-9518-5 | [link](https://arxiv.org/abs/1701.08579) | M2 | Filtering yields 4-D stopping problem | V |
| 35 | Guan, Peng & Xu, "A free boundary problem arising from a multi-state regime-switching stock trading model" | 2020 | arXiv:2008.07082 | [link](https://arxiv.org/abs/2008.07082) | M2 | Monotone smooth regime boundaries | V |
| 36 | Lv, Wu, Xiong & Zhang, "Robust optimal stopping with regime switching" | 2024 | arXiv:2411.06522 | [link](https://arxiv.org/abs/2411.06522v2) | M2 | Robust regime stopping; viscosity solution | V |
| 37 | Rodosthenous & Zhang, "When to sell an asset amid anxiety about drawdowns" | 2020 | Mathematical Finance 30(4) | [link](https://ideas.repec.org/a/bla/mathfi/v30y2020i4p1422-1460.html) | M2 | Drawdown-penalised stopping with jumps; stops and trailing stops emerge | V |
| 38 | Bayraktar & Yao, "Optimal Stopping with Expectation Constraints" | 2020 | arXiv:2011.04886 | [link](https://arxiv.org/abs/2011.04886v3) | M2, M1 | DPP with constraint level as state | V |
| 39 | Pedersen & Peskir, "Optimal Mean-Variance Selling Strategies" | 2016 | Math. Financial Economics 10(2) | [link](https://personalpages.manchester.ac.uk/staff/goran.peskir/markowitz.pdf) | M2 | Time inconsistency of variance objectives | V |
| 40 | Leung & Zhang, "Optimal trading with a trailing stop" | 2017 | arXiv:1701.03960 | [link](https://ar5iv.arxiv.org/html/1701.03960) | M2 | Double stopping solved exit-first | V |
| 41 | Leung, Li & Wang, "Optimal Multiple Trading Times Under the Exponential OU Model with Transaction Costs" | 2015 | arXiv:1504.04682 | [link](https://arxiv.org/abs/1504.04682) | M2 | Disconnected entry regions | V |
| 42 | Lempa, J., "A class of Solvable Multiple Entry Problems with Forced Exits" | 2016 | arXiv:1610.02877 | [link](https://arxiv.org/abs/1610.02877) | M2 | Multiple entries with catastrophe risk | V |
| 43 | Carmona & Touzi, "Optimal Multiple Stopping and Valuation of Swing Options" | 2008 | Mathematical Finance 18(2) | [link](https://ideas.repec.org/a/bla/mathfi/v18y2008i2p239-268.html) | M2 | Two stakes = two exercise rights | V |
| 44 | Zhao, Tse & Zheng, "Reinforcement Learning for Speculative Trading under Exploratory Framework" | 2026 | arXiv:2604.02035 | [link](https://arxiv.org/abs/2604.02035) | M2 | Entropy-regularised entry/exit stopping; no scale-in | V |
| 45 | Polson & Witte, "A Bellman View of Jesse Livermore" | 2014 | arXiv:1407.2642 | [link](https://arxiv.org/abs/1407.2642) | M2 | Only academic pyramiding + DP hit | V |
| 46 | Glover & Hulley, "Short Selling with Margin Risk and Recall Risk" | 2019 | arXiv:1903.11804 | [link](https://arxiv.org/abs/1903.11804) | M2 | Stopping with forced exits (analogue) | V |
| 47 | Chow, Ghavamzadeh, Janson & Pavone, "Risk-Constrained Reinforcement Learning with Percentile Risk Criteria" | 2015 | arXiv:1512.01629 | [link](https://arxiv.org/abs/1512.01629) | M2 | Chance/CVaR-constrained MDP on stopping | V |
| 48 | Confortola & Fuhrman, "Partially observed controlled Markov chains and optimal control of the Wonham filter" | 2026 | arXiv:2602.16392 | [link](https://arxiv.org/abs/2602.16392) | M2 | Filter-as-state separation | V |
| 49 | Ludkovski, M., "Monte Carlo Methods for Adaptive Disorder Problems" | n.d. | Author PDF (venue not shown) | [link](https://ludkovski.pstat.ucsb.edu/sites/default/files/2023-01/nmfLudkovski.pdf) | M2 | Wiener+Poisson filter with regression MC stopping | V |
| 50 | Longstaff & Schwartz, "Valuing American Options by Simulation: A Simple Least-Squares Approach" | 2001 | Review of Financial Studies 14(1) | [link](https://ideas.repec.org/a/oup/rfinst/v14y2001i1p113-47.html) | M2 | Regression Monte Carlo for continuation values | V |
| 51 | Becker, Cheridito & Jentzen, "Deep optimal stopping" | 2018 | arXiv:1804.05394 | [link](https://arxiv.org/abs/1804.05394) | M2 | Neural stopping on GPU (alternative solver) | V |

**Ledger M3/M4 (41 entries)**

| # | Citation | Year | Venue | URL | Model(s) | One-line relevance | Tag |
|---|---|---|---|---|---|---|---|
| 52 | Lyons, T., "Rough paths, Signatures and the modelling of functions on streams" | 2014 | arXiv:1405.4537 (ICM survey) | [link](https://arxiv.org/abs/1405.4537) | M3 | Signature faithfulness foundation | V |
| 53 | Chevyrev & Kormilitzin, "A Primer on the Signature Method in Machine Learning" | 2016 | arXiv:1603.03788; Springer chapter | [link](https://arxiv.org/abs/1603.03788) | M3 | Embedding choices (time, lead-lag, basepoint) | V |
| 54 | Király & Oberhauser, "Kernels for sequentially ordered data" | 2016 | arXiv:1601.08169 (JMLR venue unverified) | [link](https://arxiv.org/abs/1601.08169) | M3 | Original signature kernel | V |
| 55 | Salvi, Cass, Foster, Lyons & Yang, "The Signature Kernel is the solution of a Goursat PDE" | 2020 | arXiv:2006.14794; DOI 10.1137/20M1366794 | [link](https://arxiv.org/abs/2006.14794) | M3 | Untruncated kernel on GPU | V |
| 56 | Chevyrev & Oberhauser, "Signature moments to characterize laws of stochastic processes" | 2018 | arXiv:1810.10971 (JMLR venue unverified) | [link](https://arxiv.org/abs/1810.10971) | M3 | Characteristic signature MMD | V |
| 57 | Issa & Horvath, "Non-parametric online market regime detection and regime clustering for multidimensional and path-dependent data structures" | 2023 | arXiv:2306.15835 | [link](https://arxiv.org/abs/2306.15835) | M3 | Online sig-MMD regimes; closest finance prior (no decisions) | V |
| 58 | Horvath, Issa & Muguruza, "Clustering Market Regimes using the Wasserstein Distance" | 2021 | arXiv:2110.11848 (J. Comput. Finance) | [link](https://arxiv.org/abs/2110.11848) | M3 | Order-blind predecessor (contrast) | V |
| 59 | Shao, Chan, Cochrane, Foster & Lyons, "Dimensionless Anomaly Detection on Multivariate Streams with Variance Norm and Path Signature" | 2020 | arXiv:2006.03487 | [link](https://arxiv.org/abs/2006.03487) | M3 | Variance-norm signature anomaly score (M3 scorer a) | V |
| 60 | Zozoulenko, Cass & Gonon, "Infinite-dimensional Mahalanobis Distance with Applications to Kernelized Novelty Detection" | 2024 | arXiv:2407.11873 | [link](https://arxiv.org/pdf/2407.11873) | M3 | Kernelised kNN Mahalanobis theory | V |
| 61 | Gasteratos, Jacquier, Lemercier, Lyons & Salvi, "Novelty detection on path space" | 2025 | arXiv:2512.03243 | [link](https://arxiv.org/html/2512.03243v1) | M3 | Path novelty with false-positive bounds | V |
| 62 | Cochrane, Foster, Chhabra, Lemercier, Salvi & Lyons, "SK-Tree: a systematic malware detection algorithm on streaming trees via the signature kernel" | 2021 | arXiv:2102.07904 | [link](https://arxiv.org/abs/2102.07904) | M3 | Signature-kernel detection outside finance | V |
| 63 | Akyildirim, Gambara, Teichmann & Zhou, "Applications of Signature Methods to Market Anomaly Detection" | 2022 | arXiv:2201.02441 | [link](https://arxiv.org/abs/2201.02441) | M3 | Signature anomaly scoring in markets | V |
| 64 | Campi, Staerman, Peters & Matsui, "Signature Isolation Forest" | 2024 | arXiv:2403.04405 | [link](https://arxiv.org/abs/2403.04405) | M3 | Alternative non-kernel scorer | V |
| 65 | Rahimzadeh Arashloo, S., "Signature-Kernel One-Class Learning with Manifold Regularisation for Multivariate Time Series Anomaly Detection" | 2025 | arXiv:2507.23449 | [link](https://arxiv.org/pdf/2507.23449) | M3 | One-class signature-kernel SVDD (no calibration) | V |
| 66 | Morrill & Kormilitzin, "The Signature-based Model for Early Detection of Sepsis from Electronic Health Records" | 2019 | Computing in Cardiology (CinC) | [link](https://www.cinc.org/2019/Program/accepted/14.html) | M3 | Short multichannel path early warning (medical analogue) | V |
| 67 | Bayer, Hager, Riedel & Schoenmakers, "Optimal stopping with signatures" | 2021 | arXiv:2105.00778 (Ann. Appl. Probab. per notes [K]) | [link](https://arxiv.org/abs/2105.00778) | M3, M2 | Signature stopping rules (contrast) | V |
| 68 | Ning, Chakraborty & Lee, "Optimal Entry and Exit with Signature in Statistical Arbitrage" | 2023 | arXiv:2309.16008 | [link](https://arxiv.org/abs/2309.16008) | M3 | Signature entry/exit stopping in trading | V |
| 69 | Futter, Horvath & Wiese, "Signature Trading: A Path-Dependent Extension of the Mean-Variance Framework with Exogenous Signals" | 2023 | arXiv:2308.15135 | [link](https://arxiv.org/abs/2308.15135) | M3 | Signature sizing with drawdown control | V |
| 70 | Futter, Muça Cirone & Horvath, "Kernel Learning for Mean-Variance Trading Strategies" | 2025 | arXiv:2507.10701 | [link](https://arxiv.org/html/2507.10701v1) | M3 | Path kernels on 5-minute equity bars | V |
| 71 | Guo, Jin, Kuang, Qian & Wang, "Signature Decomposition Method Applying to Pair Trading" | 2025 | arXiv:2505.05332 | [link](https://arxiv.org/abs/2505.05332) | M3 | Signature terms as trade filters | V |
| 72 | Ollivier, Y., "Ricci curvature of Markov chains on metric spaces" | 2007 | arXiv:math/0701886 (J. Funct. Anal. 2009 [K]) | [link](https://arxiv.org/abs/math/0701886) | M4 | Ollivier–Ricci curvature definition | V |
| 73 | Sreejith, Mohanraj, Jost, Saucan & Samal, "Forman curvature for complex networks" | 2016 | arXiv:1603.00386; DOI 10.1088/1742-5468/2016/06/063206 | [link](https://arxiv.org/abs/1603.00386) | M4 | Forman curvature on networks; cheap | V |
| 74 | Sandhu, Georgiou & Tannenbaum, "Ricci curvature: An economic indicator for market fragility and systemic risk" | 2016 | Science Advances 2(5): e1501495 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC4928924) | M4 | Curvature as market fragility hallmark | V |
| 75 | Samal, Pharasi, Ramaia, Kannan, Saucan, Jost & Chakraborti, "Network geometry and market instability" | 2021 | Royal Society Open Science 8(2): 201734 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC8074692/) | M4 | Four curvatures on daily networks; Forman most risk-correlated | V |
| 76 | Sánchez García & Gherghe, "On the Ollivier-Ricci curvature as fragility indicator of the stock markets" | 2024 | arXiv:2405.07134 | [link](https://arxiv.org/abs/2405.07134) | M4 | Parameter sensitivity critique; sub-graph idea | V |
| 77 | Akgüller, Balcı, Batrancea & Gaban, "Network Geometry of Borsa Istanbul: Analyzing Sectoral Dynamics with Forman–Ricci Curvature" | 2025 | Entropy 27(3): 271 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC11941537/) | M4 | Sector-level Forman curvature (daily, descriptive) | V |
| 78 | Srinivasan, B., "Intrinsic Geometry of the Stock Market from Graph Ricci Flow" | 2025 | arXiv:2510.15942 | [link](https://arxiv.org/abs/2510.15942v2) | M4 | Ricci-flow clustering of market graph | V |
| 79 | Ni, Lin, Luo & Gao, "Community Detection on Networks with Ricci Flow" | 2019 | Scientific Reports | [link](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6620345/) | M4 | Inter-community edges negatively curved | V |
| 80 | Farooq, Chen, Georgiou, Tannenbaum & Lenglet, "Network curvature as a hallmark of brain structural connectivity" | 2019 | DOI 10.1038/s41467-019-12915-x | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC6821808) | M4 | Curvature robustness maps (brain analogue) | V |
| 81 | Rosas, Mediano, Gastpar & Jensen, "Quantifying High-order Interdependencies via Multivariate Extensions of the Mutual Information" | 2019 | Phys. Rev. E 100, 032305 | [link](https://arxiv.org/abs/1902.11239) | M4 | O-information definition | V |
| 82 | Scagliarini, Nuzzi, Antonacci, Faes, Rosas, Marinazzo & Stramaglia, "Gradients of O-information: low-order descriptors of high-order dependencies" | 2022 | arXiv:2207.03581 | [link](https://arxiv.org/abs/2207.03581) | M4 | Localising redundancy; US macro data | V |
| 83 | Gatica, Cofré, Mediano, Rosas, Orio, Diez, Swinnen & Cortes, "High-Order Interdependencies in the Aging Brain" | 2021 | Brain Connectivity 11(9) | [link](https://scienceportal.tecnalia.com/en/publications/high-order-interdependencies-in-the-aging-brain/) | M4 | Sign convention Ω>0 = redundancy | V |
| 84 | Scagliarini, Pappalardo, Biondo, Pluchino, Rapisarda & Stramaglia, "Pairwise and high-order dependencies in the cryptocurrency trading network" | 2022 | arXiv:2207.04004 (Sci. Rep. per search) | [link](https://ar5iv.arxiv.org/html/2207.04004) | M4 | O-information on 1-minute crypto bars | V |
| 85 | Scagliarini, Faes, Marinazzo, Stramaglia & Mantegna, "Synergistic Information Transfer in the Global System of Financial Markets" | 2020 | Entropy 22(9): 1000 | [link](https://www.mdpi.com/1099-4300/22/9/1000) | M4 | Synergy beyond pairwise Granger | V |
| 86 | Ince, Giordano, Kayser, Rousselet, Gross & Schyns, "A statistical framework for neuroimaging data analysis based on mutual information estimated via a gaussian copula" | 2017 | Human Brain Mapping 38(3) | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC5324576) | M4 | Gaussian-copula estimator used before O-information | V |
| 87 | Rocchi, Tsui & Saad, "Emerging interdependence between stock values during financial crashes" | 2016 | arXiv:1611.02549 | [link](https://arxiv.org/html/1611.02549) | M4 | Information flow strengthens in crises | V |
| 88 | Laloux, Cizeau, Bouchaud & Potters, "Noise Dressing of Financial Correlation Matrices" | 1999 | Phys. Rev. Lett. 83, 1467 | [link](https://arxiv.org/abs/cond-mat/9810255) | M4 | Marchenko–Pastur cleaning | V |
| 89 | Bun, Bouchaud & Potters, "Cleaning large correlation matrices: tools from random matrix theory" | 2017 | Physics Reports | [link](https://arxiv.org/abs/1610.08104) | M4 | Rotationally invariant estimators | V |
| 90 | Bates, Candès, Lei, Romano & Sesia, "Testing for Outliers with Conformal p-values" | 2023 | Annals of Statistics 51(1) | [link](https://arxiv.org/abs/2104.08279) | M3, M4 | Conformal p-value validity; calibration-conditional | V |
| 91 | Laxhammar & Falkman, "Inductive conformal anomaly detection for sequential detection of anomalous sub-trajectories" | 2015 | Annals of Math. and AI 74(1–2) | [link](https://api.crossref.org/works/10.1007%2FS10472-013-9381-7) | M3 | Sequential conformal trajectory anomalies (record only) | V-rec |
| 92 | Adams, Berman, Michalenko & Tucker, "Conformal Anomaly Detection for Functional Data with Elastic Distance Metrics" | 2025 | arXiv:2504.01172 | [link](https://arxiv.org/pdf/2504.01172) | M3 | Conformal + path-shape distance analogue | V |

**Ledger M5/M6 (40 entries)**

| # | Citation | Year | Venue | URL | Model(s) | One-line relevance | Tag |
|---|---|---|---|---|---|---|---|
| 93 | Kou & Wang, "First passage times of a jump diffusion process" | 2003 | Adv. Appl. Probab. 35(2) | [link](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/first-passage-times-of-a-jump-diffusion-process/26C746E1FD196D6B5EC96621EB67D42D) | M5 | Exact first-passage transforms for double-exponential jumps | V |
| 94 | Belkaid & Utzet, "Efficient computation of first passage times in Kou's jump-diffusion model" | 2016 | arXiv:1604.06028 | [link](https://www.arxiv.org/abs/1604.06028) | M5 | Fast Fourier inversion (simulator check) | V |
| 95 | Jiang & Pistorius, "On perpetual American put valuation and first-passage in a regime-switching model with jumps" | 2008 | Finance and Stochastics 12(3) | [link](https://ideas.repec.org/a/spr/finsto/v12y2008i3p331-355.html) | M5, M2 | Regime-switching jump first passage (one-sided) | V |
| 96 | Lipton & López de Prado, "A closed-form solution for optimal mean-reverting trading strategies" | 2020 | arXiv:2003.10502; IJTAF 23(08) | [link](https://arxiv.org/abs/2003.10502v1) | M5 | Optimal profit-take/stop under OU | V |
| 97 | Bertram, W. K., "Analytic solutions for optimal statistical arbitrage trading" | 2010 | Physica A 389(11) | [link](https://econpapers.repec.org/RePEc:eee:phsmap:v:389:y:2010:i:11:p:2234-2243) | M5 | First-passage trade length and return | V |
| 98 | Leung & Li, "Optimal mean reversion trading with transaction costs and stop-loss exit" | 2015 | arXiv:1411.5062 (IJTAF 18(3)) | [link](https://arxiv.org/pdf/1411.5062.pdf) | M5 | Higher stop → lower optimal take-profit | V |
| 99 | Baviera & Santagostino Baldi, "Stop-loss and leverage in optimal statistical arbitrage with an application to energy market" | 2017 | arXiv:1706.07021 | [link](https://arxiv.org/pdf/1706.07021) | M5 | Stop chosen by first-exit analysis in energy spread | V |
| 100 | Huang & Kudryavtsev, "Barrier crossing probability prediction using spiking neural networks under the Kou jump-diffusion model" | 2026 | J. Mathematical Sciences | [link](https://link.springer.com/article/10.1007/s10958-026-08653-3) | M5 | ML as barrier-probability solver (contrast) | V |
| 101 | Niculescu-Mizil & Caruana, "Predicting good probabilities with supervised learning" | 2005 | ICML 2005 | [link](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting) | M5 | Boosted-tree probabilities need calibration | V |
| 102 | Vovk & Petej, "Venn-Abers predictors" | 2014 | UAI 2014; arXiv:1211.0025 | [link](https://ar5iv.arxiv.org/html/1211.0025) | M5 | Calibrated probability interval; lower bound p0 | V |
| 103 | Breeden & Litzenberger, "Prices of state-contingent claims implicit in option prices" | 1978 | Journal of Business 51(4) | [link](https://econpapers.repec.org/RePEc:ucp:jnlbus:v:51:y:1978:i:4:p:621-51) | M5 | Risk-neutral fair-probability alternative (record only) | V |
| 104 | Aït-Sahalia, Cacho-Diaz & Laeven, "Modeling financial contagion using mutually exciting jump processes" | 2015 | J. Financial Economics 117(3) | [link](https://www.nber.org/papers/w15850) | M6 | Mutually exciting jumps across markets | V |
| 105 | Bacry, Mastromatteo & Muzy, "Hawkes processes in finance" | 2015 | Market Microstructure and Liquidity 1(1) | [link](https://arxiv.org/abs/1502.04592) | M6 | Hawkes review; estimation choices | V |
| 106 | Embrechts, Liniger & Lin, "Multivariate Hawkes processes: an application to financial data" | 2011 | J. Applied Probability 48(A) | [link](https://www.cambridge.org/core/journals/journal-of-applied-probability/article/multivariate-hawkes-processes-an-application-to-financial-data/6B92AF7568A19E9DD7528EEF6745BB07) | M6 | Marked multivariate Hawkes likelihood | V |
| 107 | Ogata, Katsura & Tanemura, "Modeling of spatio-temporal seismic activity and its residual analysis" | c. 2001 | ISM manuscript | [link](https://www.ism.ac.jp/~ogata/RM779/as_it_is/main_double.pdf) | M6 | ETAS form with magnitude productivity | V |
| 108 | Veen & Schoenberg, "Estimation of space-time branching process models in seismology using an EM-type algorithm" | 2008 | JASA 103 | [link](https://econpapers.repec.org/RePEc:bes:jnlasa:v:103:y:2008:m:june:p:614-624) | M6 | EM on branching structure; flat likelihoods | V |
| 109 | Mohler, Short, Brantingham, Schoenberg & Tita, "Self-exciting point process modeling of crime" | 2011 | JASA 106(493) | [link](https://mshort9.math.gatech.edu/papers/crime3.pdf) | M6 | Time-varying background ETAS (analogue) | V |
| 110 | Filimonov & Sornette, "Quantifying reflexivity in financial markets: towards a prediction of flash crashes" | 2012 | Phys. Rev. E 85, 056108 | [link](https://arxiv.org/abs/1201.3572) | M6 | Branching ratio as endogeneity | V |
| 111 | Filimonov & Sornette, "Apparent criticality and calibration issues in the Hawkes self-excited point process model" | 2015 | Quantitative Finance 15(8) | [link](https://ideas.repec.org/a/taf/quantf/v15y2015i8p1293-1314.html) | M6 | Upward bias of branching ratio; baseline caution | V |
| 112 | Rambaldi, Pennesi & Lillo, "Modeling FX market activity around macroeconomic news: a Hawkes process approach" | 2015 | Phys. Rev. E 91, 012819 | [link](https://www.arxiv.org/abs/1405.6047) | M6 | Exogenous kernel template | V |
| 113 | Bonnet, Martinez Herrera & Sangnier, "Maximum likelihood estimation for Hawkes processes with self-excitation or inhibition" | 2021 | arXiv:2103.05299 | [link](https://arxiv.org/abs/2103.05299) | M6 | Inhibitory kernels | V |
| 114 | Chavez-Demoulin, Davison & McNeil, "Estimating value-at-risk: a point process approach" | 2005 | Quantitative Finance 5(2) | [link](https://ideas.repec.org/a/taf/quantf/v5y2005i2p227-234.html) | M6 | Self-exciting POT | V |
| 115 | Grothe, Korniichuk & Manner, "Modeling multivariate extreme events using self-exciting point processes" | 2014 | J. Econometrics 182(2) | [link](https://econpapers.repec.org/RePEc:eee:econom:v:182:y:2014:i:2:p:269-289) | M6 | Multivariate POT-Hawkes | V |
| 116 | Bormetti, Calcagnile, Treccani, Corsi, Marmi & Lillo, "Modelling systemic price cojumps with Hawkes factor models" | 2015 | Quantitative Finance 15(7); arXiv:1301.6141 | [link](https://arxiv.org/abs/1301.6141) | M6 | One-factor Hawkes needed for cojump synchronisation | V |
| 117 | Tomlinson, Greenwood & Mucha-Kruczyński, "2T-POT Hawkes model for left- and right-tail conditional quantile forecasts of financial log-returns" | 2022 | arXiv:2202.01043 | [link](https://arxiv.org/html/2202.01043) | M6 | Two-tail POT-Hawkes; no exogenous drivers | V |
| 118 | Giesecke, Spiliopoulos & Sowers, "Default clustering in large portfolios: typical events" | 2013 | Annals of Applied Probability 23(1) | [link](https://arxiv.org/pdf/1104.1773v3) | M6 | Factor + contagion intensity (credit analogue) | V |
| 119 | Gresnigt, Kole & Franses, "Interpreting financial market crashes as earthquakes: A new early warning system for medium term crashes" | 2015 | J. Banking & Finance 56 | [link](https://www.sciencedirect.com/science/article/abs/pii/S0378426615000643) | M6 | ETAS crash warnings beat GARCH/ACD | V |
| 120 | Adelfio, Agosto, Chiodi & Giudici, "Financial contagion through space-time point processes" | 2020 | Statistical Methods & Applications | [link](https://d-nb.info/1217191690/34) | M6 | Space-time ETAS on many names | V |
| 121 | Yang, Liu, Yu & Mo, "Energy ETF return jump contagion: a multivariate Hawkes process approach" | 2022 | European J. Finance 28(7) | [link](https://researchwith.stevens.edu/en/publications/energy-etf-return-jump-contagion-a-multivariate-hawkes-process-ap/) | M6 | Energy-ETF negative jumps self-excite; oil and S&P drivers | V |
| 122 | Gonzato & Sgarra, "Self-exciting jumps in the oil market: Bayesian estimation and dynamic hedging" | 2021 | Energy Economics 99 | [link](https://www.sciencedirect.com/science/article/abs/pii/S0140988321001845) | M6, M5 | Self-exciting WTI jumps | V |
| 123 | Wang, Yao & Wang, "Research on linkage effect of large fluctuations between international crude oil market and Chinese stock market based on Hawkes process" | 2022 | Chinese J. Management Science 30(8) | [link](https://www.zgglkx.com/EN/10.16381/j.cnki.issn1003-207x.2019.1889) | M6 | Oil–equity cross-excitation weaker than self-excitation | V |
| 124 | Ferro & Segers, "Inference for clusters of extreme values" | 2003 | JRSS B 65(2) | [link](https://ideas.repec.org/a/bla/jorssb/v65y2003i2p545-556.html) | M6 | Intervals estimator; automatic declustering | V |
| 125 | Smith & Weissman, "Estimating the extremal index" | 1994 | JRSS B 56(3) | [link](https://bibbase.org/network/publication/smith-weissman-estimatingtheextremalindex-1994) | M6 | Extremal-index estimators | V |
| 126 | Süveges, M., "Likelihood estimation of the extremal index" | 2007 | Extremes 10 | [link](https://link.springer.com/doi/10.1007/s10687-007-0034-2) | M6 | Likelihood θ with D(2) diagnostic | V |
| 127 | Ledford & Tawn, "Statistics for near independence in multivariate extreme values" | 1996 | Biometrika 83(1) | [link](https://scilit.com/publications/85d3b29c0e6aaf168fce1a3d821a3a4b) | M6 | Tail-dependence coefficient η | V |
| 128 | Heffernan & Tawn, "A conditional approach for multivariate extreme values" | 2004 | JRSS B 66(3) | [link](https://ideas.repec.org/a/bla/jorssb/v66y2004i3p497-546.html) | M6 | Conditional extremes model | V |
| 129 | Poon, Rockinger & Tawn, "Extreme value dependence in financial markets: diagnostics, models, and financial implications" | 2004 | Review of Financial Studies 17(2) | [link](https://econpapers.repec.org/RePEc:oup:rfinst:v:17:y:2004:i:2:p:581-610) | M6 | Joint-tail diagnostics for indices | V |
| 130 | Bae, Karolyi & Stulz, "A new approach to measuring financial contagion" | 2003 | Review of Financial Studies 16(3) | [link](https://ideas.repec.org/a/oup/rfinst/v16y2003i3p717-763.html) | M6 | Co-exceedance counts as contagion measure | V |
| 131 | Adrian & Brunnermeier, "CoVaR" | 2016 | American Economic Review 106(7) | [link](https://econpapers.repec.org/RePEc:aea:aecrev:v:106:y:2016:i:7:p:1705-41) | M6 | Static systemic baseline | V |
| 132 | Acharya, Pedersen, Philippon & Richardson, "Measuring systemic risk" | 2017 | Review of Financial Studies 30(1) | [link](https://econpapers.repec.org/RePEc:oup:rfinst:v:30:y:2017:i:1:p:2-47.) | M6 | MES baseline | V |

**Ledger M7 and evaluation (46 entries)**

| # | Citation | Year | Venue | URL | Model(s) | One-line relevance | Tag |
|---|---|---|---|---|---|---|---|
| 133 | Long, Sim & Zhou, "Robust Satisficing" | 2023 | Operations Research 71(1) | [link](https://ideas.repec.org/a/inm/oropre/v71y2023i1p61-82.html) | M7 | Fragility-minimising target framework | V |
| 134 | Sim, Tang, Zhou & Zhu, "The Analytics of Robust Satisficing: Predict, Optimize, Satisfice, Then Fortify" | 2025 | Operations Research 73(5) | [link](https://ideas.repec.org/a/inm/oropre/v73y2025i5p2708-2728.html) | M7 | Residual-based satisficing + fortify; closest precedent | V |
| 135 | Brown & Sim, "Satisficing Measures for Analysis of Risky Positions" | 2009 | Management Science 55(1) | [link](https://ideas.repec.org/a/inm/ormnsc/v55y2009i1p71-84.html) | M7 | Aspiration-level measures | V |
| 136 | Chen & Sim, "Goal-Driven Optimization" | 2009 | Operations Research 57(2) | [link](https://ideas.repec.org/a/inm/oropre/v57y2009i2p342-357.html) | M7 | Probability vs shortfall-size trade-off | V |
| 137 | Jaillet, Qi & Sim, "Routing Optimization Under Uncertainty" | 2016 | Operations Research 64(1) | [link](https://ideas.repec.org/a/inm/oropre/v64y2016i1p186-200.html) | M7 | Requirements-violation index for discrete decisions | V |
| 138 | Ramachandra, Rujeerapaiboon & Sim, "Robust Conic Satisficing" | 2021 | arXiv:2107.06714 | [link](https://arxiv.org/abs/2107.06714) | M7 | Conic satisficing; portfolio evidence | V |
| 139 | Ruan, Zhou, Chen & Ho, "Robust Satisficing MDPs" | 2023 | ICML (PMLR 202) | [link](https://proceedings.mlr.press/v202/ruan23a/ruan23a.pdf) | M7 | Sequential satisficing | V |
| 140 | Xue, Rujeerapaiboon & Sim, "Robust Benchmark Satisficing" | 2025 | SSRN 5296720 (talk abstract verified) | [link](https://isca.dufe.edu.cn/content_93850.html) | M7 | Benchmark-relative satisficing | V |
| 141 | Ma, Lu & Long, "From Optimization to Satisficing: Robust Screening under Distributional Ambiguity" | 2026 | arXiv:2605.17741 | [link](https://arxiv.org/html/2605.17741) | M7 | Recent satisficing direction (pricing) | V |
| 142 | Mohajerin Esfahani & Kuhn, "Data-driven Distributionally Robust Optimization Using the Wasserstein Metric" | 2018 | Mathematical Programming; arXiv:1505.05116 | [link](https://arxiv.org/abs/1505.05116v2) | M7 | Wasserstein DRO guarantees | V |
| 143 | Gao & Kleywegt, "Distributionally Robust Stochastic Optimization with Wasserstein Distance" | 2023 | Math. Oper. Res. 48(2) | [link](https://arxiv.org/abs/1604.02199v3) | M7 | Few-atom worst cases (explains BR failure) | V |
| 144 | Kuhn, Shafiee & Wiesemann, "Distributionally Robust Optimization" | 2025 | Acta Numerica 34 | [link](https://arxiv.org/abs/2411.02549) | M7 | DRO survey | V |
| 145 | Bertsimas & Kallus, "From Predictive to Prescriptive Analytics" | 2020 | Management Science 66(3) | [link](https://arxiv.org/abs/1402.5481) | M7, eval | kNN prescriptions; coefficient of prescriptiveness | V |
| 146 | Kannan, Bayraksan & Luedtke, "Residuals-based distributionally robust optimization with covariate information" | 2023 | Mathematical Programming (online 2023) | [link](https://arxiv.org/abs/2012.01088v2) | M7 | Residual scenarios from a forecast | V |
| 147 | Xie, W., "On distributionally robust chance constrained programs with Wasserstein distance" | 2021 | Mathematical Programming | [link](https://academicnewsletter.sufe.edu.cn/info/397181) | M7 | DR chance constraint = CVaR; MIP forms | V |
| 148 | Chen, Kuhn & Wiesemann, "Data-Driven Chance Constrained Programs over Wasserstein Balls" | 2024 | Operations Research 72(1) | [link](https://arxiv.org/abs/1809.00210v3) | M7 | Exact MILP reformulation | V |
| 149 | Shapiro, Zhou & Lin, "Bayesian Distributionally Robust Optimization" | 2023 | SIAM J. Optimization | [link](https://optimization-online.org/2021/12/8729/) | M7 | Parametric prior + ambiguity | V |
| 150 | Nguyen, Zhang, Wang, Blanchet, Delage & Ye, "Robustifying Conditional Portfolio Decisions via Optimal Transport" | 2021 | arXiv:2103.16451 | [link](https://arxiv.org/abs/2103.16451) | M7 | Contextual OT-DRO portfolios | V |
| 151 | Swain & Ojha, "Robust Portfolio Optimization under Ambiguous Chance Constraints" | 2023 | arXiv:2311.04598 | [link](https://arxiv.org/pdf/2311.04598) | M7 | Target-return probability formulation | V |
| 152 | Bonami & Lejeune, "An Exact Solution Approach for Portfolio Optimization Problems Under Stochastic and Integer Constraints" | 2009 | Operations Research 57(3) | [link](https://ideas.repec.org/a/inm/oropre/v57y2009i3p650-670.html) | M7 | Integer rules + target chance constraint | V |
| 153 | Calafiore & Campi, "The scenario approach to robust control design" | 2006 | IEEE Trans. Automatic Control 51(5) | [link](https://iris.polito.it/handle/11583/1398197) | M7 | Origin of scenario certificates | V |
| 154 | Campi & Garatti, "The Exact Feasibility of Randomized Solutions of Uncertain Convex Programs" | 2008 | SIAM J. Optimization 19(3) | [link](https://garatti.faculty.polimi.it/Publications/Journals/2008_campi-garatti.pdf) | M7, facts | Exact binomial scenario bound (8.4% at N=34) | V |
| 155 | Campi & Garatti, "Wait-and-judge scenario optimization" | 2018 | Mathematical Programming B 167 | [link](https://academicnewsletter.sufe.edu.cn/info/397778) | M7 | A-posteriori support-count assessment (convex) | V |
| 156 | Garatti & Campi, "Risk and complexity in scenario optimization" | 2022 | Mathematical Programming | [link](https://academicnewsletter.sufe.edu.cn/info/397035) | M7 | Two-sided risk bounds | V |
| 157 | Garatti & Campi, "Non-convex scenario optimization" | 2025 | Mathematical Programming | [link](https://academicnewsletter.sufe.edu.cn/info/395920) | M7 | Wait-and-judge without convexity; needed for discrete menu | V |
| 158 | Carè, Garatti & Campi, "The wait-and-judge scenario approach applied to antenna array design" | 2019 | Comput. Management Science 16(3) | [link](https://ideas.repec.org/a/spr/comgts/v16y2019i3d10.1007_s10287-019-00345-5.html) | M7 | Worked wait-and-judge application | V |
| 159 | Calafiore, G. C., "Direct data-driven portfolio optimization with guaranteed shortfall probability" | 2013 | Automatica 49 | [link](https://iris.polito.it/handle/11583/2503507) | M7 | Scenario-type shortfall guarantee in finance | V |
| 160 | Calafiore, G. C., "Scenario Optimization Methods in Portfolio Analysis and Design" | 2017 | Springer ISOR vol. 245 (chapter) | [link](https://link.springer.com/chapter/10.1007/978-3-319-41613-7_3) | M7 | Scenario portfolio methods | V |
| 161 | Dentcheva & Ruszczyński, "Optimization with stochastic dominance constraints" | 2003/2004 | SIAM J. Optimization 14(2) | [link](https://researchwith.stevens.edu/en/publications/optimization-with-stochastic-dominance-constraints/) | M7 | SSD constraints; utility multipliers | V |
| 162 | Dentcheva & Ruszczyński, "Portfolio optimization with stochastic dominance constraints" | 2006 | J. Banking & Finance 30(2) | [link](https://ideas.repec.org/a/eee/jbfina/v30y2006i2p433-451.html) | M7 | Scenario SSD portfolios (LP) | V |
| 163 | Browne, S., "Reaching goals by a deadline: digital options and continuous-time active portfolio management" | 1999 | Adv. Appl. Probab. 31(2) | [link](https://www.cambridge.org/core/journals/advances-in-applied-probability/article/abs/reaching-goals-by-a-deadline-digital-options-and-continuoustime-active-portfolio-management/73CD9DEE7FCCD733988A72AFCE62573A) | M7 | Goal-probability policies are digital | V |
| 164 | Das, Markowitz, Scheid & Statman, "Portfolio Optimization with Mental Accounts" | 2010 | JFQA 45(2) | [link](https://ideas.repec.org/a/cup/jfinqa/v45y2010i02p311-334_00.html) | M7 | Threshold-probability goals | V |
| 165 | Föllmer & Leukert, "Quantile hedging" | 1999 | Finance and Stochastics 3(3) | [link](https://ideas.repec.org/a/spr/finsto/v3y1999i3p251-273.html) | M7 | Success-probability maximisation (Neyman–Pearson) | V |
| 166 | Elmachtoub & Grigas, "Smart 'Predict, then Optimize'" | 2022 | Management Science 68 | [link](https://ieor.berkeley.edu/publication/smart-predict-then-optimize-2/) | M7 | SPO+ (linear objectives only) | V |
| 167 | Mandi, Kotary, Berden, Mulamba, Bucarey, Guns & Fioretto, "Decision-Focused Learning: Foundations, State of the Art, Benchmark and Future Opportunities" | 2024 | JAIR 81 | [link](https://arxiv.org/abs/2307.13565v4) | M7 | DFL survey/benchmark | V |
| 168 | Donti, Amos & Kolter, "Task-based End-to-end Model Learning in Stochastic Optimization" | 2017 | NeurIPS; arXiv:1703.04529 | [link](https://arxiv.org/abs/1703.04529) | M7 | Scenario-producing DFL | V |
| 169 | Bailey & López de Prado, "The Deflated Sharpe Ratio" | 2014 | J. Portfolio Management 40(5) | [link](https://papers.ssrn.com/abstract=2460551) | eval | DSR with trial count (gate F) | V |
| 170 | Bailey, Borwein, López de Prado & Zhu, "The probability of backtest overfitting" | 2017 | J. Computational Finance 20(4) | [link](https://www.risk.net/journal-of-computational-finance/2471206/the-probability-of-backtest-overfitting) | eval | PBO via CSCV (gate F) | V |
| 171 | White, H., "A Reality Check for Data Snooping" | 2000 | Econometrica 68(5) | [link](https://www.econometricsociety.org/publications/econometrica/2000/09/01/reality-check-data-snooping) | eval | Best-of-search vs benchmark | V |
| 172 | Hansen, P. R., "A Test for Superior Predictive Ability" | 2005 | J. Business & Economic Statistics 23(4) | [link](https://scilit.com/publications/3acb201045eb64ffec5aeeb2043454cc) | eval | SPA test vs Z10 | V |
| 173 | Romano & Wolf, "Stepwise Multiple Testing as Formalized Data Snooping" | 2005 | Econometrica 73(4) | [link](https://www.econometricsociety.org/publications/econometrica/browse/2005/07/01/stepwise-multiple-testing-formalized-data-snooping) | eval | Which models beat Z10 (FWER) | V |
| 174 | Politis & Romano, "The Stationary Bootstrap" | 1994 | JASA 89 | [link](https://gnosis.library.ucy.ac.cy/handle/7/57533) | eval | Resampling engine | V |
| 175 | Harvey, Liu & Zhu, "... and the Cross-Section of Expected Returns" | 2016 | Review of Financial Studies 29(1) | [link](https://nber.org/papers/w20592) | eval | t > 3 hurdle | V |
| 176 | Barras, Scaillet & Wermers, "False Discoveries in Mutual Fund Performance: Measuring Luck in Estimated Alphas" | 2010 | J. Finance 65(1) | [link](https://ideas.repec.org/a/bla/jfinan/v65y2010i1p179-216.html) | eval | FDR view of configuration population | V |
| 177 | Holm, S., "A Simple Sequentially Rejective Multiple Test Procedure" | 1979 | Scand. J. Statistics 6(2) | [link](https://bibbase.org/network/publication/holm-asimplesequentiallyrejectivemultipletestprocedure-1979) | eval, M7 | Holm across goals and menu actions | V |
| 178 | Vickers & Elkin, "Decision curve analysis: a novel method for evaluating prediction models" | 2006 | Medical Decision Making 26(6) | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC2577036) | eval | Net-benefit decision curves | V |

**Round-1 notes: additional [V] items not in the four ledgers (38 entries)**

| # | Citation | Year | Venue | URL | Model(s) | One-line relevance | Tag |
|---|---|---|---|---|---|---|---|
| 179 | Authors not recorded in notes, Bayesian stop-loss thresholds from drawdown distributions (title paraphrased) | 2016 | arXiv:1609.00869 (listing only) | [link](https://arxiv.org/pdf/1609.00869) | M1, M5 | Bayesian choice of stop thresholds (listing only) | V-listing |
| 180 | Dandapanthula & Ramdas, "Multiple testing in multi-stream sequential change detection" | 2025 | arXiv:2501.04130 | [link](https://arxiv.org/pdf/2501.04130) | facts, M6 | Multi-stream e-detectors; delay ≈ 2 log(1/α)/μ² | V |
| 181 | Dayanik, Poor & Sezer, multisource Bayesian quickest detection (Wiener and Poisson sources) | 2008 | Annals of Applied Probability | [link](https://arxiv.org/pdf/0708.0224) | M2, M6 | Joint Wiener/Poisson disorder detection (listing) | V-listing |
| 182 | Howard, Ramdas, McAuliffe & Sekhon, "Time-uniform, nonparametric, nonasymptotic confidence sequences" | 2021 | Annals of Statistics 49(2) | [link](https://arxiv.org/abs/1810.08240v3) | M1 | Time-uniform confidence sequences (listing) | V-listing |
| 183 | Riedel, F., "Optimal stopping with multiple priors" | 2009 | Econometrica 77(3) | [link](https://econpapers.repec.org/RePEc:ecm:emetrp:v:77:y:2009:i:3:p:857-908) | M2 | Multiple-priors Snell envelope (listing) | V-listing |
| 184 | Authors not recorded in notes, mean-reversion trading with sequential deadlines (description) | 2017 | arXiv:1707.03498 (listing) | [link](https://arxiv.org/pdf/1707.03498) | M2 | Sequential-deadline trading (listing) | V-listing |
| 185 | Henderson and co-authors, partial liquidation under prospect theory (description) | n.d. | Warwick working paper (listing) | [link](https://warwick.ac.uk/fac/sci/statistics/staff/academic-research/henderson/publications/ptpartialliquidation-jm-191017.pdf) | M2 | Partial liquidation (listing) | V-listing |
| 186 | Authors not recorded in notes, "Speculative trading, prospect theory and transaction costs" | 2019 | arXiv:1911.10106 (listing) | [link](https://arxiv.org/pdf/1911.10106) | M2 | Speculative trading stopping (listing) | V-listing |
| 187 | Bury et al., "Deep learning for early warning signals of tipping points" | 2021 | PNAS 118 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC8488604) | background | DL early warning beats AR1/variance | V |
| 188 | Authors not recorded in notes, arXiv:2407.18693 (deep-learning tipping-point early warning, 2024 extension) | 2024 | arXiv:2407.18693 | [link](https://arxiv.org/html/2407.18693v2) | background | Recent DL tipping prediction | V |
| 189 | Authors not recorded in notes, arXiv:2409.07590 (deep-learning tipping/flickering early warning) | 2024 | arXiv:2409.07590 | [link](https://arxiv.org/html/2409.07590v1) | background | Recent DL early warning | V |
| 190 | Authors not recorded in notes, "Echoes Before Collapse: Deep Learning Detection of Flickering in Complex Systems" | 2025 | arXiv:2509.04683 | [link](https://arxiv.org/html/2509.04683v1) | background | Flickering detection | V |
| 191 | Du Plessis, Volodina, Boulton, Fadera, Kachhara, Lenton, Ritchie & Ashwin, "From trends to optimized forecasts: Quantifying the skill and advancing the utility of dynamics-based early warnings for tipping events" | 2026 | arXiv:2610.01677 | [link](https://arxiv.org/pdf/2610.01677) | eval, M3, M4, M6 | Skill via proper scores and net benefit; avoid tipped-only samples | V |
| 192 | Dakos, van Nes, Donangelo, Fort & Scheffer, "Spatial correlation as leading indicator of catastrophic shifts" | 2010 | Theoretical Ecology 3 | [link](https://link.springer.com/article/10.1007/s12080-009-0060-6) | M4 | Cross-unit correlation as early warning | V |
| 193 | Kéfi et al., "Early warning signals of ecological transitions: methods for spatial patterns" | 2014 | PLoS ONE 9:e92097 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC3962379) | M4 | Spatial early-warning methods | V |
| 194 | Guttal, Raghavendra, Goel & Hoarau, "Lack of critical slowing down suggests that financial meltdowns are not critical transitions, yet rising variability could signal systemic risk" | 2016 | PLoS ONE 11:e0144198 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC4711996) | facts | No AR1 warning before crashes; variance rises | V |
| 195 | Diks, Hommes & Wang, "Critical slowing down as an early warning signal for financial crises?" | 2019 | Empirical Economics | [link](https://link.springer.com/article/10.1007/s00181-018-1527-3) | facts | Only 1987 AR1 rise significant | V |
| 196 | Hardiman, Bercot & Bouchaud, "Critical reflexivity in financial markets: a Hawkes process analysis" | 2013 | EPJ B 86:442 | [link](https://arxiv.org/abs/1302.1405) | M6 | Branching ratio near 1 with power-law kernels | V |
| 197 | Yang, "Analysis of contagion in China's stock market: a Hawkes process perspective" | 2025 | arXiv:2512.08000 | [link](https://arxiv.org/abs/2512.08000v1) | M6 | Self-exciting and inhibitory sector Hawkes | V |
| 198 | Authors not recorded in notes, "Detection of Mutual Exciting Structure in Stock Price Trend Dynamics" | 2021 | Entropy 23:1411 | [link](https://pmc.ncbi.nlm.nih.gov/articles/PMC8625259) | M6 | Self-exciting trend contagion | V |
| 199 | Authors not recorded in notes, system-dynamics conference paper P1265 (contagion as a self-exciting process) | 2026 | Int. System Dynamics Conference proceedings | [link](https://proceedings.systemdynamics.org/2026/papers/P1265.pdf) | M6 | Contagion framed as self-exciting | V |
| 200 | Bree & Joseph, "Testing for financial crashes using the log periodic power law model" | 2013 | Int. Review of Financial Analysis; arXiv:1002.1010 | [link](https://arxiv.org/abs/1002.1010v2) | background | LPPL instability out of sample | V |
| 201 | Filimonov & Sornette, "Power law scaling and 'Dragon-Kings' in distributions of intraday financial drawdowns" | 2015 | Chaos, Solitons & Fractals 74 | [link](https://arxiv.org/abs/1407.5037v1) | M6 | ε-drawdowns; dependent extreme staircases | V |
| 202 | Authors not recorded in notes, modelling non-stationary extremal dependence through a geometric approach (description) | 2025 | arXiv:2509.22501 | [link](https://arxiv.org/pdf/2509.22501) | M6 | Non-stationary tail dependence | V |
| 203 | Authors not recorded in notes, comparing and quantifying tail dependence (description) | 2022 | arXiv:2208.10319 | [link](https://arxiv.org/pdf/2208.10319) | M6 | Tail-dependence comparison | V |
| 204 | Authors not recorded in notes, extremal graphical models applied to EU carbon futures | 2026 | arXiv:2606.17723 | [link](https://arxiv.org/pdf/2606.17723) | M6 | Extremal graphical models application | V |
| 205 | Mann & Kutz, "Dynamic mode decomposition for financial trading strategies" | 2016 | Quantitative Finance 16; arXiv:1508.04487 | [link](https://arxiv.org/pdf/1508.04487) | background | DMD trading (pre-cost) | V |
| 206 | Authors not recorded in notes, learnable Koopman-enhanced transformers with spectral control | 2026 | arXiv:2602.02592 | [link](https://arxiv.org/html/2602.02592v1) | background | Koopman forecasting | V |
| 207 | Authors not recorded in notes, "Linear and nonlinear causality in financial markets" | 2023 | arXiv:2312.16185 | [link](https://arxiv.org/abs/2312.16185v1) | background | CCM vs Granger in markets | V |
| 208 | Gidea & Katz, "Topological data analysis of financial time series: Landscapes of crashes" | 2018 | Physica A; arXiv:1703.04385 | [link](https://ar5iv.labs.arxiv.org/html/1703.04385) | background | Landscape norms before 2000/2008 (two episodes) | V |
| 209 | Gidea, Goldsmith, Katz, Roldan & Shmalo, TDA (landscapes + k-means) to recognise critical transitions in cryptocurrency time series (title not recorded in notes) | 2018 | arXiv:1809.00695 | [link](https://arxiv.org/pdf/1809.00695) | background | TDA on crypto | V |
| 210 | Akingbade, Gidea, Manzi & Nateghi, heuristic link between LPPLS bubbles and TDA early-warning signals (title not recorded in notes) | 2023 | arXiv:2304.06877 | [link](https://arxiv.org/abs/2304.06877) | background | TDA signals explained by LPPLS | V |
| 211 | Taylor, S., "Clustering Financial Return Distributions Using the Fisher Information Metric" | 2019 | Entropy 21(2):110 | [link](https://mdpi.com/1099-4300/21/2/110) | background | Fisher–Rao clustering | V |
| 212 | Bury, T., "Market structure explained by pairwise interactions" | 2013 | Physica A 392 | [link](https://arxiv.org/abs/1210.8380) | background | Ising ordered/disordered market states | V |
| 213 | Lacasa & Flanagan, "Irreversibility of financial time series: a graph-theoretical approach" | 2016 | Phys. Lett. A; arXiv:1601.01980 | [link](https://arxiv.org/abs/1601.01980) | background | Irreversibility complementary to volatility | V |
| 214 | Campi & Garatti, "Complexity is an effective observable to tune early stopping in scenario optimization" | 2023 | IEEE Trans. Automatic Control | [link](https://marco-campi.unibs.it/pdf-pszip/2023-TAC-tune%20N%20.pdf) | M7 | Complexity-based scenario sizing (PDF listed) | V-listing |
| 215 | Mei, Liu & Chen, "Distributionally robust second-order stochastic dominance constrained optimization with Wasserstein ball" | 2021 | arXiv:2101.00838 | [link](https://arxiv.org/abs/2101.00838v2) | M7 | DR-SSD constraints | V |
| 216 | Authors not recorded in notes, (distributionally robust) stochastic-dominance portfolio optimisation | 2025 | OR Spectrum, DOI 10.1007/s00291-025-00814-1 | [link](https://link.springer.com/article/10.1007/s00291-025-00814-1) | M7 | SD portfolio (record only) | V-rec |

## Appendix B: unverified, title-only and background-knowledge references (not counted)

None of these items counts toward the 216. "[K]" means the item is cited from a researcher's background knowledge and was not re-checked on 2026-12-03. "Title-only" means it was seen as a title in search results but not opened. "Unverified" means a lead that was named but not located or not fetchable. Several items that the report's equations rely on are classical results marked [K] in the text.

| Group | References | Status | Where used |
|---|---|---|---|
| Quickest detection and sequential analysis | Page (1954) CUSUM; Lorden (1971); Moustakides (1986); Shiryaev; Roberts; Pollak; Tartakovsky, Nikiforov & Basseville, *Sequential Analysis* (CRC 2014); Peskir & Shiryaev, *Optimal Stopping and Free-Boundary Problems* (2006); Johari et al., always-valid inference; Ramdas & Wang e-values monograph | [K] / title-only | Facts (Lorden bound), M6 |
| Filtering and control classics | Wonham (1964); Zakai (1969); Fearnhead & Liu (2007, JRSS-B); Peng (1997) g-expectations; Chen & Epstein (2002); Cheng & Riedel (2013); El Karoui et al. (1997) reflected BSDEs; Everett-type Lagrangian argument for constrained DPs; Wonham filter with jumps (arXiv 0904.2888; a McMaster thesis, blocked) | [K] / title-only | M2 |
| First passage and Lévy theory | Kyprianou, *Fluctuations of Lévy Processes*; Karlin & Taylor (1981); Taylor (1975, Ann. Probab.); Lehoczky (1977, Ann. Probab.); Hadjiliadis & Večeř (2006, Quant. Finance); Metwally & Atiya Brownian-bridge correction for jump diffusions; Guo's regime-switching first-passage work; "Selling at the ultimate maximum in a regime switching model" (arXiv 1508.06770) | [K] / unverified | Facts, M5 |
| Kelly and drawdown | Kelly (1956, BSTJ); Breiman (1961); Thorp's papers; MacLean, Sanegre, Zhao & Ziemba (2004); Chekhlov, Uryasev & Zabarankin (2005) CDaR; Elie & Touzi (2008); "The Grossman and Zhou investment strategy is not always optimal" (Stat. Prob. Letters 2005; seen as a Lund record in round 1); "Optimal Kelly Portfolio under Risk Constraints" (SCIRP 2025, not opened); "The action gambler and equal-sized wagering" (J. Appl. Prob., not opened); "Drawdown: from practice to theory and back again" (arXiv 1404.7493, round-1 link only) | [K] / title-only | M1 |
| Optimal stopping, finance of stops | Imkeller & Rogers (2014); Kaminski & Lo (2014); Ekström, Lindberg & Tysk (2011); Zhang & Zhang (2008, Automatica); Rubinstein & Reiner (1991); Daniel & Moskowitz (2016); Barroso & Santa-Clara (2015); Moreira & Muir (2017); Spivak & Cvitanić (1999); Föllmer & Leukert (2000) efficient hedging; Browne (1999, Finance Stoch.) and Browne (1997); Roy (1952); "Minimax Policies for Selling an Asset and Dollar Averaging" (Mgmt Sci 1971); arXiv 1707.05253; arXiv 2103.02331 | [K] / title-only | Literature review, M5, M7 |
| Meta-labelling and calibration | Joubert (2022), "Meta-labeling: theory and framework", *J. Financial Data Science* 4(3); Meyer, Barziy & Joubert (2023), "Meta-labeling: calibration and position sizing"; López de Prado (2018), *Advances in Financial Machine Learning*; Platt (1999); Zadrozny & Elkan (2001/2002) | Seen second-hand only (Wikipedia references) — **must be checked before any M5 novelty claim** | M5 |
| Hawkes and extremes | Hawkes (1971, Biometrika); Ogata (1988, JASA 83); Brémaud & Massoulié (1996); Blanc, Donier & Bouchaud (2017) QHawkes; McNeil & Frey (2000); Danielsson et al. (2001); Engelke & Hitz (2020, JRSS-B); *Applied Economics* (2025), "Extreme jump risk contagion across oil and stock markets: evidence from a Hawkes process" (fetch failed; **possibly close to M6**); *J. Financial Markets* (2015), "Testing and modeling jump contagion across international stock markets: a nonparametric intraday approach"; "Can uncertainty affect extreme events in the oil market? A MIDAS touch to dynamic POT models"; arXiv 2503.14814 | [K] / unverified / title-only | M6 |
| Early warning, dynamics, LPPLS | Scheffer et al. (2009); Dakos et al. (2012); Kuehn (2011); Ashwin et al. (2012); Ditlevsen & Johnsen (2010); Boettiger & Hastings (2012); Ditlevsen & Ditlevsen (2023); Wang et al. (2012) flickering; Dakos & Bascompte (2014); Chen, Liu, Liu & Aihara (2012) DNB; Cotilla-Sanchez et al. (2012); O'Regan & Drake (2013); Dai et al. (2012, Science); Quax et al. (2013); Johansen, Ledoit & Sornette (2000); Filimonov & Sornette (2013) LPPLS calibration; Feigenbaum (2001); Sornette (2009) dragon-kings; Johansen & Sornette (2001/2002); Bulla & Bulla (2006); Gatheral, Jaisson & Rosenbaum (2018); Bennedsen et al. (2022); arXiv 2408.06433 (title-only); arXiv 2106.05116 (title-only); U. Pretoria WP 2022-28 (title-only) | [K] / title-only | Literature review |
| Rare events and dynamics | Dembo & Zeitouni (1998); Glasserman, Heidelberger & Shahabuddin (2000); Glasserman & Li (2005); Rubinstein (1997) and de Boer et al. (2005) cross-entropy; Cérou & Guyader (2007); Ragone, Wouters & Bouchet (2018); Schmid (2010) DMD; Williams, Kevrekidis & Rowley (2015) EDMD; Brunton et al. (2017) HAVOK; Sugihara & May (1990); Sugihara et al. (2012); Ye et al. (2015); Pathak et al. (2018); JRFM 19:558 and preprints 202606.1652 (title-only) | [K] / title-only | Facts (one-bet argument), background |
| Geometry, topology, information | Cohen-Steiner, Edelsbrunner & Harer (2007); Bubenik (2015); Perea & Harer (2015); Carlsson & de Silva (2010); Myers, Munch & Khasawneh (2023); Singh, Mémoli & Carlsson (2007) Mapper; Gidea (2017); Forman (2003); augmented Forman formula F = 4 − d_u − d_v + 3t; Devriendt & Lambiotte (2022); Mantegna (1999); Onnela et al. (2003); Amari & Nagaoka (2000); Amari (1998); Nielsen (2020); Pennec, Fillard & Ayache (2006); Cuturi (2013); Ramdas, García Trillos & Cuturi (2017); Fournier & Guillin (2015); Genevay et al. (2019); Williams & Beer (2010); Bandt & Pompe (2002); Zunino et al. (2009); Fiedor (2014); Lempel & Ziv (1976); Rissanen / Grünwald MDL; Borysov, Roudi & Balatsky (2015); Lacasa et al. (2012); Roldán & Parrondo (2010); Plerou et al. (2002); Allez & Bouchaud (2012); Kalsi, Lyons & Perez Arribas (2020); Hambly & Lyons (2010); Bayer, Pelizzari & Schoenmakers (2025, Finance Stoch., title-only); Epps effect; weighted conformal prediction under covariate shift | [K] / title-only | M3, M4 |
| Title-only finance and topology items (round 1) | Computers 2025 TDA crisis paper; Axioms 2026 Turkish markets; AUEB WP 2023 (Arvanitis & Detsis); arXiv 2102.00070; arXiv 2304.14885; cond-mat/0401092; arXiv 2610.03764; Bury EPJ B (2013); Bury thesis arXiv 1403.5179; arXiv 1310.8169; Zanin et al. (2018, Entropy); Lacasa et al. arXiv 1510.01318; NHSJS 2026 signature crypto paper; Sandhu arXiv 1505.05182; Energy Strategy Reviews 2025 oil contagion; Energy Economics 110 (2022) and 129 (2024) tail-dependence papers | Title-only | Literature review |
| Optimisation and OR | Gao (2023, Oper. Res.); Blanchet, Kang & Murthy (2019); Van Parys, Mohajerin Esfahani & Kuhn (2021); Esteban-Pérez & Morales (2022); Smith & Winkler (2006) optimiser's curse; Campi & Garatti (2011) sampling-and-discarding; Nemirovski & Shapiro (2006); Luedtke & Ahmed (2008); Ben-Tal et al. (2004); Kuhn, Wiesemann & Georghiou (2011); Georghiou, Wiesemann & Kuhn (2015); Bertsimas, Shtern & Sturt (2023); Iyengar (2005); Nilim & El Ghaoui (2005); Hall, Long, Qi & Sim (2015); Brown, De Giorgi & Sim (2012); Luedtke (2008); Liu & Grigas (2021); Amos & Kolter (2017); Agrawal et al. (2019); Costa & Iyengar (2023); Butler & Kwon (2023); Elmachtoub, Lam, Zhang & Zhao (2023); Hu, Kallus & Mao (2022); Berthet et al. (2020); Ederington (1979); Zhou, Chakrabarty & Lukose (2008); Babaioff et al. (2007); Arlotto & Gurvich (2019); Balseiro, Lu & Mirrokni (2023); Charnes–Cooper transformation; Campi, Garatti & Ramponi (2018, IEEE TAC); Campi & Garatti SIAM book (2018); "Wang et al. 2025" robust-satisficing portfolio paper (not located); AIMS 2023 satisfaction-criterion sparse portfolio; arXiv 2003.12685, 2206.00231, 2605.31306, 1109.5316 (title-only); arXiv 2604.00553; arXiv 2107.07339; arXiv 2610.07846 (Scen-Opt) | [K] / title-only / unverified | M7, literature review |
| Evaluation | Benjamini & Hochberg (1995); Harvey & Liu (2015) "Backtesting"; Brier (1950); Fawcett (2006); López de Prado CPCV; Hansen, Lunde & Nason model confidence set | Not verified this session | Evaluation protocol |

## Appendix C: corrections and discrepancies found during verification

| # | Item | Correction or discrepancy | Source of the correction |
|---|---|---|---|
| 1 | Sandhu, Georgiou & Tannenbaum (2016) | Published in ***Science Advances*** 2(5): e1501495, not *Scientific Reports* as the brief stated. An earlier arXiv version is 1505.05182 | Ledger M3/M4, entry 24 (PMC record) |
| 2 | Busseti–Ryu–Boyd proof | The proof uses a stopping time and a Wald-type stopped-random-walk identity under a tilted measure, with no martingale or Ville language. The theorem assumes IID returns and a constant bet vector. The conditional/Ville reading and the monthly reset are this report's extensions | Ledger M1/M2, entry 1 (author PDF) |
| 3 | Busseti–Ryu–Boyd venue | The arXiv page lists no journal. *J. Investing* 25(3):118–134 (DOI 10.3905/joi.2016.25.3.118) was seen only in a search hit and in round-1 [K] notes | Ledger M1/M2, entry 1 |
| 4 | BRB worked numbers in the brief | Confirmed: one stake at +3%/−10%, p = 0.9 gives 1.144 at β = 1/6 (λ = 17.01) and 0.961 at β = 1/3 (λ = 10.43). In addition, it fails narrowly at β = 1/4 (1.010). Because a single 10% stop lands exactly on α = 0.9, the second term equals (1 − p)/β exactly | This report, facts section [D] |
| 5 | Issa & Horvath (2023) author order | Issa, Z. & Horvath, B. on arXiv 2306.15835; round-1 notes wrote "Horvath & Issa" | Ledger M3/M4, entry 7 |
| 6 | Rodosthenous & Zhang | Published in *Mathematical Finance* 30(4):1422–1460 (2020), DOI 10.1111/mafi.12278; round-1 notes had seen only arXiv v1 | Ledger M1/M2, entry 37 |
| 7 | Kuhn, Shafiee & Wiesemann | *Acta Numerica* 34 (2025), 579–804, not 2024 | Ledger M7, V12 |
| 8 | Kannan, Bayraksan & Luedtke | *Mathematical Programming*, online September 2023 per OSTI (round-1 said 2024); volume and pages not shown | Ledger M7, V14 |
| 9 | Gao & Kleywegt | *Mathematics of Operations Research* 48(2), 603–655 (2023) | Ledger M7, V11 |
| 10 | Dentcheva & Ruszczyński, SIAM J. Optim. 14(2) | The visited page lists 2004; commonly cited as 2003 | Ledger M7, V29 |
| 11 | Elmachtoub & Grigas | The visited page lists 2017 with no pages; the journal version is *Management Science* 68 (2022, per round-1 [K]); verify the year and pages | Ledger M7, V34 |
| 12 | Poon, Rockinger & Tawn (2004) | The EconPapers parse showed only Poon as author; the standard citation has three authors | Ledger M5/M6, entry 37 |
| 13 | Calafiore (2013) | The abstract says "expected shortfall" while the title says "shortfall probability"; check the full text before quoting the guarantee | Ledger M7, V27 |
| 14 | Waudby-Smith & Ramdas | NSF-PAR shows JRSS-B 86(1) but no year or DOI; 2024 comes from the brief | Ledger M1/M2, entry 16 |
| 15 | SAVI (Ramdas et al.) | The arXiv page shows no journal; *Statistical Science* 38(4) (2023) comes from round-1 notes and the brief | Ledger M1/M2, entry 17 |
| 16 | Dandapanthula & Ramdas | The fetched PDF is dated 19 October 2026 (a revision); the arXiv identifier indicates January 2025 | Round-1 stochastic notes |
| 17 | Yang, arXiv 2512.08000 | Marked [V] with abstract details in round-1 dynamics notes, but "not opened" in the M5/M6 ledger; counted once, on the round-1 verification | Appendix A |
| 18 | Extremal-index stake spacing (round-1 idea) | Conceptually flawed: both stakes share the stop over overlapping 60-session windows, so spacing entries by 1/θ does not make stop-outs independent. Replaced in M6 by the hazard-decay delay rule; θ kept as a diagnostic | Ledger M5/M6, Q4; round-2 review |
| 19 | Scenario certificate for M7 | The convex wait-and-judge theorem (Campi–Garatti 2018) does not apply to a discrete, non-convex menu. Use Garatti–Campi (2025) non-convex theory or exact Clopper–Pearson bounds per action with Holm. The N = 34 table values (8.4/13.2/17.4/24.9%) are the a-priori convex bound with zero violations; the one-support value equals the Clopper–Pearson bound, and wait-and-judge is slightly looser at the same count | Ledger M7, Q3 |
| 20 | Expectation target in M7 | A +5% expectation target is unattainable for every menu action (A0's mean is about +3.3% at p = 0.9), so the satisficing target must be a goal score, not E[g] | This report, M7 [D] |
| 21 | Reference P(year passes) for Z10 | The brief and the Stage 75 record give 0.645; the Stage 73 status line gives 0.655. Gate E uses 0.645 here; Stage 78 should recompute and record one value | Project status file |
| 22 | Fair-rate notation | Round-1 notes quote "about 78% at a 10% stop" (log-Brownian, 0.781) and "0.769" (martingale form); both are correct under their own model and are reported side by side here | Round-1 notes; facts section |
| 23 | Hawkes (1971), Ogata (1988) | Seen only as search hits or in-text citations; not counted, although the ETAS form is verified through Ogata, Katsura & Tanemura | Ledger M5/M6, Gaps |
| 24 | Breeden & Litzenberger (1978) | Counted as [V] although the EconPapers page had no abstract (record only) | Ledger M5/M6, entry 11 |
