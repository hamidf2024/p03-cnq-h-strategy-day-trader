# Field-by-field paper review and the model queue (2026-12-03)

**Owner's request (2026-12-03):** "refer to our research map ... check field by field the scientific papers to
understand how they develop new model or design, and what's their goal, pros and cons and application ... Non-stop
design and develop new models till reach our 4 goals."

This note links the research map (docs/20) to recent papers. For each field it records what the papers do, their
pros and cons, and what has already been tried here. It is aimed at the one failure every model shares: **several
trades stopped in the same month**, which breaks goal 4's −10% floor.

## The arithmetic that frames everything

- **A single stop breaks the floor.** Each trade is $1,000 with a 15% stop, so one stopped trade loses 15% of a
  stake, more than the 10% floor. The floor holds only in months where no stop is hit.
- **The two goals pull apart.** Goal 4 also needs 8 months of +5% a year, about two +3% wins a month, so a design must
  open several trades a month and still have almost no stopped trade in any month.
- **What tightening does.** Stops tighter than about 10% stop the winners first: models AM–AO showed that 16 of model
  Z's 53 winners first fell more than 5%.

## Papers read in this round

| Paper | Field | Goal and design | Results reported | Pros | Cons | Fit to our failure |
|---|---|---|---|---|---|---|
| CAST: cross-asset state-space trading system for drawdown control (arXiv 2609.14205) | Control / Kalman / MPC | Multi-asset Kalman forecasts with cross-asset noise coupling; daily linear-program controller that penalises trade size times forecast uncertainty | 30-stock baskets 2010–2025: drawdown 3–16%, Sharpe 0.27–0.52; without the uncertainty penalty, NASDAQ drawdown 81% | Uncertainty shrinks risk automatically; no retraining | No trading costs; 30 diversified stocks, not 4 related ones | High (uncertainty-scaled entries) |
| Downside risk reduction with regime-switching signals (arXiv 2402.05272) | Regime models (HMM, statistical jump model) | 0/1 in or out of an index from a jump model on downside deviation and Sortino ratios | S&P 500 1990–2023: max drawdown −27% against −55% buy-and-hold, Sharpe 0.68 against 0.54 | Simple, low turnover | About two weeks of lag at turns; misses fast crashes; exposure about 80% | Medium (entry gate only) |
| CVaR for quantitative trading, direct reinforcement learning (arXiv 2109.14438) | Reinforcement learning, risk-sensitive | Policy trained to minimise the conditional value-at-risk of losses | No numbers in the parts read | Convex, explicit risk knob | Single asset; no evidence seen | Low as a model; the joint-tail idea is useful |
| Taming momentum crashes (Bianchi, De Polis, Petrella) | Econometrics (score-driven skew-t) | Exposure scaled by conditional Sharpe and a time-varying negative-skew term | Momentum 1930–2020: Sharpe 1.57 against 0.74; leverage 0.57 | Targets the crash mode (volatility plus negative skew) | Not significant against Daniel–Moskowitz; needs long history | Medium |
| Conformal risk control for nonstationary portfolio VaR (arXiv 2602.03903) | Statistics (conformal prediction) | Model-free buffer on a VaR forecast, weighted by time and regime similarity | US index 2018–2024: 1.1% breaches against a 1% target | Calibration guarantee under weak assumptions | Daily index only; monthly samples are too few for a 90–99% quantile | Low (too few monthly samples) |

Also seen in the search: cross-asset futures timing with parametric policies ("when do AI models beat simple rules?",
arXiv 2607.00475), regime-robust deep portfolios (DeePM, arXiv 2601.05975), and attention-enhanced RL portfolios
(arXiv 2510.06466). These are multi-asset allocation papers; their common finding is that risk control and regime
awareness, not model size, drive results.

## Fields already covered in this project (Stages 9–53)

