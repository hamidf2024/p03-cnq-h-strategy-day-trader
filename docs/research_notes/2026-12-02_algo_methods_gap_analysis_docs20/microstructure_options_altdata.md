# Microstructure, options/volatility, event-driven, alternative-data and commodity-fundamental methods for trading CNQ (gap analysis)

Scope note for the report writer: this session ran about 20 tool calls. Claims with an inline link were checked against that source in this session. Claims marked "(prior knowledge, not verified this session)" come from the researcher's background knowledge. They are kept under Inferences or Gaps, never under Cited Findings, and should be checked before anyone relies on them. The project context assumed throughout: CNQ, 5-minute Alpaca bars from July 2020, 25 peer/ETF symbols, train on 2020-2023, test once on 2024-2026, target of at least 1% average per trade and at least 50% win rate.

## Q1. Options-implied information (IV level and term structure, skew, IV spread, VRP, put-call ratios, option volume/OI, OVX) and free or cheap historical sources

### Takeaway
Single-stock option signals have published edges. The Cremers-Weinbaum IV spread and risk-neutral skew still appear to work in 2015-2026 data. The Xing-Zhang-Zhao smirk has decayed to insignificance since 2023, and put-call ratios built from public data are weak. All of these were documented as cross-sectional, weekly-to-monthly signals across thousands of stocks, not as intraday signals for one stock. The bigger problem for this project is data: Alpaca's free option history starts in February 2024, which falls entirely inside the test window. CNQ-specific option features therefore cannot be trained on 2020-2023 without buying data (Cboe DataShop, ORATS, or OptionMetrics via WRDS). The exception is market-level series such as OVX and Cboe aggregate put-call ratios, which are free back to 2020.

