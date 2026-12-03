# Seven new deep-learning designs: CA to CG (Stage 75, 2026-12-03)

The owner asked for seven new deep-learning models, each aimed at all four goals, with meaningful methodological
contributions:

- two designs from one research perspective;
- two from a substantially different perspective;
- three hybrids.

The research review and the full designs are in docs/70. All seven were built, run on 2020–2023 only, and gated.

**Result: none passed.** The best chance of a passing training year among the 56 settings was 0.65. That is exactly
what model Z already achieves with 10% stops on the same months ("Z10", 0.645), so no design improved on its own
baseline.

The models split the same way as the RL designs (docs/66, docs/68). Those that protected July 2021 lost months of +5%,
and those that kept the months of +5% lost July 2021:

- **M2 CONTAGION-MAE (CB), Deep SAD head on group masks, deciding at the session-1 close:**
  - **every month within −10% in all three years**;
  - July 2021 at −2.1% instead of −20%;
  - +2.16% a trade, 83.3% winners, months of +5% 6 / 7 / 8, deflated Sharpe 0.75.

  This is the best floor-holding result of any learned (RL or deep) model so far. It still had one spare month too few
  (gate A), five exits sold recoverable dips, and its chance of a passing year was 0.53.
- **M3 SOFT-SCORECARD (CC), trained on real events, full objective:**
  - +2.71% a trade, 91.7% winners, floor held in every year (worst −10.0%);
  - but it played safe structures through all of 2021, with 0 months of +5% that year;
  - gate B passed, deflated Sharpe 0.83.
- **M4 ANALOG-ATTENTION (CD)** and **M6 TAIL-ATLAS (CF)** held the floor in all 16 settings. M4 did it by choosing one
  guarded stake; M6 by exiting in most months. Their chances of a passing year were 0.10 at best.
- **M1 PEH-NET (CA)**, **M5 NEURAL-GAIN FILTER (CE)** and **M7 SLIDE-PRIOR PFN (CG)** kept the months of +5% (best
  0.58, 0.63 and 0.65), but none of their settings flagged July 2021 (−20%).
- **M7's separability posterior:** the probability it gives that slides are separable early (ρ > 0.3):
  - about **0.1** whenever its context included the dense pseudo-entries;
  - 0.1–0.26 in 2021 with real signal events as context;
  - 0.5–0.84 only in 2022, after July 2021 had entered the context, falling back to 0.26–0.58 by late 2023.

  This is the project's first model-based statement on the question. It agrees with the dip audit (docs/65): on the
  dense data, slides do not look separable at day 2.

Training years only. The data copies were cut at 2023-12-29 and deleted afterwards. No test-year run was made; the
count stays at 39.

- Code: `src/stage75_dl_lib.py` (shared layer) and `src/stage75_deep_designs.py`.
- Results: `results/experiments/stage75_deep_designs.json`.

## What was built (and how it differs from docs/70)

**Shared layer:**

- **Panel:** the 26-symbol 30-minute panel, with returns divided by a trailing 20-session volatility profile for each
  time of day.
- **Trade walker:** a vectorised 5-minute walker for every stake.
- **Pseudo-entries:** about 4,600 on the six producers, plus about 5,400 on 14 related symbols. Each has
  full-information outcomes for five structures:
  - A0: model Z's two stakes with 10% stops;
  - A1: stake 1 only;
  - A2: stake 1 with a breakeven stop after +1.5%;
  - A3: the dip ladder with 10% stops;
  - A4: a 2.6% target.
- **Real events:** 163 real signal events for each buy pattern.
- **Slide label:** the median of the other five producers falls a further 2.5 daily standard deviations by session 6.

**Validation rules:**

- Strict walk-forward. The dense models (M1, M2, M5, M6, M7) refit every half year: 2021-01, 2021-07, 2022-01,
  2022-07, 2023-01 and 2023-07. The decision models (M3, M4) refit every year.
- Each refit uses only labels resolved before it.
- Exit thresholds come from a false-alarm budget (4% or 8%) over "good dips": earlier real signals whose Z10 month made
  +5%. For M6 the threshold is the stricter of that budget and conformal risk control at α.

**Simplifications against docs/70**, chosen to fit two CPU cores:

