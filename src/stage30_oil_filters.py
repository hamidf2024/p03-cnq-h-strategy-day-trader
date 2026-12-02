"""
Stage 30: oil-volatility, futures-curve, credit and risk filters on model Z's campaign (plan in docs/20).

The plan named OVX (oil volatility index), the futures curve, CFTC positioning and the WCS differential. OVX, CFTC
and WCS files cannot be fetched from the research machine and are not in the project data; the closest measures that
ARE in the project's price files are used instead (daily closes, causal, from the 26 symbols):
  oilvol   USO 20-day realised volatility                    (proxy for OVX)        block when HIGH
  curve    20-day change of log(USL / USO), 12-month vs front (contango building)   block when HIGH
  brent    20-day change of log(BNO / USO), Brent-WTI gap     (proxy for crude differentials) block when LOW
  credit   HYG 20-day return                                  (credit stress)        block when LOW
  fear     VIXY 20-day return                                 (equity fear)          block when HIGH
  oiltrend USO 60-day return                                  (oil downtrend)        block when LOW
Each is turned into its trailing percentile (previous 250 sessions). A signal day is blocked when the measure is in
its worst 20% / 33% (direction fixed above, before any result).
Pre-registered family (24): 6 measures x 2 thresholds x 2 modes (skip the month's signal / move it to the next allowed
day of the same month). Scored with stage30_lib (gates A-F).
"""
import json, os, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, stage15_lib as S15
import stage30_lib as SL, stage25b as B

MEASURES = {'oilvol': 'high', 'curve': 'high', 'brent': 'low', 'credit': 'low', 'fear': 'high', 'oiltrend': 'low'}
FAMILY = [dict(measure=m, worst=w, mode=md) for m in MEASURES for w in (0.20, 0.33) for md in ('skip', 'next')]
AUX = ['USL', 'BNO', 'HYG', 'VIXY']


def daily_closes(sym):
    df = L.load_5min(sym); return L.daily(df).close


def measures(bench):
    c = {s: daily_closes(s) for s in ['USO'] + AUX}
    r = np.log(c['USO']).diff()
    m = dict(oilvol=r.rolling(20).std(), curve=np.log(c['USL'] / c['USO'].reindex(c['USL'].index)).diff(20),
             brent=np.log(c['BNO'] / c['USO'].reindex(c['BNO'].index)).diff(20), credit=c['HYG'].pct_change(20),
             fear=c['VIXY'].pct_change(20), oiltrend=c['USO'].pct_change(60))
    return {k: bench.pct_rank(v.dropna()) for k, v in m.items()}


def blocked(pr, cfg, d):
    v = pr[cfg['measure']].get(d, np.nan)
    if np.isnan(v):
        return False
    return v >= 1 - cfg['worst'] if MEASURES[cfg['measure']] == 'high' else v <= cfg['worst']


def make_factory(bench, pr):
    b = bench.b

    def make(cfg, s, buys):
        allow = {d: ok and not blocked(pr, cfg, d) for d, ok in bench.allow[s].items()}
        if cfg['mode'] == 'next':
            days, first = b.signal_days(s, f"F30{s}{json.dumps(cfg)}", b.ref[s], dict(fam='F1', q=0.5), allow)
        else:
            d0, first = bench.sig[s]; days = [d for d in d0 if allow.get(d, False)]
        return B.campaign(b.tapes[s], days, SL.ZC, bench.atr[s], buys), first
    return make


def select():
    bench = SL.Bench30(); pr = measures(bench)
    out = bench.evaluate('S30', FAMILY, make_factory(bench, pr), len(FAMILY), kind='filter')
    out['note'] = 'OVX, CFTC positioning and WCS were not available; price-based proxies from the project files were used (see the docstring).'
    TL.save('stage30_oil_filters.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
