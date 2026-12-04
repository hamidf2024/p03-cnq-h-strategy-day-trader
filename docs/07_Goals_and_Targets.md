# Goals & Targets

*Added 2026-11-23, at the owner's direction ("define target and goals for this
project; first target and goal is developing a model/method which can have 1%
gross per day"). This document sits alongside `00_Project_Charter.docx` (the
project's original objective and priority order) and `01_Phases_of_Development.docx`
(the stage-by-stage roadmap) rather than replacing them: the charter's priority
order is kept below as a guardrail, and this file adds the first concrete,
numeric performance target the project is now aimed at.*

## Update 2026-11-23: three goal ladders (current goals)

The owner replaced the single target with three goals, each with three levels,
and asked for dollar figures on $1,000 per trade instead of $100. They are
recorded in `00_Project_Charter.docx` ("Performance Goals") and scored by
`src/goals_scorecard.py`.

| Goal | Level 1 | Level 2 | Level 3 |
|---|---|---|---|
| **G**: average gross % per trade | G1: 1% | G2: 2% | G3: more than 3% |
| **WR**: win rate | WR1: 50% | WR2: 65% | WR3: more than 75% |
| **S**: months per year in which the average gross % per trade is above 1% | S1: 8 of 12 | S2: 10 of 12 | S3: 12 of 12 |
| **GM**: months per year whose trades add up to 5% or more (added 2026-11-23) | GM1: 8 of 12 | GM2: 10 of 12 | GM3: 12 of 12 |

**Definitions used for scoring.** All on the blind years 2024-01-02 to
2026-11-18, with the configuration each method froze in its own stage.

- G: profit per share / entry price x 100, before costs, averaged over trades.
  On $1,000 per trade, G1 = $10, G2 = $20, G3 = more than $30 per trade.
