# Lessons for Future ML Model & Trading Method Development

*Added 2026-11-23, at the owner's direction ("create lessons learned document
to capture all lessons during model and method development and results which
could be used for developing new ML models and trading methods"). This is a
different document from `06_Lessons_Learned.docx`: that file is the
stage-by-stage research log (one dated entry per rule-change test, in the
order it happened). This file instead pulls the generalizable, reusable
lessons out of that log and out of Stages 8-10 specifically, organized by
topic rather than by date, so a future ML model or new trading method can be
built without re-learning the same things the hard way. Every claim below
traces back to a dated entry in `06_Lessons_Learned.docx` or to Stage 9/10's
own results (see citations in each section) -- nothing here is new analysis,
it is a reorganization of what this project already found.*

*Note on scope: `06_Lessons_Learned.docx` does not yet have a Stage 10 entry
(it currently ends at Stage 9, 2026-11-18). The walk-forward findings below
draw on Stage 10's actual results (published on project-03.html and in
`src/stage10_walk_forward_training.py`), but a formal dated research-log entry
for Stage 10 still needs to be added to `06_Lessons_Learned.docx` -- flagged
here rather than silently left out.* *(Resolved 2026-11-23: dated Stage 10,
Stage 11 and Stage 12 entries are now in `06_Lessons_Learned.docx`. From
Stage 12 on, each stage's lessons are filed directly into the topic section
they belong to below, marked with the stage number, and indexed in a short
per-stage section at the end.)*

## 1. Data lessons

- **Vendor differences matter when thresholds are sub-cent.** This project's
  zone-touch tolerance is as tight as 1.2 cents (`band=0.012`). Cross-checking
  Alpaca's IEX feed against the original Yahoo consolidated-tape file over
  their overlap window showed close but not tick-for-tick agreement (median
  diff ~0.01%, max ~0.46%) -- close enough for the rule-based backtester,
  but NOT close enough for a candidate-level ML pipeline built on the
  IEX-sourced history to reproduce the same window's numbers that the
  original Yahoo-sourced file gave. **Lesson for future ML work:** before
  trusting any model trained on a new data source, re-run the exact bar-for-
  bar regression check (below) on that specific source, even if the
  underlying rule engine already passed it on a different source. A model
  trained on slightly different prices will learn slightly different
  candidates and thresholds, and the mismatch compounds instead of averaging
  out. (Stage 9, `06_Lessons_Learned.docx`.)
- **Stock splits and corporate actions need explicit handling, and need to be
  checked against a reproducibility gate, not assumed.** CNQ's 2024-06-11
  2-for-1 split was split-adjusted when the 6.3-year history was acquired;
  the fix was verified by confirming the already-published 32-day window
  still reproduced exactly after splicing in the adjusted long history.
  **Lesson:** any new data source (a new symbol for the basket test, a
  different vendor, intraday vs. daily-adjusted feeds) needs the same
  "reproduces a known-good result exactly" gate before anything built on top
  of it is trusted.
- **More history changes the honest picture a lot, and always in the
  direction of regression to the mean.** V7.1's headline numbers on the
  original 32-day tuning window (72.9% win rate, PF 3.81, net/trade 0.036)
  dropped to 61.3% / 1.31 / 0.0078 across the full 6.3-year, 3,605-trade
  history -- still genuinely positive in every one of 7 calendar years, but
  roughly 4-5x weaker per trade than the narrow window suggested. **Lesson
  for new methods (rule-based or ML):** never report or compare models using
  a sample under a few hundred trades without flagging that explicitly; a
  model that looks excellent on 75 trades should be assumed to regress
  toward something much more modest once tested on years, not weeks, of data.

- **(Stage 12) One symbol's own bars leave out its main driver, and cap how
  much any model can learn.** Stage 12 had only CNQ's 5-minute bars; peer
  stocks and crude oil could not be reached from the research environment.
  Every candidate therefore had ~800 daily labels to learn from and ~8-17
  blind trades a year to be judged on. **Lesson:** for a multi-day method,
  treat peer and driver data (here SU, CVE, IMO, XOM, CVX, WTI) as a
  prerequisite, not an extension -- it multiplies training labels, supplies
  symbols the model has never seen for a clean test, and is the only
  practical way to reach a trade count that can confirm or reject an edge.

- **(Stage 13 preparation) Read the feed and the licence before choosing a
  data source, not after.** The data-source review
  (`11_Peer_and_Oil_Data_Sources.md`) found three things that had been missed
  when the CNQ history was first acquired: the vendor's free plan allows the
  consolidated feed for historical requests (the CNQ file used the IEX feed,
  about 2.5% of market volume, which is a likely contributor to the vendor-
  sensitivity noted above); the vendor states its data may not be
  redistributed, while this repository is public; and a widely used free
  mirror of the official oil-price series forbids machine-learning use in
  its terms, where the official source is public domain. **Lesson:** for
  every new data source record, before the first download, which feed it
  is, what share of the market it covers, and what its terms say about
  model training and publication -- and prefer the primary publisher over a
  mirror.
- **(Stage 13) Peer data was the missing ingredient for the profit goal.** One
  model trained on six oil stocks at once (six times the labels) is the first
  in the project to clear 1% per trade on unseen years, in each year
  (+1.41%, 39 trades). The CNQ-only version of the same idea reached 0.99% on
  25 trades with one losing year. **Lesson:** before adding model capacity,
  add independent rows; related instruments are the cheapest source.

## 2. Labeling and feature engineering lessons (for ML specifically)

- **Label candidates by simulating the existing rule engine's own management,
  not by a naive "would this have been profitable" heuristic.** Stage 8's ML
  candidate set labels every zone touch in the entry window (not just the
  ones the hand rule would take) by running V7.1's *exact* stop/target/
  ratchet/exit logic forward from that bar. This keeps the label consistent
  with how a trade would actually have been managed, instead of a simplified
  proxy (e.g. "price up N bars later") that the execution logic wouldn't
  actually have captured.
- **A model is only as trustworthy as its ability to reproduce the rule
  engine's own numbers when restricted to the rule engine's own candidates.**
  Before trusting any ML result, Stage 8 restricted the candidate set to
  exactly the touches V7.1's hand rule would confirm and replayed them
  sequentially; this reproduced V7.1's official numbers bar-for-bar (0
  mismatches) before any ML number was reported. This check caught two real
  implementation bugs (a break-statement misread in the zone-exit loop, and
  conflating the entry band with a separate swing-confirmation band) that
  would otherwise have silently corrupted every downstream ML result.
  **This is the single most important process lesson in this document: build
  the validation-against-known-good-output gate before trusting any new
  numeric result, every time, not just once.**
- **Candidate volume is small relative to what high-capacity models need.**
  28 training days produced 475 labeled candidates (Stage 8); even the full
  6.3-year history produces on the order of a few thousand per year (Stage
  10's 2020 training fold: 1,956 ML candidates from V7.1's logic). This is
  why a transformer was explicitly ruled out (this project's own Project 9
  and Project 13 pages independently found transformers need far more data
  than this) and a shallow, heavily regularized gradient-boosted model
  (`GradientBoostingClassifier(n_estimators=60, max_depth=2, learning_rate=
  0.05, subsample=0.8)`) was used instead. **Lesson:** match model capacity to
  the realistic candidate count for one symbol at 5-minute resolution; a
  bigger model is not a free upgrade here, and the basket/multi-symbol
  expansion (queued, not yet done) is the more promising way to get more
  training data, not a bigger model on the same single-symbol data.
- **A model that matches win rate without matching trade selection is a
  different, not better, signal.** The Stage 8 ML-alone model matched V7.1's
  win rate almost exactly (73.1% vs. 72.9%) but only 5 of its 36 highest-
  confidence picks overlapped with the 95 rule-confirmed candidates in the
  same test window. **Lesson:** always check candidate overlap with the
  existing rule's picks, not just aggregate metrics -- a model can look
  competitive in isolation while actually having learned something entirely
  different and weaker.

- **(Stage 12) Label every day, not only the event days.** The Field-Fusion
  model predicted the 5-day excess return for all ~800 training days rather
  than for the ~40 days a rule would have traded. Its fold-by-fold rank
  correlation was small but positive every year (+0.11 / +0.03 / +0.05) and
  it held on blind data (+0.12), while the far better-looking event rule
  reversed. **Lesson:** when events are scarce, train on the dense version of
  the question and trade only the top of the ranking; and prefer a small
  signal with the same sign in every fold over a large one in one fold.
- **(Stage 12) A transformer can be given enough data by self-supervised
  pretraining on the bars -- and still not beat a shallow tree model.** A
  PatchTST-style encoder pretrained by masked-patch reconstruction on
  62,000 five-minute bars, frozen, with a ridge probe, produced +0.64% per
  blind trade (excess +0.17%) against the tree model's +0.99% (excess
  +0.63%); its validation edge came from a single year. This agrees with
  the 2025-2026 literature on time-series foundation models for returns
  (zero-shot models at or below tree baselines). **Lesson:** this refines
  the earlier "transformer ruled out" note: the obstacle is not that a
  transformer cannot be trained here, it is that model capacity is not the
  binding constraint -- independent data is.
- **(Stage 12) Ideas from other fields earn their place as features, not as
  trading rules.** Kalman-filter displacement and velocity, Ornstein-
  Uhlenbeck expected reversion, realised-volatility ratios, jump share,
  Hurst and path-efficiency measures were all among the tree model's most-
  used inputs. The one candidate that turned a physics picture directly
  into a rule (the "spring-release" entry) was the one that failed blind.
  **Lesson:** use physics, control and information-theory constructs to
  describe the state of the market causally, and let a regularised model
  and walk-forward validation decide how much weight each deserves.
- **(Stage 13) Set entry thresholds on the model's own recent forecasts.** A
  trailing rank over the last 120 out-of-sample forecasts gave 37 validation
  and 39 test trades; Stage 12's fixed training quantile gave 25 where 72
  were expected. **Lesson:** in-sample forecasts are more spread out than live
  ones; a causal trailing rank keeps trade frequency stable.
- **(Stage 13) The model with the best rank correlation was not the best to
  trade.** The transformer had the highest out-of-fold rank correlation
  (0.076 against 0.059 for gradient boosting), yet the ensemble containing it
  traded worse than gradient boosting alone, on validation and on test.
  **Lesson:** judge a forecaster on the trades its top forecasts produce, not
  on its average correlation.

