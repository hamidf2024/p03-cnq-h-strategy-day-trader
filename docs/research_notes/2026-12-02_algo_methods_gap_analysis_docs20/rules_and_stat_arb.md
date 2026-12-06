# Rule-based, technical, classic systematic and statistical-arbitrage methods for a single US-listed oil stock (CNQ) — catalogue and gap analysis

Scope reminder (from assignment): CNQ on NYSE, 5-minute bars Jul 2020 – Nov 2026, plus 25 peers/ETFs (SU, CVE, IMO, XOM, CVX, USO, XLE, USL, BNO, UNG, VLO, MPC, PSX, XOP, OIH, ENB, TRP, FXC, UUP, EWC, SPY, VIXY, TLT, HYG, GLD). Long-only by default, $1,000 per trade, stop at 5% or 15%. Targets: average trade >= +1%, win rate >= 50%, >= 8/12 months with average trade > 1%, >= 8 months summing >= +5%, at most two losing months each no worse than -10%. Train 2020-2023, test once 2024-2026.

Already tested (per assignment): zone bounces (opening range, prior-day high/low, candle confirmation); Donchian/Turtle breakout long-only and long/short; percent-of-price stops/targets; dip-timed monthly campaign (buy after 5% drop from 10-day high); trend-following short side; monthly campaign with +3-5% targets; two buys per month; hedged CNQ vs XLE with Kalman beta (residual mean reversion); peer "spring" residual z-score vs peers and oil; six-stock oil basket.

Method used: 10 web searches and 18 page fetches (Sept-Dec 2026 web). Where a page could not be fetched (SSRN, ScienceDirect), I relied on abstracts from RePEc/IDEAS or conference summaries and say so. Numbers not verified this session are flagged in Gaps, not stated as findings.

---

## 1. Intraday patterns (ORB, VWAP, intraday momentum, overnight vs intraday, end-of-day, gaps, time-of-day)

### Takeaway
Intraday edges documented for US equities and oil are real but small (roughly 0.1R per trade, or a few basis points a day), and independent replications show they mostly disappear after spread and slippage. The two leads most relevant to an oil stock are (a) intraday momentum conditioned on the EIA release half-hour on Wednesdays and (b) end-of-day reversal / last-half-hour effects. None of them on its own plausibly reaches the project's +1% average per trade, so intraday rules are best used as entry timing or filters for multi-day holds.

### Catalogue (method, description, holding period, evidence, data, fit)

