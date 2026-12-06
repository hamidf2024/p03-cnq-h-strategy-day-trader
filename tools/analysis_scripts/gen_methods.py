# Generates the "Methods tested, by field" section with origin tags (Known method / New design).
K, N = 'k', 'n'
FIELDS = [
 ('rules', 'Hand rules and classic systems', 'Rule-based entries and exits, written by hand or taken from trading practice', [
   ('V1&ndash;V7.1', 'St 1&ndash;10', 'Zone-bounce day-trading rules from the owner&rsquo;s chart zones: opening range, prior-day levels, candle confirmation', N, 'the owner&rsquo;s own zones; support/resistance is a classic idea'),
   ('V7.1 %', 'St 11', 'V7.1 with stops and targets as a percent of price', N, 'variant of V7.1'),
   ('Donchian', 'St 11', 'Channel breakout swing system, long-only and long + short', K, 'Donchian channels; &ldquo;Turtle&rdquo; rules'),
   ('P', 'St 13', 'Dip-timed campaign: first day 5% below the 10-day high', K, 'buy-the-dip after a pullback'),
   ('Q', 'St 13', 'Long when the trend is up, short when it is down', K, 'trend following'),
   ('&mdash;', 'St 26', 'Oil-event engine around the weekly EIA inventory report', K, 'event-driven trading on inventory surprises'),
   ('&mdash;', 'St 27', 'Short-term reversal as a second engine', K, 'Connors RSI(2)'),
   ('AH', 'St 36', 'Model Z plus a short campaign when the forecast ranks low', K, 'long/short on forecast ranks'),
   ('AP', 'St 44', 'Buy whenever the forecast newly turns strong', K, 'signal-crossing entries'),
 ]),
 ('ml', 'Machine learning', 'Gradient-boosted trees, linear models, ensembles and labelling methods', [
   ('Rule OR / AND', 'St 8&ndash;10', 'Gradient-boosted classifier on zone touches, combined with the rule', K, 'ML filter on a trading rule'),
   ('B', 'St 12', 'Field-Fusion GBM over 33 features from physics, signal processing and statistics', N, 'own cross-field feature set; GBM is known'),
   ('D', 'St 12', 'Fusion gate: the physics rule (A) vetoed by the tree model', N, 'own combination'),
   ('E', 'St 13', 'Peer-Fusion GBM trained on six oil stocks together', K, 'pooled panel GBM (Gu, Kelly &amp; Xiu 2020)'),
   ('G', 'St 13', 'Ensemble of trees, ridge and a cross-asset transformer, ranks averaged', K, 'rank-averaged ensemble'),
   ('H, L', 'St 13', 'Model E with a target and stop (H) or a 5% stop (L)', K, 'fixed bracket exits'),
   ('R', 'St 14', 'Macro-fusion GBM with 51 market features (oil curve, Brent, gas, refiners, currency, credit, volatility)', K, 'GBM on macro features'),
   ('T', 'St 15', 'Campaign on a forecast with wavelet features', K, 'wavelet multi-scale features'),
   ('U', 'St 15', 'Meta-labelling: a second model vets each signal', K, 'meta-labelling (L&oacute;pez de Prado 2018)'),
   ('&mdash;', 'St 15', 'Conformal prediction filter; quantile forecasts for targets and stops', K, 'split conformal; quantile regression'),
   ('&mdash;', 'St 20', 'Symbolic regression, Gaussian processes', K, 'genetic programming; GP regression'),
   ('AE', 'St 28', 'Triple-barrier labels with uniqueness weights, and a drift switch', K, 'L&oacute;pez de Prado 2018'),
 ]),
 ('dl', 'Deep learning', 'Sequence models, transformers, image models and the seven Stage 75 designs (three of them hybrids)', [
   ('C', 'St 12', 'PatchTST-style encoder self-trained on 5-minute bars, then a linear probe', K, 'PatchTST (Nie et al. 2023)'),
   ('in G', 'St 13', 'Small cross-asset transformer reading six stocks, oil and the sector', K, 'cross-asset attention'),
   ('Y', 'St 20', 'LSTM forecast driving a monthly campaign', K, 'LSTM (Hochreiter &amp; Schmidhuber 1997)'),
   ('&mdash;', 'St 20', 'TCN, N-BEATS, N-HiTS, PatchTST, temporal fusion transformer', K, 'published architectures'),
   ('&mdash;', 'St 20', 'CNNs on 20-day and two-day chart pictures', K, 'Jiang, Kelly &amp; Xiu 2023'),
   ('&mdash;', 'St 20', 'Synthetic training data: block resampling and TimeGAN', K, 'TimeGAN (Yoon et al. 2019)'),
   ('AU', 'St 50', 'Stocks-as-tokens transformer trained on &ldquo;+3% before &minus;10%&rdquo;', K, 'cross-sectional attention'),
   ('CA', 'St 75', 'PEH-NET: competing first-passage hazards (target / stop / neither) re-checked after entry, trained on 22,000 pseudo-entry checkpoints of 26 symbols', N, 'survival analysis, linear recurrences, meta-labelling'),
   ('CB', 'St 75', 'CONTAGION-MAE: autoencoder that hides whole asset groups; the group that moves beyond what the others explain flags a slide (Mahalanobis or Deep SAD)', N, 'masked autoencoders; co-movement reconstruction; Deep SAD'),
   ('CC', 'St 75', 'SOFT-SCORECARD: policy trained by gradient through a smooth yearly four-goal scorecard (Gumbel-softmax actions)', N, 'decision-focused learning; soft sorting'),
   ('CD', 'St 75', 'ANALOG-ATTENTION: attention over earlier entries and their counterfactual outcomes; stays small when no analog matches', N, 'X-Trend; retrieval; neural processes'),
   ('CE', 'St 75', 'NEURAL-GAIN FILTER (hybrid): two-regime sector-drift filter whose gain and switching hazard are learned', N, 'KalmanNet; IMM switching filters'),
   ('CF', 'St 75', 'TAIL-ATLAS (hybrid): neural quantile + generalised-Pareto tail of the further fall, with conformal risk control', N, 'neural EVT (EQRN); conformal risk control'),
   ('CG', 'St 75', 'SLIDE-PRIOR PFN (hybrid): transformer meta-trained on simulated markets, read in-context on real data; also estimates whether slides are separable', N, 'TabPFN; ForecastPFN'),
 ]),
 ('rl', 'Reinforcement learning and online learning', 'Agents and bandits that learn which stakes, exits or engines to use; 18 methods', [
   ('&mdash;', 'St 20', 'PPO agent rewarded on the four goals', K, 'PPO (Schulman et al. 2017)'),
   ('&mdash;', 'St 20', 'Hedge weights and a Thompson-sampling bandit over signals', K, 'Freund &amp; Schapire; Thompson sampling'),
   ('AV', 'St 51', 'Each month, choose the engine (Z, AQ, AT, AS) by exponential weights', K, 'Hedge / exponential weights'),
   ('BK', 'St 67', 'LinUCB and UCB1 choose the second stake, signal by signal', K, 'Li et al. 2010; Auer et al. 2002'),
   ('BL', 'St 68', 'Exits learned by approximate dynamic programming on past trades', K, 'Longstaff &amp; Schwartz 2001'),
   ('BM', 'St 69', 'Constrained RL: bonus for +5% months, learned price on months below &minus;10%', K, 'RCPO (Tessler et al. 2019)'),
   ('BN', 'St 70', 'Goal-probability RL: Dirichlet beliefs over month outcomes, maximise P(+5%) &minus; P(breach)', N, 'distributional bandit built for the yearly goal'),
   ('BO', 'St 72', 'SLIDE-GUARD: exit both stakes on a sector-confirmed slide, with a learned safety critic', N, 'after Recovery RL (Thananjeyan et al. 2021)'),
   ('BP', 'St 72', 'BELIEF-ADD: time the second stake by the belief that a slide has started', N, 'after Bayes-adaptive RL / PEARL'),
   ('BQ', 'St 72', 'SAUTE-YEAR: year planner with budget states and a hard shield', K, 'Saute RL (Sootla et al. 2022) with exact DP'),
   ('BR', 'St 72', 'ADVERSARY-CERT: adversarial stress test, certify or keep the incumbent', N, 'robust adversarial RL + Seldonian-style fallback'),
   ('BS', 'St 72', 'OPT-GOAL / PESS-FLOOR: optimistic on +5% months, pessimistic on the floor', N, 'satisficing bandit built for goal 4'),
   ('BT, BT2', 'St 73', 'SCORECARD-ES: CMA-ES optimising the yearly goal score in a simulator', K, 'CMA-ES (Hansen); OpenAI ES'),
   ('BU', 'St 73', 'PRIOR-ENSEMBLE: 30 bootstrapped trees with random priors gate the second stake', K, 'randomized priors (Osband et al. 2018); REDQ'),
   ('BV', 'St 73', 'CONFORMAL-DIAL: aggressiveness dial moved by conformal decision theory', K, 'Lekeufack et al. 2023; conformal risk control'),
   ('BW', 'St 73', 'ESPER-CLONE: stake mode cloned from cluster-average outcomes', K, 'ESPER (Paster et al. 2022)'),
   ('BX', 'St 73', 'DPT-YEAR: in-context year policy meta-trained on simulated years', K, 'Decision-Pretrained Transformer (Lee et al. 2023)'),
 ]),
 ('phys', 'Maths, physics and signal processing', 'Models of how prices move, regimes and jumps', [
   ('A', 'St 12', 'Spring-release rule: Kalman equilibrium price with Ornstein&ndash;Uhlenbeck reversion', K, 'OU mean reversion'),
   ('F', 'St 13', 'Peer-and-oil spring: buy or sell when CNQ strays from peers and oil', K, 'residual stat-arb (Avellaneda &amp; Lee 2010)'),
   ('&mdash;', 'St 12', 'Hurst exponent, permutation entropy, rough-path signatures as features', K, 'published estimators'),
   ('&mdash;', 'St 15', 'Hidden Markov regimes, Hawkes jumps, transfer entropy, Kalman oil beta, model-predictive exits', K, 'published methods'),
   ('Z', 'St 20', 'Regime-age campaign: trade model R only when a change-point detector says the regime is settled', N, 'BOCPD (Adams &amp; MacKay 2007) used as a filter'),
   ('AW', 'St 52', 'Fragility switch: absorption ratio of 26 symbols chooses AQ (calm) or AT (fragile)', N, 'absorption ratio (Kritzman et al. 2011)'),
   ('AY', 'St 55', 'Statistical jump model; skip buys in its &ldquo;bear&rdquo; state', K, 'Nystrup et al.; Shu &amp; Mulvey 2024'),
   ('BI', 'St 65', 'Sell on a jump day of the sector or CNQ', K, 'Lee &amp; Mykland 2008 jump test'),
   ('&mdash;', 'St 32', 'Extreme-value (generalised Pareto) stops; downside semivariance filter (AG)', K, 'EVT; semivariance'),
 ]),
 ('camp', 'Campaign and exit design', 'When to buy within the month and how to sell', [
   ('I', 'St 13', 'First-passage campaign: forecast above its median, 2% target, no stop', N, 'own design'),
   ('J', 'St 13', 'One trade a month on the first strong forecast day, +4% target', N, 'own design'),
   ('K, M', 'St 13', 'J with a 5% stop (K) or a 15% stop (M)', N, 'variants of J'),
   ('N', 'St 13', 'Two trades a month, one per half-month', N, 'own design'),
   ('O', 'St 13', 'One signal, two buys at different times', N, 'own design'),
   ('X', 'St 18', 'One trade a month sized to make +5% alone', N, 'own probe'),
   ('AA', 'St 21', 'Guarded pyramid: three forecasts, regime filter, second buy only once the first wins', N, 'own design'),
   ('AB', 'St 25', 'Targets and stops sized to the 20-day range; break-even and decaying targets', K, 'ATR-sized exits'),
   ('AD', 'St 25', 'Stakes scaled to volatility', K, 'volatility targeting'),
   ('AN, AO', 'St 42&ndash;43', 'Buy again only after a win, or after a win and a 2&ndash;3% pullback', N, 'own sequencing rules'),
   ('BF', 'St 62', 'Second stake by a limit order below the first', K, 'limit-order entry'),
   ('BG', 'St 63', 'Dip limit or buy-stop above, whichever fills first', K, 'one-cancels-other bracket'),
   ('BH', 'St 64', 'Dip ladder: extra stakes 3% and 6% below the signal', K, 'scaling in'),
 ]),
 ('risk', 'Risk and money management', 'Controlling the month, not just the trade', [
   ('V', 'St 16', 'CNQ against its sector: long CNQ, short a Kalman-beta amount of XLE', K, 'beta-hedged pair'),
   ('W', 'St 17', 'Three engines with a hedge switch', N, 'own design'),
   ('&mdash;', 'St 24', '+5% monthly profit lock and partial profit taking', K, 'profit lock; scale-out'),
   ('AC', 'St 25b', 'Many-trade engine with open risk capped', N, 'own design'),
   ('AI, AJ', 'St 37&ndash;38', 'One trade at a time; each stop = 10% plus the month&rsquo;s banked profit', N, 'own monthly loss budget'),
   ('AK', 'St 39', 'Budgeted price grid', K, 'grid trading'),
   ('AM', 'St 41', 'Two buys under one shared stop at the month&rsquo;s budget', N, 'own design'),
   ('AS, AT', 'St 48&ndash;49', 'One or two trade slots across stocks; AT is the owner&rsquo;s &ldquo;middle design&rdquo;', N, 'own designs'),
   ('AX', 'St 54', 'Monte-Carlo joint-tail gate on each buy', N, 'from CVaR and conformal risk control'),
   ('AZ', 'St 56', 'Open-trade cap scaled by volatility', K, 'volatility-managed exposure (Moreira &amp; Muir 2017)'),
   ('BA', 'St 57', 'Open-trade cap scaled by negative skew and downside volatility', K, 'crash-risk exposure'),
   ('BB', 'St 58', 'Keep every buy; smaller stop when skew is high', N, 'own design'),
   ('BC', 'St 59', 'Month kill switch on the running total', K, 'CPPI (Black &amp; Jones 1987)'),
   ('BJ', 'St 66', 'One price stop for both stakes; second stake only on a dip', N, 'own risk-budget design'),
   ('AF', 'St 30', 'Oil-volatility, curve, credit and fear filters', K, 'published filters'),
   ('&mdash;', 'St 33', 'Defined-risk option spreads (model-priced)', K, 'bull call spreads'),
 ]),
 ('breadth', 'Breadth and independent sleeves', 'More trades from other symbols', [
   ('&mdash;', 'St 19', 'Basket of six oil stocks in one account', K, 'diversification'),
   ('AL', 'St 40', 'Loss-budget engine fed by model R and CNQ&rsquo;s lag behind oil', N, 'own design'),
   ('AQ', 'St 45', 'CNQ model Z plus the same campaign on refiners, each with its own forecast', N, 'own design'),
   ('AR', 'St 47', 'CNQ plus non-energy funds with their own forecasts', N, 'own design'),
   ('BD', 'St 60', 'Time-series momentum sleeve in SPY, GLD and TLT', K, 'Moskowitz, Ooi &amp; Pedersen 2012'),
   ('BE', 'St 61', 'Buy SPY after a fear spike', K, 'VIX-spike buying'),
 ]),
 ('val', 'Validation', 'Checks that keep the results honest', [
   ('&mdash;', 'all', 'Walk-forward training with purged labels; one frozen, logged run per model', K, 'purged walk-forward'),
   ('&mdash;', 'all', 'No-skill line: buy every day with the same exit', K, 'benchmark comparison'),
   ('&mdash;', 'all', 'Peer-stock, shifted-entry and leave-one-stock-out checks; leak checks', K, 'robustness checks'),
   ('&mdash;', 'St 22', 'Deflated Sharpe ratio, probability of backtest overfitting, White&rsquo;s reality check', K, 'Bailey &amp; L&oacute;pez de Prado; White 2000'),
   ('&mdash;', 'St 22', 'Block-bootstrap chance that a year passes all four goals; Gate F', N, 'built for this project&rsquo;s goals'),
   ('&mdash;', 'St 71', 'Dip audit: could sessions 1&ndash;2 tell July 2021 from the dips that recovered?', N, 'own audit'),
 ]),
]

