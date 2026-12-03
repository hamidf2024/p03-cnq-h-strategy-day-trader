# Five designs from the latest-RL review: BT to BX (Stage 73, 2026-12-03)

The owner asked for five more RL methods, built from a deep review of the latest RL research (docs/67). The five were
built, run on 2020–2023 only, and gated:

- **BT SCORECARD-ES:** CMA-ES on the yearly goal-4 score.
- **BU PRIOR-ENSEMBLE:** a randomized-prior bootstrap ensemble.
- **BV CONFORMAL-DIAL:** conformal decision theory with conformal risk control.
- **BW ESPER-CLONE:** outcome-conditioned cloning with cluster-average labels.
- **BX DPT-YEAR:** a decision-pretrained in-context policy.

**Result: none passed.** No design met all four goals in all three training years, and none kept July 2021 inside the
−10% floor while keeping the months of +5%.

The research report predicted this from the dip audit (docs/65): by session 2, July 2021 looks like the dips that
recovered. The run shows the same trade-off from five more angles:

- **The designs that held the floor in every year (BU and BV, all 16 settings)** traded one stake in almost every
  month. One stake can make at most +3% a month, so months of +5% fell to 0–4 a year and P(all four) fell to
  0–0.013.
- **The designs that kept the months of +5% (BT2, BW and BX)** lost −20% in July 2021, because they traded two stakes
  there. Their best P(all four) values were 0.586, 0.602 and 0.470. All are below model BM's 0.618 and all fail gate A.
- **BT as specified had a broken simulator** (explained below). It was re-run once, as BT2, on a corrected simulator
  with a fixed family of 8 settings. Both runs are counted.

Training years only. The data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made, so the
count stays at 36. Trials: the ledger, plus the loop (464, or 504 for BT2), plus 48 settings.

- Code: `src/stage73_latest_rl_designs.py` and `src/stage73b_scorecard_es_event_sim.py`.
- Results: `results/experiments/stage73_latest_rl_designs.json` and `results/experiments/stage73b_scorecard_es_event_sim.json`.

## What was built

**Rules shared by all five designs:**

- Every stake carries a stop of 10% or less, so one stopped stake cannot breach the floor by itself.
- Every model used in a month was fitted only on events and outcomes resolved before that month. The simulator for a
  year uses only data before that year.
- July 2021 is a strict test.

**The pooled event bank** holds model Z's signals on the six oil names: 167 events (52 in 2021, 59 in 2022, 56 in
2023). Each event has its full-information outcome on the real 5-minute bars for each stake mode:

- stake 1;
- the second buy at 10:00;
- a second buy at the session-1 close;
- a session-1-close buy with a budget stop;
- 3% and 6% dip limit buys, with and without budget stops.

| Design | As built | Settings |
|---|---|---|
| BT SCORECARD-ES | CMA-ES (population 8, 25 generations) searches a rule with 5 or 7 parameters: stake-1 stop 6–10%, stake-2 stop 3–10%, stake-2 timing (session 1 or 2), dip offset 0–3%, target 2.5–4%, and in the conditional family a month budget B of 6–10% plus a sector confirmation of −6 to −2%. Fitness is the 20th percentile (q20), across 4 simulator draws, of P(a year passes) from 300 simulated years; or mean − 2 × P(breach year). The rule is refitted for each year and frozen, then applied on the real tapes | fitness {q20, mean−2·breach} × family {structural, conditional} × slide prior {×1, ×2} (8) |
| BT2 (correction) | As BT, but on an event-anchored simulator: each simulated month starts the day after a real pooled Z signal dated before the year, then continues as a stationary bootstrap with block length L. There is no slide layer. 2021 has no earlier signals, so it uses the cold-start rule (Z with 10% stops) | fitness × family × L {10, 30} (8) |
| BU PRIOR-ENSEMBLE | 30 gradient-boosted regressors, each bootstrapped by month clusters, each with a fixed random-prior network scaled by β. They are trained on pooled events resolved before the month. Stake 2 is added at the session-1 close only if the pessimistic estimate (REDQ pair-minimum or 10th percentile) is above 0 and the ensemble spread is below its training 90th percentile. Optionally, everything exits at the session-2 close if the 10th percentile of the month total is below −10% | checkpoints {s1, s1+s2} × pessimism {REDQ, p10} × β {0, 1} (8) |
| BV CONFORMAL-DIAL | Aggressiveness dial a on the ladder P1 → a1 (dip stake with budget stop) → a2 (session-1 stake with budget stop) → Z10 → LAD10. Update a ← a + η(ε − ℓ)·4, with ℓ = clip(−month/10, 0, 1). Each January the dial starts at 0 or at the conformal-risk-control level from pooled earlier months (worst of six names, α = 1/12) | ε {0.10, 0.20} × η {0.05, 0.15} × init {safe, CRC} (8) |
| BW ESPER-CLONE | Earlier pooled events are clustered by k-means on the state. For each cluster the mode is chosen from {P1, Z10, S1C, LAD10} by the lower bound of P(+5%) − λ × the upper bound of P(breach), using cluster-average outcomes, not each event's own luck. A multinomial logistic policy then clones the choice | k {4, 8} × features {signal close, + session 1} × λ {2, 10} (8) |
| BX DPT-YEAR | A meta-trained in-context policy: an MLP over a summary of in-year history by action (counts and category shares), plus months left, +5% months still needed and losing tokens left. It is trained on 250 simulated signal-years × 12 months per year, labelled by the exact year dynamic program. The transformer is replaced by an MLP, which RvS shows is equivalent at this scale | context {6, 24} × prior width {1.0, 1.5} × actions {profiles, + session-1 exit} (8) |