- 30-minute streams instead of 5-minute;
- a GRU instead of the LRU, which docs/70 lists as an ablation;
- daily instead of 5-minute resolution for M5's second setting;
- semi-annual instead of quarterly refits;
- decisions at 30-minute closes;
- M3 and M4 decide at the signal close rather than at session 1.

The Mac's GPU could not be used: the bridge to the Mac is a Linux sandbox with no access to it.

| Model | As built | Settings (8 each) |
|---|---|---|
| CA (M1) PEH-NET | Two GRUs read the last two sessions of 30-minute returns for 26 symbols and 20 days of daily returns. With a position vector, they output competing first-passage hazards (target first / stop first / neither, for each of the next 6 sessions) plus a slide probability. Trained on about 20,000 pseudo-entry checkpoints; 3-seed ensemble | score {stop-first incidence, slide probability} × points {session-1 and session-2 closes, every 30-minute bar to midday of session 3} × budget {4%, 8%} |
| CB (M2) CONTAGION-MAE | An autoencoder over one session of 26-symbol 30-minute returns, trained to reconstruct a hidden group (producers, sector funds, oil, downstream, market) or random cells. Each group's reconstruction residual over the last 3 hours forms a fingerprint, scored by Ledoit-Wolf Mahalanobis distance (only when producers and sector are below their reconstruction) or by a Deep SAD head that uses slide labels | masking {group, random} × points {session-1 close; also session-2 close} × head {Mahalanobis, Deep SAD} |
| CC (M3) SOFT-SCORECARD | A policy network on 32 features at the signal close picks a structure (A0–A4; plus skip or fallback entries in months with no signal). It is trained by gradient through a smooth yearly scorecard over simulated years, using Gumbel-softmax actions | menu {base, + fallback} × objective {all four goals, goal 4 only} × training months {real events with pseudo cold start, pseudo-entries only} |
| CD (M4) ANALOG-ATTENTION | Cross-attention from the new signal to K earlier entries, whose values carry the counterfactual outcomes of all five structures. It picks the best predicted structure, and buys stake 1 only when the attention entropy is in the top 10% | pool {producers, + 14 related symbols} × K {64, 256} × λ {0 predict, 1 joint decision loss} |
| CE (M5) NEURAL-GAIN FILTER | Two regimes (normal, slide) of sector drift on the producers' median return. A small network sets each regime's Kalman-style gain from covariates (XLE, USO, SPY, VIXY, HYG). The switching hazard comes from a GRU or is constant. Trained on 1- and 3-session predictive likelihood | resolution {30-minute, daily} × hazard {GRU, constant} × supervision {likelihood, + weak slide labels} |
| CF (M6) TAIL-ATLAS | A neural 90% quantile plus a generalised-Pareto tail of the further fall by session 6, giving P(the fall breaks the floor). Calibrated monthly by conformal risk control on earlier real events | loss {asset, producer median} × representation {PEH-NET encoder, MLP on hand features} × α {0.08, 0.15} |
| CG (M7) SLIDE-PRIOR PFN | A small transformer meta-trained only on 1,500 batches of simulated tasks (heavy-tailed correlated features; slides shifted by 3ρ). It reads real context in-context and returns P(slide) for the new signal, plus P(ρ > 0.3) | ρ prior {uniform, sceptical Beta(1,3)} × slide share {empirical, ×2} × context {real events, + pseudo-entries} |

Trials counted: the ledger, plus the loop (512), plus 8 for each family.

## Result (2021–2023; best setting of each, by chance of a passing year)

