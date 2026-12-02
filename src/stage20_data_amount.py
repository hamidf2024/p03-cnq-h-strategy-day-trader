"""
Stage 20, step 1: does more training data help, on the data we already have?  (training years only)

Owner's question (2026-12-02): "I don't think adding more data could be helpful, like back to 2016 ... only add
more noise; prove that, based on current data we have, more data help for training and learning winning pattern".

Three tests, all out of sample inside 2020-2023 (S13_CUTOFF=2023-12-29; nothing here touches 2024-2026):
 1. Learning curve (more history). Folds 2022 and 2023, each predicted by a model trained only on earlier rows
    (labels purged). The training window is cut to the last N months before the fold (N = 6, 9, 12, 18, 24, all).
    If more history helps, the out-of-sample skill rises with N.
 2. Old against recent. For the 2023 fold: train on the most recent 12 months only, on the OLDER rows only
    (everything before those 12 months), and on both. If old data were only noise, "both" would be no better
    than "recent only", and "old only" would have no skill.
 3. More breadth. Same windows, trained on CNQ's rows only against all six stocks pooled (six times the rows).
Learners: the Stage 14 pooled gradient-boosted model (model R's settings and seeds, 108 features) and a ridge
regression on the same features. Skill = Spearman rank correlation (IC) between the forecast and the realised
forward return of CNQ, at 5 and 20 sessions, and the top-fifth-minus-average forward return of CNQ.
Uncertainty: a block bootstrap of days (20-day blocks) gives a 90% interval for each IC.
"""
import json, os, sys
import numpy as np, pandas as pd
import lightgbm as lgb
import s13_lib as L, stage13_peer_fusion as P, stage14_lib as S14

RES = os.environ.get('S13_OUT', 'results/experiments')
RNG = np.random.default_rng(0)


def ic_with_ci(g, H, B=400, block=20):
    g = g.sort_values('date'); x, y = g.pred.values, g[f'fwd{H}'].values
    ic = pd.Series(x).corr(pd.Series(y), method='spearman')
    n = len(x); nb = int(np.ceil(n / block)); bs = []
    for _ in range(B):
        st = RNG.integers(0, max(1, n - block), nb); idx = np.concatenate([np.arange(s, min(n, s + block)) for s in st])[:n]
        bs.append(pd.Series(x[idx]).corr(pd.Series(y[idx]), method='spearman'))
    lo, hi = np.nanpercentile(bs, [5, 95])
    top = g[g.pred >= g.pred.quantile(0.8)][f'fwd{H}'].mean() - g[f'fwd{H}'].mean()
    return dict(ic=round(float(ic), 3), ci90=[round(float(lo), 3), round(float(hi), 3)], top_fifth_excess_pct=round(float(top), 2), n_days=int(n))


def fit_predict(p, feats, tr, te, H, learner):
    mu = float(p.loc[tr, f'fwd{H}'].mean()); yl = P.label(p, H, mu)
    X = p.loc[tr, feats]; Xt = te[feats]
    if learner == 'gbm':
        ms = [lgb.LGBMRegressor(random_state=sd, **P.GBM).fit(X, yl[tr]) for sd in P.SEEDS]
        return np.mean([m.predict(Xt) for m in ms], axis=0)
    m, mu_, sd_ = P.fit_ridge(X, yl[tr])
    return m.predict(((Xt - mu_) / sd_).clip(-5, 5).fillna(0))


def main():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    panel, D, intr = P.get_panel(); cal = D['USO'].index
    assert cal.max() <= pd.Timestamp('2023-12-31'), 'test years found in the data'
    p, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    out = dict(cutoff=cut, question='does more training data help?', learning_curve=[], old_vs_recent=[], breadth=[])

    def run(fold, H, learner, months=None, scope='all six', only_old=False, recent_only=None):
        days = cal[cal.year == fold]; tr = P.train_rows(p, cal, days[0], H)
        first_day = p.loc[tr, 'date'].min()
        if months is not None:
            tr = tr & (p.date >= days[0] - pd.DateOffset(months=months))
        if only_old:
            tr = tr & (p.date < days[0] - pd.DateOffset(months=recent_only))
        if scope == 'CNQ':
            tr = tr & (p.stock == 'CNQ')
        te = p[p.date.isin(days) & p.valid & (p.stock == 'CNQ')]
        q = te[['date', f'fwd{H}']].assign(pred=fit_predict(p, feats, tr, te, H, learner)).dropna()
        r = ic_with_ci(q, H); r.update(fold=fold, H=H, learner=learner, scope=scope, train_rows=int(tr.sum()),
                                      train_months=round((p.loc[tr, 'date'].max() - p.loc[tr, 'date'].min()).days / 30.4, 1),
                                      train_from=str(p.loc[tr, 'date'].min().date()), first_available=str(first_day.date()))
        return r

    # 1. learning curve
    for fold, Ns in ((2022, [6, 9, 12, None]), (2023, [6, 12, 18, 24, None])):
        for H in (5, 20):
            for learner in ('gbm', 'ridge'):
                for N in Ns:
                    r = run(fold, H, learner, N); r['window'] = 'all' if N is None else f'{N} months'
                    out['learning_curve'].append(r)
                    print('curve ', fold, H, learner, r['window'], r['train_months'], 'IC', r['ic'], r['ci90'], 'top5th', r['top_fifth_excess_pct'], flush=True)
    # 2. old against recent (2023 fold)
    for H in (5, 20):
        for learner in ('gbm', 'ridge'):
            for name, kw in (('recent 12 months only', dict(months=12)), ('older rows only (before those 12 months)', dict(only_old=True, recent_only=12)),
                             ('both (all history)', dict())):
                r = run(2023, H, learner, **kw); r['training'] = name; out['old_vs_recent'].append(r)
                print('oldrec', H, learner, name, r['train_from'], r['train_months'], 'IC', r['ic'], r['ci90'], flush=True)
    # 3. breadth: CNQ only against six stocks pooled
    for fold in (2022, 2023):
        for H in (5, 20):
            for scope in ('CNQ', 'all six'):
                r = run(fold, H, 'gbm', None, scope); out['breadth'].append(r)
                print('breadth', fold, H, scope, r['train_rows'], 'IC', r['ic'], r['ci90'], flush=True)
    json.dump(out, open(f'{RES}/stage20_data_amount.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
