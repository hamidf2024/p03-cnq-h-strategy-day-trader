# Stage 19: would a basket of six oil stocks help? (2026-12-02)

Owner's request: "check Trade a basket of oil stocks, to see it would be helpful or not".

**Answer: no. On the training years the basket did not bring the goals closer; it made the losing months
deeper.** The six stocks fall together in sector slides, so their stopped trades land in the same months.
Nothing was run on 2024-2026 (still 25 runs).

## 1. What was tested

`src/stage19_basket_probe.py`, training years only (all 26 price files, copies cut at 2023-12-29, deleted
afterwards); `results/experiments/stage19_basket_probe.json`.

- Six stocks in one account: CNQ, SU, CVE, IMO, XOM, CVX, $1,000 per trade. Each stock is traded on its
  **own** signals: its month-ahead forecast (Stage 14 pooled model), its oil-lag and sector-lag Kalman
  residuals, and their equal-weight ensemble (all out of fold or past only).
- A month's total is the sum of all trades opened in it, in any stock; goals 1-4 are scored on that account
  (goal 4 in its current form: 8 months of +5% a year, at most two losing months, none worse than -10%).
- 384 settings: a monthly campaign per stock (first day the stock's signal ranks in its top 50% or 30%, or
  the first trading day; target 3-5%, stop 5-15%, 20 or 60 sessions) and a daily campaign per stock (every
  day the signal ranks in its top 40% or 25%, one open trade per stock; target 2-4%, stop 2-5%, 10 or 20
  sessions; with or without an account-wide 5% monthly loss budget). Settings were chosen and scored on the
  same years, so this is the most favourable view. Every setting was also scored on CNQ alone.

## 2. Results

| | Basket (six stocks) | CNQ alone (same settings) |
|---|---|---|
| Settings meeting all four goals in 1 training year | 2 of 384 | 7 of 384 |
| ... in 2 or 3 training years | 0 | 0 |
| Monthly mean / spread ratio, median | 0.15 | 0.09 |
| Monthly mean / spread ratio, best | 0.50 | 0.78 |
| Worst month, median of settings with G >= 1% | -40% | -10% |

Goal 4 at -10% needs a monthly ratio of roughly 1.3 (Stage 16 arithmetic with the new floor). The basket
raises the typical ratio a little because it trades more often, but it never gets near 1.3, and its worst
months get much deeper: in sector slides all six stocks stop out together (one setting lost 92% in a month in
2022 - six or more stopped $1,000 trades). The signals of different stocks are only partly independent (average
correlation of their ensemble ranks 0.43; daily returns correlate 0.73-0.84).

Best basket setting by the goals: the daily campaign on each stock's month-ahead forecast (top 25%, +4% / 5%
stop, 10 sessions): 231 trades, +1.03% per trade, 67.1% winners, but S 4 / 3 / 6, months of +5% 4 / 5 / 6
and 1 / 4 / 4 losing months (worst -28%).

## 3. Reading

More stocks only help when their bets are independent. Oil producers share the oil price and the sector's
swings, so a basket of them adds trades but not independent outcomes, and losses arrive together. A basket
that could help would need stocks from unrelated sectors (and a model that works on each), or hedged trades
whose edge holds on each stock - model V's hedged engine did not (Stage 16).