| Field | Tried (examples) | Result here |
|---|---|---|
| Rules and patterns | Donchian, RSI(2), dips, EIA days | Too few or weak trades |
| Tabular ML | Gradient boosting (model R), meta-labels, triple-barrier labels | The best forecasts (model R, IC about 0.3) |
| Deep learning | LSTM, TCN, N-BEATS, PatchTST, TFT, cross-asset transformer (AU) | No skill beyond trees |
| Reinforcement / online learning | Stage 20 agents; engine choice by exponential weights (AV) | Cannot foresee the first crash |
| Regime and change points | BOCPD regime age (Z), absorption ratio (AW) | AW best on training, missed four test crashes |
| Physics and maths | Kalman lag, wavelets, EVT, copulas, absorption ratio | Filters move the failure rather than removing it |
| Breadth | Six oil producers, refiners, pipelines, non-energy funds | Refiners add good trades but share the crash |
| Risk engines | Loss budgets (AI, AS), breakeven slots (AT), joint-tail gate (AX) | Floor held only by trading less |

## The queue

In order. Each model is fixed before any result, run on 2020–2023 only, gated, published, and reported.

1. **AX — Monte-Carlo joint-tail gate** (CVaR / conformal / CAST idea): skip a buy when the simulated chance of
   the month losing more than 10% is too high. *(Done: docs/47.)*
2. **AY — Jump-model regime gate** on the basket's downside statistics (paper 2402.05272), as a day-level entry
   filter for the AQ basket. *(Done: docs/48.)*
3. **AZ — Uncertainty-scaled number of open trades** (CAST): allow two or three open trades when the forecasts agree
   and their recent errors are small, one otherwise. *(Done: docs/49.)*
4. **BA — Skew-and-downside-volatility exposure** (momentum-crash paper): the number of open stakes falls when the
   basket's rolling negative skew and downside volatility rise. *(Done: docs/50.)*
5. **BB — Skew-dependent stop** (exit instead of entry): keep every buy, use a 10% or 5% stop when skew is high.
   *(Done: docs/51.)*
6. **BC — Month-level portfolio insurance** (CPPI / drawdown control): close the month's open trades when its running
   total reaches the floor. *(Done: docs/52.)*
7. **BD — Time-series momentum sleeve** (Moskowitz, Ooi & Pedersen 2012): SPY, GLD and TLT bought on their own trend,
   next to the CNQ engine. *(Done: docs/53.)*
8. **BE — Fear-spike sleeve** (VIX as fear gauge; Giot 2005, Banerjee et al. 2007): SPY bought after a VIXY spike.
   *(Done: docs/54.)*
9. **BF — Limit-order entries** (market microstructure; Glosten & Milgrom 1985, Handa & Schwartz 1996): model Z's
   second stake bought by a limit order below the first. *(Done: docs/55.)*
10. **BG — Dip or confirmation** (buy-stop added to BF's limit). *(Done: docs/56.)*
11. **BH — Dip ladder** (scaling in on noise dips, after BF). *(Done: docs/57.)*
12. **BI — Jump-test crash exit** (Lee & Mykland 2008; bipower variation). *(Done: docs/58.)*
13. **BJ — Common price stop with a dip stake** (risk budgeting; Kaminski & Lo 2014). *(Done: docs/59.)*
14. **BK — Contextual bandit for the second stake** (RL: LinUCB, UCB1, risk-aware rewards). *(Done: docs/60.)*
15. **BL — Exits by approximate dynamic programming** (RL optimal stopping: Longstaff-Schwartz, Tsitsiklis-Van Roy,
    risk-sensitive utility). *(Done: docs/61.)*
16. **BM — Constrained RL on the month** (CMDP; RCPO Lagrangian). *(Done: docs/62.)*
17. **BN — Distributional goal-probability RL** (distributional RL; Dirichlet Thompson sampling). *(Done: docs/63.)*

RL research review (docs/64, 2026-12-03) and the next designs, in order:

18. **Dip audit** of model Z's 28 training signals: was July 2021 separable from the dips that recovered (sector moves,
    peer breadth, CNQ against its sector) by day 2? If not, no RL design can beat about 0.62. *(Done: docs/65. Not separable.)*
19. **BO — SLIDE-GUARD** (shielding / Recovery RL): exit both stakes only on a sector-confirmed slide.
20. **BP — BELIEF-ADD** (Bayes-adaptive / PEARL-style belief): time the second stake by the belief that a slide has started.
21. **SAUTE-YEAR** (Saute RL): year-level planner with budget states and a hard block.
22. **ADVERSARY-CERT** (robust adversarial RL, RAMBO, SPIBB-style certification) and **OPT-GOAL/PESS-FLOOR** (fixed BN).
    *(19-22 done as BO-BS: docs/66. None passed; certification kept BM.)*
