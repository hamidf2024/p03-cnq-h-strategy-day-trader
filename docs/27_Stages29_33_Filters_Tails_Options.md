# Stages 29–33: pre-trained models, oil and risk filters, news, tail filters, options (2026-12-02)

Owner's request: "continue to the last stage, don't need my permission after completing each stage, update me here
when you finished each stage".

**Summary**

- No stage produced a model that passed.
- **Stages 29 and 31 could not run.** Their data has to be downloaded on the owner's Mac.
- **Stages 30 and 32:** none of 40 filters on model Z's campaign removed its −30% month of 2021 or beat Z.
- **Stage 33:** hypothetical option spreads held the −10% monthly floor by construction, but the win rate collapsed.

Training years only: the data copies were cut at 2023-12-29 and deleted afterwards. No run on 2024–2026 was made;
the count stays at 31.

**Shared setup for Stages 30, 32 and 33**

- All three use one bench, `src/stage30_lib.py`. It is model Z's campaign, changed in one way per setting.
- **Gates** A–F with the −10% floor:
  - **B for filters:** the trades a filter removes must have made less than the ones it keeps, in every year.
  - **B for other changes:** profit per trade above Z's in every year.
  - **E:** chance of a passing year above Z's (0.56).

## Stage 29: pre-trained models (TabPFN, Kronos, TimesFM, Chronos): not run

- Their weights are on Hugging Face, which neither the research machine nor the Mac sandbox can reach. None of the
  weights are in the project folder.
- The TabPFN package on PyPI does not bundle its weights.
- Model files were not fetched from other sites without the owner's OK.

**To run it:** the owner runs `python3 src/stage15_download_pretrained.py` on the Mac. The stage then uses the same
bench and gates.

## Stage 30: oil-volatility, curve, credit and risk filters

Code: `src/stage30_oil_filters.py`. Results: `results/experiments/stage30_oil_filters.json`.

OVX, CFTC positioning and WCS prices are not reachable from here. The closest measures in the project's own price
files were used instead, all causal, each as its trailing 250-session percentile:

| Measure | Stands in for | A signal is blocked when it is in its worst 20% / 33% of |
|---|---|---|
| USO 20-day volatility | OVX | high |
| 20-day change of log(USL / USO) | curve moving into contango | high |
| 20-day change of log(BNO / USO) | crude differentials | low |
| HYG 20-day return | credit stress | low |
| VIXY 20-day return | equity fear | high |
| USO 60-day return | oil downtrend | low |

**Mode:** skip the month's signal, or move it to the next allowed day. 24 settings in all.

**Result**

- No setting passed any gate except B (two Brent-gap settings).
- The best chance of a passing year was 0.54 (USO volatility, worst 20%, next allowed day), against Z's 0.56.
  Most settings fell to 0.10–0.45.
- **Every setting kept the −30% month of 2021.** Two added new ones (−30%, −46%).
- Six stocks: at most 8 of 18 stock-years.
- PBO 0.40.

## Stage 31: news and LLM scores: not run

There is no news history in the project. The Alpaca news download (`python3 src/stage20_download_new_info.py`) has to
be run by the owner on the Mac.

## Stage 32: tail-aware filters and extreme-value stops

Code: `src/stage32_tail_filters.py`. Results: `results/experiments/stage32_tail_filters.json`.

**Measures** (CNQ's own, causal):

- downside semi-deviation over 20 days
- a 99% one-day loss from a generalised Pareto fit to the worst 10% of the last 250 days (extreme-value theory, EVT)
- the count of daily moves beyond 3 standard deviations in the last 20 days
- the distance below the 60-day high

**Stops:** 15% (Z), or an EVT stop set to 3 × the 99% loss, clipped to 6–15%. 16 settings in all.

**Result**

- No filter beat Z. The best (semi-deviation, worst 20%) reached 0.53; the others 0.27–0.51.
- The −30% month of 2021 survived every filter.
- **The EVT stop never differed from 15%.** 3 × CNQ's EVT 99% one-day loss was at least 14.7% (median 17.7%;
  below 15% on 1.5% of days), so after the cap it equalled 15% on every signal day. Those 8 settings reproduce their
  twins.
- Six stocks: at most 9 of 18 stock-years.

## Stage 33: defined-risk options (hypothetical)

Code: `src/stage33_options.py`. Results: `results/experiments/stage33_options.json`.

**Setup**

- Each of Z's two buys becomes a bull call spread: buy at the money, sell 3% or 5% higher.
- **Pricing:** Black-Scholes at 1.10 × CNQ's 20-day realised volatility, a 4% rate, and 5% bid-ask paid on each
  side.
- **Risk:** the most a trade can lose is its premium, $50, $100 or $150 of each $1,000 stake.
- **Family:** expiry 21 or 42 sessions; exit at expiry, or when the spread is worth 80% of its width. 24 settings.
- **Not modelled:** real option quotes, liquidity and broker approval.

**Results**

| Premium | Profit per $1,000 stake | Win rate | Months of +5% a year | Losing months a year | Worst month | P(year passes all four) |
|---|---|---|---|---|---|---|
| $50 | +1.0% to +2.1% | 61–77% | 3–7 | 1–6 | **−10% (floor held in every year, all 8 settings)** | 0.07 – 0.25 |
| $100 | +2.0% to +4.1% | 61–77% | 3–7 | 1–6 | −20% | 0.02 – 0.10 |
| $150 | +3.0% to +6.2% | 61–77% | 3–7 | 1–6 | −30% | 0.01 – 0.10 |

**Why the win rate falls**

- A share trade wins as soon as CNQ *touches* +3% at any time in 60 sessions.
- A call spread pays only if CNQ is above the strikes at expiry (or the spread reaches 80% of its value), and the
  premium decays meanwhile.
- So the defined loss is bought at the price of the high win rate that made model Z work.

**Gates:** none passed A, C (at most 3 of 18) or E. PBO 0.20.

## What Stages 29–33 mean

- **Filters cannot see Z's bad month coming.** Neither the oil market (volatility, curve, Brent gap), credit and
  fear, nor CNQ's own tail measures were elevated before it.
- **The loss floor can be bought with options, but not together with the win rate.** The goals ask for both.
- **Together with Stages 24–28, every way of changing model Z left in the plan has now been tried.** The remaining
  routes are data the owner must download (Stages 29 and 31), and the scope decision (Stage 34).