| Model | Profit / trade | Win rate | Months of +5% | Worst months | July 2021 | P(all four) | Months vs Z10 (better / worse) |
|---|---|---|---|---|---|---|---|
| Z10 (Z with 10% stops, reference) | 2.38% | 94.4% | 7 / 9 / 9 | −20 / +6 / +6 | −20% | 0.645 | — |
| CA PEH-NET (stop-first, c2c3, 4%) | 1.94% | 87.0% | 7 / 8 / 8 | −20 / −3.3 / −7.9 | −20% | 0.58 | 0 / 2 |
| CB CONTAGION-MAE (Mahalanobis, group, c2c3) | 2.26% | 90.7% | 7 / 9 / 8 | −20 / +6 / −0.7 | −20% | 0.63 | 0 / 1 |
| **CB (Deep SAD, group, session-1 close)** | **2.16%** | 83.3% | 6 / 7 / 8 | **−7.0 / −3.3 / −4.1** | **−2.1%** | 0.53 | 1 / 4 |
| CC SOFT-SCORECARD (pseudo months) | 2.06% | 92.0% | 7 / 9 / 8 | −38.9 / +5.2 / −1.0 | −38.9% | 0.63 | 0 / 1 |
| **CC (real events, full objective)** | **2.71%** | 91.7% | 0 / 9 / 9 | **−10.0 / +6 / +6** | −10.0% | 0.42 | 1 / 7 |
| CD ANALOG-ATTENTION (best) | 2.57% | 88.0% | 3 / 8 / 1 | −10 / 0 / 0 | −10% | 0.10 | 1 / 13 |
| CE NEURAL-GAIN FILTER (30-min, constant hazard) | 2.21% | 90.7% | 7 / 8 / 9 | −20 / −3.3 / +6 | −20% | 0.63 | 0 / 1 |
| CF TAIL-ATLAS (best) | 0.70% | 61.1% | 2 / 3 / 4 | −2.1 / −5.9 / −6.1 | −2.1% | 0.00 | 1 / 16 |
| CG SLIDE-PRIOR PFN (best = never fired) | 2.38% | 94.4% | 7 / 9 / 9 | −20 / +6 / +6 | −20% | 0.645 | 0 / 0 |

Overfitting probability (PBO) by family:

| CA | CB | CC | CD | CE | CF | CG |
|---|---|---|---|---|---|---|
| 0.57 | 0.50 | 0.46 | 0.74 | 0.63 | 0.13 | 0.80 |

No setting reached a deflated Sharpe ratio of 0.95; the best was CC at 0.83. No family passed gate A.

## Why each design failed

- **CA:** the competing-risk network fired on ordinary dips at least as often as on slides. With the threshold set so
  that only 4% of good dips trigger an exit, July 2021's scores stayed below it. Bar-level decisions added false alarms
  without catching the slide.
- **CB:** among the detectors built to fire rarely (CA, CB, CE, CG), the Deep SAD head was the only score that ranked
  July 2021 above the 96th percentile of good dips at the session-1 close. It caught July 2021 and four other months (May 2021, January 2022, May 2022, July 2023), most
  of which would have recovered. The Mahalanobis head never ranked July 2021 above the threshold.
- **CC:**
  - The policy learned the dip ladder (A3) for about half the signals and the guarded stake (A2) for about a third.
  - With the real-event pool almost empty in January 2021, the cold-start policy chose safe structures all year, which
    gave the floor but no months of +5% in 2021.
  - Trained on pseudo-entry months it chose the ladder, and July 2021 lost −39%.
  - Fallback entries in months with no signal added months of +5% (10 in 2022), but also a −20% or −40% month in 2022.
- **CD:** retrieval favoured the guarded stake, whose average counterfactual outcome is good but rarely reaches +5% in a
  month.
- **CE:** the filter's slide probability rose with every sector dip. July 2021 was not more extreme than the good dips
  it was compared with. Adding weak slide labels made no difference, and the constant hazard did better than the
  learned one (0.63 against 0.46).
- **CF:** the generalised-Pareto tail made P(breach) high in many months, and conformal risk control lowered the
  threshold further.
- **CG:** see the separability posterior above. The PFN in effect learned that real slides look like noise, so it
  almost never fired.

## What this adds

- **Seven deep-learning designs are tested.** The models from AH onward now number 50 designs, and the trial count is
  568. Each design is tagged as a new design on the research-phase page.
- **There is a model-based estimate that slides are not separable early.** M7 put the chance at about 0.1 on the dense
  data.
- **The best floor-holding learned model is CB (Deep SAD).** It keeps 6–8 months of +5% while holding the floor in
  every year, but still falls short of gate A. It shows that a group-masked cross-asset fingerprint carries some
  information about July 2021, at the cost of five false alarms in three years.
- The conclusion stands: on this sector's signals, protecting the floor costs the months of +5%. The owner's options
  are unchanged: new data from unrelated sectors, a change to goal 4, or the forward test, where BM could be added by
  an addendum.