def esc_attr(s): return s
rows = []; nk = nn = 0
for fid, title, sub, items in FIELDS:
    fk = sum(1 for i in items if i[3] == K); fn = len(items) - fk; nk += fk; nn += fn
    rows.append(f'<tr class="fh"><td colspan="4"><b>{title}</b> <span>{sub} &middot; {fn} new, {fk} known</span></td></tr>')
    for m, st, what, og, basis in items:
        tag = '<span class="og new">New design</span>' if og == N else '<span class="og known">Known method</span>'
        rows.append(f'<tr data-og="{og}"><td class="mm">{m}<span>{st}</span></td><td>{what}</td><td>{tag}</td><td class="bs">{basis}</td></tr>')
html = f'''  <section id="methods">
    <h2>Methods tested, by field</h2>
    <p class="sub">Every model and method, grouped by the kind of idea, with the stage where it was tried and where it came from. Each was trained on 2020&ndash;2023 only. Results are in the stage list and the loop tables above.</p>
    <div class="ogkey">
      <div class="card"><span class="og known">Known method</span><p>A published method or common trading practice, used largely as published. The source is named; what this project added is the setting and the goals it was scored on.</p></div>
      <div class="card"><span class="og new">New design</span><p>Designed in this project, usually by combining or changing known parts. No published version was found in the project&rsquo;s literature reviews (docs/20, 46, 64, 67). That is not a guarantee nobody has tried it.</p></div>
      <div class="card ogcount"><div><b>{nn}</b><span>new designs</span></div><div><b>{nk}</b><span>known methods</span></div><div><b>{nn + nk}</b><span>entries in all</span></div></div>
    </div>
    <div class="ogf" role="group" aria-label="Show"><button type="button" data-f="all" aria-pressed="true">All</button><button type="button" data-f="n" aria-pressed="false">New designs</button><button type="button" data-f="k" aria-pressed="false">Known methods</button></div>
    <div class="card"><div class="table-scroll"><table class="mtab">
      <thead><tr><th>Model &middot; stage</th><th>What it is</th><th>Origin</th><th>Built on</th></tr></thead>
      <tbody>
        {chr(10).join("        " + r for r in rows).lstrip()}
      </tbody>
    </table></div>
    <p style="font-size:13.5px;color:var(--muted);margin:12px 0 0">&ldquo;&mdash;&rdquo; marks methods tested inside a stage without their own model letter. Pattern recognition from the 11 screenshots was ruled out: far too few images to train a network.</p></div>
  </section>
'''
open('/home/claude/pub/new/methods_section.html', 'w').write(html)
print(nn, nk)
