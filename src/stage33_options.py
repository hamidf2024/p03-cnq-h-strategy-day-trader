"""
Stage 33: defined-risk options instead of shares on model Z's signals (plan in docs/20). HYPOTHETICAL, training years.

The project has no option prices, so this is a model-priced test: each of model Z's two buys becomes a bull call
spread (buy a call at the money, sell one w% higher), priced with Black-Scholes at the stock's 20-day realised
volatility x 1.10 (implied volatility usually sits above realised) and a 4% rate, paying 5% more than model value on
entry and receiving 5% less on exit (bid-ask). The most a trade can lose is its premium, fixed in dollars, so the
loss limit and the monthly floor hold by construction when the premium is small enough. Results are stated as % of the
$1,000 stake (the premium is part of it; the rest stays in cash). Real option quotes, early assignment and liquidity
are not modelled; trading options also needs the owner's broker approval.
Pre-registered family (24): premium $50 / $100 / $150 a trade x spread width 3% / 5% x expiry 21 / 42 sessions x
exit at expiry / take profit when the spread is worth 80% of its width.
"""
import json, sys
import numpy as np, pandas as pd
from scipy.stats import norm
import stage20_lib as TL
import stage30_lib as SL

FAMILY = [dict(premium=pm, width=w, expiry=e, exit=x) for pm in (50, 100, 150) for w in (3.0, 5.0) for e in (21, 42) for x in ('expiry', 'tp80')]
R, IV_MULT, COST = 0.04, 1.10, 0.05
BUYS = {'close+next1000': [(0, 'close'), (1, '10:00')], 'next1000+next1300': [(1, '10:00'), (1, '13:00')]}


def call(S, K, T, sig):
    if T <= 0:
        return max(S - K, 0.0)
    d1 = (np.log(S / K) + (R + sig ** 2 / 2) * T) / (sig * np.sqrt(T)); d2 = d1 - sig * np.sqrt(T)
    return S * norm.cdf(d1) - K * np.exp(-R * T) * norm.cdf(d2)


def spread(S, K1, K2, T, sig):
    return call(S, K1, T, sig) - call(S, K2, T, sig)


def make_factory(bench):
    b = bench.b

    def make(cfg, s, buys):
        tape = b.tapes[s]; c = bench.close[s]; vol = np.log(c).diff().rolling(20).std() * np.sqrt(252)
        d0, first = bench.sig[s]; rows = []
        for sd in d0:
            sig = float(vol.get(sd, np.nan)) * IV_MULT
            if np.isnan(sig):
                continue
            i = tape.pos[sd]
            for off, when in BUYS[buys]:
                if i + off >= len(tape.days) - 1:
                    continue
                d = tape.days[i + off]; k = tape.bar_index(d, when); S0 = float(tape.bars[d][4][k]); j0 = tape.pos[d]
                K1, K2 = S0, S0 * (1 + cfg['width'] / 100); width = K2 - K1
                debit = spread(S0, K1, K2, cfg['expiry'] / 252, sig) * (1 + COST)
                last = min(j0 + cfg['expiry'], len(tape.days) - 1); val, xd, why = None, tape.days[last], 'expiry'
                for j in range(j0 + 1, last + 1):
                    St = float(tape.bars[tape.days[j]][4][-1]); Tl = (j0 + cfg['expiry'] - j) / 252
                    v = spread(St, K1, K2, Tl, sig)
                    if cfg['exit'] == 'tp80' and v >= 0.8 * width:
                        val, xd, why = v, tape.days[j], 'target'; break
                    if j == last:
                        val = v
                if val is None:
                    val = spread(float(tape.bars[tape.days[last]][4][-1]), K1, K2, max(0, (j0 + cfg['expiry'] - last) / 252), sig)
                recv = val * (1 - COST) if why == 'target' or val > 0 else 0.0
                pnl = cfg['premium'] * (recv / debit - 1)
                rows.append(dict(signal_day=sd, entry_date=d, exit_date=xd, ret=pnl / 1000 * 100, reason=why, debit_pct_of_width=round(debit / width * 100, 1)))
        return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'debit_pct_of_width']), first
    return make


def select():
    bench = SL.Bench30()
    out = bench.evaluate('S33', FAMILY, make_factory(bench), len(FAMILY), kind='change')
    out['note'] = 'Hypothetical: Black-Scholes prices at 1.10 x realised volatility with 5% bid-ask on each side; no real option quotes.'
    TL.save('stage33_options.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