23. **BT — SCORECARD-ES** (CMA-ES / OpenAI ES / ARS): optimise the yearly goal-4 score directly in a simulator.
24. **BU — PRIOR-ENSEMBLE** (bootstrapped DQN with randomized priors, REDQ, SAC-N/EDAC): pessimistic second-stake gate on real pooled events.
25. **BV — CONFORMAL-DIAL** (conformal decision theory, conformal risk control): start-safe aggressiveness dial.
26. **BW — ESPER-CLONE** (ESPER, RvS, Decision-Transformer line): outcome-conditioned cloning with cluster-average labels.
27. **BX — DPT-YEAR** (Decision-Pretrained Transformer, Algorithm Distillation): in-context year policy meta-trained on simulated years.
    *(23-27 done as BT-BX: docs/67 review, docs/68 results. None passed; BM stays closest. BT re-run once as BT2 on a
    corrected, signal-anchored simulator.)*
28. **CA — PEH-NET** (competing-risk survival, linear recurrences, meta-labelling): post-entry first-passage hazards from dense pseudo-entries.
29. **CB — CONTAGION-MAE** (masked autoencoders, co-movement reconstruction, Deep SAD): group-masked cross-asset fingerprint.
30. **CC — SOFT-SCORECARD** (decision-focused learning, soft sorting, Gumbel-softmax): policy trained through a differentiable yearly scorecard.
31. **CD — ANALOG-ATTENTION** (X-Trend, retrieval, neural processes): episodic attention over counterfactual action outcomes.
32. **CE — NEURAL-GAIN FILTER** (KalmanNet, IMM switching filters): learned gain and switching hazard for sector drift regimes.
33. **CF — TAIL-ATLAS** (EQRN / neural EVT, conformal risk control): calibrated breach probability of the further fall.
34. **CG — SLIDE-PRIOR PFN** (TabPFN, ForecastPFN, prior-fitted networks): in-context slide detector with a separability posterior.
    *(28-34 done as CA-CG: docs/70 review, docs/71 results. None passed; CB Deep SAD held the floor in every year with 6/7/8 +5% months.)*
35. **DA — KELLY-LEDGER** (risk-constrained Kelly, test supermartingales, Ville): monthly-reset admission rule for fixed stakes with a floor-gap check.
36. **DB — BUDGETED TWO-ENTRY STOPPING** (regime-switching optimal stopping, Longstaff-Schwartz, Wonham/HMM filter): add-stake-2 / exit decisions under a floor penalty.
37. **DC — SIGNATURE TYPICALITY** (rough paths, signature MMD regime detection, conformal anomaly detection): veto by how unlike earlier winners the joint path looks.
38. **DD — ENERGY-BLOCK GEOMETRY** (Forman-Ricci curvature, O-information, RMT cleaning): sector decoupling and redundancy during sessions 1-2.
39. **DE — FAIR-WIN-RATE CERTIFICATE** (first-passage theory, regime-switching jump diffusion, isotonic calibration): stake count from P_ML minus a no-skill P_fair.
40. **DF — CO-EXCEEDANCE HAWKES** (multivariate/marked Hawkes, ETAS, co-exceedance contagion): slide-hazard veto or hazard-decay delay of stake 2.
41. **DG — ROBUST SATISFICING** (Long-Sim-Zhou satisficing, contextual scenarios, Clopper-Pearson + Holm certificates): least fragile certified action.
    *(35-41 done as DA-DG: docs/73 review (216 verified papers), docs/74 results. None passed; DC held the floor in every year with P4 0.680 above Z10's 0.645 but failed gate A in 2022 and gates C, D, F. Runs 44-45 (docs/75): DC +1.09%, a false exit in August 2024; DF = Z10.)*

The project's limits still apply to every new model:

- The test years have been used 45 times and cannot confirm anything new.
- Every family counts toward the deflated Sharpe ratio.
- The pre-registered forward test (Stage 35) is the only clean evidence left.
