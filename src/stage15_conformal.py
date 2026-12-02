"""
Stage 15, method: conformal prediction. Trade only when the whole range of the forecast is above zero.

Training years only (S13_CUTOFF=2023-12-29). Design fixed before computing:

 Forecast   the Stage 14 pooled gradient-boosted model (108 features, Stage 13 settings and seeds), label =
            20-session forward return standardised by the stock's 20-day volatility (as model R).
 Conformal  for each walk-forward year (2021, 2022, 2023) the rows known before that year are split in two:
            the last 250 sessions (a third of them in the 2021 fold, which has
            only 2020 behind it) are the CALIBRATION set, the rows before them (purged by 20 sessions) FIT
            the model. Calibration errors give a one-sided lower bound with guaranteed coverage 1 - alpha:
              split   L = forecast - c, c = (1-alpha) quantile of (forecast - outcome) on calibration rows
              CQR     a quantile model at level alpha gives q_lo; L = q_lo - c, c = (1-alpha) quantile of
                      (q_lo - outcome) on calibration rows (conformalised quantile regression)
            L is turned back into a forward return in % with that day's volatility. "Range above zero"
            means L > 0: at confidence 1 - alpha the next 20 sessions are expected to gain.
 Levels     1 - alpha = 50%, 60%, 70%, 80%.
 Signals    filter: the reference forecast's ranking, but only on days with L > 0;
            bound:  rank days by L itself, only days with L > 0.
 Checks     coverage on the out-of-fold year (share of outcomes at or above L) against 1 - alpha, share of
            days allowed, then the Stage 15 bench (families F1, F2 and gate A-E in stage15_lib).
"""
import json
import os
import sys
import time
import numpy as np
import pandas as pd
import lightgbm as lgb
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B

RES = os.environ.get('S13_OUT', 'results/experiments')
H = 20
LEVELS = [0.5, 0.6, 0.7, 0.8]
CALIB = 250


def fit(X, y, alpha=None):
    prm = dict(P.GBM)
    if alpha is not None:
        prm.update(objective='quantile', alpha=alpha)
    return [lgb.LGBMRegressor(random_state=s, **prm).fit(X, y) for s in P.SEEDS]


def pred(ms, X):
    return np.mean([m.predict(X) for m in ms], axis=0)


def main():
    t0 = time.time(); b = B.Bench(); p = b.p14; cal = b.cal; feats = b.feats
    scale = p.vol20 * np.sqrt(H) * 100
    rows = []; cover = {}
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]; known = P.train_rows(p, cal, days[0], H)
        kdates = sorted(p.loc[known, 'date'].unique()); cstart = kdates[-min(CALIB, len(kdates) // 3)]
        cpos = cal.get_indexer([cstart])[0]; fit_last = cal[cpos - H - 1]
        fitr = known & (p.date <= fit_last); calr = known & (p.date >= cstart)
        mu = float(p.loc[fitr, f'fwd{H}'].mean()); ylab = P.label(p, H, mu)
        te = p.date.isin(days) & p.valid
        m_mean = fit(p.loc[fitr, feats], ylab[fitr])
        f_cal, f_te = pred(m_mean, p.loc[calr, feats]), pred(m_mean, p.loc[te, feats])
        y_cal = ylab[calr].values; y_te = ylab[te].values
        out = p.loc[te, ['date', 'stock', f'fwd{H}', 'vol20']].copy(); out['f'] = f_te
        n = len(y_cal)
        for lv in LEVELS:
            a = 1 - lv; k = min(1.0, lv * (1 + 1 / n))
            c = np.quantile(f_cal - y_cal, k); out[f'split_{lv}'] = f_te - c
            mq = fit(p.loc[fitr, feats], ylab[fitr], alpha=a)
            qc, qt = pred(mq, p.loc[calr, feats]), pred(mq, p.loc[te, feats])
            c2 = np.quantile(qc - y_cal, k); out[f'cqr_{lv}'] = qt - c2
            for kind in ('split', 'cqr'):
                cover.setdefault(f'{kind}_{lv}', {})[y] = round(float((y_te >= out[f'{kind}_{lv}'].values).mean()), 3)
        # back to % forward return: fwd = mu + y * scale
        sc = scale[te].values
        for col in [c for c in out.columns if c.startswith(('split_', 'cqr_'))] + ['f']:
            out[col] = mu + out[col] * sc
        rows.append(out); print(f'fold {y}: fit to {fit_last.date()}, calibrate {cstart.date()}..{kdates[-1].date()} ({n} rows), test {int(te.sum())} rows', flush=True)
    q = pd.concat(rows)
    print('coverage of the lower bound on the out-of-fold year (target = level):', json.dumps(cover), flush=True)
    allowed = {col: round(float((q[col] > 0).mean()), 3) for col in q.columns if col.startswith(('split_', 'cqr_'))}
    allowed_cnq = {col: round(float((q[q.stock == 'CNQ'][col] > 0).mean()), 3) for col in allowed}
    print('share of days with the whole range above zero, all six:', allowed, '| CNQ:', allowed_cnq, flush=True)
    # how good are the allowed days? mean 20-session forward return on allowed vs all days (CNQ, out of fold)
    qc = q[q.stock == 'CNQ']
    fwd_allowed = {col: (round(float(qc[qc[col] > 0][f'fwd{H}'].mean()), 2), int((qc[col] > 0).sum())) for col in allowed}
    print('CNQ mean 20-session forward return when allowed (%, days):', fwd_allowed, '| all days', round(float(qc[f'fwd{H}'].mean()), 2), flush=True)
    res = {}; summ = {}
    for col in allowed:
        allow = {s: (q[q.stock == s].set_index('date')[col] > 0).to_dict() for s in L.STOCKS}
        bound = {s: q[q.stock == s].set_index('date')[col].sort_index() for s in L.STOCKS}
        if allowed_cnq[col] < 0.02:
            summ[f'{col} filter'] = summ[f'{col} bound'] = dict(note='fewer than 2% of CNQ days allowed'); continue
        r1 = b.evaluate(f'CONF-{col}-filter', b.ref, allow=allow, verbose=False)
        r2 = b.evaluate(f'CONF-{col}-bound', bound, allow=allow, verbose=False)
        res[f'{col} filter'], res[f'{col} bound'] = r1, r2
        summ[f'{col} filter'], summ[f'{col} bound'] = B.summarise(r1), B.summarise(r2)
        print(col, 'filter', summ[f'{col} filter'], '\n', col, 'bound ', summ[f'{col} bound'], flush=True)
    passers = [(k, ck) for k, r in res.items() for ck, v in r.items() if v.get('passes')]
    best3 = sorted([(v['G'], k, ck) for k, r in res.items() for ck, v in r.items() if v.get('level1_three_goals')], reverse=True)[:5]
    print('PASSERS:', passers or 'none', '| best three-goal settings:', best3, '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(method='conformal prediction', cutoff=os.environ.get('S13_CUTOFF'), levels=LEVELS, calibration_sessions=CALIB, coverage=cover,
                   share_allowed_all=allowed, share_allowed_cnq=allowed_cnq, cnq_fwd20_when_allowed=fwd_allowed,
                   cnq_fwd20_all_days=round(float(qc[f'fwd{H}'].mean()), 2), summary=summ, passers=passers,
                   best_three_goal=best3, settings=res), open(f'{RES}/stage15_conformal.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