**1a. Opening-range breakout (ORB), "stocks in play" variant (Zarattini/Barbon/Aziz)**
- Description: take the direction of the first N-minute candle (5 min in the main paper). Enter on a break of the range, stop at the opposite extreme of the range, exit at the close or at a large R-multiple target. Trade only names with abnormal relative volume or news ("stocks in play").
- Holding period: intraday, minutes to the close.
- Evidence: the authors report that the top-20 "Stocks in Play" 5-min ORB portfolio returned >1,600% net from 2016-2023 (S&P 500: ~198%), with Sharpe 2.81 and annualized alpha of 36%. They say ORB remains effective with 15-, 30- and 60-minute ranges, but the page gives no per-length numbers and states no cost assumptions — [Concretum Group summary](https://concretumgroup.com/a-profitable-day-trading-strategy-for-the-u-s-equity-market/).
- A QuantConnect replication covered only 2016: Sharpe 2.396 vs SPY 0.836, with 17 of 25 ORB-length/universe combinations beating the benchmark. Community comments report win rates of about 17% for the code as written, a roughly 10% drawdown during COVID, and that a $50 minimum price hurt performance. None of this is verified, and the post shows no post-2016 results — [QuantConnect research](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/).
- Original single-instrument ORB (Zarattini & Aziz, "Can Day Trading Really Be Profitable?", SSRN 4416622): first 5-min candle direction, stop at the candle's other extreme, target 10R or the close. The paper reports a 24% hit rate, +0.13R per trade and 33%/yr on QQQ with 4x leverage, counting commissions but no spread or slippage — [MQL5 replication blog](https://www.mql5.com/en/blogs/post/776235).
- Independent replication on NQ, SPX, Dow, DAX and FTSE CFDs, Jan 2015 – Jun 2026. Gross results reproduce: NQ +0.131R, 23.2% hit rate. Net of spread and slippage, nothing is significant: NQ +0.002R; SPX -0.081R; Dow -0.081R; DAX -0.038R; FTSE -0.079R. The rule lost in 2015-2017, and 2021-2026 gave at most +0.06R on NQ. Against a random-direction benchmark it beat on NQ, DAX and FTSE by about 0.1R (t ≈ 2) — [MQL5 replication blog](https://www.mql5.com/en/blogs/post/776235).
- Data: 1- or 5-min OHLCV plus relative volume. CNQ data is enough.
- Fit: poor for the goals. The win rate is far below 50% by design (17-24%), and the edge per trade (~0.1R) is around one round-trip cost. CNQ is a "stock in play" only on news or earnings days. ALREADY PARTLY TESTED: opening-range zone bounces were tested, but the low-win-rate breakout-to-close variant with a relative-volume filter appears not to have been. It is a materially different variant, but low priority.

**1b. VWAP trend (price above VWAP = long, below = short/flat)**
- Description: hold long while price is above session VWAP and flip or flatten below it. Variants add a minimum distance or deadband from VWAP, skip the first minute, and flatten before the close.
- Holding period: intraday, several flips a day.
- Evidence: Zarattini & Aziz report that $25k on QQQ grew to $192,656 net of commissions (+671%) from Jan 2018 to Sep 2023, with max drawdown 9.4% and Sharpe 2.1 (buy-and-hold: +126%, MDD 37%, Sharpe 0.7). Win rate and slippage are not stated — [Concretum Group summary](https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/).
- Replication critiques: QuantConnect users found the original code performed "very poor[ly]". A 2% deadband helped but stayed "far from" the paper. One config-matched LEAN port reproduced in-sample behaviour, but out-of-sample results were "a lot less exciting than the headline numbers" after realistic spreads. Jared Broad said it is very sensitive to the minimum filter and "gets eaten alive by covid" — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/).
- Data: 1-5 min OHLCV (VWAP is computable from bar volume).
- Fit: poor as a standalone. It has many small trades with an average far below 1% and a low win rate. It may be useful as a filter (only take long entries when price is above VWAP). NOT in the tested list.

**1c. Intraday momentum: first half-hour predicts last half-hour (Gao, Han, Li & Zhou, JFE 2018)**
- Description: if the return from the prior close to 10:00 is positive, buy at 15:30 and sell at the close (short if negative).
- Holding period: 30 minutes.
- Evidence: on SPY 1999-2012, R² was about 2% (4.3% during the financial crisis). A first-half-hour timing strategy earned 6.34%/yr. The effect is stronger on high-volatility days, recession days and some macro-news days — [Alpha Architect](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/). Published reference: [RePEc JFE 129(2) 394-414](https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414).
- Crude oil version: on USO 2006-2018, only the first half-hour predicts the last half-hour (positively), and the overnight component carries most of the information. A timing strategy yields "substantial profits", but the abstract gives no figure. Routine inventory announcements shape intraday volume, but "do not predict the last half-hour's returns" — [Wen, Gong, Ma & Xu, Economic Modelling 2021 (IDEAS abstract)](https://ideas.repec.org/a/eee/ecmode/v95y2021icp374-384.html).
- Contrasting EIA-day result: on EIA announcement days the third half-hour (10:30-11:00 ET, when the report is released) significantly and positively predicts the last half-hour. On non-EIA days only the first half-hour does, driven by its overnight component. The effect is stronger in high-volatility periods. The authors attribute it to informed trading and liquidity provision — [Indriawan, Lien, Wen & Xu, Energy Journal 44(5), 2023, exec summary](https://www.iaee.org/ej/ejexec/ej44-5-Xu-exsum.pdf); [IDEAS record](https://ideas.repec.org/a/sae/enejou/v44y2023i5p149-172.html). Note the apparent tension with Wen et al. 2021 on whether announcements matter. The 2023 paper conditions on the announcement half-hour itself, while the 2021 abstract refers to the announcement information.
- Data: CNQ 5-min bars plus USO/BNO 5-min bars, and an EIA calendar (Wednesdays 10:30 ET, shifted after holidays).
- Fit: moderate as a signal, poor as a standalone trade. A 30-minute hold cannot average +1%. But "Wednesday 10:30-11:00 USO and CNQ direction" is a cheap, testable conditioning signal for entering at 15:30 and holding overnight or for several days. NOT in the tested list.

**1d. End-of-day reversal (Soebhag, Baltussen & Da, 2024)**
- Description: stocks that lost the most from the prior close to 30 minutes before the close tend to rebound in the last half-hour, and winners give back.
- Holding period: 30 minutes.
- Evidence: on US common stocks 1993-2019, a daily long-short quintile strategy earned 0.035%/day gross value-weighted (~8.8%/yr) and 0.044%/day equal-weighted. Net figures are not given — [CXO Advisory summary](https://www.cxoadvisory.com/?p=46335).
- Data: 5-min bars.
- Fit: poor standalone (a few bps). Conceptually, a weak CNQ day is a mild argument for buying near the close rather than mid-day. NOT tested.

**1e. Overnight vs intraday return decomposition ("tug of war", Lou, Polk & Skouras, JFE 2019)**
- Description: split each day into close-to-open and open-to-close returns. Stocks with high past overnight returns keep earning overnight and lose intraday, and the reverse holds for intraday winners. Momentum-type premia accrue overnight.
- Holding period: overnight (close to open) or intraday, rebalanced monthly in the paper.
- Evidence: an overnight-winner-minus-loser portfolio earned a 3.47%/month overnight 3-factor alpha (t = 16.83) and -3.02% intraday (t = -9.74). For price momentum, the overnight CAPM alpha is 0.98% (t = 3.84) and the intraday alpha is about zero. Momentum, time-series momentum, earnings momentum and short-term reversal earn their premia overnight. The authors note costs would make the strategies much less profitable — [Lou, Polk & Skouras PDF](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf).
- Data: daily open and close. CNQ data is enough.
- Fit: moderate as a design insight for the long-only CNQ book. It implies that holding overnight rather than flattening intraday is where trend and momentum returns accrue for momentum-type signals. It argues against pure day-trading rules for a trend thesis. NOT explicitly tested (the tested items are intraday zone trades and multi-day campaigns, with no overnight-only rule).

**1f. Gap fade / gap-and-go**
- Description: fade opening gaps toward the prior close (gap fill), or follow large news gaps that hold the opening range.
- Holding period: intraday.
- Evidence: I found no peer-reviewed or rigorous independent study with net-of-cost numbers in this session. Search hits were vendor and blog pages (e.g. [TradingView Gap Fill Statistics script](https://id.tradingview.com/script/Z6OZBtbQ-Gap-Fill-Statistics/), [tastylive large-gap probability](https://www.tastylive.com/news-insights/the-probability-of-closing-a-large-gap)), which I did not rely on. Related academic finding: in crude oil (USO) the overnight component of the first half-hour predicts the last half-hour positively, i.e. continuation, not fade — [Wen et al. 2021](https://ideas.repec.org/a/eee/ecmode/v95y2021icp374-384.html).
- Fit: unknown. The oil evidence points to gap continuation over the rest of the day rather than fade. NOT tested.

**1g. Time-of-day seasonality** — covered implicitly by 1c-1e (open and close half-hours are where predictability concentrates). No separate CNQ-specific source found.

### Inferences
- Rough sizing (my estimate, not sourced): CNQ's typical daily range is a few percent. A 0.1R edge on a 0.5-1% stop is about 0.05-0.1% per trade, an order of magnitude below the +1% target. Intraday-only rules are structurally unlikely to meet the goals unless they hold through the close into multi-day positions.
- The most oil-specific intraday asset is the EIA-day third-half-hour signal, because it is tied to a known information event in CNQ's driving commodity. It is cheap to test with USO/BNO and CNQ 5-min bars.
- Lou-Polk-Skouras plus the oil overnight finding suggest an "enter near the close, exit next day or later" design dominates "enter at the open, exit at the close" for momentum-type signals.

### Gaps
- I could not access the full Indriawan et al. (2023) or Wen et al. (2021) papers. Sample period, R², and strategy returns net of cost for the EIA-day signal are unknown.
- No study found that tests intraday momentum or EIA effects on oil equities (CNQ, SU, XOM) rather than USO or futures.
- No rigorous net-of-cost gap-fade evidence for single large caps found.
- The Zarattini ORB paper's exact cost model and per-ORB-length figures were not visible.

---

## 2. Calendar and event effects (day-of-week, turn-of-month, pre-holiday, opex, PEAD, dividends, EIA, OPEC)

### Takeaway
The classic calendar anomalies have largely decayed in US large caps: the turn-of-month [0:3] window is roughly gone over the past decade, pre-holiday effects have been fragile since the late 1980s, and PEAD has been absent in large caps since about 2006. The only calendar or event hooks with credible oil-specific evidence are the weekly EIA release (via intraday predictability) and the general finding that oil-price moves are underreacted to by equities with a lag of days.

### Cited Findings
- **Turn-of-month (TOM)**: classical window [0:3] (last day plus 3) earned ~12 bps/day in 1897-1986 (Lakonishok & Smidt) and 15-20 bps/day for international ETFs 1996-2012. In recent data, the [0:3] effect on US equity ETFs is only a few bps and not significant, "has largely disappeared over the past decade", and has faded to zero on QQQ, with an inverse effect on IWM. Canada (EWC-like) was one of the exceptions where [0:3] was still significant. The broader [-3:3] window still shows 5-12 bps/day on most equity ETFs but has trended down. Long-only TOM strategies on SPY/QQQ/IWM had lower CAGR than buy-and-hold, assuming 5 bps one-way costs — [QuantSeeker](https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they).
- Contrasting view: a 2022 thesis on US stocks 1986-2021 finds TOM present (0.55% average per four-day window holding all stocks), and turn-of-year at 1.66% per window, concentrated in small, volatile, low-momentum stocks. Turn-of-quarter has diminished — [Harbourfront Quant newsletter](https://harbourfrontquant.substack.com/p/do-calendar-anomalies-still-work).
- **End-of-month reversal (Graziani 2024)**: returns from the fourth Friday to month-end are negatively correlated with the next month's S&P 500 return, reported in and out of sample — [Harbourfront Quant](https://harbourfrontquant.substack.com/p/do-calendar-anomalies-still-work).
- **Pre-holiday**: Quantpedia's indicative 6.39%/yr is its own calculation from a 0.239% DJIA pre-holiday daily return over 1896-2002, not a backtest. Hansen & Lunde find calendar effects diminished from the late 1980s except in small caps. An S&P 500 study for 2014-2018 found positive abnormal returns around several holidays, with the day before the holiday best (short sample) — [Quantpedia pre-holiday](https://quantpedia.com/strategies/pre-holiday-effect).
- **PEAD**: "stock prices fully reflect earnings surprises on the announcement date". PEAD has been absent for large stocks since 2006, and has recently disappeared for microcaps too — [Martineau, Critical Finance Review 11(3-4)](https://nowpublishers.com/article/Details/CFR-0122).
- **EIA weekly report (Wed 10:30 ET)**: on EIA days the release half-hour predicts the last half-hour return in crude oil. See 1c — [Energy Journal exec summary](https://www.iaee.org/ej/ejexec/ej44-5-Xu-exsum.pdf).
- **Oil-price underreaction ("Striking oil", Driesprong, Jacobsen & Maat, JFE 2008)**: changes in oil prices predict stock market returns worldwide. A rise in oil prices lowers future stock returns, and predictability strengthens with lags of several trading days, which the authors read as investor underreaction — [RePEc abstract](https://econpapers.repec.org/RePEc:eee:jfinec:v:89:y:2008:i:2:p:307-327).

### Inferences
- For a single large-cap Canadian oil name, TOM, pre-holiday and day-of-week effects are unlikely to deliver +1% per trade (they are bps/day effects even where alive). At best they are tie-breakers for which day to enter a monthly campaign. The project already runs monthly campaigns, so a TOM-timed entry (buy day -3 to 0, hold into the new month) is a cheap materially-different variant to test. The Canada exception in the QuantSeeker results is mildly encouraging.
- PEAD should not be pursued on CNQ (a large cap) as drift. Earnings-day volatility is better treated as a "stock in play" day for 1a, or as a day to avoid.
- "Striking oil" suggests a slow-diffusion channel: oil moves over the last several days may not yet be priced into equities. For an oil producer the sign should be positive (oil up implies CNQ catches up), unlike the market-wide negative sign. This overlaps with the tested "spring residual vs oil" idea. A materially different variant would be a pure lagged-oil-return signal (USO/BNO 3-10 day return minus CNQ return) without a z-score, used as a long entry filter.

### Gaps
- No session evidence found for options-expiration-week effects, ex-dividend effects (CNQ pays a quarterly dividend), OPEC-meeting event studies on oil equities, or day-of-week effects in 2015-2026. These remain unverified. OPEC dates and dividend dates would need an external calendar (not in OHLCV).
- No CNQ- or energy-sector-specific TOM study found.

---

## 3. Classic technical systems (MA crossovers, time-series momentum, 52-week high, RSI(2)/Bollinger/Connors, Keltner, Ichimoku, volume/OBV, S/R detection)

### Takeaway
Short-term mean reversion in an uptrend (Connors RSI(2)-type) is the classic technical family with the most favourable profile for the project's win-rate target. It typically shows >60% winners, but averages well under +1% per trade on diversified universes. Time-series momentum and trend rules are statistically weaker at the single-asset level than the 2012 headlines suggested. Ichimoku, Keltner and OBV have no credible independent evidence that I could find.

### Cited Findings
- **RSI(2) mean reversion (Connors)**: rules are close > 200-day MA, close < 5-day MA, RSI(2) < 10, buy next open, exit when close > 5-day MA. On Nasdaq-100 constituents Dec 2006 – late 2025, with up to four slots: win rate 64.33%, average winner +2.33%, average loser -3.02%, annual return 17.84%, max drawdown 29.15%, profit factor 1.45, Sharpe 1.10. No subperiod (decay) breakdown is given — [Backtest substack](https://backtest.substack.com/p/the-2-period-rsi-a-simple-system). The implied average trade is about +0.42% (0.6433×2.33 − 0.3567×3.02). This is my arithmetic, not the author's.
- **Time-series momentum (TSMOM)**: Moskowitz, Ooi & Pedersen (2012) tested 55 futures and forwards, 1985-2009, and found TSMOM "everywhere". Huang, Li, Wang & Zhou (JFE 2020) found that, asset by asset, 47 of 55 assets have t < 1.65, and only three have significant out-of-sample R² for 2000-2015. The pooled t = 4.34 is not significant against bootstrap critical values (4.83-12.53). A TSMOM strategy performs "virtually the same" as a strategy based on historical mean returns — [Alpha Architect](https://alphaarchitect.com/2020/03/an-empirical-challenge-for-trend-following/); [RePEc](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:3:p:774-794).
- **Momentum accrues overnight**: time-series and price momentum premia are earned close-to-open, not intraday — [Lou, Polk & Skouras](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf).

### Inferences
- RSI(2)/Connors fits the 50%+ win-rate goal better than breakout systems. But diversified results average about +0.4% per trade, so meeting +1% on a single stock would require (a) deeper oversold triggers (e.g. RSI(2) < 5, or multiple down days) traded less often, (b) using CNQ's higher volatility relative to NDX names (unknown), or (c) adding a peer or oil filter. A single-stock, long-only, one-position version will have few trades a year. The project's "8 of 12 months" requirement then becomes hard because many months will have zero trades.
- The tested "dip-timed monthly campaign (buy after 5% drop from 10-day high)" is a cousin of short-term mean reversion. RSI(2) with a 200-day trend filter and a "close > 5-day MA" exit is a materially different exit logic (quick, signal-based exit instead of a +3-5% target). It counts as a gap.
- MA crossovers and 12-month TSMOM on one stock: Huang et al. imply weak single-asset predictability, and Donchian (a close relative) was already tested. Low priority.
- 52-week-high proximity (George-Hwang style) is a cross-sectional anomaly. It does not translate naturally to one stock (gap — no session source).

### Gaps
- No session sources were found for Bollinger %b, Keltner, Ichimoku, OBV/volume indicators, algorithmic support/resistance, or the 52-week-high effect with 2015-2026 net-of-cost numbers. The report writer should treat their effectiveness as unverified.
- No subperiod decay analysis for RSI(2) was found. Connors Research has a "Does Mean Reversion Still Work?" piece ([TradingMarkets](https://tradingmarkets.com/?p=1593757)) that I did not fetch.

---

## 4. Statistical arbitrage (cointegration pairs, distance method, PCA/eigenportfolio residuals, ETF arb, lead-lag, cross-listing, commodity-equity spreads)

### Takeaway
Classic stat-arb (pairs, PCA/ETF residual reversion) shows a clear historical edge, but with strong post-2002 decay and big sensitivity to spreads. The project has already tested the two most natural variants (CNQ vs XLE Kalman residual, CNQ vs peers and oil residual). Cross-listing arbitrage (TSX vs NYSE) is a latency/HFT game and not viable with 5-min bars. The untested angles are lead-lag (oil or ETFs leading CNQ at short horizons) and lagged oil underreaction at multi-day horizons.

### Cited Findings
- **PCA / ETF residual stat-arb (Avellaneda & Lee 2010)**: PCA-based strategies had an average annual Sharpe of 1.44 net of costs over 1997-2007, falling to 0.9 over 2003-2007. ETF-based strategies had Sharpe 1.1 over 1997-2007 and degraded similarly after 2002. Adding volume information ("trading time") lifted ETF-based Sharpe to 1.51 over 2003-2007 — [Quantitative Finance 10(7) abstract](https://ideas.repec.org/a/taf/quantf/v10y2010i7p761-782.html).
- **Distance-method pairs, UK (Bowen & Hutchinson)**: 1980-2012 net returns were 6.2%/yr (top 5 pairs) and 8.9%/yr (top 20) vs 10.9% for the FTSE All-Share, with volatility of about 4.4-5.0%. Round-trip costs implied by the Gatev-style approach were about 71-73 bps per pair. Alternative spread estimates cut returns by up to about 4%/yr. Alphas become insignificant once liquidity factors and time-varying betas are included. Committed-capital Sharpe ratios fell from 1.58 to 1.01 (top 5) and from 2.30 to 1.82 (top 20) between 1980-1997 and 1997-2012. The paper notes US pairs profits declined after 1989 — [UCC working paper](https://www.ucc.ie/en/media/research/centreforinvestmentresearch/wp/PT2.5.pdf).
- **Cross-listing TSX/NYSE/CME arbitrage**: 74 cross-listed stocks, Jan-Jun 2019, with synchronized feeds accounting for 4.9-5.2 ms NYSE-TSX latency. Limit-order latency arbitrage nets about CAD 8M/yr for an HFT firm (36 of 74 pairs profitable). "International latency arbitrage with market orders is never profitable" — [Poutré, Dionne & Yergeau, CIRRELT 2021-29](https://www.cirrelt.ca/documentstravail/cirrelt-2021-29.pdf).
- **Oil-to-equity lagged predictability**: oil price changes predict stock returns with a lag of several days (underreaction) — [Driesprong, Jacobsen & Maat 2008](https://econpapers.repec.org/RePEc:eee:jfinec:v:89:y:2008:i:2:p:307-327).
- **Oil (USO) intraday**: overnight and first-half-hour returns predict the last half-hour — [Wen et al. 2021](https://ideas.repec.org/a/eee/ecmode/v95y2021icp374-384.html).

### Inferences
- Cointegration pairs (Engle-Granger/Johansen) and the distance method on CNQ vs SU/CVE/IMO are materially the same economic idea as the tested "peer spring residual z-score" and "CNQ vs XLE Kalman" tests. Re-testing them is unlikely to add much unless the variant changes the exit logic or adds a volume or "trading-time" filter (Avellaneda-Lee's volume improvement is the one documented enhancement).
- Lead-lag at 5-minute resolution (USO/BNO/XLE/XOP leading CNQ by one or more bars) is a distinct, untested hypothesis. At that horizon, though, any edge is likely a few bps (the HFT literature shows cross-market lags are measured in milliseconds for liquid pairs), so it would serve as an entry trigger, not a profit engine. Multi-day lagged oil underreaction (Driesprong et al.) is more compatible with +1% per trade.
- Cross-listing arbitrage (CNQ TSX vs NYSE with USD/CAD) is not feasible: no TSX data, and it is a millisecond-latency game per CIRRELT. It is useful only as a reminder that the NYSE CNQ price is tightly tied to TSX plus FX, so FXC/UUP moves feed directly into CNQ USD price (a possible filter).
- Crack-spread / refiner-vs-producer spreads (VLO/MPC/PSX vs CNQ) could be built from the peer list, but no session evidence on profitability was found.

### Gaps
- No 2015-2026 net-of-cost evidence found for single-pair oil-equity cointegration trading, crack-spread equity trades, or intraday oil-futures-to-oil-equity lead-lag. The Jansen (Duke) paper and Kurov-Olson-Wolfe (2024) on oil-equity causality appeared in search results ([Kurov et al. 2024](https://www.skidmore.edu/economics/documents/Kurov-Olson-Wolfe_2024_Have-the-Causal-Effects-between-Equities-Oil-Prices-and-Monetary-Policy-Changed-Over-Time_241108.pdf)) but were not read.
- No US pairs-trading decay numbers (Do & Faff 2010) were directly fetched. Only Bowen-Hutchinson's statement that US profits declined after 1989 is cited.

---

## 5. Volatility-based rules (volatility breakouts, NR7/squeeze, ATR exits, trailing/chandelier stops, time stops)

### Takeaway
I found no rigorous independent, recent, net-of-cost evidence for NR7, Bollinger/Keltner squeeze, or chandelier exits as standalone edges. The best-supported volatility-related finding is conditional: intraday momentum and EIA-day predictability are stronger in high-volatility regimes. ATR-scaled exits are an engineering choice rather than an anomaly, but they matter for this project because percent-of-price stops have already been tested.

### Cited Findings
- Intraday momentum is stronger on high-volatility days — [Alpha Architect on Gao et al.](https://alphaarchitect.com/2014/08/attention-prop-traders-the-first-half-hour-of-trading-predicts-the-last-half-hour/). The EIA-day third-half-hour effect is stronger in high-volatility periods — [Energy Journal exec summary](https://www.iaee.org/ej/ejexec/ej44-5-Xu-exsum.pdf).
- An ATR filter (ATR > 1% of price) kept ORB Sharpe at 2.237 in the 2016 QuantConnect replication. ATR floors from $0 to $2 all beat buy-and-hold (Sharpe 1.5-2.7). This is a single year only — [QuantConnect research](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/).
- ORB stop placement at the opposite side of the opening range (a volatility-scaled stop) produces win rates around 17-24% — [MQL5 replication](https://www.mql5.com/en/blogs/post/776235); [QuantConnect](https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/).

### Inferences
- ATR-scaled stops and targets (e.g. stop = 2-3×ATR(14) daily, target = k×ATR) and time stops (exit after N days if the target is not hit) are a materially different exit family from the tested fixed-percentage stops. They adapt to CNQ's volatility regime change from 2020 (very high) to 2023-2026 (lower), which fixed 5%/15% stops cannot. This is a high-value, low-cost gap because it can be bolted onto existing entry signals.
- Volatility contraction (NR7, squeeze) entries resemble the tested Donchian breakout, so expect low win rates. Low priority.
- Regime filtering by VIXY or CNQ's realized volatility (trade only in high or low vol) is untested and cheap.

### Gaps
- No session sources for NR7, NR4, Bollinger squeeze, chandelier exit, or Larry Williams volatility breakout performance in 2015-2026.

---

## 6. What does recent (2015-2026) evidence say about what still works after costs?

### Takeaway
After realistic costs, most published intraday rules (ORB, VWAP trend) shrink to about zero out of sample. Classic calendar effects and large-cap PEAD have decayed. Pairs and PCA stat-arb Sharpe ratios roughly halved after the early 2000s. What survives are modest, conditional effects: short-term mean reversion in uptrends (positive but under +1%/trade), event-conditioned intraday momentum (EIA days, high vol), overnight accrual of momentum, and slow diffusion of oil moves into equities.

### Cited Findings
- ORB net of spread and slippage: four of five indices negative, none significant. Out-of-sample 2021-2026 gave at most +0.06R — [MQL5](https://www.mql5.com/en/blogs/post/776235).
- VWAP trend: out-of-sample "a lot less exciting" after spreads — [QuantConnect forum](https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/).
- TOM [0:3] largely gone in the past decade on US ETFs — [QuantSeeker](https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they).
- PEAD absent in large caps since 2006 — [Martineau](https://nowpublishers.com/article/Details/CFR-0122).
- Stat-arb Sharpe fell from 1.44 to 0.9 (PCA) after 2002 — [Avellaneda & Lee](https://ideas.repec.org/a/taf/quantf/v10y2010i7p761-782.html).
- TSMOM single-asset evidence weak — [Huang et al. via Alpha Architect](https://alphaarchitect.com/2020/03/an-empirical-challenge-for-trend-following/).
- RSI(2) on NDX stocks still profitable through 2025 (64% win rate, PF 1.45) — [Backtest substack](https://backtest.substack.com/p/the-2-period-rsi-a-simple-system).
- End-of-day reversal ~8.8%/yr gross (1993-2019) — [CXO Advisory](https://www.cxoadvisory.com/?p=46335).

### Inferences
- The project's +1%/trade average target is the binding constraint. The surviving literature edges are 0.05-0.5% per trade. Meeting +1% realistically needs multi-day holds (several days to weeks) where CNQ's volatility (~2%/day, my estimate) can produce larger moves, with entries timed by the small edges above.

### Gaps
- No 2020-2026 study specific to Canadian oil sands equities was found.

---

## 7. Gap analysis: which method families are NOT in the already-tested list, ranked by expected promise for this project

### Takeaway
The most promising untested families combine a multi-day hold with an oil-specific or high-win-rate entry. In order: (1) RSI(2)/Connors-style short-term mean reversion with a trend filter and signal exit; (2) lagged-oil underreaction / lead-lag entry filter (USO/BNO multi-day move not yet reflected in CNQ); (3) ATR-scaled stops, targets and time stops grafted onto existing entries; (4) EIA-Wednesday intraday-momentum entry held overnight or for several days; (5) overnight-only holding of momentum signals; (6) turn-of-month-timed monthly campaign entry. Pure intraday rules (ORB-to-close, VWAP trend, gap fade, end-of-day reversal) and re-runs of cointegration pairs are low priority.

### Cited Findings (supporting the ranking)
- Mean reversion: 64% win rate, ~+0.42%/trade implied, PF 1.45 on NDX 2006-2025 — [Backtest substack](https://backtest.substack.com/p/the-2-period-rsi-a-simple-system).
- Oil underreaction with multi-day lags — [Driesprong et al.](https://econpapers.repec.org/RePEc:eee:jfinec:v:89:y:2008:i:2:p:307-327).
- EIA release half-hour predicts last half-hour, stronger in high vol — [Energy Journal](https://www.iaee.org/ej/ejexec/ej44-5-Xu-exsum.pdf).
- Momentum premia earned overnight — [Lou, Polk & Skouras](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf).
- TOM still significant for Canada in [0:3] while decayed elsewhere — [QuantSeeker](https://www.quantseeker.com/p/turn-of-the-month-strategies-do-they).
- Intraday ORB/VWAP net of costs ~0 — [MQL5](https://www.mql5.com/en/blogs/post/776235); [QuantConnect forum](https://www.quantconnect.com/forum/discussion/16706/bear-bull-traders-039-paper-on-quot-the-holy-grail-quot-not-so-fast/).
- Cross-listing arb unprofitable with market orders — [CIRRELT](https://www.cirrelt.ca/documentstravail/cirrelt-2021-29.pdf).

### Inferences — ranked gap list with fit assessment

| Rank | Gap (not in tested list) | Holding | Data needed (in hand?) | Why promising / risks |
|---|---|---|---|---|
| 1 | Short-term mean reversion: RSI(2)<5-10 or 3+ down closes, above the 200-day MA, exit on close > 5-day MA or a time stop. Optional peer/oil confirmation (CNQ oversold while USO not) | 2-7 days | CNQ daily (yes) | Highest win rate of the classic families (~64%). Distinct exit logic from the tested dip campaign. Risk: average trade ~0.4% on diversified universes and few CNQ trades a year, so monthly-count goals are hard |
| 2 | Lagged oil underreaction / lead-lag entry: USO or BNO N-day return (3-10d) strongly positive while CNQ lags. Long CNQ, hold days. 5-min variant: USO move in the last 1-3 bars as an entry trigger | 3-10 days (or intraday trigger) | USO, BNO, CNQ (yes) | Documented underreaction over days. Oil-specific. Different from the tested z-score residual (raw lagged oil signal, no mean-reversion assumption). Risk: overlap with the "spring" test, and the 2008 study is market-wide, not producer-specific |
| 3 | ATR-scaled stops, targets and time stops (chandelier/trailing) applied to the best existing entries | n/a (exit layer) | CNQ OHLC (yes) | Adapts to 2020 vs 2024-26 vol regimes, where fixed 5%/15% stops cannot. Cheap. Risk: overfitting the multiplier on 2020-23 |
| 4 | EIA-Wednesday signal: CNQ/USO direction 10:30-11:00 ET on report days, enter at 15:30 or the close in that direction (long only if up), hold overnight to several days | 1-5 days | 5-min CNQ, USO, BNO plus EIA calendar (calendar derivable: Wednesdays, holiday shifts) | Only oil-specific intraday anomaly with peer-reviewed support. About 50 signals a year, which helps monthly coverage. Risk: evidence is on crude, not equities, and the effect size is unknown |
| 5 | Overnight-hold variant: convert existing momentum or trend signals to close-to-open (or close entry, next close exit) holding | overnight | CNQ daily O/C (yes) | Momentum accrues overnight. Risk: overnight-only returns per trade are small, so it may serve as a timing tweak rather than a standalone strategy |
| 6 | Turn-of-month-timed campaign entry (buy day -3 to 0, hold into the month) and end-of-month reversal filter | days to month | CNQ daily (yes) | Canada was an exception where TOM persisted. Easy variant of the existing monthly campaign. Risk: bps-sized effect |
| 7 | Volatility-regime filter (VIXY level, CNQ realized vol) on existing rules | filter | VIXY, CNQ (yes) | Many intraday effects are stronger in high vol. Cheap |
| 8 | ORB "stock in play" variant (trade only CNQ days with 2x+ relative volume, 5-min OR breakout, hold to close or a trailing stop, possibly overnight) | intraday-overnight | 5-min CNQ (yes) | Materially different from zone bounces. Risk: ~20% win rate violates the >=50% goal, and net edge ~0 in replications |
| 9 | VWAP trend / VWAP-reversion filter | intraday | 5-min (yes) | Mostly useful as a filter. Standalone fails after costs |
| 10 | End-of-day reversal, gap fade | 30 min - intraday | 5-min (yes) | Edge in bps, can't meet +1% |
| 11 | Crack-spread / refiner-producer spread (VLO/MPC/PSX vs CNQ) | days-weeks | peers (yes) | No evidence found. Conceptually a pairs variant (already-tested family) |
| 12 | Cointegration pairs (Engle-Granger/Johansen) with SU/CVE/IMO, or PCA residual with volume "trading time" | days | peers (yes) | Same family as tested peer-residual and XLE-Kalman. Only the volume-adjusted signal is materially new |
| — | Not feasible: TSX-NYSE cross-listing arb (needs TSX tick data plus ms latency); PEAD (decayed for large caps, needs earnings surprise data); OPEC and ex-dividend event studies (need external calendars, no evidence found) | | | |

### Gaps
- Effect sizes for ranks 2, 4, 5 and 6 on CNQ specifically are unknown and must be measured in-sample (2020-2023).
- No literature evaluates single-stock systems against goals like "8 of 12 months with average trade >1%". Given 0.1-0.5% literature edges, the goal set itself may be unrealistically strict for any family in this catalogue. The report writer should flag this as an inference.
