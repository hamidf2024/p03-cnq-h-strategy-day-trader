"""
Stage 32: tail-aware filters and extreme-value stops on model Z's campaign (plan in docs/20). Training years only.

Model Z's failures are rare months in which both buys hit the 15% stop. These filters try to see such months coming
from CNQ's own recent tail behaviour (each stock its own, causal, trailing 250-session percentiles):
  semivar   downside semi-deviation of the last 20 daily returns              block when HIGH
  evt       99% one-day loss from a generalised Pareto fit to the worst 10% of the last 250 daily returns   block when HIGH
  jumps     number of daily moves beyond 3 standard deviations in the last 20 sessions (raw count >= 1 / >= 2)
  drawdown  distance below the 60-day high                                      block when DEEP
Stop rule: fixed 15% (model Z) / extreme-value stop = clip(3 x the EVT 99% loss, 6%, 15%).
Pre-registered family (16): semivar, evt, drawdown x worst 20% / 33%; jumps x >= 1 / >= 2; each x 2 stop rules.
Result note: 3 x the EVT 99% one-day loss for CNQ was at least 14.7% (median 17.7%; below 15% on 1.5% of days), so the EVT stop equalled
model Z's 15% stop on every signal day and the 'evt' settings reproduce their 'fix15' twins exactly.
"""
import json, sys
import numpy as np, pandas as pd
from scipy.stats import genpareto
import s13_lib as L, stage20_lib as TL
import stage30_lib as SL, stage25b as B, stage25_adaptive_exits as S25

FAMILY = ([dict(measure=m, level=w, stop=st) for m in ('semivar', 'evt', 'drawdown') for w in (0.20, 0.33) for st in ('fix15', 'evt')]
          + [dict(measure='jumps', level=k, stop=st) for k in (1, 2) for st in ('fix15', 'evt')])


def evt_var(r, win=250):
    out = pd.Series(np.nan, index=r.index); v = (-r).values
    for i in range(win, len(v)):
        x = v[i - win:i]; x = x[~np.isnan(x)]
        if len(x) < 200:
            continue
        u = np.quantile(x, 0.90); exc = x[x > u] - u
        try:
            c, loc, sc = genpareto.fit(exc, floc=0)
            out.iloc[i] = u + genpareto.ppf(1 - 0.01 / 0.10, c, loc=0, scale=sc)
        except Exception:
            pass
    return out


def tail_measures(bench):
    res = {}
    for s in L.STOCKS:
        c = bench.close[s]; r = np.log(c).diff()
        sv = r.clip(upper=0).pow(2).rolling(20).mean().pow(0.5)
        ev = evt_var(r)
        sd = r.rolling(60, min_periods=40).std().shift(1); jumps = (r.abs() > 3 * sd).astype(float).rolling(20).sum()
        dd = 1 - c / c.rolling(60).max()
        res[s] = dict(semivar=bench.pct_rank(sv.dropna()), evt=bench.pct_rank(ev.dropna()), drawdown=bench.pct_rank(dd.dropna()), jumps=jumps, evt_raw=ev)
    return res


def make_factory(bench, tm):
    b = bench.b

    def make(cfg, s, buys):
        m = tm[s]; d0, first = bench.sig[s]; days = []
        for d in d0:
            if cfg['measure'] == 'jumps':
                bad = m['jumps'].get(d, 0) >= cfg['level']
            else:
                v = m[cfg['measure']].get(d, np.nan); bad = (not np.isnan(v)) and v >= 1 - cfg['level']
            if not bad:
                days.append(d)
        if cfg['stop'] == 'fix15':
            return B.campaign(b.tapes[s], days, SL.ZC, bench.atr[s], buys), first
        rows = []
        for d in days:                                     # extreme-value stop: one stop level per signal day
            ev = m['evt_raw'].get(d, np.nan); st = 15.0 if np.isnan(ev) else float(np.clip(3 * ev * 100, 6.0, 15.0))
            S25.STOPS['evtX'] = (0.0, st, st)                # levels() clips 0 x ATR into [st, st] -> st
            t = B.campaign(b.tapes[s], [d], dict(target='fix3', stop='evtX', be=False, decay=False), bench.atr[s], buys)
            rows.append(t)
        return (pd.concat(rows) if rows else B.campaign(b.tapes[s], [], SL.ZC, bench.atr[s], buys)), first
    return make


def select():
    bench = SL.Bench30(); tm = tail_measures(bench)
    lab = lambda c: json.dumps(c, sort_keys=True)
    out = bench.evaluate('S32', FAMILY, make_factory(bench, tm), len(FAMILY), kind='filter', label=lab)
    TL.save('stage32_tail_filters.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