- WR: wins / (wins + losses). A trade within half a cent per share of zero is
  a scratch and is left out (the project's convention since V1). The share of
  all trades that made money is given in brackets.
- S: a month counts when the average gross % per trade of the trades opened
  in it is above 1%. A month with no trade does not count. A level must hold
  in every year; 2026 has 11 months and is judged on the same fraction.
  *Corrected 2026-11-23:* the first scoring counted months whose summed gross
  % was above 1%. The owner confirmed the test is the average per trade
  within the month, and everything below uses that.
- GM (fourth goal, added by the owner 2026-11-23): a month counts when the
  gross % of the trades opened in it add up to 5% or more, $50 or more at
  $1,000 per trade. The owner confirmed the reading with an example: +4%,
  +4% and -2% make +6% and the month counts. Counted per year like S.
- Losing months (owner, 2026-12-02, FOURTH and current form): a year counts
  toward a GM level only if it has at most TWO negative months and each of them
  is no worse than -10% (-10.0% itself is allowed; a month with no trades is not
  negative). Example confirmed by the owner: 8 months at +8%, 2 at +1%, and
  losing months of -9% and -6% make GM1; a year with three losing months does
  not. Third form (2026-11-24 to 2026-12-02): two negative months, each no
  worse than -3%. Examples confirmed by the owner: 8 months at +8%, 2 at +1%, 1 at
  -2% and 1 at -2.9% make GM1; the same year with one losing month at -3.5%
  does not; a year with three losing months of -0.5% does not. A year that
  breaks the rule counts as zero months, for the level and for the
  overall-progress ranking. Earlier forms the same day allowed no negative
  month, then one of no more than -2%. The first form was it was
  asked for after the owner saw that model O's 8 and 10 qualifying months
  came with year totals of only +2.9% and +17.9%, because two months of -30%
  cancel almost eight months of +8%.
- After costs: 1 cent per share for the round trip, about $0.28 on a $1,000
  trade.

### Risk rule set by the owner, 2026-11-23: worst trade within 5% (strict) and 15% (wide)

The owner first set a 5% limit on the loss of any single trade, then asked for
5% and 15% to be considered together. Every model must carry a stop. A
model's levels count, and it is ranked, only inside the 15% limit; each model
is also marked as inside or outside the 5% limit. A model keeps a limit if it
has a stop at that level or tighter by design, or if its worst test trade was
within it. A gap through the stop can still make one loss somewhat larger;
the worst trade is reported. Reason: WR and S count how often trades win, not
how much the losers lose, and model J reached all three levels with no stop
and losses of up to 17%.

### Scorecard, blind 2024-2026, $1,000 per trade (four goals, two loss limits)

Months are listed as 2024 / 2025 / 2026 (2026 has 11 months).

| Rank | Model | Trades | G: avg gross %/trade | WR | S: months averaging above 1% per trade | GM: months totalling 5% or more | Negative months (a GM level allows two, each no worse than -10%) | Levels | Worst trade and limit kept | $ per trade after 1 cent |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | M. One-a-month, 15% stop | 35 | +1.85% | 88.6% | 10 / 12 / 9 | 0 / 1 / 0 | 2 / 0 / 2 | G1 WR3 S1 GM0 | -15.7%, within 15% | +$18.18 |
| 2 | U. Meta-labelled campaign | 48 | +1.56% | 81.2% | 5 / 8 / 6 | 4 / 8 / 5 | 2 / 0 / 3 | G1 WR3 S0 GM0 | -15.3%, within 15% | +$15.31 |
| 3 | T. Wavelet-feature campaign | 58 | +1.48% | 82.8% | 5 / 10 / 7 | 4 / 10 / 7 | 3 / 1 / 3 | G1 WR3 S0 GM0 | -16.6%, within 15% | +$14.53 |
| 4 | O. One-a-month, two buys | 70 | +0.23% | 78.6% | 9 / 10 / 8 | 8 / 10 / 8 | 3 / 2 / 3 | G0 WR3 S1 GM0 | -15.1%, within 15% | +$1.97 |
| 5 | P. Dip-timed campaign | 70 | -0.21% | 80.0% | 7 / 10 / 10 | 7 / 10 / 10 | 5 / 2 / 1 | G0 WR3 S0 GM0 | -15.0%, within 15% | -$2.34 |
| 6 | E. Peer-Fusion GBM | 39 | +1.41% | 60.5% | 6 / 4 / 4 | 3 / 2 / 2 | 4 / 3 / 2 | G1 WR1 S0 GM0 | -7.1%, within 15% | +$13.77 |
| 7 | N. Two-a-month campaign | 68 | +0.74% | 70.6% | 6 / 8 / 5 | 6 / 8 / 5 | 5 / 3 / 6 | G0 WR2 S0 GM0 | -15.7%, within 15% | +$7.10 |
| 8 | K. One-a-month, 5% stop | 35 | +0.02% | 71.4% | 8 / 10 / 7 | 0 / 0 / 0 | 4 / 2 / 4 | G0 WR2 S0 GM0 | -5.4%, within 5% | -$0.12 |
| 9 | L. Peer-Fusion GBM, 5% stop | 39 | +1.05% | 60.5% | 6 / 4 / 3 | 3 / 3 / 1 | 4 / 3 / 3 | G1 WR1 S0 GM0 | -5.0%, within 5% | +$10.17 |
| 10 | H. Peer-Fusion, target and stop | 38 | +0.85% | 55.3% | 6 / 3 / 2 | 3 / 3 / 1 | 3 / 3 / 2 | G0 WR1 S0 GM0 | -5.0%, within 5% | +$8.22 |
| 11 | G. Fusion ensemble | 38 | +0.81% | 56.8% | 1 / 3 / 3 | 1 / 3 / 2 | 3 / 2 / 3 | G0 WR1 S0 GM0 | -7.5%, within 15% | +$7.85 |
| 12 | V. CNQ against its sector (hedged) | 131 | +0.50% | 61.8% | 3 / 4 / 4 | 3 / 3 / 2 | 3 / 3 / 4 | G0 WR1 S0 GM0 | -3.5%, within 5% | +$4.66 |
| 13 | C. Transformer probe | 51 | +0.64% | 51.0% | 3 / 3 / 5 | 1 / 2 / 4 | 5 / 4 / 3 | G0 WR1 S0 GM0 | -7.3%, within 15% | +$6.09 |
| 14 | B. Field-Fusion GBM | 25 | +0.99% | 48.0% | 3 / 2 / 2 | 1 / 0 / 1 | 1 / 3 / 3 | G0 WR0 S0 GM0 | -7.3%, within 15% | +$9.65 |
| 15 | F. Peer-and-oil spring | 56 | +0.43% | 50.9% | 3 / 6 / 4 | 1 / 3 / 3 | 7 / 4 / 4 | G0 WR1 S0 GM0 | -8.0%, within 15% | +$4.04 |
| 16 | D. Fusion gate | 19 | +0.52% | 55.6% | 4 / 2 / 2 | 1 / 0 / 1 | 1 / 2 / 3 | G0 WR1 S0 GM0 | -7.7%, within 15% | +$4.88 |
| 17 | Rule OR Model | 3,890 | +0.02% | 59.9% | 0 / 0 / 0 | 0 / 1 / 4 | 2 / 2 / 1 | G0 WR1 S0 GM0 | -0.6%, within 5% | -$0.10 |
| 18 | V7.1 percent-scaled | 1,411 | +0.02% | 70.2% | 0 / 0 / 0 | 0 / 1 / 0 | 5 / 4 / 4 | G0 WR2 S0 GM0 | -2.0%, within 5% | -$0.08 |
| 19 | V7 | 1,834 | +0.02% | 59.9% | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 4 / 3 | G0 WR1 S0 GM0 | -0.6%, within 5% | -$0.10 |
| 20 | V7.1 | 1,597 | +0.02% | 59.4% | 0 / 0 / 0 | 0 / 0 / 0 | 4 / 4 / 4 | G0 WR1 S0 GM0 | -0.6%, within 5% | -$0.08 |
| 21 | A. Spring-release | 21 | -0.70% | 40.0% | 4 / 1 / 2 | 1 / 0 / 1 | 1 / 3 / 5 | G0 WR0 S0 GM0 | -9.9%, within 15% | -$7.32 |
| 22 | V6 | 1,794 | +0.02% | 56.2% | 0 / 0 / 0 | 0 / 0 / 0 | 5 / 4 / 3 | G0 WR1 S0 GM0 | -0.6%, within 5% | -$0.13 |
| 23 | V5 | 2,284 | +0.01% | 55.0% | 0 / 0 / 0 | 0 / 0 / 1 | 4 / 4 / 4 | G0 WR1 S0 GM0 | -0.6%, within 5% | -$0.18 |
| 24 | V4 | 2,188 | +0.01% | 49.3% | 0 / 0 / 0 | 0 / 1 / 1 | 4 / 4 / 6 | G0 WR0 S0 GM0 | -0.6%, within 5% | -$0.16 |
| 25 | V3 | 2,741 | +0.01% | 49.3% | 0 / 0 / 0 | 0 / 1 / 1 | 3 / 4 / 5 | G0 WR0 S0 GM0 | -0.6%, within 5% | -$0.16 |
| 26 | V2 | 2,124 | +0.01% | 49.1% | 0 / 0 / 0 | 0 / 0 / 0 | 3 / 5 / 6 | G0 WR0 S0 GM0 | -0.6%, within 5% | -$0.18 |
| 27 | V1 | 1,654 | +0.02% | 38.0% | 0 / 0 / 0 | 0 / 1 / 0 | 3 / 6 / 5 | G0 WR0 S0 GM0 | -0.6%, within 5% | -$0.13 |
| 28 | Donchian swing, long+short | 17 | -1.59% | 18.8% | 2 / 0 / 1 | 0 / 0 / 1 | 3 / 6 / 3 | G0 WR0 S0 GM0 | -7.2%, within 15% | -$16.16 |
| not ranked | Donchian swing, long-only | 9 | -0.05% | 22.2% | 1 / 0 / 1 | 1 / 0 / 1 | 1 / 4 / 2 | G0 WR0 S0 GM0 | -5.0%, within 5% | -$0.75 |
| not ranked | I. First-passage campaign | 78 | +0.59% | 84.6% | 6 / 7 / 9 | 3 / 1 / 4 | 3 / 2 / 2 | G0 WR3 S0 GM0 | -17.3%, OVER 15% | +$5.65 |
| not ranked | J. One-a-month campaign | 35 | +2.24% | 88.6% | 10 / 12 / 9 | 0 / 1 / 0 | 2 / 0 / 2 | G2 WR3 S1 GM0 | -17.3%, OVER 15% | +$22.14 |

**Attempt at level 1 on all four goals (model N, 2026-11-23).** Two trades a
month (one in each half), +6% target, 15% stop, 60-day limit; chosen on
2021-2023 with the test years removed from the data, where it reached level 1
on all four goals in every year (G +2.60%, WR 79.7%, S 8 / 8 / 8, GM 8 / 8 / 7
of 10). On 2024-2026, one run: 68 trades, **+0.74% per trade, 70.6% win rate,
S 6 / 8 / 5, GM 6 / 8 / 5**; 12 trades stopped at 15%; year totals +14.9%,
+55.4%, -20.0%; up to five trades open at once. It reaches WR2 only. Level 1
on all four goals is not reached. This was the twentieth walk-forward model
run on 2024-2026.

**Stricter gate and a search with no test run (2026-11-23).** After N, a new
model must pass its training-years gate with a margin of at least one month
on S and GM in every year, and the same rule must hold on the five peer
stocks. 112 settings of a monthly campaign with a second, later entry were
tested on 2021-2023 with the test years removed: none passed, so nothing was
run on 2024-2026 (still twenty looks). The one arrangement that passes is two
$1,000 trades opened on the same day with model M's exit, which is model M
with double the money rather than a new model; it would lift GM only because
GM adds up trades. Whether that should count is an open question for the
owner (`docs/12`, Section 12).

**Stops from 1% to 15% (owner's request, 2026-11-23).** To find the best stop
size, 1,620 settings were tested on 2021-2023 with the test years removed:
ten stop sizes from 1% to 15%, six targets, three time limits, nine entry
patterns. The best stop is 15%, the widest allowed: with one trade a month
and a +5.5% target, G is +2.08%, the win rate 81%, S 8 / 9 / 9 and GM 8 / 9 /
9 at 15%, against +0.86%, 56%, 5 / 7 / 6 at 5% and +0.95%, 31%, 3 / 4 / 3 at
1%. No setting passed the gate, so nothing was run on 2024-2026 (`docs/12`,
Section 13).

**Model O, two buys at different times (2026-11-23): stopped at the training
gate.** With the same-time rule settled, model M's signal and exit (+4%
target, 15% stop, 60 sessions) were tested with two $1,000 buys at different
times: six fixed patterns, for example 10:00 and the close of the session
after the signal. On 2021-2023 with the test years removed, every pattern
reached level 1 on all four goals (best: G +1.85%, win rate 87.5%, S 8 / 10 /
10, GM 8 / 10 / 10 against a need of 8 / 8 / 7) and held on the peer stocks
(15 to 17 of 18 stock-years). None had the required spare month: 2021 came
in at exactly 8 of 12 for every pattern. By the gate fixed after model N, no
pattern was frozen and no run on 2024-2026 was made at that point (it was run
later at the owner's instruction; see below). `docs/12`, Section 14.

**Model P, dip-timed campaign (2026-11-23): passed the training gate by a wide
margin, failed on 2024-2026.** P waits each month for CNQ to fall 5% below its
10-day high (buying on the 15th trading day if it has not), then buys twice
the next day at 10:00 and 13:00; each buy sells at +3%, at a 15% stop or
after 60 sessions. No machine learning. On 2021-2023 with the test years
removed it had 68 trades, G +2.39%, win rate 95.6%, S and GM 11 / 11 / 10
against a need of 8 / 8 / 7, held on the peer stocks (17 of 18 stock-years)
and on late 2020, and 86 of 1,008 settings passed every part of the gate. On
2024-2026, one run, the twenty-first: 70 trades, **-0.21% per trade (95%
range -1.9% to +1.3%), win rate 80.0%, S 7 / 10 / 10, GM 7 / 10 / 10**; ten
trades stopped at 15%, all entered between May 2024 and February 2025; year
averages -3.07%, +0.76%, +1.86%. It reaches WR3 only. A +3% target with a 15%
stop needs about 83% winners to break even; P had 96% on the training years
and 80% on the test years. Entering on every day with the same exit made the
same (excess -0.05%), so waiting for a dip added nothing on the test years.
By the fixed ranking rule P is ranked first, because it has the most months
on GM and a high win rate, although it lost money; rank measures progress
toward the four goals, not profit. `docs/12`, Section 15.

**Model O run on 2024-2026 (2026-11-23): level 1 on WR, S and GM, not on G.**
The owner repeated the instruction to train on 2020-2023, test on 2024-2026
and repeat until level 1 is reached, so model O was run once although it had
not passed the stricter training gate; the run log records that. Buys at
10:00 and 13:00 of the session after model M's signal, +4% target, 15% stop,
60 sessions. Result, the twenty-second run on the test years: 70 trades,
**+0.23% per trade (95% range -1.6% to +1.9%), win rate 78.6%, S 9 / 10 / 8
of 11, GM 8 / 10 / 8 of 11**; 54 targets, 13 stops, 3 time exits; year
averages +0.12%, +0.75%, -0.23%. **It is the first model at level 1 on both
month goals (S1 and GM1, with WR3), and it misses G1.** No model reaches
level 1 on all four goals.

What O shows about model M: O buys a few hours after M on the same 35
signals. In 7 of those months M's trade reached +4% and at least one of O's
did not; in three (January 2025, February 2025, June 2026) M won on an
overnight jump and both of O's buys, made after the jump, were stopped at
15%. M has 4 stops in 35 trades, O 13 in 70. M's 88.6% win rate and +1.85%
per trade depend on its exact entry price and should be read with that in
mind.

**Model Q, trend direction (2026-11-23): stopped at the training gate.** A
version of the campaign that sells short when the trend is down (own stock,
sector fund or six-stock basket; 20 to 120 sessions) was tested on 2021-2023
with the test years removed: none of 24 settings passed, most did worse than
always buying, and the few that did better failed the late-2020 check. No run
on 2024-2026. `docs/12`, Sections 16 and 17.

**A combination that shows level 1 on all four goals, not counted
(2026-11-23).** Put together afterwards from trades already tested, model M's
buy at the close plus a second buy at 10:00 the next day shows G +1.05%, win
rate 82.9%, S 9 / 10 / 8 and GM 8 / 10 / 8 on 2024-2026. It is one of seven
arrangements of the same buys and the only one that passes; it was picked
with the answers in view, the training years chose a different arrangement
(model O), and it has no room to spare on G, S or GM. It is not recorded as a
test result and no model is recorded at level 1 on all four goals. It has
been frozen, with M, O and L, for a forward test on trades opened after
2026-11-20 (`results/experiments/forward_test_manifest.json`; `docs/12`,
Section 18).

**Stage 14, new information (2026-11-24): better forecast, gate not passed,
no test run.** Eighteen more symbols (oil curve, Brent, natural gas,
refiners, currency, market, volatility, credit) were added. On 2021-2023 with
the test years removed, the month-ahead forecast improves (rank correlation
for CNQ 0.114 to 0.166) and a campaign timed by it (model R) makes more than
the same campaign timed by the old forecast in all eight settings (+1.58%
against +0.85%). No setting passes all five parts of the gate: the closest
fails one part. Nothing was run on 2024-2026; the count stays at 22 runs.
`docs/13_Stage14_New_Information.md`.

**Goal 4, feasibility on the training years (2026-11-24).** 8,627 settings of many-trades-a-month CNQ campaigns (forecast
filters, 1-5 trades open, targets 1-4%, stops 1-15%, month-end exits, a
monthly loss budget) were scored on 2021-2023 with the test years removed,
picking and scoring on the same years (an upper bound). Under the rule of one
losing month of no more than -2%, none reaches level 1 on all four goals;
44 keep goal 4 in one year and none in two. Re-run under the current rule
(two losing months, each no worse than -3%): still none reaches all four;
55 keep goal 4 in one year and none in two. The losing months of these
designs run far beyond -3% (a stopped trade loses up to 15% at once).
Holding CNQ had three months below -2% in each of those years. No model was run on
2024-2026. `docs/13`, Section 6.

**Hedged trades (2026-11-24).** Buying CNQ and selling short its beta in a
sector fund (XLE or XOP) halves the trade's volatility but removes most of the
profit; in 3,882 settings on the training years (upper bound) none reaches
level 1 on all four goals and none keeps goal 4 for two years. The settings
that keep losing months small trade too little for eight months of +5%.
`docs/13`, Section 7.

**Stage 15, the research-list methods (2026-12-02).** Conformal prediction,
quantile forecasts, meta-labelling, hidden Markov regimes, Hawkes jumps,
wavelets, transfer entropy, a Kalman oil beta and model-predictive exits were
each scored on the training years on one shared bench with one gate (1,640
settings). None passed. Several reached level 1 on G, WR and S on the training
years, but in each case a losing month of about -30% (both buys stopped at 15%)
broke goal 4. At the owner's request the two closest were run once on
2024-2026 anyway, recorded as runs made without passing the gate (runs 23 and
24): **T, wavelet-feature campaign: 58 trades, +1.48%, 82.8%, S 5 / 10 / 7, GM
4 / 10 / 7, losing months 3 / 1 / 3 (G1, WR3); U, meta-labelled campaign: 48
trades, +1.56%, 81.2%, S 5 / 8 / 6, GM 4 / 8 / 5, losing months 2 / 0 / 3 (G1,
WR3).** Both fell short of their training results (T: +2.79%, 92.9%). U's 2025
(8 months of +5%, no losing month) is the only year of any model that meets
goal 4. Ranking now M, U, T, O, P. The pre-trained models wait for the owner to
download their weights. `docs/14`.

**Stage 16, model V (2026-12-02).** A new design: CNQ traded against the
sector fund XLE (buy CNQ, sell short a Kalman-beta amount of XLE) when CNQ has
fallen behind its sector, with 2-3% targets and stops on the hedged result. On
the training years it is the first design whose losing months stay within the
rule in every year (8 of 48 settings; e.g. +1.09% per trade, 73.4% winners,
losing months 0 / 0 / 2), but it traded in only 17 of 34 months (months of +5%:
2 / 2 / 1), and the same engine fails on all five peers. Not run on 2024-2026.
Run once on 2024-2026 anyway at the owner's request (run 25): 131 trades,
**+0.50% per trade, 61.8% winners, S 3 / 4 / 4, GM 3 / 3 / 2, losing months
3 / 3 / 4, worst month -8.8%** (WR1; rank 11). Goal 4 needs a monthly
mean-to-spread ratio of about 1.5; tested models reach about 0.3. `docs/15`.

**Stage 17, model W (2026-12-02).** Oil, sector and macro engines averaged by
rank, with a hedge switch (CNQ against XLE when the macro engine expects a weak
sector). 48 settings on the training years: none passes the gate; best +2.00%
per trade with 79-84% winners but S 3 / 6 / 7 and a worst month of -41% or
worse. Not run. By the fundamental law (annual ratio ~ IC x sqrt(independent
bets)), goal 4 needs an annual ratio near 5; one stock offers about 1-2.
`docs/16`.

**Basket of six oil stocks (Stage 19, 2026-12-02).** CNQ, SU, CVE, IMO, XOM and
CVX in one account, each on its own signals (384 settings, training years,
upper bound): 2 settings meet all four goals in one year (7 for CNQ alone), none
in two; the worst months deepen (median -40%) because the stocks stop out
together. Not helpful. `docs/17`.

**Does more data help? Second research list (Stage 20, 2026-12-02).** On the
training years, longer history gave no steady gain and pooling five more stocks
lowered CNQ's forecast quality (2023 IC 0.42 alone vs 0.26 pooled); the 2016
download was dropped. Fourteen more methods (deep sequence models, reinforcement
learning, chart-picture CNNs, symbolic regression, Gaussian processes, bandits,
change points, synthetic data, order flow; 36 forecasts and filters, goal 4 at
-10%): none passes the gate. Closest, all four goals in two of three training
years: the LSTM (5-session target, +2.01%, 93% winners) and model R with a
change-point filter (+2.13%, 94.6%). At the owner's request both were run once
on 2024-2026 without passing the gate (runs 26 and 27): **Z (regime-age
campaign) 54 trades, +1.38%, 90.7% winners (G1, WR3), S 7/8/9, months of +5%
7/8/9, losing months 1/2/0; its 2026 meets goal 4**; Y (LSTM campaign) 60
trades, +0.80%, 85.0% (WR3, S1 with 9/8/8), months of +5% 8/8/8 but a losing
month below -10% every year. Ranking now M, Z, U, T, Y; 33 models, 27 runs; no
model is level 1 on all four goals. `docs/18` Section 9.

**Model AA, guarded pyramid (Stage 21, 2026-12-02).** Built from the strengths of
M, Z, R/Y/T, O and V: one campaign a month on the average rank of three forecasts,
optional regime-age filter, a second buy only once the first is up (whose stop then
moves to its entry), stops of at most 9.5%. On the training years 50 of 72 settings
kept every month within -10%, but none reached 8 months of +5% with at most two
losing months (best weakest year: 6 months of +5%); 0 of 120 settings (with AA2)
pass the gate. At the owner's request the closest setting was run once on
2024-2026 (run 28, after a leak check showing all inputs identical on 2020-2023
with or without the test years): 43 trades, +0.78%, 80.5% winners (WR3), S
6/6/5, months of +5% 4/4/5, losing months 2/2/3, every month within -10% (worst
-9.7%). Rank 6 of 34; Top 10 now M, Z, U, T, Y, AA; E, O, P, Rule OR Model.
`docs/19` Section 4.

**Runs 29-31 (Stage 25b, 2026-12-02).** At the owner's request, three settings
that did not pass the gate were run once each on 2024-2026, after exact
reproduction and a leak check (ATR20, regime age and all 108 inputs identical on
2020-2023 with or without the test years). AB (model Z with a target of 1.25 x
the 20-day range): 54 trades, +1.29%, 90.7% winners, S 7/8/9, months of +5%
7/6/9, losing 1/2/0; rank 3 of 37. AC (many trades a month, open stops capped at
10%, +5% lock): 81 trades, +0.73%, 63.0%, S 4/4/4; rank 13, keeps 5%. AD (AB with
volatility-scaled stakes, scored per $1,000 of stake): +1.18%, 90.7%, months of
+5% 7/8/9, bootstrap chance of a passing year 0.40 (Z 0.35), but its worst trade
is -18.9% of $1,000, so it breaks the 15% limit and is not ranked. Ranking now M,
Z, AB, U, T, Y; 37 models; 31 runs. `docs/23`.

**Runs 32-34 (2026-12-02).** At the owner's request, the best model of Stages 28, 30 and 32 was run once each on
2024-2026 without passing the gate (leak check clean, exact reproduction). AE (Z's campaign on the triple-barrier
forecast): 62 trades, +1.00%, 88.7% winners, S 10/8/9 (S1), months of +5% 10/8/9, losing 1/3/0; rank 4 of 40.
AF (oil-volatility filter): 50 trades, +0.53%, 86.0%; rank 11. AG (downside-swing filter): 40 trades, +0.76%,
87.5%; rank 9. All trail model Z. Ranking now M, Z, AB, AE, U, T; 40 models; 34 runs. `docs/30`.

**Run 35 (2026-12-03).** The owner widened the scope (CNQ base, data on hand) and asked for one run of the CNQ +
refiners basket (model AQ: model Z on CNQ plus one buy a month in VLO, MPC and PSX, each with its own forecast) on
2024-2026 without passing the gate (leak check clean, exact reproduction, verified). 153 trades, +1.17%, 88.9%
winners, S 8/9/10 (S1), months of +5% 7/9/10, but losing months 4/3/1, worst -45% / -19% / -34%. The refiners'
own buys were stopped together in April and October 2024 (-15% each). Rank 6 of 41 (M, Z, AB, AE, U, AQ); level 1
on G, WR and S. No model reaches GM1. 41 models; 35 runs. `docs/38`.

**Run 36 (2026-12-03).** At the owner's request, model AW (Stage 52: a market-fragility switch, absorption ratio of
26 symbols read before each month, running AQ when calm and AT when fragile) was run once on 2024-2026 without passing
the gate (leak check clean, exact reproduction, verified). 118 trades, +0.85%, 85.6% winners, S 8/9/9, months of +5%
6/9/8, losing months 4/3/2, worst -45% / -19% / -34%. Of the 12 months flagged fragile none lost more than 10%
(October 2024: -10% instead of AQ's -39%), but four bad months were not flagged. Rank 8 of 42. No model reaches GM1.
42 models; 36 runs. `docs/45`.

**Runs 37-39 (2026-12-03).** At the owner's request, the three best RL models by training chance of a passing year
were run once each on 2024-2026 without passing the gate (exact reproduction, every 2021-2023 signal and trade
identical on the full data, verified; the online learners kept learning only from outcomes known before each
decision). BM (constrained RL, run 37): 72 trades, +1.72%, 91.7% winners (best inside the 15% limit), S 7/8/9,
months of +5% 7/8/9, losing months 1/2/0, worst -34.6% / -27.0% / +6.0%; its 2026 meets goal 4 (9 months of +5%, no
losing month); chance of a passing test year 0.40, the highest yet. **Rank 1 of 45** by overall progress (0.634
against M's 0.632). BW (ESPER-style cloning, run 38): 59 trades, +1.28%, 86.4%, months of +5% 6/7/8, worst -20% in
2024 and 2025; its 2026 also meets goal 4; rank 6. BT2 (CMA-ES scorecard rule, run 39): +0.51%, 83.3%, months of +5%
1/1/6; rank 17. No model reaches GM1. 45 models; 39 runs. `docs/69`.

**Runs 44-45 (2026-12-04).** At the owner's request, the two best Stage 78 mathematical designs were run once each on
2024-2026 without passing the gate (same frozen signals; every training trade closed before the cut identical on the
full data; refits every half year). DC (path-signature typicality, run 44) did not flag May 2024, July 2024 or
January 2025 and sold out of the August 2024 signal on the 2024-08-05 sell-off, which recovered: 54 trades, +1.09%,
83.3% winners, months of +5% 5/8/9, worst -21% / -20% / +6%; 2026 meets goal 4; rank 13 of 51. DF (co-exceedance
Hawkes, run 45) never delayed stake 2, so it equals model Z with 10% stops (+1.37%, 87.0%, 6/8/9); rank 8. The first
blind attempt stopped at the fingerprint check before scoring (an object-id cache bug in the run script, fixed with the
owner's approval and re-frozen). BM stays rank 1. No model reaches GM1. 51 models; 45 runs. `docs/75`.

**Runs 40-43 (2026-12-03).** At the owner's request, four Stage 75 deep-learning settings were run once each on
2024-2026 without passing the gate (signals from the frozen Stage 74 artefacts, every 2021-2023 signal and training
trade identical on the full data; refits on schedule). CG (simulation-trained PFN, run 40), CB with the Mahalanobis
head (run 41) and CB with the Deep SAD head (run 43, owner's choice) made no exit on the test years, so all three equal
model Z with 10% stops: 54 trades, +1.37%, 87.0% winners, months of +5% 6/8/9, worst -21% / -20% / +6%; 2026 meets
goal 4; ranks 5, 6 and 7 of 49. CC (soft-scorecard policy, real events, owner's choice, run 42) chose the dip ladder in
24 of 27 months: 70 trades, +1.38%, 87.1%, months of +5% 5/8/8, worst -30% / -17% / -0.5%; rank 9. CB Deep SAD's
training floor result did not survive a fixed random seed (July 2021 -20% when re-frozen). BM stays rank 1. No model
reaches GM1. 49 models; 43 runs. `docs/72`.

**Goal 4 eased to -10% (owner, 2026-12-02).** Re-scored from the saved trade
lists, no model re-run: no model reaches GM1 and the ranking is unchanged (M, U,
T, O, P). The closest year is T's 2025 (10 months of +5%, one losing month of
-11.0%, just past the new floor); U's 2025 (8 months, none losing) remains the
only year that meets the rule. On the training years the upper-bound search
(8,627 designs, settings chosen and scored on the same years) still finds no
design at level 1 on all four goals; 116 keep goal 4 in one year (55 under the
-3% rule), none in two (`results/experiments/stage14_goal4_feasibility_minus10.json`).
No setting of Stages 15-17 (1,797 scanned) reaches level 1 on all four or gate A
under the new floor: the binding limit becomes the eight months of +5%.

**The fourth goal, GM, with the losing-month rule.** No model reaches GM1.
Model O has the most months of 5% or more (8 / 10 / 8 of 11) but 3, 2 and 3
negative months, the worst about -30%, so none of its years counts. Only M
(and J, outside the loss limits) has a year that keeps the rule, 2025, with
no negative month at all, and in that year M has one month of 5% or more.
Allowing one, then two, small negative months changed no score: no model has
a year whose losing months are all within -3%; their losing months run from
about -4% to -30%. With a 15% stop, one stopped trade in a month with one or
two trades loses far more than 3%. The ranking counts
a year that breaks the rule as zero for goal 4; the order is in the table
above (M, U, T, O, P since the Stage 15 runs; before them M, O, P, N, E).
Model U's 2025 (Stage 15, run 24) is the one year of any model with 8 months
of +5% and no losing month.

**Where the project stands.**

- **No model reaches level 1 on all four goals.** M has G, WR and S; O has
  WR and S (it misses G at +0.23%, and GM under the losing-month rule); see the sections above for O, P, Q
  and Stage 14.
- **Stage 15's T and U (runs 23 and 24, run without passing the gate)** reach
  G1 and WR3 (+1.48% / 82.8% and +1.56% / 81.2%) but only 5 steady months in
  2024; they rank second and third behind M.
- **Inside the 15% limit, model M reaches level 1 on G, WR and S** (its
  result is fragile to the entry time; see model O above):
  one trade a month, +4% target, 15% stop, 60-day limit. 35 trades, +1.85%
  per trade (G1), 88.6% win rate (WR3), 10 / 12 / 9-of-11 qualifying months
  (S1). 31 trades hit the target; four were stopped at about 15%. Its 95%
  range is -0.4% to +3.5%; on the training years it lost money in 2022; up to
  three trades are open at once; it was the ninth Stage 13 model run on the
  test years. It needs confirming on new data.
- **Inside the 5% limit no model reaches level 1 on all three.** The closest
  are L (model E with a 5% stop: +1.05%, 60.5%; G1 and WR1) and K (one trade
  a month with a 5% stop: 71.4% win rate, 8 / 10 / 7-of-11 months, but +0.02%
  per trade).
- Model J (no stop) is outside both limits and is not ranked.

**What the stop level costs, on the training years only** (one trade a
month, +4% target, 2021-2023): stop 5%: G +0.57%, WR 62.5%, S 7 / 7 / 6.
8%: +0.62%, 71.9%, 7 / 8 / 8. 10%: +0.93%, 78.1%, 8 / 9 / 8. 15%: +1.44%,
84.4%, 9 / 9 / 9. None: +2.80%, 87.5%, 9 / 10 / 9.

**Top 10 (owner, 2026-12-02; replaces the Top five).** Models inside the 15%
limit. Places 1-6: the six highest-ranked models by overall progress. Places
7, 8, 9, 10: the best model on G, WR, S and GM respectively, judged by that
goal's own progress fraction, among ranked models not already listed (ties:
higher overall rank). Computed by `src/goals_scorecard.py` (`top10`). As of
2026-12-02: 1 M. One-a-month, 15% stop; 2 Z. Regime-age campaign; 3 U.
Meta-labelled campaign; 4 T. Wavelet-feature campaign; 5 Y. LSTM campaign;
6 O. One-a-month, two buys; 7 E. Peer-Fusion GBM (best on profit per trade);
8 P. Dip-timed campaign (best on win rate); 9 K. One-a-month, 5% stop (best on
steady months); 10 Rule OR Model (best on monthly profit: three years that keep
the losing-month rule, with 0 / 1 / 4 months of +5%). (The Top five as first
set on 2026-11-23 was M, E, K, L, H.)

**Best-on-goal tags (owner, 2026-12-02).** On the scoreboard each of places 1-6
carries a tag for every goal on which it is the best of all ranked models (G:
profit per trade; WR: win rate; S: steady months in the worst year; GM: goal-4
progress, then months of +5% in the worst year; ties tag every leader). As of
2026-12-02: M is best on profit per trade and steady months; Z is best on win
rate and monthly profit (its 2026 is one of only two years of any model that
meet goal 4).

**Other cautions.** Every same-day model loses money after the 1 cent cost.
Nineteen walk-forward models have now been run on 2024-2026.

V1 to V6 use rules set by hand on Jul-Aug 2026, which lies inside the blind
period, so their scores are flattering. The earlier targets below are kept
as history.

## Update 2026-11-23: Target 1 sharpened to per-TRADE (supersedes the
   per-day working definition's headline bar)

Later the same day, the owner's instruction became explicit: "develop new
model and trading method for CNQ that can reach our major goal which is
more than 1 percent gross per trade averagely for 2024 to 2026... use the
same approach for training data, 2020-2023 walk forward training and then
testing on 2024-2026." This resolves one of the open questions below in
the harder direction: **per trade**, not per day. For any realistic trade
count above 1/day (every method tested so far runs 2-5/day), per-trade is
the materially bigger bar of the two (per-day = trades/day x per-trade), so
this is now Target 1's headline number; the per-day table immediately below
is kept for context and because it's still a live, useful secondary view,
not because it's still the primary bar.

Stage 11 (`09_Stage11_Per_Trade_Target_Research.md`) is the research cycle
run directly against this per-trade bar. Short version: **no method tested
so far, old or new, averages anywhere close to >1% gross per trade on
honest 2024-2026 blind data** -- the best positive, high-volume result
(a percent-of-price-scaled variant of V7.1, tested in Stage 11) sits at
0.0205%/trade, about 1/49th of target. Stage 11 also tested a genuinely
new trade *structure* (a multi-day ATR/Donchian-channel swing-trend system,
since a same-day structure is close to ruled out by CNQ's own ~2%/day
average range -- see that document's Section 1 for the quantitative check)
-- it proved capable of individual trades in the +7% to +19% range (which
no same-day method can produce by construction) but did not yet validate a
reliably *positive* average on one symbol over only 9-17 blind trades.
Full methodology, results tables, and next steps: see
`09_Stage11_Per_Trade_Target_Research.md`.

## Update 2026-11-23 (Stage 12): four multi-day candidates tested blind;
   Target 1 still not met, best blind result +0.99% per trade

The owner asked for a new, innovative model drawing on machine learning
(including transformers) and on mathematics, physics and engineering, under
the same discipline (walk-forward on 2020-2023, blind on 2024-2026). Stage 12
(`10_Stage12_Field_Fusion_Research.md`) built and froze four multi-day,
long-only candidates and ran each once on 2024-2026:

| Method | Basis | Trades (2024-2026) | **Avg gross %/trade** | Excess over a random 5-day long | Gap to >1%/trade |
|---|---|---|---|---|---|
| Spring-release rule (the model selected by validation) | blind | 21 | **-0.70%** | -1.23% | negative |
| Field-Fusion GBM | blind | 25 | **+0.99%** | +0.63% | just short; 95% interval -0.88% to +2.94% |
| Transformer probe | blind | 51 | **+0.64%** | +0.17% | ~1.6x short |
| Fusion gate | blind | 19 | **+0.52%** | +0.05% | ~1.9x short |

**Target 1 status: not met.** The selected model failed outright. The best
candidate is about 49 times V7.1's per-trade average and is the first result
in this project that stays positive after a 1 cent/share cost (+0.97% per
trade), but it is below 1%, rests on 25 trades, and two of those trades
supply nearly all of the average. It is a lead to confirm on new data, not a
result. The 2024-2026 years have now been used by these candidates and must
not be used to retune them.

Open question added for the owner: should Target 1 carry a minimum number of
trades, and be stated in excess of simply holding CNQ for the same number of
days? A randomly timed 5-day long averaged +0.35% over 2024-2026, so part of
any long multi-day result is the stock's own rise rather than the method.

## Guardrails carried over from the charter (unchanged)

Per `00_Project_Charter.docx` (amended 2026-10-28), the owner's priority order
remains: **(1)** maximum net profit **after trading costs**, counted only if
it holds on data the rules weren't tuned on; **(2)** a higher win rate;
**(3)** a reasonable number of trades (roughly 1-3/day). Everything below is
additive to this order, not a replacement for it. In particular: a method
that hits a high daily-return number by firing large numbers of low-quality
trades, at the cost of win rate, profit factor, or net-of-cost profit, does
**not** satisfy the project's goals even if it clears the number in Target 1.
Every number reported against Target 1 must be produced under the same
walk-forward, out-of-sample discipline established in Stage 10 (train/validate
on past years only, freeze, test blind exactly once) -- never from an in-sample
or re-tuned fit.

## Target 1 -- average gross return of 1% per day

**Statement:** develop a model/method for CNQ 5-minute trading whose average
**gross** return per trading day reaches **1.00%**, validated out-of-sample.

**Working definition (stated explicitly since the owner's instruction didn't
spell out the exact measure -- please confirm or correct):** "gross % per day"
is computed the same way "Gross %" already is everywhere else on this project's
results pages -- a $100 notional position sized at each trade's own entry price
(100 / entry_price shares), before any commission/spread/slippage -- summed
across every trade opened on a given calendar day, then averaged across all
trading days in the test period. It is **not** compounded intraday (each
trade's $100 is independent, not the running account balance), and it does
**not** assume leverage or margin. If the owner instead means a compounded
account-level daily return, or a return computed across multiple concurrently
held symbols, that changes the research direction materially (see "Open
questions" below) and should be confirmed before Stage 11 work is scored
against this target.

### Where the project stands today (the gap)

All figures below are out-of-sample / walk-forward validated (Stage 9's full
7-year hand-tuned run, and Stage 10's genuine walk-forward-trained blind test
on 2024-2026), never in-sample fits:

| Method | Basis | Trades | Trading days | Trades/day | Avg gross %/trade | **Avg gross %/day** | Gap to 1%/day |
|---|---|---|---|---|---|---|---|
| V7.1 (hand-tuned, Stage 9, full 2020-2026 history) | 7-yr walk-forward-unchanged | 3,605 | 1,584 | 2.28 | 0.0317% | **0.072%** | ~14x short |
| V7 (Stage 10, walk-forward-trained, blind 2024-2026) | blind test, frozen config | 1,834 | 723 | 2.54 | 0.0189% | **0.048%** | ~21x short |
| V7.1 (Stage 10, walk-forward-trained, blind 2024-2026) | blind test, frozen config | 1,597 | 723 | 2.21 | 0.0204% | **0.045%** | ~22x short |
| Rule OR Model (Stage 10, walk-forward-trained, blind 2024-2026) | blind test, frozen config | 3,890 | 723 | 5.38 | 0.0178% | **0.096%** | ~10x short |

**Reading this honestly:** every method validated so far, on real out-of-sample
data, averages somewhere between 0.045% and 0.096% gross per trading day --
roughly a tenth to a fifth of the 1%/day target. The closest of the four,
Rule OR Model, gets there mainly through trading *more often* (5.4 trades/day
vs. ~2.2-2.5 for the rule-only methods) rather than a materially better
per-trade edge (its 0.0178% average per trade is in fact the lowest of the
four) -- an early, genuine signal that trade frequency is at least as
promising a lever as per-trade edge for closing this gap, not just a
consolation point for a method that otherwise ranked behind V7/V7.1 on net
profit.

### Back-of-envelope: what closing the gap would take

Holding entry quality roughly where it is now (~0.02-0.03% gross/trade, the
range these methods have actually shown out of sample), reaching 1%/day on
CNQ alone would need on the order of **35-55 trades per day** -- roughly
10-20x today's 2-5/day -- which is not realistic for a single-symbol,
long-only, zone-bounce setup on 5-minute bars without a fundamentally
different source of trades. Holding trade count roughly where it is now
(~2-5/day), reaching 1%/day would need a per-trade edge of **roughly
0.2-0.5%**, which is 7-25x any per-trade edge this project has validated out
of sample so far (including the narrow, since-revised-down 32-day V7.1
tuning window's 0.0785%/trade). In practice, closing a gap this size almost
certainly needs **both** levers moved substantially, plus likely a widening
of scope beyond "more signals on the same symbol" (see candidates below).

### Candidate directions for Stage 11 (not yet tested -- a research menu, not a plan)

Each of these would need its own walk-forward-validated, no-look-ahead,
anti-overfitting test (same discipline as Stage 10) before being trusted,
exactly like every version before it:

1. **Trade frequency.** Rule OR Model's edge over V7/V7.1 on this specific
   metric came from firing more often. Worth directly researching what drives
   that (lower confirmation bar, the ML model catching candidates the hand
   rule misses) and whether frequency can be pushed further without giving up
   the win rate / profit factor guardrail.
2. **Concurrency.** Every version so far is one-trade-at-a-time. Allowing
   multiple concurrent positions (e.g. different zones touched the same day)
   within a stated risk budget would multiply daily gross directly, without
   needing a better per-trade edge -- but needs its own risk-manager design
   and is a "materially bigger departure" in the same sense the project's own
   code comments already flag for stop/target changes.
3. **Per-trade edge.** Wider or asymmetric stop/target ratios, a stronger
   confirmation bar, or added features (the zone-strength score and
   relative-volume filter already queued in Stage 7.4/7.5 of
   `01_Phases_of_Development.docx`) could lift the ~0.02-0.03% average.
4. **Additional setups beyond zone-bounce.** A fundamentally different signal
   type (not just a parameter tweak on the existing one) adds trade
   opportunities that don't trade off against the existing rule's quality.
5. **Basket / multi-symbol.** Stage 7.3 (queued, not yet done) -- running the
   validated logic across several liquid, correlated symbols (SU, CVE, IMO,
   XOM, CVX) multiplies daily opportunity count across an account even if no
   single symbol's frequency changes. This interacts directly with the
   "Open questions" below on what "per day" means at the account level.
6. **Short side.** Stage 7.6 (queued, not yet done) -- mirrors the rule at
   resistance zones for down days, which is pure upside to trade count on
   days the long-only version currently sits out.

### Open questions for the owner (please confirm before Stage 11 is scored against this target)

- Is "1% gross per day" meant as defined above (sum of independent $100
  per-trade returns, no compounding, single symbol), or as a compounded
  account-level return, or a return assuming several symbols/positions held
  concurrently?
- Is this target meant to apply to **every** trading day, or as an **average**
  across all trading days (the way it's measured above)? The two are very
  different bars -- every validated method so far has plenty of zero-trade or
  small-loss days mixed with better days.
- "First target" implies more are coming -- happy to add Target 2, 3, ... to
  this same document as they're defined (e.g. a net-of-cost version of this
  same target, once Stage 11 produces a candidate worth cost-testing; a
  maximum-drawdown ceiling; a minimum Sharpe or Deflated Sharpe floor per
  Stage 7.7).