## 3. Overfitting-prevention lessons (the ones that generalize beyond this project)

- **A fix that's traced back to one single trade is not a fix -- it's
  curve-fitting, and should be rejected regardless of how good it looks.**
  Two concrete, explicitly rejected examples from Stage 5/7: widening the
  wide-day stop past 0.15 looked like a step-function improvement, but
  traced back to exactly one historical trade's exact stop-out level; fine-
  tuning the entry cutoff to the exact minute looked like a local peak, but
  traced back to one added winning trade offsetting one added losing trade
  five minutes later. **Lesson:** every proposed improvement should be
  decomposed by which specific trades it changes before being accepted --
  if the effect lives in one or two trades, reject it even if the headline
  metric improved.
- **A narrow, deliberately small grid beats a search over per-trade special
  cases.** Stage 10's walk-forward parameter selection used only 2 broad
  knobs (`band`, `entry_cutoff`) across a 3x3 grid (9 combinations) --
  explicitly contrasted with the REJECTED_* curve-fit presets already on
  file from earlier stages. **Lesson for any future optimization, ML or
  rule-based:** the number of free parameters searched should be small and
  stated up front, not grown opportunistically as new ideas come up mid-
  cycle -- the more combinations tried, the more some combination will look
  good purely by chance, especially on a few hundred trades.
- **Select on out-of-sample fold performance, never on in-sample fit, and
  enforce a minimum trade floor.** Stage 10's expanding-window folds (train
  2020 → validate 2021; train 2020-2021 → validate 2022; train 2020-2022 →
  validate 2023) picked parameters by net-per-trade on the *validation* year,
  never the training year, with a floor of 30 trades per candidate so no
  combination could win by getting lucky on a handful of trades. All 9
  validation folds across V7/V7.1/Rule-OR-Model stayed win-rate >58% and
  profit-factor >1.2 with no collapse from fold to fold -- the textbook
  negative signature of overfitting (great in-sample, falls apart out of
  sample) did not show up, which is itself evidence (not proof) the
  selection discipline worked.
- **The test years must be touched exactly once, after every parameter is
  already frozen -- never used to pick or re-pick anything.** Stage 10's
  2024/2025/2026 blind test years were run through the frozen final config a
  single time each, with no retuning between years. **Lesson:** the instant a
  "test" year gets used to adjust a parameter, even once, it has become a
  training year in every way that matters for honesty about the result.
