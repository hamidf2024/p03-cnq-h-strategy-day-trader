"""
Stage 20, step 6a: order-flow and market-microstructure features from the 5-minute bars (training years only).

True order-book and trade-by-trade data are not in the project; these are the standard estimates that can be
made from bars, each computed per stock per day from the bars known at the 15:50 decision time:
  of_imb1 / of_imb5 / of_imb20   order imbalance by bulk-volume classification (Easley, Lopez de Prado, O'Hara):
                                 each bar's volume split into buys and sellers by N(price change / its typical size);
                                 (buys - sells) / volume, today and over 5 and 20 sessions
  of_imb_lasthour                the same over the 14:50-15:50 bars
  of_vpin20                      average absolute imbalance over 20 sessions (a VPIN-style toxicity measure)
  of_amihud20z                   Amihud illiquidity (|return| / dollar volume), 20-day mean, z-score vs 120 days
  of_kyle20                      Kyle's lambda: slope of 5-minute returns on signed volume, 20-day mean
  of_roll20                      Roll's effective spread from 5-minute closes, 20-day mean
  of_volsurprise                 volume up to 15:50 against the 20-day average up to the same time
  of_upvol5                      share of volume in rising bars, 5 sessions
  of_skew5                       skewness of 5-minute returns, 5 sessions
Tests: (1) rank IC of model R's pooled forecaster with and without these features (walk-forward 2021-2023);
(2) the forecast with them through the Stage 15 bench and gate (goal 4 with the -10% floor).
"""
import json
import numpy as np, pandas as pd
from scipy.stats import norm
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15, stage20_lib as T

OF = ['of_imb1', 'of_imb5', 'of_imb20', 'of_imb_lasthour', 'of_vpin20', 'of_amihud20z', 'of_kyle20', 'of_roll20', 'of_volsurprise', 'of_upvol5', 'of_skew5']


def day_features(g):
    c = g.Close.values; v = g.Volume.values.astype(float); r = np.diff(np.log(np.r_[g.Open.values[0], c]))
    sd = np.std(r) if np.std(r) > 0 else 1e-4
    buy = norm.cdf(r / sd) * v; sv = (2 * norm.cdf(r / sd) - 1) * v
    lh = g.tm.values >= 890
    k = np.polyfit(sv / max(v.mean(), 1), r, 1)[0] if len(r) > 5 else np.nan
    dp = np.diff(c); cv = np.cov(dp[1:], dp[:-1])[0, 1] if len(dp) > 3 else np.nan
    return pd.Series(dict(imb=(2 * buy.sum() - v.sum()) / max(v.sum(), 1), imb_lh=sv[lh].sum() / max(v[lh].sum(), 1), kyle=k,
                          roll=2 * np.sqrt(-cv) / c[-1] if cv < 0 else 0.0, vol=v.sum(), upv=v[r > 0].sum() / max(v.sum(), 1),
                          skew=pd.Series(r).skew(), dv=(v * c).sum(), absr=abs(np.log(c[-1] / g.Open.values[0]))))


def features(bench):
    rows = []
    for s in L.STOCKS:
        x = bench.intr[s].copy(); x['tm'] = x.Datetime.dt.hour * 60 + x.Datetime.dt.minute
        x = x[(x.tm >= 570) & (x.tm <= 945)]                          # bars ending by 15:50
        d = x.groupby('date').apply(day_features)
        f = pd.DataFrame(index=d.index)
        f['of_imb1'] = d.imb; f['of_imb5'] = d.imb.rolling(5).mean(); f['of_imb20'] = d.imb.rolling(20).mean()
        f['of_imb_lasthour'] = d.imb_lh; f['of_vpin20'] = d.imb.abs().rolling(20).mean()
        am = (d.absr / d.dv.replace(0, np.nan)).rolling(20).mean(); f['of_amihud20z'] = (am - am.rolling(120, min_periods=40).mean()) / am.rolling(120, min_periods=40).std()
        f['of_kyle20'] = d.kyle.rolling(20).mean() * 1e4; f['of_roll20'] = d.roll.rolling(20).mean() * 1e4
        f['of_volsurprise'] = np.log(d.vol / d.vol.rolling(20).mean().shift(1)); f['of_upvol5'] = d.upv.rolling(5).mean(); f['of_skew5'] = d['skew'].rolling(5).mean()
        rows.append(f.assign(stock=s).reset_index())
    return pd.concat(rows)


def main():
    bench = S15.Bench(); p = bench.p14
    of = features(bench)
    extra = p[['date', 'stock']].merge(of, on=['date', 'stock'], how='left')[OF]; extra.index = p.index
    out = dict(features=OF, coverage=extra[p.date >= '2021-01-01'].notna().mean().round(3).to_dict())
    single = {}
    for c in OF:                                                      # each feature's own rank IC with the 20-session return (CNQ, 2021-2023)
        z = pd.concat([p[['date', 'stock', 'fwd20', 'fwd5']], extra[c]], axis=1); z = z[(z.stock == 'CNQ') & (z.date >= '2021-01-01')]
        single[c] = dict(ic20=round(float(z[c].corr(z.fwd20, method='spearman')), 3), ic5=round(float(z[c].corr(z.fwd5, method='spearman')), 3))
    out['single_feature_ic_CNQ'] = single; print('single-feature IC', single, flush=True)
    for H in (20, 5):
        base = S15.oof_gbm(bench, bench.feats, H=H)
        aug = S15.oof_gbm(bench, bench.feats + OF, H=H, extra=extra)
        out[f'H{H}'] = dict(ic_without=S15.ic_report(base, H), ic_with=S15.ic_report(aug, H))
        print(f'H{H} IC without', out[f'H{H}']['ic_without']['CNQ'], '| with order flow', out[f'H{H}']['ic_with']['CNQ'], flush=True)
        out[f'H{H}']['bench'] = T.report(bench, f'R_plus_orderflow_H{H}', S15.by_stock(aug), aug, H)
    T.save('stage20_orderflow.json', out)


if __name__ == '__main__':
    main()