### Cited Findings
- **Pan-Poteshman (RFS 2006), put-call ratio from open-buy volume.** Stocks with low put-call ratios beat stocks with high ratios by more than 40 bps the next day and more than 1% over the next week, risk-adjusted. The ratio was built from a proprietary CBOE dataset of buyer-initiated, position-opening volume, which public volume data does not provide. — [NBER w10925](https://www.nber.org/papers/w10925)
- **Xing-Zhang-Zhao (JFQA 2010), volatility smirk.** Stocks with the steepest smirk underperformed those with the flattest by 10.9% per year risk-adjusted, and the effect lasted at least 6 months. — [JFQA abstract](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/what-does-the-individual-option-volatility-smirk-tell-us-about-future-equity-returns/ECFD16BA9ACBDC8D577D1BD866FBEA72)
- **Decay evidence, 2015-2026.** Li & Wang, "Option-Implied Signals and Crash Risk" (unrefereed working paper), use U.S. equity options from January 2015 to April 2026 across 10,026 underlyings. Their results by signal:
  - **Smirk:** decays monotonically. The 21-day coefficient goes from -0.023 (t=-5.5) in 2015-2019 to -0.015 (t=-4.2) in 2020-2022 to -0.006 (t=-1.5, not significant) in 2023-2026. In the joint model it turns positive in the recent regime.
  - **Cremers-Weinbaum IV spread:** positive and significant in every regime (21-day full-sample t=+7.0).
  - **Risk-neutral skew proxy:** the strongest and most consistent predictor (t=-13.1 at 21 days).
  - **IV term-structure slope (30-60 day):** positive and significant in every regime (t=+4.8).
  - **Put-call volume and open-interest ratios:** "weak almost everywhere."
  - **Crash-prediction AUC:** fell to 0.53-0.56 in 2020-2022, when macro shocks dominated, then partly recovered to 0.65-0.67.
  - The paper is dated May 2026 but carries arXiv ID 2608.xxxxx (an August 2026 numbering). Treat it as preliminary. — [arXiv 2608.26115](https://arxiv.org/pdf/2608.26115)
- **Alternative explanation for the IV spread.** Campbell, Gallmeyer and Petkevich (JFQA 2023) argue that IV spreads arise under no-arbitrage for American options when volatility is time-varying. On their account, the return predictability reflects firms' exposure to aggregate volatility risk rather than informed trading, and aggregate volatility factors explain the alpha of IV-spread hedge portfolios. — [JFQA 2023 PDF](https://cambridge.org/core/services/aop-cambridge-core/content/view/9FA5F5022A15B608233F958C167DE162/S0022109023000182a.pdf/only_constant_is_change_nonconstant_volatility_and_implied_volatility_spreads.pdf)
- **Other option-implied predictors (Yae, 1996-2013).** The implied dividend yield had a top-minus-bottom decile spread of -1.17% per month (t=-6.0). Market-level out-of-sample R² for risk-neutral skewness was negative (-2.80%), and for volatility skew it was only 0.19%. This is a preliminary draft with no transaction-cost test. — [Yae working paper](https://acfr.aut.ac.nz/__data/assets/pdf_file/0007/29797/J-Yae_A-Comprehensive-Look-at-the-Option-Implied-Predictors-of-Stock-Returns.pdf)
- **Alpaca historical options.** Bars, trades, quotes, Greeks and chain snapshots are available only from February 2024. The "Indicative" feed is free, but it is derived from OPRA: its quotes are not real OPRA quotes and its trades are delayed 15 minutes. The real OPRA BBO feed requires a subscription. — [Alpaca docs: Historical Option Data](https://docs.alpaca.markets/docs/historical-option-data); a user forum thread confirms the 2024 start — [Alpaca forum](https://forum.alpaca.markets/t/does-historical-options-data-starts-from-2024-or-my-script-is-wrong/13976)
- **Data-quality warning.** One Alpaca forum thread reports missing morning-session OPRA option trades on 2024-02-26 and 2024-03-15. — [Alpaca forum](https://forum.alpaca.markets/t/missing-morning-session-in-historical-option-trades-2024-02-26-and-2024-03-15-opra/19028)

### Inferences
- **Fit to the >=1%-per-trade intraday goal is weak.** Every documented effect is cross-sectional (long-short deciles across thousands of stocks) and pays out over days to months. A single-stock, 5-minute strategy cannot diversify the idiosyncratic noise those portfolios average away. The most realistic use is as a daily regime filter or direction bias: for example, trade CNQ longs only when its IV spread (call IV minus put IV at matched strikes) is positive and its skew is not extreme.
- **Training-window mismatch.** Free Alpaca option data (February 2024 onward) covers only the test period. To train on 2020-2023 the owner would have to buy history. The options below are prior knowledge, not verified this session:
  - **Cboe DataShop:** per-symbol end-of-day or intraday option files, paid per symbol and month.
  - **ORATS:** historical end-of-day "core" data with smoothed IV, skew and term slope from 2007, paid subscription.
  - **OptionMetrics IvyDB:** academic access via WRDS only.
  - **Polygon.io (now "Massive"):** options plans with several years of history, paid.
  - **ThetaData:** a low-cost options history vendor.
- **Free market-level series that cover 2020-2026 (prior knowledge, not verified this session):**
  - OVX (Cboe Crude Oil ETF Volatility Index): FRED series OVXCLS, and a free daily-history CSV on Cboe's VIX/indices page.
  - VIX: FRED VIXCLS.
  - Cboe daily market statistics with total, equity and index put-call ratios, as historical CSVs on cboe.com.

  These can be trained across 2020-2023. They are the only realistic option-derived features with full coverage for this project, and they are already on the PLANNED list.
- **OVX minus realised volatility of USO is a free-data "oil VRP" feature.** USO realised volatility can be computed from the bars the project already holds. The VRP concept is well established for indices (Bollerslev et al.), but this researcher found no study of an oil VRP predicting oil-equity returns intraday. It is a gap and a reasonable feature to test.
- **CNQ also has options on the Montreal Exchange (TMX).** Historical Montreal Exchange data is sold through TMX Datalinx (prior knowledge, not verified). It is unlikely to be cheaper than the U.S. sources.

### Gaps
- Original Cremers-Weinbaum (JFQA 2010) magnitudes, often quoted as about 50 bps per week, could not be confirmed this session.
- No study was found of option-implied signals for CNQ, Canadian energy, or energy stocks specifically.
- Current ORATS, Cboe DataShop and Polygon/Massive pricing was not verified.
- No evidence was found on whether IV-spread or skew signals work at intraday horizons for one stock.

## Q2. High-win-rate option strategies (covered calls, cash-secured puts, credit spreads, wheel) and their realistic returns

### Takeaway
Put-writing and covered-call benchmarks deliver smoother but lower returns than the underlying, with betas of 0.57-0.82 to the S&P 500. Their high win rate comes from collecting premium every month while carrying left-tail risk; it is not alpha. On CNQ this would be a slow, monthly-cycle overlay. It would not produce a >=1% average on a 5-minute trade, and losing months would cluster in oil crashes (for example 2020), which conflicts with the "at most two losing months, each >= -10%" goal.

### Cited Findings
- **Cboe benchmark indices (BXM, BXMD, PUT, CMBO), about 35 years from 1986.**
  - All four had lower standard deviation and shallower maximum drawdowns than the other stock and commodity indices analysed.
  - Their annualised returns were below the S&P 500 but above MSCI EAFE, 30-year Treasuries and the GSCI.
  - Betas to the S&P 500 ranged from 0.57 to 0.82.
  - Since May 2006 the at-the-money BXM collected an average gross premium of 1.7% per month; the 2% out-of-the-money version collected 0.9%.
  - Source — [Cboe Insights](https://www.cboe.com/insights/posts/benchmark-indices-series-income-generation-and-smoother-returns-with-cboes-bxm-bxmd-put-and-cmbo-indices)
- **Buying straddles before earnings.** At-the-money straddles bought 3 days before an announcement and held through it earned a highly significant 3.34% return, while straddles on individual stocks in general earned significantly negative returns. — [Gao, Xing & Zhang, JFQA, "Anticipating Uncertainty: Straddles around Earnings Announcements"](https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/anticipating-uncertainty-straddles-around-earnings-announcements/7B34877AD5E06304BA3C55FBA3219FDD)

### Inferences
- **Gross premium is not net return.** A 1.7% monthly gross premium on an at-the-money covered call does not mean a 1.7% monthly net gain, because assignment caps the upside and the stock's downside stays fully exposed. For CNQ, a high-volatility single stock, premiums would be higher, and so would gap risk around OPEC meetings and earnings.
- **Fit.** These strategies can be backtested only with option data. Free Alpaca indicative data from February 2024 covers just the test window. A "synthetic" backtest is possible by pricing options with Black-Scholes from OVX or CNQ realised volatility, but it misstates the real bid-ask and the skew.
- **Pre-earnings straddle evidence.** The 3.34% figure is a cross-sectional average and was strongest in small, illiquid firms. CNQ is a large cap, so the edge is likely smaller. It is still one of the few documented option edges that is event-timed and fits a short holding period.

### Gaps
- No realistic net-return or win-rate statistics were found for wheel strategies on single energy stocks.
- The Cboe article's numeric return, volatility and drawdown figures were in charts that could not be extracted. The Cboe PUT factsheet ([PDF](https://cdn.cboe.com/resources/indices/factsheet/CboeGlobalIndices_PUT-Index.pdf)) was found but not read.
- The sample period of the straddle study was not captured, so decay since 2015 is unknown.

## Q3. Event-driven methods (earnings, EIA inventories, rig counts, OPEC+, Canadian-specific, dividends, index events, buybacks, insiders)

### Takeaway
Scheduled events concentrate the large moves CNQ needs to reach a >=1% average per trade. The best-documented events with free timestamps are:
- **Weekly EIA petroleum status report:** Wednesday 10:30 ET. Effects show up in a 5-minutes-before to 10-minutes-after window and do not persist past the announcement day.
- **Earnings:** about 4 per year. Pre-earnings straddle and implied-move evidence applies.
- **OPEC+ meetings.**

The WCS-WTI differential is a Canada-specific, freely downloadable fundamental. Its regime changed structurally when the Trans Mountain Expansion (TMX) started in May 2024, which is right at the train/test boundary.

### Cited Findings
- **EIA inventory surprises (2003-2011 daily data).**
  - Surprises significantly move crude futures, with symmetric responses to positive and negative surprises and no persistence beyond the announcement day.
  - Futures appear to anticipate the surprise one day before.
  - Options respond as well, with larger effects for out-of-the-money, near-the-money and near-term calls, and some persistence up to 2 days.
  - Gasoline and distillate inventory news matter more than other storage news.
  - The study does not cover stock prices.
  - Source — [Yang, Miao, Ramchander & Wang, EIA presentation 2017](https://www.eia.gov/finance/markets/reports_presentations/2017/yang.pdf)
- **Event window used in prior intraday work.** The same deck cites Wolfe, Kurov & Kucher (2014), who measure the EIA announcement effect from 5 minutes before to 10 minutes after the release. — [EIA presentation](https://www.eia.gov/finance/markets/reports_presentations/2017/yang.pdf)
- **WCS-WTI differential.**
  - Since TMX began commercial operation in May 2024, the differential has averaged about -US$13/bbl. That is about US$3 narrower than in January 2014 to April 2024.
  - From mid-2018 to mid-2024, a shortage of export capacity widened and destabilised it, at times beyond -US$20.
  - TMX capacity is 890 kb/d, but flows were about 425 kb/d in December 2025, leaving spare export capacity.
  - Source — [CAPP, "Understanding the WCS-WTI Differential", April 2026](https://www.capp.ca/wp-content/uploads/2026/05/Understanding-the-WCS-WTI-Differential-April-17-2026.pdf)
- **Free WCS price history.**
  - The Alberta Economic Dashboard has an oil-price page covering WTI and WCS. — [economicdashboard.alberta.ca/OilPrice](https://economicdashboard.alberta.ca/OilPrice)
  - The Government of Alberta open-data "Energy prices" dataset. — [open.alberta.ca/opendata/energy-prices](https://open.alberta.ca/opendata/energy-prices); federal mirror — [open.canada.ca](https://open.canada.ca/data/dataset/6dc97b50-5bbb-482d-8dd5-c9b23cd770dc)
  - AER ST98 reports also publish WCS and WTI history. — [AER](https://www.aer.ca/node/2778)
  - All three are monthly series, which is too coarse for intraday use.
- **Background on the differential.** The Canada Energy Regulator explains the WCS-WTI differential (quality, transport, pipeline constraints). — [CER Market Snapshot](https://cer-rec.gc.ca/en/data-analysis/energy-markets/market-snapshots/2018/market-snapshot-what-is-difference-between-canadian-u-s-benchmark-crudes.html)

### Inferences
- **EIA Wednesday 10:30 ET event study (high feasibility).** The free EIA API (weekly U.S. crude, gasoline and distillate stocks, history back to the 1980s; prior knowledge) gives the actual inventory change. A naive surprise is actual minus a seasonal 5-year average, or actual minus the API Tuesday figure; API figures are not free (prior knowledge). Consensus forecasts are not freely archived, which is a known gap.
  - The project already has 5-minute USO and CNQ bars. A concrete test: the sign and size of USO's 10:30-10:40 move as a conditioning signal for CNQ entries at 10:35-10:45, if CNQ lags USO. Transfer entropy oil to CNQ has already been tested generically; an event-conditioned version is materially different.
  - Expect the move to be absorbed within minutes, consistent with "no persistence beyond the day".
- **Earnings (about 24 events in 2020-2026).** CNQ usually releases quarterly results before the U.S. open (prior knowledge, not verified). Dates come from free sources: CNQ investor-relations press releases, SEC EDGAR 6-K/40-F filings, or the Alpaca news API, which the owner already plans to download. The sample is too small to train a model, but enough for a rule-based "gap continuation or fade on earnings day" test.
- **OPEC+ meetings (about 10-15 per year).** Dates come from OPEC press releases (free). With so few events, again rule-based only.
- **Baker Hughes rig counts (Friday 13:00 ET).** Baker Hughes publishes history free in Excel on its rig-count site (prior knowledge). Evidence for intraday equity effects was not found this session; probably weak because rig counts are slow-moving.
- **WCS differential as a feature.**
  - The free sources are monthly, which is only useful as a regime variable: wide (2020-April 2024) versus narrow (post-TMX).
  - Daily WCS settlement data generally needs paid sources (CME WCS Houston/Hardisty futures, Net Energy, Argus). This is prior knowledge, not verified.
  - A structural break at May 2024 means a model trained on 2020-2023 sees a different differential regime than the test period.
- **Dividends, buybacks, insiders and index events.**
  - CNQ declares quarterly dividends with results. It buys back stock under its normal course issuer bid; NCIB activity is reported in quarterly filings (prior knowledge).
  - Canadian insider trades are on SEDI, free but awkward to bulk-download (prior knowledge). As a foreign private issuer, CNQ insiders do not file SEC Form 4.
  - S&P/TSX 60 and S&P 500 index events are not directly relevant: CNQ is in the TSX 60, not the S&P 500.
  - None of these has strong 2015-2026 intraday evidence for a single large-cap stock.

### Gaps
- No study was found of the intraday response of oil-producer equities (CNQ, SU, CVE) to EIA surprises after 2015.
- No free archive of EIA consensus forecasts was found.
- CNQ earnings-release timing, and the historical size of its implied versus realised earnings moves, were not verified.
- No study was found linking OPEC+ meetings to intraday Canadian oil-sands equity returns.
- No evidence was found on CNQ buyback-flow timing or insider-trade predictability.

## Q4. Alternative data (news sentiment, call tone, Google Trends, social media, satellite storage, tankers, weather, CFTC COT, short interest/borrow, ETF flows, analyst revisions)

### Takeaway
Most institutional alternative data (Cushing satellite storage, tanker tracking, borrow fees) is expensive and has no free 2020-2026 history. The free, owner-downloadable items are:
- CFTC Commitments of Traders: weekly, released Friday for Tuesday positions.
- Google Trends.
- Alpaca news headlines: already planned.
- EIA and NOAA weather: heating degree days.
- FINRA daily short-sale volume and bi-monthly short interest (prior knowledge).
- ETF shares-outstanding changes as a flow proxy.

Evidence that COT positioning predicts crude returns is weak. Positioning largely follows past trend and momentum, which makes it a lagging rather than leading indicator.

### Cited Findings
- **COT positioning follows trend.** Trend and momentum signals explain more than 40% of weekly commodity position changes of large hedge funds. Out-of-sample R² is about 38% for WTI positioning changes and about 40% for Brent (1998-2019, disaggregated data from 2006). — [Boos & Grob 2022, ZHAW](https://digitalcollection.zhaw.ch/bitstream/11475/26934/3/2022_Boos-Grob_Tracking-speculative-trading.pdf)
- **Free COT reports.** The CFTC publishes disaggregated COT reports for petroleum, both futures-only and futures-plus-options, as weekly archives through 2026. — [CFTC petroleum COT, 27 Oct 2026](https://www.cftc.gov/files/dea/cotarchives/2026/futures/petroleum_sf102726.htm)

### Inferences
- **COT as a contrarian or crowding filter.** Extreme managed-money net length in WTI (for example a 3-year percentile rank above 90 or below 10) could flag crowding, but the cited evidence implies it mostly repeats past momentum. It is weekly, and released with a three-day lag (Tuesday positions out on Friday). It is not in the already-tested list, data is free (CFTC historical compressed files back to 2006, prior knowledge), and feasibility is high, but expected promise is low to moderate.
- **News sentiment and analyst revisions (already PLANNED).** Alpaca's news API (Benzinga feed, prior knowledge) has headlines from about 2015 and covers 2020-2026, so it fits the training window. This remains the most feasible alternative-data source.
- **Google Trends.** Free, but searches for "oil price" or "CNQ" are weekly or daily, normalised and noisy. Prior-knowledge evidence links attention to retail-stock returns, not large-cap energy. Low promise.
- **Reddit and StockTwits.** The StockTwits historical API is restricted. CNQ is not a retail-heavy name. Low promise.
- **Satellite Cushing storage (Orbital Insight, Kayrros, Ursa) and tanker tracking (Kpler, Vortexa).** Paid institutional products with no free history (prior knowledge). Not feasible. EIA weekly Cushing stocks are a free official proxy.
- **Weather and heating degree days.** NOAA CPC degree-day data is free (prior knowledge). It drives natural gas more than crude, and gas features (UNG) are already tested. Low incremental value.
- **Short interest.** FINRA publishes free daily short-sale volume files and bi-monthly short interest for U.S.-listed stocks (prior knowledge). CNQ's U.S. listing is on the NYSE, so it is covered. CNQ short interest is typically low; low promise. Borrow fees (S3, IHS Markit) are paid.
- **ETF flows.** Daily shares-outstanding changes for XLE, XOP and USO are free on issuer sites, although history is hard to obtain (prior knowledge). Quantpedia and others document ETF flow reversal effects, but this was not verified this session.
- **Earnings-call tone.** CNQ call transcripts are free on its investor-relations site (webcasts) and partly on Seeking Alpha or Motley Fool. Only about 24 calls fall in 2020-2026, so statistical power is minimal.

### Gaps
- No post-2015 study was found showing COT positioning predicting WTI or oil-equity returns out of sample.
- Alpaca news API coverage depth for CNQ was not verified.
- No evidence on Google Trends for oil equities was found this session.
- FINRA short-volume file availability, and the reliability of the short-volume signal, were not verified this session.

## Q5. Microstructure with richer data (limit order book imbalance, trade signs, closing auction imbalance, intraday seasonality) and free trade/quote sources

### Takeaway
With true trade and quote data, the Lee-Ready trade sign and NBBO quote imbalance would replace the bulk-volume-classification estimates the project already tested. The literature puts the predictive horizon of order-flow imbalance at seconds to minutes, far too short for a >=1% target. Closing-auction imbalance (NYSE) and intraday seasonality are the more relevant microstructure items for a 5-minute strategy.

### Cited Findings
- No sources for this question were fetched in this session (tool budget). See Inferences and Gaps.

### Inferences
- **Alpaca trades and quotes.** Alpaca's stock market-data API has historical trades and quotes from 2016 on the SIP feed for paid plans; the free plan has IEX-only data, or SIP delayed by 15 minutes (prior knowledge). Polygon/Massive stock plans include tick history from 2003 (prior knowledge). Either would give true trade signs for CNQ in 2020-2026. Data volume is large: millions of quotes per month.
- **Order-flow imbalance (Cont-Kukanov-Stoikov 2014, prior knowledge).** OFI explains price changes contemporaneously over 10-second to 5-minute windows, but its forecasting power decays within minutes. For a target of at least 1% per trade, it would serve at best as an entry-timing refinement, and it overlaps conceptually with the already-tested bulk-volume imbalance and VPIN. Materially different only because it uses true quote-level data.
- **NYSE closing-auction imbalance.** NYSE publishes imbalance messages from 15:50 ET. Historical imbalance data is in NYSE's paid "Order Imbalances" product, not in Alpaca (prior knowledge). Low feasibility.
- **TSX/NYSE cross-listing arbitrage.** CNQ trades on both the TSX (CNQ.TO, in CAD) and the NYSE. The TSX opens at 9:30 ET, the same as the NYSE, so there is no lead-lag window at the open. The TSX close (16:00 ET) also matches. Deviations from parity (NYSE price × USD/CAD vs TSX price) are typically arbitraged within seconds. Alpaca does not provide TSX data (prior knowledge). Low promise.
- **Intraday seasonality.** The project can derive U-shaped volume and volatility profiles from its own 5-minute bars at no cost. These are controls, not alpha.

### Gaps
- None of the microstructure evidence above was verified in this session. The report writer should treat this section as background only.

## Q6. Commodity fundamentals (futures term structure, roll yield, crack spreads, inventories, basis, stock vs implied-oil-price mispricing, cross-asset momentum)

### Takeaway
The project has already tested ETF-based proxies for curve slope (USL vs USO), Brent-WTI (BNO vs USO), crack spreads and natural gas. Untested gaps are:
- An equity-versus-oil "mispricing" residual: CNQ's price relative to the price implied by oil, the WCS differential, CAD and peers.
- Inventory levels relative to the 5-year average from EIA.
- Time-series and cross-sectional commodity momentum.

Free daily futures settlement history for the full WTI curve is available via EIA (spot and contracts 1-4 daily, prior knowledge), so the term-structure proxy could be upgraded beyond the ETF approximation.

### Cited Findings
- The WCS-WTI differential post-TMX (about -US$13 vs about -US$16 before) is a structural fundamental shift that affects CNQ realised prices. — [CAPP 2026](https://www.capp.ca/wp-content/uploads/2026/05/Understanding-the-WCS-WTI-Differential-April-17-2026.pdf)
- No further commodity-fundamentals sources were fetched in this session.

### Inferences
- **Equity-oil mispricing / pairs residual.** Regress CNQ log price on WTI (USO or front futures), WCS differential, USD/CAD (FXC) and peer prices (SU, CVE, IMO) over a rolling window, then trade the z-score of the residual. The data is already held. It differs from the already-tested features because it is a cointegration/statistical-arbitrage approach, not a predictive feature. Expected holding period is days rather than minutes. Promise is moderate; mean reversion of single-name residuals against peers is a long-documented stat-arb effect, but sensitive to costs and regime.
- **EIA weekly inventory level vs 5-year average.** Free (EIA API). A slow regime variable for oil direction. Low promise intraday.
- **Commodity time-series momentum.** Moskowitz-Ooi-Pedersen (2012, prior knowledge) and related work show 1-12-month trend persistence in futures. A daily or weekly oil trend filter (for example WTI above its 50-day moving average) on CNQ trade direction is easy to test with existing data.
- **Futures curve from EIA.** The EIA publishes daily NYMEX WTI contract 1-4 settlements free (prior knowledge). This gives a true curve slope (C1-C4) as a replacement for the USL/USO proxy. Materially different only in accuracy.

### Gaps
- No 2015-2026 study was found on CNQ or Canadian oil equities priced against an implied oil value.
- EIA futures-series coverage and download format were not verified this session.

## Q7. Ranked gap list: methods NOT in the already-tested list, ranked by expected promise and feasibility

### Takeaway
The highest-ranked untested ideas use events and free data the owner can download quickly: EIA Wednesday event conditioning, an equity-oil residual (stat-arb), OVX and oil VRP regime filters, and pre-earnings event rules. Single-stock option signals are well evidenced, but their training-data gap makes them a test-window-only experiment unless history is purchased.

### Cited Findings
- Supporting evidence for each ranked item is cited in Q1-Q6 above.

### Inferences
Ranking (1 = most promising and feasible):

| Rank | Method | Data needed | Free 2020-2026? | Notes |
|---|---|---|---|---|
| 1 | EIA Wednesday 10:30 ET event-conditioned entries (USO/CL move → CNQ) | EIA API inventories; existing 5-min bars | Yes | Documented futures response in minutes; tests CNQ lag. Event-conditioned, so different from tested transfer entropy. |
| 2 | Equity-vs-oil/peer cointegration residual (stat-arb) | Existing bars (CNQ, USO, FXC, SU, CVE, IMO) | Yes | Days-long hold; can reach >=1% per trade more plausibly than 5-min signals. |
| 3 | OVX regime filter and oil VRP (OVX minus USO realised volatility) | FRED OVXCLS or Cboe CSV; existing USO bars | Yes | Market-level option information with full coverage; partially overlaps the planned OVX item. |
| 4 | Earnings-day rules (gap continuation/fade; pre-earnings positioning) | Earnings dates (EDGAR, IR, Alpaca news) | Yes | About 24 events: rule-based only. Straddle evidence supports volatility, not direction. |
| 5 | Commodity time-series momentum / trend filter | Existing bars or EIA futures | Yes | Simple, robust, long-documented. |
| 6 | CNQ IV spread / skew / term slope (single-stock option signals) | Option chains with IV | Only from Feb 2024 (Alpaca indicative); paid for 2020-2023 | Strongest academic evidence; IV spread and skew still significant 2015-2026. Smirk decayed. |
| 7 | OPEC+ meeting event rules | OPEC press-release dates | Yes | Very few events. |
| 8 | COT crowding filter | CFTC disaggregated COT | Yes | Weak evidence; lagging indicator. |
| 9 | WCS differential regime | Alberta monthly WCS | Yes (monthly) | Structural break at May 2024; regime only. |
| 10 | True trade-sign / quote OFI | Alpaca SIP trades/quotes or Polygon | Paid for SIP; IEX free | Horizon too short for the >=1% target. |
| 11 | Short interest / short volume | FINRA files | Yes (prior knowledge) | Low CNQ short interest. |
| 12 | Covered calls / put-writing / wheel overlay | Option chains | Only from Feb 2024 | Win rate is "by construction", not alpha; tail losses conflict with the losing-month goal. |
| 13 | Satellite storage, tankers, borrow fees, closing-auction imbalance | Paid vendors | No | Not feasible on a low budget. |

### Gaps
- The ranking is a judgement based on evidence quality and data access, not on backtests.
- No evidence was found that any single method reaches the project's >=1% average-per-trade and >=50% win-rate targets on a single large-cap oil stock.