## Result (2021–2023)

These are the best settings by P(all four). Model Z's P(all four) is 0.562 and model BM's is 0.618.

| Design (best setting) | Profit / trade | Win rate | Months of +5% | Worst months | July 2021 | P(all four) | Gates |
|---|---|---|---|---|---|---|---|
| BT (conditional, q20) | 1.49% | 82.0% | 3 / 6 / 4 | −9.4 / −14.6 / −8.4 | −9.4% | 0.082 | none |
| BT2 (structural or conditional, q20) | 1.61–1.66% | 91.1% | 7 / 8 / 9 | −20.0 / −7.2 / −7.5 | −20.0% | **0.586** | E |
| BU (β 1, s1, REDQ) | 2.72% | 97.1% | 0 / 3 / 3 | −10.0 / +3.0 / +3.0 | −10.0% | 0.0005 | none |
| BV (ε 0.20, η 0.15) | 2.82% | 97.2% | 0 / 4 / 4 | −10.0 / +3.0 / +3.0 | −10.0% | 0.013 | B |
| BW (signal, k 4, λ 2) | 2.38% | 94.4% | 5 / 9 / 10 | −20.0 / +6.0 / +6.0 | −20.0% | **0.602** | E |
| BX (exit, context 24) | 2.23% | 93.2% | 1 / 9 / 10 | −20.0 / +6.0 / +6.0 | −20.0% | 0.470 | none |
| Z with 10% stops (reference, not a model) | — | — | 26 months in all | July 2021 −20.0 | −20.0% | 0.655 | — |

Overfitting checks (PBO): BT 0.70, BT2 0.14, BU 0.14, BV 0.14, BW 0.03, BX 0.36. No setting had a deflated Sharpe
ratio of 0.95 or more.

## Why each design failed

**BT: the specified simulator was miscalibrated.** The P(year passes) fitness was 0 for every rule, including Z with
10% stops, so CMA-ES searched a flat surface. There were two causes:

1. The bootstrap started on random days. On random days the simulated stake was stopped in about 20% of months,
   against about 5% on real signals.
2. The slide definition in docs/67 (XLE down 6% or more within 2–6 sessions) fires about 0.75 times a month in
   2020–2023, and the bootstrap already contains those slides. The layer therefore double-counted them, and the
   posterior rate hit its 0.5 cap. That is also why the ×2 prior changed nothing.

**BT2 fixed the simulator, but the evidence it learns from is the six names together.** On pooled signals, Z with 10%
stops breaches the floor in 17–20% of simulated months, so even the best rule has a simulated P(year passes) of only
0.07–0.15. On the real CNQ tapes the frozen rules reach 0.586, which is above Z (gate E) but below BM. 2021 had to use
the cold-start rule, so July 2021 stays at −20%.

**BU never saw July 2021.** The first ensemble decision came in August 2021, when enough pooled events had resolved,
so July traded stake 1 only (−10%). Later, the pessimistic gate added stake 2 in only 34 of 184 decisions. Months of
+5% collapsed (0–4 a year). The floor held in every setting.

**BV's dial almost never left the safe end.** With ε = 0.10–0.20, the dial only moves up after months with no loss,
and it moves down sharply after any loss, so most months traded one stake. The CRC start made no difference: no level
above 0 met α = 1/12 on pooled earlier months. The floor held, but the goal of months of +5% was lost.

**BW chose the same mode in July 2021 as in its winning months** (Z10 or LAD10). This hits the design's own kill rule.
Cluster-average outcomes see no difference before the fact, which repeats the dip audit's finding. The best setting
was close to BM (0.602) and lost only 2 months against Z with 10% stops.

**BX learned to skip 2021.** The simulated years it was meta-trained on (the miscalibrated simulator) made two-stake
months look dangerous early in the history, so it skipped almost every 2021 month (1 month of +5%). In 2022–2023 it
learned two stakes and matched Z. The prior-width axis made no difference.

## What this adds

- **Five more RL methods tested; the RL count is now 18**:
  - earlier: PPO, Hedge, Thompson, AV, BK, BL, BM, BN, BO–BS;
  - this stage: BT–BX.

  The models from AH onward now number 43 new designs.
- **There is one more independent confirmation that the floor and the +5% goal conflict on CNQ.** Every setting that
  held July 2021 inside −10% lost the months of +5%. Every setting that kept the months of +5% lost −20% in July 2021.
- **A methods lesson:** a simulator for a signal-based strategy must start on signal days. A slide layer must not
  double-count events the bootstrap already contains.
- BM (0.618) remains the closest model, and it also fails the floor. The open decisions still belong to the owner:
  new sector data, a change to goal 4, or the pre-registered forward test.