- **An ML probability threshold must be chosen on a split *inside* the
  training window, never on the fold's own validation/test data.** Stage
  10's Rule-OR-Model picks its GBM threshold on an inner time-split of the
  last ~28% of each fold's training days, before ever looking at that fold's
  validation year. This is the same principle as the point above, one level
  deeper (it applies to a hyperparameter of the model, not just to the
  model's own predictions).
- **Walk-forward-selected parameters can differ meaningfully from hand-tuned
  ones, and that's useful information, not just a curiosity.** Stage 10's
  walk-forward selection converged on `band=0.02, cutoff=12:55` for both
  V7 and V7.1 in the final frozen config and 2 of 3 folds -- wider and
  earlier than the hand-picked `band=0.012, cutoff=13:55` from the original
  32-day tuning window. **Lesson:** the parameters that look best on a short,
  hand-picked window are not necessarily the parameters that generalize
  best; whenever a new method is walk-forward tested, compare its selected
  parameters against any hand-tuned version and treat a large divergence as
  a signal about what the hand-tuning window was and wasn't representative
  of, not just noise.
- **Exploit any no-cross-day-state property of the simulator for speed, but
  verify the assumption first.** `run_version()` resets zones, position, and
  attempt counters at the start of every trading day, and the only thing
  computed outside the per-day loop (`prior_hlc`) is built once from the
  full `days` list before any subsetting. This means a trade list for any
  date range equals the union of running each day individually, so one
  trade list per (config, year) can be cached and composed by concatenation
  instead of re-simulating overlapping ranges for every grid candidate --
  this is what made Stage 10's 72-job grid search and three models' walk-
  forward folds complete in minutes rather than hours. **Lesson for a new
  method:** check for this property explicitly before relying on it (a
  method with real cross-day state, e.g. a multi-day position or a trend
  filter using a rolling window that spans day boundaries, would break this
  optimization silently and produce wrong cached results).

- **(Stage 12) The design search is part of the fit.** The spring-release
  rule's final form (enter only after the stretch has started to shrink)
  was chosen by trying several entry conditions on 2021-2023 -- the same
  years then used to "validate" it. On those years it showed a t-statistic
  of 2.1, a permutation p-value of 0.007 and positive results in all 60
  neighbouring parameter settings. On blind 2024-2026 it lost 0.70% per
  trade. **Lesson:** statistics computed after a search over rule *forms*
  are in-sample no matter how they are labelled. Either freeze the form
  before looking at any validation number, or hold back one training year
  that the design search never touches and confirm on it before the blind
  run. Count the variants tried and say so next to the result.
- **(Stage 12) A clean parameter neighbourhood is not independent evidence.**
  All 60 neighbours of the frozen rule were positive in training, which
  looked like robustness. They were 60 slightly different views of the same
  ~27 trades in the same three years. **Lesson:** neighbourhood checks
  detect knife-edge parameters; they say nothing about whether the effect
  exists outside the sample. Do not count them as confirmation.
- **(Stage 12) When two validation views disagree, believe the stricter
  one.** Scored the Stage-10 way (pick on the training years, score on the
  next year) the same rule family showed +0.05% excess on its only fold with
  more than five trades. The pooled view showed +2.36%. The pooled view was
  used; the strict view was right. **Lesson:** a result has to survive the
  harshest reasonable validation available, not the most flattering.
- **(Stage 12) Check a threshold by the trade count it produces in each
  fold, not only by the average it produces.** The first protocol set ML
  trade thresholds on a small inner split; they ranged from -5.3 to +9.2
  across folds and produced 1 trade in one year and 33 in another. The
  average looked fine. **Lesson:** an unstable trade count is a broken
  threshold; anchor thresholds to something stable (here, a quantile of the
  model's own predictions on its training rows) and inspect per-fold counts
  before reading any performance number.
- **(Stage 13) A gate passed in a rising market proves little.** On 2021-2023
  buying CNQ on any day for 5 days averaged +1.04%, and 53% of months were
  above 1%. Model J passed "level 1 in every validation year" with zero excess
  over entering on any day. **Lesson:** every validation gate needs a
  no-skill line built with the same exit rule; report the excess beside the
  raw level.
- **(Stage 13) Repeating until a goal is met changes what the result means.**
  Six models were run on 2024-2026 in this stage, the last two designed after
  earlier results were known. **Lesson:** log every look in a file the code
  enforces, state the count beside the result, and treat a level reached this
  way as a candidate for forward testing, not as a finding.
- **(Stage 13) Passing a gate exactly at its threshold is not passing.**
  Model N cleared level 1 on all four goals in every training year with 8, 8
  and 8 qualifying months against a requirement of 8, 8 and 7, then scored 6,
  8 and 5 on the test years. **Lesson:** require a margin on any counted
  goal (for example one month to spare in every year) before spending a test
  run, and treat a setting that passes with none as a fail.
- **(Stage 13) Write the gate before the search, and let "nothing passed" be
  a result.** After N the gate was tightened in code first (one month of
  margin on each month goal in every training year, and the same rule on the
  five peer stocks), then 112 settings were run with the test years removed.
  None passed, so no run on 2024-2026 was made. A search that ends without a
  test run is the gate working, not a wasted stage.
- **(Stage 13) Check whether a goal can be met by counting instead of by
  trading.** GM adds up the percentages of a month's trades, so opening two
  $1,000 trades on the same day doubles the month's total without changing
  the bet. When a goal can be reached by splitting or repeating a position,
  say so and ask the owner how the goal should count before reporting it as
  reached.
- **(Stage 13) Size the stop against the stock's ordinary swing.** CNQ moves
  about 2% on an ordinary day. On the training years a stop of 1% to 3% was
  hit in more than half of the monthly trades and the win rate fell below
  50%; every step wider improved the win rate and the month goals, up to the
  15% limit. A stop inside the noise is a cost, not protection. Test the
  whole range on training data before choosing one, and remember the range
  was priced in rising years.
- **(Stage 13) Hold the gate hardest when the answer looks known.** Model O
  was model M with two buys at different times, and M's test result was
  already public, so a good test result for O was likely. On the training
  years O reached level 1 exactly, with no spare month in 2021, and the gate
  stopped it. A gate that is waived when the outcome is expected to be good
  is not a gate; the decision to run anyway belongs to the owner and is
  recorded as such.
- **(Stage 13) Settle how a goal counts before designing to it.** GM adds up
  trades, so the owner was asked whether trades opened together count
  separately. The answer (same time: one trade; different times: separate)
  went into the charter and the scoring code before any model used it.
- **(Stage 13) A gate built from one market regime cannot test for another.**
  Model P passed four checks: a spare-month margin, the five peer stocks,
  late 2020, and its neighbouring settings. All four drew on the same rising
  years, and 561 of 1,008 settings reached level 1 there. On 2024-2026 its
  win rate fell from 96% to 80% and it lost money. Checks across stocks and
  settings show a result is not one setting's luck; they do not show the
  regime will last. When more than half of a search passes, the search is
  measuring the period, not the rule.
- **(Stage 13) Work out the break-even win rate before trusting a high one.**
  A +3% target with a 15% stop needs 83% winners to break even. A training
  win rate of 96% looks like a wide margin and is only 13 points of room;
  one slide (ten stops from six signals) used all of it. State the
  break-even rate beside any win rate, and prefer exits whose break-even is
  far below the rate expected in a bad year.
- **(Stage 13) Compare with the no-skill line on the training years, not only
  after the test.** On the test years P's timing added nothing over buying
  every day with the same exit. That comparison was available on the
  training years before the run and should be part of the gate: a timing
  rule must beat "any day, same exit" in every training year.
- **(Stage 13) Shift the entry by a few hours before believing a result.**
  Model O bought on model M's signals a few hours later, with M's exit. M
  had 4 stops in 35 trades and an 88.6% win rate; O had 13 stops in 70 and
  78.6%. In three months M won on an overnight jump straight after its entry
  and both of O's buys, made after the jump, were stopped. A result that
  changes this much when the entry moves by half a day rests on a few entry
  prices. Re-run every candidate with the entry shifted (next open, next
  10:00, next close) on the training years and report the spread.
- **(Stage 13) Record when a run is made without passing the gate.** The
  owner's instruction was to test each trained model, so O was run although
  the gate had stopped it. The frozen artefact and the run log carry
  `gate_passed: false`, and the page says so. A gate that is overridden must
  leave a trace, or later readers will take the run for a validated one.
- **(Stage 13) Trend direction does not rescue a monthly campaign.** Selling
  short when the trend is down did worse than always buying in 17 of 24
  training settings: at one to three months a single stock tends to bounce,
  so the short is opened just before the rebound.
- **(Stage 13) When a passing variant can be assembled without a run, the
  test set is spent.** After 22 runs on 2024-2026, one of seven arrangements
  of already-tested buys showed level 1 on all four goals. It was written up
  as what it is, a choice made with the answers in view, and not as a
  result. From that point the honest next step is a forward test: freeze the
  candidates with their hashes and a date, and score only trades opened
  afterwards.
- **(Stage 14) Test the information before building the model.** Before any
  campaign was built on the eighteen new symbols, the same model was trained
  with and without them and compared out of sample. The new features did
  nothing at 5 sessions and helped at 20 (rank correlation for CNQ 0.114 to
  0.166). That told us where a model could use them, and it is a result in
  its own right even though the campaign built on it did not pass the gate.
- **(Stage 14) Make the gate ask where the gain comes from.** Model R had to
  beat the same campaign timed by the old forecast (it did, in all eight
  settings) and beat buying every day in every year (it did not, in 2021).
  The first says the new information matters; the second says the timing is
  not yet reliable. Without both questions the near-miss would have looked
  like a pass or like nothing.
- **(Goal scoring) A count of good months says nothing about the bad ones.**
  Model O reached "8 of 12 months of 5% or more" with a year total of +2.9%:
  eight months of +8% and two of -30%. The owner saw the mismatch in the
  table and tightened goal 4 so that a year with a negative month does not
  count. When a goal counts successes, show the size of the failures beside
  it (the year total, the losing months) from the first report, and check
  whether the goal can be met while the money result is poor.
- **(Goal scoring) Price a goal before building models for it.** After goal 4
  was changed to allow only one small losing month a year, an upper-bound
  search (8,627 settings picked and scored on the same training years) found
  none that meets it together with the other three goals, and none that keeps
  it for two years. Checking first cost minutes and saved a test-year run.
  When a goal changes, run the upper bound before designing to it.

## 4. Evaluation and metrics lessons

- **Trading costs are not optional and change which method wins.** The
  backtester reported no commissions/spread/slippage until Stage 7.1. At a
  realistic 1-2 cent/share round-trip cost, only V7 and V7.1 stay profitable
  at all among the 8 rule versions, and even they go net-negative in most
  individual years once tested honestly (Stage 9's year-by-year cost table:
  V7.1 net-negative in 6 of 7 years at 1 cent/share). Stage 10 confirmed this
  again under genuine walk-forward training, not just hand-tuned parameters:
  all three methods (V7, V7.1, Rule OR Model) go net negative in 2024 and
  2025 at 1 cent/share, and are only marginally positive in 2026. **Lesson:
  any new model or method must be judged net of a stated realistic cost
  before being called viable, not just on gross edge** -- gross edge
  surviving out-of-sample is necessary but has not yet been sufficient for
  any method this project has tested.
- **A consistent per-trade normalization makes methods with very different
  trade counts comparable.** The `$100/trade` convention (100 / entry_price
  shares, i.e. return on a fixed $100 notional per trade) and its percentage
  form (`Gross %`) are used throughout so that a method generating 5 trades/
  day can be compared on equal footing with one generating 2/day, without
  the raw $/share totals being misread as directly comparable (e.g. Stage
  8's "Rule OR model" posted a larger total $/share than "Rule AND model
  agrees" mostly because it had 83 trades vs. 17, not because its per-trade
  quality was better -- the per-trade and Gross % columns make that visible
  immediately where a raw total wouldn't).
- **A metric that only measures "quality per trade" can hide the real
  question, and vice versa.** Profit factor and win rate measure trade
  quality; net $/share (or Gross % summed per day) measures total output.
  Stage 8's "Rule AND model agrees" variant had the best win rate (83.3%) and
  profit factor (17.6) of anything tried in the whole project, on only 17
  trades -- not enough volume to beat V7.1 on total net profit, the owner's
  stated #1 priority, but flagged as worth revisiting once more data gives
  it room to generate more trades. **Lesson:** report both dimensions
  together, every time, and don't let a strong result on one dimension stand
  in for the other.

- **(Stage 12) For any multi-day long method, report the return in excess of
  simply being long.** A randomly timed 5-day long in CNQ averaged +0.92% in
  2020-2023 and +0.35% in 2024-2026. A long swing rule inherits that for
  free, so its raw average per trade overstates its skill. **Lesson:** next
  to every per-trade average for a held position, report the same-length
  random-entry return and the difference, and select on the difference.
- **(Stage 12) Work out the sample size the claim needs before running the
  test.** Five-day CNQ trades have a standard deviation of about 5%. Telling
  a true 1% average from zero needs on the order of 100 trades; the blind
  period supplied 19-51 per candidate. The Field-Fusion model's +0.99% has
  a 95% interval of -0.88% to +2.94%. **Lesson:** if the available blind
  data cannot deliver the required number of trades, say so before the run
  and plan how to get it (more symbols, more time), instead of discovering
  afterwards that neither success nor failure can be established.
- **(Stage 12) An average-per-trade target is driven by a few trades; show
  what is left without them.** Two of the Field-Fusion model's 25 blind
  trades (+13.1%, +10.3%) account for almost all of its +0.99% average; the
  other 23 average +0.06%, and the median trade is -0.40%. **Lesson:** always
  report the median and the average excluding the top one or two trades
  beside any per-trade average. This is the multi-day version of the
  project's existing "traced to one trade" rule.
- **(Stage 12) Costs stop mattering once the per-trade move is large.** At 1
  cent per share the Field-Fusion model keeps +0.97% of +0.99% per trade,
  where the same cost turns V7.1's +0.0204% negative. **Lesson:** the cost
  problem found in Stages 9-10 belongs to very small per-trade edges, not to
  CNQ; holding period is the most direct lever on it.
- **(Goal scoring) A win rate that drops break-even trades can hide a third
  of the trades.** Scored on 2024-2026, V7.1 percent-scaled wins 70.2% of
  decided trades but 46.3% of all trades, because 34% of its trades end
  within half a cent of entry. Under the first number it reaches WR2; under
  the second it reaches nothing. **Lesson:** print the scratch count and the
  wins-of-all-trades figure beside any win rate, and settle which one a goal
  means before scoring against it.
- **(Goal scoring) "Above 1% for the month" has two readings that rank the
  methods in opposite order.** The steadiness goal was first scored as the
  month's summed gross return above 1%; the owner meant the month's average
  per trade above 1%. Under the sum, Rule OR Model led with 8 of 12 months
  in every year, on 3,890 trades of +0.018% each. Under the average, no
  same-day method has a single qualifying month in 35 (best month 0.13% per
  trade) and the multi-day models lead with 3 to 5 months a year. **Lesson:**
  a summed-return measure rewards trade count, an average rewards per-trade
  edge; say which one a goal uses, in the goal's own sentence.
- **(Goal scoring) A steady monthly average needs edge and frequency
  together.** The multi-day models clear 1% per trade in some months but
  trade in only 16 to 29 of 35 months, and a qualifying month is often one
  trade. **Lesson:** report months-with-trades beside months-above-target,
  and treat a one-trade month as weak evidence.
- **(Goal scoring) A composite ranking moves with every definition under
  it.** The same fixed rule gave two different top fives before and after
  the steadiness correction. **Lesson:** fix the ranking rule before
  computing it (done here), and publish the leader of each goal, the
  after-cost flag and the trade count beside it so the ranking is never read
  alone.
- **(Stage 13) Goals that count winners reward small wins and large losses.**
  A +4% target with no stop reached WR3 and S1 with 31 winners and four
  losers of up to 17%. Win rate and months-above-target say nothing about
  the size of the losses. **Lesson:** beside any goal that counts winners,
  report the worst trade, the average loser, the capital at work when trades
  overlap, and the result of the same exit entered on any day.
- **(Stage 13) Work out what a goal requires before building for it.** A
  short calculation on training data showed S1 needs 75 to 80% directional
  accuracy with time-based exits, far beyond any model here. That redirected
  the work from forecasting to exit design after one round instead of many.
  **Lesson:** turn each goal into a required accuracy or edge first.
- **(Stage 13) Count months by entry and say so.** S places a trade in its
  entry month, so a trade that takes two months to reach its target still
  makes its entry month count. **Lesson:** state the attribution rule next to
  any per-period count.
- **(Stage 13) Set the risk limit before the performance goals are chased.**
  The owner's 5% worst-trade rule was added after model J had reached all
  three levels with losses of 17%. Under the rule J is out, and the same
  design with a 5% stop averages zero. **Lesson:** a goal set needs its
  loss limit from the start; otherwise the search finds the designs that the
  missing limit allows.
- **(Stage 13) Show what a limit costs on training data, not on the test
  years.** The effect of stops at 5, 8, 10 and 15% was tabulated on 2021-2023
  only, so the owner can choose a level without another look at 2024-2026.

## 5. Strategy-domain lessons (useful context for any new method on this instrument/timeframe)

- **A zone can play two roles (entry trigger and exit checkpoint), and a fix
  aimed at one role can silently break the other.** The Opening-Range zone
  was found not to be something the owner actually enters on (0 of 14 real
  annotated trades touched an OR-zone level as an entry), but removing it
  entirely made results worse because it also removed its value as an exit
  checkpoint for unrelated trades. The fix that actually worked was demoting
  it to exit-only, not removing it. **Lesson:** before changing or removing
  any rule component in a new method, check whether it's doing more than one
  job.
- **The single most common real-trading mistake was entering on the first
  touch of a new high/low before a zone was actually confirmed by a second
  test** -- this recurs across essentially every discretionary audit note in
  Part 1 of `06_Lessons_Learned.docx`, and is why first-touch vs. confirmed-
  zone tagging is treated as a first-class concept in the rule engine, not
  an afterthought.
- **A root cause traced to a specific, generalizable mechanism (not a single
  trade) is the bar for a real fix.** V7→V7.1's fix (reject OPEN-zone wick
  bounces that don't reclaim the day's open) came from splitting trades by
  confirmation type, zone kind, and entry price vs. the day's open, and
  found a 44% vs. 80% win-rate split that held across the full tested range
  -- not a single-trade artifact. It improved every headline metric at once,
  which is the standard this project holds every accepted change to.
- **"Let winners run" ideas have been tried four separate ways and rejected
  every time on this instrument/timeframe.** A price-proximity gate, a
  cooldown change, a 2-candle confirmation requirement, and a ratchet-gated
  version were all tested as ways to capture more of the nominal 2:1 stop/
  target ratio (realized average win and average loss are close to each
  other in practice, not 2:1, because the primary exit rule closes winners
  early). All four reduced net P&L. **Lesson for a new method:** this is a
  settled negative finding specific to this zone-bounce, mean-reversion-style
  setup -- don't re-spend research cycles re-testing "let winners run"
  variants without a genuinely new mechanism, but also don't assume the
  finding transfers to a structurally different method (e.g. a trend-
  following or breakout method) without re-testing it there.
- **A long-only design is structurally weaker in multi-week downtrends, and
  the mechanical fixes tried so far didn't help.** A trailing trend filter
  and a downtrend stop multiplier both made results worse; a downtrend zone
  filter showed a small improvement but on only 7 trades -- too fragile to
  adopt. This remains an open, unsolved problem and the most likely reason
  a short-side mirror (queued, not yet built) could add real, non-redundant
  value rather than just more of the same trades.

- **(Stage 12) How long a pullback takes to recover is not a stable
  property.** In 2021-2023, buying after a stretched pullback had started to
  turn was followed by a bounce within five days in every year. In 2025-2026
  the same entries were down 0.9% the next day and 1.0% after three days, and
  were positive only by day ten. **Lesson:** a fixed holding period tuned on
  one regime is a hidden parameter; the volatility level (1.89% a day blind
  against 2.44% in training) and the speed of the surrounding trend both
  changed the recovery time.
- **(Stage 13) First-passage exits turn a market's swing into a high hit
  rate.** For CNQ, +2% within 20 days was reached in 82 to 96% of trades and
  +4% within 60 days in 87 to 89%, in both the training and the test years.
  The cost is the tail: the trades that miss lose 6 to 17%. **Lesson:** a
  target exit is a way to shape results, not a source of edge; its average
  equals the market's drift over the holding time plus whatever the entry
  adds.
- **(Stage 13) Relative value against peers and oil was real but small.**
  The spring rule's excess was +1.3% per trade on validation and +0.4% on
  test, with half its trades short. **Lesson:** useful as a feature (it is
  inside model E), weak as a stand-alone rule.

## 6. Process lessons (how this project avoided repeating its own mistakes)

- **Persist the actual code, not just its prose description and outputs.**
  An early backtester lived only in a prior session's temporary storage and
  was lost when that session ended; Version 5 had to be rebuilt from the
  written rule spec, and the rebuild wasn't an exact match (the "second
  pullback" zone-confirmation test had never been given a precise numeric
  definition, so the rebuilt engine's reading of it differed slightly).
  **This is why every stage from Stage 9 onward ships both a results write-up
  and the actual script that produced it** (e.g. `stage10_walk_forward_
  training.py`), committed to the repository, not described only in prose.
- **Regression-check every new build against a known-good output before
  trusting anything built on top of it.** Every version change has been
  re-checked against an established known-good result before new numbers
  were reported (V6 against its own known output; Stage 8's ML pipeline
  against V7.1's official numbers; Stage 9's full-history data against the
  original 32-day window; Stage 10's smoke test against its own fold-1
  numbers). This single habit has caught real bugs every time it's been
  applied (see Section 2) and should be the first step of any new model or
  method, not an afterthought once results look plausible.
- **Log rejected experiments with the same rigor as accepted ones.** The
  REJECTED_* presets, the four rejected "let winners run" variants, the two
  rejected downtrend fixes, and the ML-alone/AND-filter variants that didn't
  beat V7.1 on net profit are all kept on file with their reasoning, not
  deleted. **Lesson:** a negative result that's well isolated (e.g. "traced
  to one trade, rejected" or "made every metric worse") is exactly as
  valuable as a positive one for stopping a future research cycle from
  re-testing the same dead end.

- **(Stage 12) Make "the blind test is run once" a property of the code, not
  a promise.** Stage 12 hashed the frozen models, logged the single blind
  run, made the script refuse a second run, kept a separate `verify` mode
  that only re-runs the identical artefact, and exercised the blind code
  path on training data first (a dry run) so a coding slip could not force
  a second look at the blind years. **Lesson:** build these guards before
  the run; they cost minutes and remove the temptation and the ambiguity.
- **(Stage 12) Publish the superseded protocol and the exploration scripts.**
  The first protocol, its validation results and the five exploration
  scripts that led to the final design are in the repository. **Lesson:**
  the path to a design is part of the evidence about it -- in this case it
  is what explains why the selected model's validation numbers were too
  good.
- **(Goal scoring) Save the per-trade list of every blind run.** Stages 10
  and 11 saved only totals, so scoring the new goals meant re-running six
  frozen configurations and first proving they reproduced the published
  trade counts and averages. They did, exactly, but only because the code
  and configurations were frozen. **Lesson:** a new question about an old
  result needs the trades, not the summary; write the trade list out at the
  time, and keep a regression check that fails loudly if a re-run differs.
  It paid off the same day: the steadiness correction was re-scored from the
  saved lists in seconds, with no re-run.
- **(Goal scoring) Restate a new goal with one worked example before scoring
  it.** The steadiness goal was scored, documented and published on a
  misreading, then redone. One line back to the owner ("a month counts when
  X; for example model M in March would count because ...") would have
  caught it. **Lesson:** when a goal's wording allows two formulas, show the
  formula and an example and get a yes before building on it.
- **(Stage 13) Publish and report each model as it lands.** Each model was
  frozen, run once, scored, put on the website and reported before the next
  was designed. **Lesson:** it keeps the record of what was known when each
  design was made, which is what makes the count of looks honest.

## 7. What this means for Stage 11 / new ML models, concretely

Tying the above back to `07_Goals_and_Targets.md`'s Target 1 (1% gross
return per day, currently 10-22x out of reach across all validated methods):

1. **Trade frequency, not just per-trade edge, is a lever worth researching
   directly.** The Rule OR Model's advantage on daily gross came from firing
   roughly 2.4x as often as V7/V7.1, not from a better per-trade edge (its
   per-trade average is in fact the lowest of the three methods tested in
   Stage 10). Any new ML model aimed at closing the Target 1 gap should be
   evaluated on *trades/day contributed*, not only on win rate / profit
   factor, and the labeling approach in Section 2 (label every zone touch,
   not just hand-rule-confirmed ones) is already set up to support this.
2. **Scale candidate volume before scaling model complexity.** Section 2's
   finding (candidate counts are small relative to what high-capacity models
   need) means the basket/multi-symbol expansion (Stage 7.3, queued) is a
   higher-value next step for ML development than a bigger model on the same
   single-symbol data.
3. **Any new model must go through the full gate before being trusted:**
   reproduce a known-good baseline bar-for-bar first (Section 2), select
   parameters only on out-of-sample fold performance with a minimum trade
   floor (Section 3), freeze before touching test years, test each blind
   year exactly once, and report net-of-cost, not just gross (Section 4).
   None of this is optional just because the model is new or the stakes
   (the 1%/day target) are higher than before -- if anything, the larger the
   target, the larger the temptation to curve-fit toward it, and the more
   this discipline matters.

## 8. Stage 11 additions (per-trade target research, 2026-11-23)

*The owner sharpened Target 1 to >1% gross **per trade** (see
`07_Goals_and_Targets.md`'s 2026-11-23 update) -- a materially harder bar
than per-day. Stage 11 (`09_Stage11_Per_Trade_Target_Research.md`) is the
research cycle run against it. These lessons generalize beyond that
specific target.*

- **Check the instrument's own volatility against the target BEFORE
  building anything, not after.** Stage 11 computed CNQ's actual daily
  high-low range (2024-2026: ~2.0-2.4% of open, on average) before writing
  a single line of model code, and that one number by itself ruled out
  every same-day trade structure for a >1%-net-of-losers-per-trade target
  -- a same-day trade cannot average more than roughly half the day's own
  total range, even with perfect entries. **Lesson: for any numeric
  per-trade or per-period target, compute the instrument's own realized
  range at the intended holding period FIRST** -- it tells you immediately
  whether the target is a modeling problem (find a better rule within a
  feasible structure) or a structural one (the holding period itself must
  change), and saves real effort that would otherwise go into tuning a
  structure that cannot reach the number by construction.
- **A multi-day/swing structure opens up per-trade magnitudes a same-day
  structure cannot reach, but trades far too infrequently to validate
  reliably on one symbol.** Stage 11's Donchian-channel breakout swing
  system produced individual blind-test trades of +7.55% and +19.43% --
  both impossible for any EOD-flattened method -- but only 9-17 total
  blind trades across 3 full years, net to a roughly breakeven-to-negative
  average. **Lesson: when a new method's edge shows up only in rare, large
  trades (a trend-following profile, not a high-frequency one), a 2-3 year
  single-symbol blind test is very likely too small a sample to tell
  "doesn't work" apart from "hasn't had enough chances yet" -- treat this
  pattern as a signal to scale sample size (multi-symbol/basket) before
  concluding the mechanism itself failed, not as a disproof on its own.**
- **"Let winners run" being rejected 4 times for the existing mean-reversion
  setup (Section 5 above) did not transfer to a genuinely different holding
  structure, exactly as flagged it might not.** Stage 11's swing system IS
  a "let winners run" design in spirit (a trailing channel exit, no fixed
  target) and, unlike the 4 earlier same-day variants, it did produce real
  outsized winners in blind testing. It still didn't net positive overall
  in this particular 3-year window -- but for a different reason (sample
  size, per the point above), not the same reason the 4 same-day variants
  failed. **Lesson: when a prior negative finding is retested on a
  structurally different method, as this project's own lessons explicitly
  recommend, a different outcome for a different reason is a useful,
  distinct result -- don't collapse it into "still doesn't work" without
  checking WHY it didn't work this time.**
- **Percent-of-price scaling a fixed-dollar rule is worth checking
  explicitly when the price level has moved a lot, but check it before
  assuming it explains a gap.** CNQ's average price rose 4.6x (2020 to
  2026) across this project's data while V7/V7.1's stop/target stayed
  fixed in cents -- a plausible, concrete reason "Avg gross %/trade" could
  be smaller than the strategy's designed edge in later years. Stage 11
  tested this directly and found an **essentially null result** (0.0205%
  vs. the original 0.0204%/trade) -- the walk-forward grid search picked
  the narrowest offset on every fold, meaning this specific mechanism
  (band/zone-touch tolerance staying fixed-dollar, and the weak-candle
  early-exit rule dominating actual captured win/loss size over the
  nominal stop/target distance) already tracks price level well enough
  through other paths. **Lesson: a plausible mechanical hypothesis for why
  a number looks small is still worth testing on its own, even when (maybe
  especially when) it later turns out not to be the explanation -- a
  quick, narrowly-scoped null result is cheap and closes off a specific,
  recurring question (reviewers/the owner will keep asking "did you
  account for the price change?" otherwise) rather than being wasted
  effort.**

## 9. Stage 12 additions (field-fusion swing research, 2026-11-23)

*Stage 12 (`10_Stage12_Field_Fusion_Research.md`) built four multi-day
candidates on 2020-2023 -- a physics-based rule, a gradient-boosted model
over features from several fields, a self-supervised transformer, and a
meta-labelled combination -- and ran each once on 2024-2026. Target 1 was
not met: the model chosen by validation lost 0.70% per trade; the best
candidate averaged +0.99% on 25 trades, not statistically distinguishable
from zero. The lessons are filed in the topic sections above, each marked
"(Stage 12)":*

- Section 1 (data): single-symbol data is the ceiling; peer and driver data
  are a prerequisite for multi-day work.
- Section 2 (ML): label every day; a pretrained transformer did not beat a
  shallow tree model; other fields' ideas work as features, not as rules.
- Section 3 (overfitting): the design search is part of the fit; a clean
  neighbourhood is not independent evidence; believe the stricter
  validation view; check thresholds by per-fold trade count.
- Section 4 (evaluation): report excess over being long; compute the
  required sample size first; show the average without the top trades;
  costs fade at multi-day holds.
- Section 5 (strategy): pullback recovery time is regime-dependent.
- Section 6 (process): enforce the single blind run in code; publish the
  superseded protocol and exploration scripts.

*Added after Stage 12, in preparation for Stage 13: one data lesson in
Section 1 on checking a source's feed and licence before first use
(`11_Peer_and_Oil_Data_Sources.md`).*

## 10. Goal-ladder scoring additions (2026-11-23)

*The owner set three goals with three levels each (gross % per trade: 1 / 2 /
more than 3; win rate: 50 / 65 / more than 75; months per year in which the
average trade is above 1%: 8 / 10 / 12 of 12) and asked for $1,000 per trade
as the dollar basis. All 16 methods were scored on 2024-2026
(`src/goals_scorecard.py`, `07_Goals_and_Targets.md`). No method reaches
level 1 on all three. The steadiness goal was first scored on the month's
summed return and corrected the same day to the month's average per trade.
The lessons are filed above, each marked "(Goal scoring)":*

- Section 4 (evaluation): show wins of all trades beside the win rate; a sum
  and an average rank methods in opposite order; a steady monthly average
  needs edge and frequency together; never read a composite ranking alone.
- Section 6 (process): save per-trade lists from every blind run and gate
  re-runs on reproducing published numbers; restate a new goal with a worked
  example before scoring it.


## 11. Stage 13 additions (peer-and-oil models, 2026-11-23)

*Stage 13 (`12_Stage13_Peer_Fusion_Research.md`) built six models with the
peer and oil data. E, a pooled gradient-boosted model, reached G1 and WR1.
J, one trade a month with a +4% target and no stop, reached level 1 on all
three goals on 2024-2026, with cautions about its loss shape and the number
of test runs. Lessons are filed above, each marked "(Stage 13)":*

- Section 1 (data): peer data supplied the independent rows the profit goal
  needed.
- Section 2 (ML): trailing-rank thresholds; rank correlation is not trade
  performance.
- Section 3 (overfitting): a gate passed in a rising market proves little;
  repeated runs change what a result means.
- Section 4 (evaluation): goals that count winners reward negative skew;
  compute what a goal requires first; state how months are attributed; set
  the risk limit before chasing the goals and price it on training data.
- Section 5 (strategy): first-passage exits shape results and carry a tail;
  relative value is a feature, not a rule.
- Section 6 (process): publish and report each model as it lands.
- Section 3 (overfitting), added after model N: a pass at the threshold is
  not a pass; write the gate before the search and accept an empty result;
  check whether a goal can be met by counting trades rather than by trading.
- Section 3, added after model P: a gate built from one regime cannot test
  for another; work out the break-even win rate; compare with the no-skill
  line on the training years before the test run.
- Section 3, added after model O's run and model Q: shift the entry by a few
  hours before believing a result; record a run made without passing the
  gate; trend direction does not rescue a monthly campaign.

## 12. Stage 15 additions (research-list methods, 2026-12-02)

*Stage 15 (`14_Stage15_Research_List_Methods.md`) tested nine methods from the
research list on one shared bench and gate, training years only. None passed;
nothing was run on 2024-2026.*

- **Build the bench before the methods.** One file fixed the trade families,
  the goals and the gate before any method was computed. Every method was then
  judged by the same 40 settings and the same reference, so "better" meant the
  same thing each time and nothing could be tuned to look good.
- **Check that the reference reproduces.** The rebuilt Stage 14 forecast gave
  exactly the Stage 14 scores (0.114 -> 0.166). Without that check a "gain"
  could be a change in the plumbing.
- **Calibration guarantees assume a stable world.** Conformal bounds meant to
  hold 70% of the time held 22-66%; quantile forecasts were worse than the
  unconditional quantile in most years. On a stock whose years differ this
  much, test a method's promise out of fold before using it.
- **Forecast score and campaign results can disagree.** The Kalman signal had
  rank IC 0.40 (the best of the project) and weak campaigns; wavelets lowered
  the forecast score and gave the best campaigns. Judge a method by the goal
  it is meant to serve, and distrust the best of many noisy settings.
- **Read the failure mode, not just the score.** Every near-miss failed goal 4
  the same way: 0-2 losing months a year, but each about -30% (two buys
  stopped at 15%). Count losing months and measure their size separately.
- **A hard loss cap is a strategy, not a free fix.** A -2% monthly floor kept
  months near -3% but closed half the trades on ordinary dips and removed the
  profit. Price a constraint on the training years before adopting it.
- **Use filtered, not smoothed, regime probabilities.** hmmlearn's
  predict_proba uses later days; a regime filter must use the forward
  algorithm only.
- **Look for clustering before modelling it.** Daily jumps in CNQ barely
  cluster (Hawkes self-excitation 0 to 0.14), so a jump filter had nothing to
  act on. Fit the simple version first.
- **Missing values can hide or fake a signal.** The Stage 13 oil residual had
  only 74 valid days in 2021 because of gaps in the oil fund's series; the
  Kalman version, which skips gaps, used the full year.

- **(Stage 15, after runs 23 and 24) A training near-miss shrinks on unseen
  years.** The best of 1,640 training settings (wavelets: +2.79%, 92.9%, S
  8/10/8) gave +1.48%, 82.8%, S 5/10/7 on 2024-2026; meta-labelling went from
  +2.18% to +1.56%. Expect roughly half the per-trade edge to survive a pick
  made from many settings, and judge a candidate by its margin, not its peak.

## 13. Stage 16 additions (model V, sector-anchored hedged reversion, 2026-12-02)

- **Hedge the part you are not betting on, not the part you are.** Hedging a
  forecast of CNQ's own direction removed the profit (Stage 14); betting on
  the gap between CNQ and XLE and hedging the sector kept the edge and, for
  the first time, kept every training year's losing months within -3%.
- **Small losing months and many good months are separate problems.** Once
  the hedge controlled the size of losses, the binding limit became how often
  the signal fires (17 of 34 months had a trade). Checking more often in the
  day added trades on the same days, which brought the deep months back.
- **Test the mechanism on the peers before believing it.** The same engine
  lost or broke even on all five peers; the CNQ result rests on 64 trades.
- **Translate a goal into the statistics it demands.** Goal 4 needs a monthly
  mean-to-spread ratio of about 1.5 (annual Sharpe about 5); the best tested
  models reach about 0.3. Compute this before designing, so the size of the
  gap is known.
- **(After run 25) Loss control on training years is a hypothesis, not a
  property.** Model V kept every training year within the losing-month rule;
  on 2024-2026 it had 3-4 losing months a year (worst -8.8%). The hedge still
  cut the worst month from about -30% to about -9% and kept the average trade
  positive, so the mechanism is real but weaker than the training years said.

## 14. Stage 17 additions (model W, three-engine ensemble, 2026-12-02)

- **Combine engines that use different information, with fixed weights.**
  Equal-weight ranks of the oil, sector and macro engines beat each engine
  alone in 18 of 48 settings without fitting any weight.
- **Choose how to hold, not only whether to trade.** Hedging with XLE only
  when the macro engine expects the sector to be weak raised profit per trade
  in 21 of 24 pairs of settings.
- **Use the fundamental law before designing.** Annual ratio ~ IC x sqrt(independent
  bets). Goal 4 needs about 5; one stock with IC 0.3-0.4 and 12-25 independent
  bets a year gives about 1-2. Without more independent bets or a much stronger
  forecast, no model design can close that gap.

- **(Goal 4 eased to -10%, 2026-12-02) Relaxing one half of a two-sided goal
  exposes the other.** With the loss floor at -10%, no model or training-year
  design reaches GM1; the eight months of +5% a year became the binding half.
  Re-run the upper-bound search after every goal change before promising
  anything.
- **(Stage 18 probe) Under goal 4 at -10%, one trade a month turns each month
  into one yes/no bet.** The goal then needs about a 90% win rate with a signal
  in nearly every month; the signals reaching that win rate fire in only about
  half the months, and trading every month gives 60-70%.

## 15. Stage 19 addition (basket of six oil stocks, 2026-12-02)

- **A basket helps only if its bets are independent.** Six oil producers
  traded on their own signals in one account added trades but not independent
  outcomes: the monthly mean/spread ratio rose only from 0.09 to 0.15 (median),
  and the worst months deepened from about -10% to about -40%, because the
  stocks stop out together in sector slides.


## 16. Stage 20 additions (second research list; does more data help?, 2026-12-02)

- **Test "more data" directly before collecting it.** A learning curve (train on
  the last 6, 12, 18, 24 months or all, then forecast the next year), an
  old-against-recent split and a CNQ-only against pooled comparison cost
  minutes. On this project's data, more history did not bring a steady gain,
  older rows still carried skill on their own, and pooling five more stocks made
  CNQ's forecast worse (2023 IC 0.42 alone vs 0.26 pooled). Two folds give wide
  intervals, so report them.
- **Deep sequence models do not beat a tree model on a few thousand daily rows.**
  LSTM, TCN, N-BEATS, N-HiTS, PatchTST and a TFT each had at least one training
  year with IC near zero or negative. Their higher profit per trade on the bench
  came from choosing among many settings on the same years.
- **Never run two PyTorch/LightGBM jobs at once on a 2-core machine.** OpenMP
  threads spin against each other: a 15-second job took over 10 minutes.
- **Reinforcement learning needs many more episodes than three years of one
  stock give.** A PPO agent with a reward built from the goals learned to trade
  (67-71% winners) but did not learn to avoid the losing months.
- **Chart pictures of 5-minute bars carried no forecast (IC about 0).** Daily
  chart pictures carried a weak one (0.12). This repeats, with a CNN, the
  project's first finding about reading 5-minute screenshots.
- **Synthetic data does not create information.** Jittered resampling and a
  TimeGAN-style generator left the LSTM's skill unchanged or lower.
- **A regime-age filter is cheap and helped the most.** Bayesian online
  change-point detection with model R's forecast traded only in price regimes
  at least 20 sessions old met all four goals in two training years. It shares
  the same weakness as every monthly campaign: two buys stopped in one month
  give -30%, below the -10% floor.
- **Bars-based order-flow estimates add little to a daily forecast.** Kyle's
  lambda and Amihud illiquidity carried some signal on their own (IC 0.16 and
  0.11), but added to model R they raised CNQ's IC only from 0.166 to 0.182.
- **(Runs 26-27) The regime-age filter held up best out of sample.** Model R
  traded only in price regimes at least 20 sessions old kept a 90.7% win rate
  and +1.38% a trade on 2024-2026 (training +2.13%), and its 2026 met goal 4.
  The LSTM kept its steady months (9 / 8 / 8) but its profit per trade fell to
  +0.80%. Simple filters built on an existing forecast degrade less than a new
  deep network chosen among many settings.

## 17. Stage 21 addition (model AA, guarded pyramid, 2026-12-02)

- **The losing-month floor can be built in.** Buying the second $1,000 only
  after the first trade is up, and then moving the first trade's stop to its
  entry, caps a month's loss at about one stop. With stops of 9.5% or less,
  50 of 72 settings kept every training-year month within -10% (earlier
  designs: about -30%).
- **But the cap moves the problem, it does not remove it.** Smaller stops are
  hit more often, so losing months rose to two to four a year. A +5% month
  then needs both trades to reach their target, and the second is only bought
  on strength, so at most 6 such months came in the weakest year.
- **Adding campaigns inside a month that is already up makes it worse.** A
  later stopped trade often turned a winning month into a losing one (AA2).
- **(Run 28) The floor held out of sample, the profit did not.** On 2024-2026
  model AA kept every month within -10% (worst -9.7%), as designed, but its
  profit per trade fell from +1.48% to +0.78% and it had only 4-5 months of
  +5% a year. A structural guarantee carries over to new data; a forecast's
  edge shrinks.

## 18. Stages 22-24 addition (validation layer, forward test, month accounting, 2026-12-02)

- **Count the trials, then deflate.** About 20,030 configurations have been
  tried. Allowing for that, every model's 2024-2026 Sharpe ratio is about what
  the best of 20,000 random strategies would show (deflated Sharpe about 0).
  Even counting only the 34 models run on the test years, none reaches 0.95.
- **Rank by the chance of a passing year, not by the average trade.**
  Resampling each model's months gives a direct chance that a year meets all
  four goals. The ranking changes: model M (rank 1) has 0, because its losing
  months break goal 4; model Z has 0.35. This chance is now the bar a new model
  must beat (Gate F).
- **The search itself overfits.** Across the 31 ranked models, the best on one
  half of the months is below the median on the other half in 67% of splits.
  White's reality check gives the best model p = 0.35.
- **Only forward data is clean now.** 2024-2026 has been used 28 times. A
  pre-registered forward test (frozen artefacts with hashes, forward start
  2026-11-23, 12-month minimum) is the only honest confirmation left.
- **A month rule needs an engine with many good trades.** The +5% profit lock
  did what it should on a daily-entry engine: about one fewer losing month and
  1.5 more months of +5% over three years. But the daily entries made only
  +0.1% to +0.55% per trade, against +2.13% for Z's one-campaign setting, and
  open trades pushed months to -21% to -33%. Scale-out raised the average trade
  but cost months. Fix the trades first; accounting rules only fine-tune them.

## 19. Stage 25 addition (adaptive exits, 2026-12-02)

- **A stop inside the daily noise kills the edge.** CNQ moves 2-2.5% a day.
  Stops of 3-5% (sized to keep two stopped buys within the -10% floor) were hit
  before the +3% target so often that the win rate fell by about 25 points and
  the average trade went to about zero. Gaps still produced -15% months.
- **Breakeven stops are the same mistake in another form.** Moving the stop to
  entry after a partial gain turned most winners into flat trades: the win rate
  fell by 26 points and the months of +5% fell by about nine over three years.
- **A volatility-sized target helps the per-trade goals, not goal 4.** 1.25 x the
  20-day range gave +2.62% a trade and the best chance yet of a year passing G,
  WR and S (0.83) on the training years, but fewer months of +5% in calm years.
- **Report PBO with the effect sizes.** PBO was low (0.01) only because the 24
  settings differ by a lot, not because any of them beats the reference.

## 20. Stage 25b addition (checks, capped engine, sized stakes, runs 29-31, 2026-12-02)

- **Look at the neighbours before believing a peak.** The 1.25 x ATR target had a
  0.55 chance of a passing training year; 1.125 x and 1.375 x had 0.39 and 0.28.
  On 2024-2026 it made +1.29% a trade against +1.38% for the fixed +3% it was
  meant to improve. A setting whose neighbours are much worse is fitted noise.
- **A risk cap is a seat belt, not an engine.** Capping open stops at 10% with a
  floor guard cut the worst months from about -30% to about -12%, but the daily
  entries still made only +0.7% a trade at a 63% win rate.
- **Scaling the stake changes the months, not the edge, and can break a limit.**
  Volatility-scaled stakes gave the best bootstrap chance of a passing test year
  (0.40), but calm-month stakes of up to $2,000 turned a 15% stop into -18.9% of
  $1,000. Score sized trades per $1,000 of stake and check the loss limit on
  that basis.

## 21. Stage 26 addition (EIA oil-event engine, 2026-12-02)

- **Check a scheduled event against the tape before using it.** The EIA release
  time (Wednesday 10:30, Thursday 11:00 after a Monday holiday) was confirmed by
  USO's volume spike (3.4x the prior bars, >2x in 75% of 179 weeks).
- **Always run a placebo day.** The oil surprise's correlation with CNQ's next 1-5
  days was 0.02 / 0.02 / -0.01 on release days and 0.08 / 0.04 / -0.04 on
  Tuesdays: the event adds nothing. CNQ does not catch up with oil after the
  report; it has already moved within 30 minutes.
- **Rare, edgeless trades look safe.** Months were shallow only because there were
  one or two small trades in them.

## 22. Stage 27 addition (second engine and combination, 2026-12-02)

- **A second engine on the same stock is not an independent engine.** The RSI(2)
  reversal rule fired 0.5-1 times a month and its months moved with model Z's
  (correlation up to 0.43): its trades come in the same oil-driven months.
- **PBO is meaningless when half the family contains the reference.** It was 0.00
  because every "Z + reversal" setting beat every lone reversal setting.
- **Check where added trades land.** The best combination raised the chance of a
  passing training year from 0.56 to 0.61 with 17 extra trades, but its worst
  month deepened from -30% to -38%.

## 23. Stage 28 addition (triple-barrier labels and a drift switch, 2026-12-02)

- **Compare on the same months.** 60-session labels left no 2021 fold, so those
  forecasts were scored on 2022-2023 only (Z's good years). Against model R's
  forecast on the same months the "gain" vanished (0.92-0.98 vs 0.98).
- **Matching the label to the exit did not change the ranking of days.** The
  triple-barrier forecasts correlate 0.29-0.40 with the 20-day return, like
  model R; their correlation with the label was slightly better in 2023 and as
  poor in 2022.
- **A performance-based drift switch trades less, not better.** Standing aside
  when the recent rank correlation turned negative raised profit per trade by
  0.2 points but cut the chance of a passing year by 0.09.

## 24. Stages 29-35 addition (filters, tails, options, scope, final freeze, 2026-12-02)

- **Warning signs did not precede model Z's bad month.** 40 filters built from oil
  volatility, the futures curve, the Brent-WTI gap, credit, equity fear, oil trend
  and CNQ's own tail measures (semi-deviation, EVT loss, jumps, drawdown) all kept
  the -30% month of 2021; none beat Z.
- **Check that a variant actually differs.** The EVT stop (3 x the 99% one-day loss,
  capped at 15%) equalled the 15% stop on every signal day; its settings were
  duplicates.
- **Defined risk costs the win rate.** Model-priced call spreads held every month
  within -10%, but a spread pays only if the price is above the strikes at expiry,
  while a share trade wins when the target is touched once: 61-77% winners
  instead of 95%.
- **Restating a goal is not a method.** Easing goal 4 alone does not bring any
  tested model to level 1 on all four; the binding limit is the number of
  independent bets.
- **Freeze before looking.** The Stage 25b models were added to the forward test
  by an addendum written before any forward trade was scored, without changing
  the original pre-registration.

## 25. Runs 32-34 addition (best of Stages 28, 30, 32 on 2024-2026, 2026-12-02)

- **A different forecast is not a better one.** The triple-barrier campaign (AE)
  had 10 months of +5% in 2024 against Z's 7, then lost money in 2025; overall
  +1.00% against Z's +1.38%.
- **Filters that failed on the training years failed the same way on new data.**
  The oil-volatility and downside-swing filters again removed good months and
  kept the -30% months (+0.53% and +0.76% a trade).

## 26. Models AH-AK addition (2026-12-02)

- **A forecast built for buying does not tell you when to sell short.** The bottom
  ranks of model R's forecast lost money as shorts (-0.2 to -0.9% a trade).
- **The floor can be engineered with a monthly loss budget.** One trade at a time,
  each stop = 10% + the month's closed profit: every month within -10% in 20 of 24
  settings, 95.6% winners at best.
- **More trades on one stock means weaker trades.** Looser entries, shorter holds
  and a price grid raised trades to 2-5 a month but cut profit per trade to about
  0-1% and raised losing months.

## 27. Model AL addition (2026-12-02)

- **A good 20-day forecast is not a good entry for a quick target.** The oil-lag
  signal (rank correlation 0.33 with the next 20 sessions, 0.32 with model R)
  made only +0.2-0.8% a trade as an entry for a +2.5-3% target; combined with
  model R it added trades but not months of +5%.

## 28. Model AM addition (2026-12-02)

- **Measure how far winners dip before tightening a stop.** 16 of model Z's 53
  winning buys fell more than 5% below entry before reaching +3%. A 10% stop
  shared by two buys (about 5% each) sold them at a loss: win rate fell from
  94.6% to 66-86%.
- **Check the code by reproducing the reference.** With a 30% budget the pooled
  stop never binds, and AM matched model Z trade for trade.
- **Exact ties need a tolerance.** Two +2.5% exits sum to 4.99999..., which a
  ">= 5" test misses.

## 29. Model AN addition (2026-12-02)

- **Split the result by position in the sequence.** In the best chain setting the
  first buys won 18 of 18 (+3.11%), while buys made at once after a +3% win lost
  -1.13% (72% winners). The total hid two different trades.
- **CNQ tends to pull back after a quick +3% rise.** Buying at that moment is
  buying the top of a short swing.

## 30. Model AO addition (2026-12-02)

- **A diagnosis can be right and still not be enough.** Re-buying on a 2% pullback
  after a win lifted second buys from -1.13% to +0.57% a trade, but the first buy
  on a strong day (+3.09%, 22 of 22) remains the only high-quality trade, about 0.7
  a month.

## 31. Model AP addition (2026-12-02)

- **Test the explanation, not only the strategy.** Buying every fresh forecast
  crossing showed the edge is not freshness: crossings on the month's first strong
  day made +1.9% to +3.3% a trade, other fresh crossings -1.1% to +0.9%.

## 32. Model AQ addition (2026-12-03, scope widened by the owner)

- **More good trades came from other stocks, not from more CNQ trades.** Adding one
  buy a month in each refiner (own forecast) gave +2.3% a trade at 94% winners and
  lifted P(year passes all four) from 0.56 to 0.67 with PBO 0.03.
- **Same-sector stocks share the crash.** The refiners' months moved with CNQ's
  (correlation 0.76); in July 2021 four energy buys were stopped on one day (-57%).
- **A floor measured in % of one stake caps how many trades can be open.** With 15%
  stops, any two buys stopped together break a -10% floor.

## 33. Run 35 addition (model AQ on 2024-2026, 2026-12-03)

- **A training-year warning about one month is still a warning.** The single July
  2021 crash month in training became two refiner-only crash months in 2024
  (April, October: three refiner stops each). Months of +5% held up (7 / 9 / 10),
  the floor did not.

## 34. Model AR addition (2026-12-03)

- **Independence needs skill too.** Non-energy funds moved apart from CNQ (monthly
  correlation about -0.2), but model R's oil-built features had no skill on them
  (rank correlation -0.05 to -0.21) and their trades lost money.

## 35. Model AS addition (2026-12-03)

- **The floor and the +5% months pull against each other.** One trade slot fed
  by CNQ and three refiners held every month near -10% at worst, but made only
  1.7 trades a month (months of +5% 7 / 9 / 5); several slots (model AQ) gave the
  months but broke the floor.
- **Choosing the highest forecast across stocks loses CNQ's best day.** CNQ's
  trades fell to +0.4% when picked on rank instead of on its first strong day.

## 36. Model AT addition (2026-12-03, owner's "middle design")

- **A breakeven-gated second slot keeps the floor.** Allowing a second trade only
  once the first is at breakeven held every month within -10% in 12 of 16
  settings, the best floor result with several stocks.
- **But floor-safe designs top out near two trades a month.** AS and AT both gave
  about 1.7-1.9 trades a month and P(year passes) about 0.3 on CNQ + refiners.

## 37. Model AU addition (2026-12-03, transformer field)

- **Attention across assets did not add skill.** A transformer with stocks as tokens,
  trained on the trade label (+3% before -10% in 20 sessions), had rank correlation
  about 0 with the label on the oil producers and -0.15 with the next 20 sessions
  on CNQ (model R about +0.3). 91-594 training days are far too few for it.

## 38. Model AV addition (2026-12-03, online-learning / RL field)

- **Learning from finished months cannot dodge the first crash.** An exponential-
  weights learner over four engines settled on the best one (AQ) and inherited its
  July 2021 month; with 60-session holds, no month was "known" until August 2021.
  A floor needs a switch that acts on information from before the crash.

## 39. Model AW addition (2026-12-03, physics / random-matrix field)

- **A fragility signal from before the month can protect the floor.** The
  60-session absorption ratio (top-5 eigenvalue share of 26 symbols' correlations)
  flagged July 2021 in advance; running the two-slot engine in flagged months and
  the AQ basket otherwise gave every month within -10%, months of +5% 7 / 10 / 9,
  P(year passes) 0.82 and deflated Sharpe 0.88 - the best of the project.
- **But one event and PBO 0.70 make it fragile evidence.** Every setting that did
  not flag July 2021 kept the -57% month.

## 40. Run 36 addition (model AW on 2024-2026, 2026-12-03)

- **A switch built on one training event caught one of five test events.** The
  market-wide fragility measure flagged October 2024 (AT -10% instead of AQ -39%)
  but not the refiner-only crash of April 2024 or CNQ's own -30% months, and the
  cautious months cost trades: +0.85% a trade against AQ's +1.17%.

## 41. Model AX addition (2026-12-03, risk / CVaR field)

- **A joint-tail gate built from past joint returns cannot tell good from bad
  buys.** Skipped buys made +2.10% a trade, kept buys +2.29%.
- **One 15% stop alone breaks a -10% floor.** The floor can only hold if stops
  almost never happen in a month, or if a month's stops add up to at most 10%.

## 42. Model AY addition (2026-12-03, regime field)

- **A buy-and-hold drawdown regime is the wrong signal for a buy-the-dip strategy.**
  The jump model's "bear" days were the strategy's best entries (skipped buys
  +2.4% to +3.0% against +1.7% to +2.2% kept), and it did not flag the sudden
  July 2021 crash.

## 43. Model AZ addition (2026-12-03, control / volatility-managed field)

- **Volatility-managed exposure needs volatility clustering.** July 2021 came out
  of a calm period (stress percentile about 0.2), so capping open trades by
  recent volatility removed good trades in calm months but not the crash trades.
- **Win rate and +5% months can move in opposite directions.** Fewer trades at a
  93% win rate still gave fewer months reaching +5%.

## 44. Model BA addition (2026-12-03, crash-risk econometrics field)

- **Negative skew warns earlier than volatility.** Before July 2021 the skew
  percentile was about 0.48 against volatility's 0.2; it was the first slot rule
  whose skipped buys were not better than the kept ones.
- **The floor can be held, but only by trading less.** Skew with two slots held
  the -10% floor in all three years (worst -6.3%) with 54 trades and only one +5%
  month in 2023. Next: change the exit, not the entry, when skew is high.

## 45. Model BB addition (2026-12-03, crash-risk exits)

- **A smaller stop in high-risk periods cuts winners first.** The buys made when
  skew was high made +1.8% to +3.0% with a 15% stop and -0.4% to +1.8% with a 5% or
  10% stop. A risk reading that does not separate failing buys cannot choose the stop.

## 46. Model BC addition (2026-12-03, portfolio insurance)

- **A floor enforced during the month sells recoverable dips.** A -8% kill switch
  held the floor in all three years but fired in 11 of 34 months; the closed trades
  made -4.0% where the normal exit would mostly have reached +3%.
- **Gaps leak through a floor.** On 2021-07-19 the basket opened below the floor, so
  a -10% switch still gave -14.9%.

## 47. Model BD addition (2026-12-03, cross-asset trend)

- **Independence without an edge does not help.** Trend-following trades in SPY,
  GLD and TLT were negatively correlated with CNQ's months (-0.07 to -0.33) but made
  -3.6% to +1.3% a trade; all three funds' trend trades lost in 2022.
- **A +3% target suits CNQ's volatility, not a broad fund's.** Low-volatility funds
  need weeks to reach it, so a second source must move about as much as CNQ.

## 48. Model BE addition (2026-12-03, volatility / fear premium)

- **The fear premium is real but small over weeks.** SPY bought on VIXY spikes made
  +0.2% to +0.6% a trade at best, and lost when bought one day later; the 2022
  bear market had many spikes that kept falling.

## 49. Model BF addition (2026-12-03, microstructure / limit orders)

- **Model Z's dips are mostly noise, not information.** A second stake bought by a
  limit 3% below the first made +2.41% a trade (first buys +2.48%, Z's next-morning
  buy about +1.78%); only 1 of 21 was stopped. Adverse selection was weak.
- **A limit misses the months that run away.** Fills came in about three months of
  four; the fallback buy after a run-up made only +1.0% to +1.2%.

## 50. Model BG addition (2026-12-03, confirmation entries)

- **Add on dips, not on strength.** A buy-stop 1.5-2.5% above model Z's first buy
  made only +0.7% to +1.2% a trade and crowded out the better dip buys.

## 51. Model BH addition (2026-12-03, scaling in)

- **Dip stakes are the best trades, but they land in months that already pass.** A
  ladder at 3% and 6% below the signal made +2.31% a trade (95.3% winners; the 6%
  stakes +3.29% with no stop) and lifted P(G, WR, S) to 0.80, yet P(all four) stayed
  at Z's 0.56 and July 2021 got worse (-39%). PBO 0.04, the first stable family.
- **The whole remaining gap is one kind of month:** a sudden sector crash right after
  a signal.

## 52. Model BI addition (2026-12-03, jump detection)

- **The goal-4 crash was a staircase, not a jump.** July 14-19, 2021: four falls of
  2-5% with rising volatility; no day crossed 3 bipower standard deviations on XLE or
  CNQ. Jump tests catch shocks, not slides.

## 53. Model BJ addition (2026-12-03, risk budgeting)

- **A 10% price stop is better than 15% for model Z's first stake** (+2.66% a trade,
  27 of 28 winners). With a dip stake under the same stop, the floor held in all
  three years and P(G, WR, S) reached 0.94 (DSR 0.85), the best in the project.
- **The floor and +5% months still pull apart:** a 5% dip comes in about 4 months of
  10, so most months had one stake and could not reach +5%.

## 54. Model BK addition (2026-12-03, RL: contextual bandits)

- **A bandit learns the right second stake but pays for exploring.** UCB1 on CNQ's own
  signals moved from Z's fixed buy to the dip ladder and reached 96.4-96.6% winners,
  +2.5% a trade and July 2021 at -24%; but 2021, its learning year, had only 4 months
  of +5% (P(all four) 0.52 vs Z 0.56). Pooling six stocks was worse.

## 55. Model BL addition (2026-12-03, RL: optimal stopping)

- **Learned exits say "hold".** Approximate dynamic programming on past trajectories
  found holding better in almost every state; risk-averse utilities sold recoverable
  dips (profit fell to +0.4-0.7%). A crash unlike past trades cannot be learned from them.

## 56. Model BM addition (2026-12-03, constrained RL)

- **Putting the goal in the reward beat model Z** (P(all four) 0.62 vs 0.56; +2.70% a
  trade, 97.5% winners, P(G, WR, S) 0.95): the learner chose the dip ladder by itself.
- **A floor learned from experience cannot stop the first breach.** The Lagrange
  multiplier rose only after July 2021, the one breach in three years.

## 57. Model BN addition (2026-12-03, distributional RL)

- **A goal-probability learner needs optimism.** With pseudo-outcomes at +3%, no action
  could reach +5%, ties went to "one stake", and the dip actions were never tried.
- **One stake until the signal proves itself** halved July 2021 (-15%) and kept
  P(all four) at 0.57.

## 58. Dip audit (2026-12-03, after the RL research review docs/64)

- **July 2021 was not separable from recoverable dips by session 2.** XLE's two-day
  move was -2.01 sd against -1.89 for a winning signal (October 2023); peers were all
  down on both days in five winning signals too. Only a threshold set at July 2021's own
  value would flag it. On this sector, no early-information RL design can honestly beat
  about 0.62.

## 59. The five review designs BO-BS (2026-12-03)

- **Every design hit its kill rule.** A rule-only slide guard brought July 2021 to the
  floor (-10.0%) but sold recoverable dips (-13.9% month in 2022, 2 fewer +5% months);
  a learned safety critic trained on a slide-rich simulator fired in most months
  (+0.2-0.8% a trade). Designs that kept the guard on inherited its false alarms;
  the certification wrapper kept BM ("No Solution Found").
- **A simulator full of slides makes a learned guard alarmist**; calibrating it needs
  a real slide rate, and the data hold one slide.

## 60. The five latest-RL designs BT-BX (2026-12-03)

- **The floor and the +5% months traded off in every design.** BU (randomized-prior
  ensemble) and BV (conformal dial) held every month inside -10% but played one stake
  (0-4 months of +5% a year); BT2 (CMA-ES on the yearly score), BW (ESPER-style
  cloning) and BX (in-context year policy) kept the +5% months (P(all four) 0.59, 0.60,
  0.47) but lost -20% in July 2021. None beat BM (0.618).
- **A simulator for a signal strategy must start on signal days**, and a slide layer
  must not double-count slides the bootstrap already holds: the first BT run had a flat
  fitness (P(year passes) 0 for every rule) for both reasons. Pooled six-name signals
  breach the floor in about 20% of simulated months, so the pooled evidence alone does
  not support goal 4.

## 61. Runs 37-39: the top three RL models on 2024-2026 (2026-12-03)

- **The best training RL model held up best, but short of training.** BM (constrained RL)
  made +1.72% a trade with 91.7% winners and a chance of a passing test year of 0.40
  (training +2.70%, 0.62); it ranks first of 45 on the scoreboard and its 2026 meets
  goal 4. BW made +1.28% (2026 meets goal 4); BT2 +0.51%.
- **An online learner cannot price a breach it has seen once.** All three lost more than
  10% in May 2024; BM's breach price rose afterwards but the ladder still won on value.
- **Tighter stops cost recoverable trades on the test years too.** BW's 10% stops were
  hit in July 2024, where 15% stops recovered to +3%.

## 62. Seven deep-learning designs CA-CG (2026-12-03)

- **Dense training labels did not make the slide separable.** Networks trained on about
  22,000 pseudo-entry checkpoints (CA), a group-masked cross-asset autoencoder (CB), a
  neural-gain regime filter (CE) and a simulation-trained PFN (CG) kept the +5% months
  but none flagged July 2021 at a 4% false-alarm budget, except CB's Deep SAD head,
  which also flagged four recoverable months.
- **The PFN's own posterior agrees with the dip audit:** P(slides separable early) was
  about 0.1 on dense data; it rose to 0.5-0.8 only after July 2021 was in its context.
- **A policy trained through a smooth yearly scorecard learns the ladder and the
  guarded stake**, but with no real events at its first refit it plays safe for a whole
  year: floor held, no +5% months in 2021.
- **Calibrated tail models and retrieval both hold the floor by trading less** (CF, CD).

## 63. Runs 40-43: deep-learning settings on 2024-2026 (2026-12-03)

- **Three slide detectors made no exit on the test years**; their trades equal model Z
  with 10% stops (+1.37%, 87.0% winners, 2026 meets goal 4, May and July 2024 and
  January 2025 below -10%). The soft-scorecard policy chose the dip ladder and deepened
  May 2024 to -30%.
- **Fix every random seed before trusting a training result.** CB Deep SAD's
  floor-holding result came from an unseeded mask generator; with a seed, July 2021 was
  -20% again.
- **Test code paths that only appear with more data.** The PFN context builder crashed
  at the first 2024 refit (more than 256 past signals), a case training never reached.

## 64. Seven mathematical designs DA-DG (Stage 78, 2026-12-03)

- **The joint shape of the multi-asset path carried information the 2-day z-scores missed.**
  The depth-2 path signature of eight channels over sessions 1-2, scored against earlier
  winning entries (M3, DC), sold out of July 2021 at the session-2 close and held the
  -10% floor in every training year with P(year passes all four) 0.680 against Z10's
  0.645 (DSR 0.96). It is one event: depth 3 missed July, and three 2022 false alarms
  cost the 2022 +5% months (gate A failed). Treat path shape as a lead, not a rule.
- **A sufficient risk bound can be too loose to act on.** The conditional Busseti-Ryu-Boyd
  ledger (M1) refused a single 10%-stop stake whose true chance of touching the floor was
  about 0.10-0.15, far below the tolerance: it held the floor by not trading. Use exact
  probabilities for a single large bet and keep the floor-gap check (stops of open stakes
  within the remaining budget), which alone rules out Z's unprotected pair.
- **Model-optimal control inherits the model's view of a slide.** The LSM dynamic program
  (M2) could withhold stake 2 in July 2021 only by withholding it in most months, because
  the HMM's 'slide' state is a high-volatility state present about 38% of the time.
- **The forecast's edge per signal is thin against the barrier geometry.** The calibrated
  win probability averaged 0.767 against a no-skill regime-switching first-passage
  probability of 0.754 (and 0.842 with fitted drift): a certificate demanding an edge
  removes most second stakes (M5).
- **Sector co-exceedances self-excite even though CNQ's own jumps do not** (branching ratio
  0.39-0.57), but the hazard at the July 2021 signal was half the alarm level (M6).
- **Satisficing with a breach-size penalty prefers one stake.** The least fragile certified
  action was one stake or the 2.6% target, never Z10, so +5% months vanish (M7).
- **Run heavy work where the data live.** On the owner's Mac (M3 Pro) the whole stage ran in
  339 s with no price file leaving the project folder. MPS has no float64, so calibration
  stays on the CPU; with identical random numbers the GPU's float32 barrier exits matched
  float64 exactly, and signatures to 2e-7.
- **Smoke runs are trials too.** Three design details changed after the smoke run (DA's
  beta, the DA/DG scenario pool, DG's utility); the 20 smoke settings are in the ledger.

## 65. Runs 44-45: mathematical designs on 2024-2026 (2026-12-04)

- **One training event is not a detector.** The path-signature exit (DC) that caught July 2021
  did not flag May 2024, July 2024 or January 2025, and fired once on the August 5, 2024
  market-wide sell-off, which recovered within days: 2024 lost 1.21% a trade.
- **A sector-clustering hazard (DF) never reached its threshold on the test years**, so its
  trades equal model Z with 10% stops: the fourth detector family with no effect out of sample.
- **Never key a cache by Python object id across rebuilt objects.** Freed objects' ids are
  reused; the run script's outcome cache silently attached labels to the wrong signals. The
  training-trade fingerprint check caught it before anything was scored; keep such checks
  in every blind script.

