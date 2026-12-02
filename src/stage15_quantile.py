"""
Stage 15, method: quantile forecasts, used to place each trade's target and stop.

Training years only (S13_CUTOFF=2023-12-29). Design fixed before computing:

 Labels     for each stock and day, over the next 20 sessions after the close:
              MFE  how far price rises at most  (highest high / entry - 1, in %)
              MAE  how far price falls at most  (1 - lowest low / entry, in %)
            standardised by the stock's 20-day volatility for training, turned back into % for use.
 Forecasts  pooled quantile gradient-boosted models (108 features, Stage 13 settings and seeds),
            walk-forward 2021, 2022, 2023: MFE at the 30% and 50% levels, MAE at the 70% and 80% levels.
 Exits      the target and stop of each trade come from that day's forecasts instead of fixed levels:
              QA  target = MFE 50%,  stop = MAE 80%
              QB  target = MFE 30%,  stop = MAE 80%
              QC  target = MFE 30%,  stop = MAE 70%
            target clipped to 1-8%, stop to 1-15%.
 Entries    the reference forecast (model R's 20-session forecast), families F1 and F2 of the bench
            (their fixed target and stop are replaced by the forecast levels).
 Checks     calibration out of fold (share of outcomes below each forecast quantile, against its level),
            skill against the unconditional quantile of the training rows (pinball loss), then gate A-E.
"""
import json
import os
import time
import numpy as np
import pandas as pd
import lightgbm as lgb
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B

RES = os.environ.get('S13_OUT', 'results/experiments')
H = 20
LEVELS = {'mfe': [0.3, 0.5], 'mae': [0.7, 0.8]}
VARIANTS = {'QA': (('mfe', 0.5), ('mae', 0.8)), 'QB': (('mfe', 0.3), ('mae', 0.8)), 'QC': (('mfe', 0.3), ('mae', 0.7))}


def excursions(b):
    out = []
    for s in L.STOCKS:
        x = b.intr[s]; g = x.groupby('date'); hi = g.High.max().reindex(b.cal); lo = g.Low.min().reindex(b.cal); c = b.D[s].close
        fh = pd.concat([hi.shift(-k) for k in range(1, H + 1)], axis=1).max(axis=1, skipna=False)
        fl = pd.concat([lo.shift(-k) for k in range(1, H + 1)], axis=1).min(axis=1, skipna=False)
        out.append(pd.DataFrame({'date': b.cal, 'stock': s, 'mfe': (fh / c - 1) * 100, 'mae': (1 - fl / c) * 100}))
    return pd.concat(out, ignore_index=True)


def pinball(y, q, a):
    d = y - q
    return float(np.mean(np.maximum(a * d, (a - 1) * d)))


def main():
    t0 = time.time(); b = B.Bench(); p = b.p14.copy(); cal = b.cal; feats = b.feats
    ex = excursions(b); p = p.merge(ex, on=['date', 'stock'], how='left')
    assert len(p) == len(b.p14)
    scale = p.vol20 * np.sqrt(H) * 100
    parts = []; calib = {}; skill = {}
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]; tr = P.train_rows(p, cal, days[0], H) & p.mfe.notna() & p.mae.notna()
        te = p.date.isin(days) & p.valid
        o = p.loc[te, ['date', 'stock', 'mfe', 'mae']].copy()
        for lab, lvls in LEVELS.items():
            z = (p[lab] / scale).clip(0, 6)
            for a in lvls:
                prm = dict(P.GBM); prm.update(objective='quantile', alpha=a)
                ms = [lgb.LGBMRegressor(random_state=sd, **prm).fit(p.loc[tr, feats], z[tr]) for sd in P.SEEDS]
                qz = np.mean([m.predict(p.loc[te, feats]) for m in ms], axis=0)
                col = f'{lab}_{a}'; o[col] = np.clip(qz, 0, None) * scale[te].values
                yy = o[lab].values; ok = ~np.isnan(yy) & ~np.isnan(o[col].values)
                calib.setdefault(col, {})[y] = round(float((yy[ok] <= o[col].values[ok]).mean()), 3)
                uq = float(np.quantile(p.loc[tr, lab].dropna(), a))
                skill.setdefault(col, {})[y] = round(1 - pinball(yy[ok], o[col].values[ok], a) / pinball(yy[ok], np.full(ok.sum(), uq), a), 3)
        parts.append(o); print('fold', y, 'done', flush=True)
    q = pd.concat(parts)
    print('calibration (share of outcomes below the forecast; target = level):', json.dumps(calib), flush=True)
    print('skill vs unconditional quantile (pinball, 1 = perfect, 0 = no better):', json.dumps(skill), flush=True)
    qc = q[q.stock == 'CNQ']
    typical = {c: round(float(qc[c].median()), 2) for c in q.columns if c[:3] in ('mfe', 'mae') and '_' in c}
    print('CNQ median forecast levels (%):', typical, flush=True)
    res = {}; summ = {}; lv = {}
    for v, ((tl, ta), (sl, sa)) in VARIANTS.items():
        lev = {s: {d: (float(np.clip(r[f'{tl}_{ta}'], 1, 8)), float(np.clip(r[f'{sl}_{sa}'], 1, 15)))
                   for d, r in q[q.stock == s].set_index('date').iterrows()} for s in L.STOCKS}
        lv[v] = lev
        fn = (lambda lev: (lambda s, days, cfg: lev[s]))(lev)
        res[v] = b.evaluate(f'QUANT-{v}', b.ref, exits=fn, verbose=False)
        summ[v] = B.summarise(res[v])
        tl_ = pd.DataFrame(lev['CNQ'].values(), columns=['T', 'S'])
        summ[v]['cnq_target_median'] = round(float(tl_['T'].median()), 2); summ[v]['cnq_stop_median'] = round(float(tl_['S'].median()), 2)
        print(v, summ[v], flush=True)
    passers = [(k, ck) for k, r in res.items() for ck, v in r.items() if v.get('passes')]
    rows = sorted([(v['G'], k, ck, v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], v.get('reference_G')) for k, r in res.items() for ck, v in r.items() if 'G' in v], reverse=True)
    for r in rows[:6]:
        print(r, flush=True)
    by_neg = sorted([(max(v['losing_months']), -min(v['worst_month']), k, ck, v['G'], v['GM5']) for k, r in res.items() for ck, v in r.items() if 'G' in v])[:4]
    print('fewest losing months:', by_neg, flush=True)
    print('PASSERS:', passers or 'none', '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(method='quantile forecasts for targets and stops', cutoff=os.environ.get('S13_CUTOFF'), levels=LEVELS, variants={k: list(v) for k, v in VARIANTS.items()},
                   calibration=calib, skill_vs_unconditional=skill, cnq_median_levels=typical, summary=summ, passers=passers,
                   top_by_G=[list(r[:3]) + [r[3]] for r in rows[:6]], fewest_losing_months=by_neg, settings=res),
              open(f'{RES}/stage15_quantile.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
