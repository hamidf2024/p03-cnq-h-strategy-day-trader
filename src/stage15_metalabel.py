"""
Stage 15, method: meta-labelling. A second model decides whether to take each signal of the first.

Training years only (S13_CUTOFF=2023-12-29). Design fixed before computing:

 Primary    the reference forecast (model R's 20-session forecast): its signals are the bench's usual
            entries (trailing rank >= q).
 Labels     for every stock and valid day, the trade the bench would make at that day's close with a given
            exit (target T, stop s, time limit): 1 if it reaches the target, 0 otherwise. One label set per
            exit used by the bench: F1 (T 3 or 4 %, stop 15 %, 60 sessions) and F2 (T 2 or 3 %, stop 2 or
            3 %, 20 sessions).
 Secondary  pooled gradient-boosted classifier (Stage 13 tree settings, 5 seeds) on the 108 features plus
            the primary's forecast and its trailing rank (missing before the primary has a forecast).
            Walk-forward 2021, 2022, 2023: a year is scored by a model fitted only on trades that had CLOSED
            before that year began.
 Rule       take a primary signal only if the secondary's probability of reaching the target is at least
            the training hit rate + m, m = 0, 0.05 or 0.10.
 Checks     out-of-fold AUC and the hit rate of taken vs all signals, then the bench (gate A-E), each label
            set on the bench settings that use the same exit.
"""
import json
import os
import time
import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.metrics import roc_auc_score
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B

RES = os.environ.get('S13_OUT', 'results/experiments')
EXITS = [(3.0, 15.0, 60), (4.0, 15.0, 60), (2.0, 2.0, 20), (2.0, 3.0, 20), (3.0, 2.0, 20), (3.0, 3.0, 20)]
MARGINS = [0.0, 0.05, 0.10]
CLF = dict(P.GBM); CLF.update(objective='binary')


def labels(b, T, s, hold):
    rows = []
    for st in L.STOCKS:
        tp = b.tapes[st]
        for d in tp.days:
            if not b.valid[st].get(d, False) or tp.pos[d] >= len(tp.days) - 2:
                continue
            k = len(tp.bars[d][0]) - 1; e, xd, px, why = b.buy(st, d, k, T, s, hold)
            if why == 'time' and tp.pos[xd] - tp.pos[d] < hold:     # ran out of data: outcome unknown
                continue
            rows.append((d, st, int(why == 'target'), xd))
    return pd.DataFrame(rows, columns=['date', 'stock', 'y', 'exit_date'])


def main():
    t0 = time.time(); b = B.Bench(); cal = b.cal
    p = b.p14[['date', 'stock', 'valid'] + b.feats].copy()
    ref = pd.concat([s.rename('prim').to_frame().assign(stock=k) for k, s in b.ref.items()]).reset_index().rename(columns={'index': 'date'})
    ref['prim_rank'] = np.nan
    for k in L.STOCKS:
        m = ref.stock == k; ref.loc[m, 'prim_rank'] = b.rank((k, 'REF'), b.ref[k]).reindex(ref.loc[m, 'date']).values
    p = p.merge(ref, on=['date', 'stock'], how='left'); feats = b.feats + ['prim', 'prim_rank']
    res = {}; diag = {}
    for (T, s, hold) in EXITS:
        lab = labels(b, T, s, hold); d = p.merge(lab, on=['date', 'stock'], how='inner')
        prob = []
        for y in P.VAL_YEARS:
            start = cal[cal.year == y][0]
            tr = d[(d.exit_date < start)]; te = d[d.date.dt.year == y]
            ms = [lgb.LGBMClassifier(random_state=sd, **CLF).fit(tr[feats], tr.y) for sd in P.SEEDS]
            pr = np.mean([m.predict_proba(te[feats])[:, 1] for m in ms], axis=0)
            prob.append(te[['date', 'stock', 'y', 'prim_rank']].assign(p=pr, base=float(tr.y.mean())))
        q = pd.concat(prob); key = f'T{T}_s{s}_h{hold}'
        auc = {int(y): round(float(roc_auc_score(g.y, g.p)), 3) for y, g in q.groupby(q.date.dt.year) if g.y.nunique() == 2}
        sig = q[q.prim_rank >= 0.5]
        dg = dict(auc=auc, hit_rate_all_days=round(float(q.y.mean()), 3), hit_rate_primary_signals=round(float(sig.y.mean()), 3), training_hit_rate={int(y): round(float(g.base.iloc[0]), 3) for y, g in q.groupby(q.date.dt.year)})
        for m_ in MARGINS:
            take = sig[sig.p >= sig.base + m_]
            dg[f'taken_m{m_}'] = dict(share=round(len(take) / max(1, len(sig)), 3), hit_rate=round(float(take.y.mean()), 3) if len(take) else None)
        diag[key] = dg; print(key, dg, flush=True)
        fam = [c for c in B.FAMILY if c['T'] == T and c['stop'] == s]
        for m_ in MARGINS:
            allow = {st: ((g.p >= g.base + m_)).set_axis(g.date).to_dict() for st, g in q.groupby('stock')}
            r = b.evaluate(f'META-{key}-m{m_}', b.ref, allow=allow, family=fam, verbose=False)
            res[f'{key} m{m_}'] = r; sm = B.summarise(r); print('  margin', m_, sm, flush=True)
    passers = [(k, ck) for k, r in res.items() for ck, v in r.items() if v.get('passes')]
    rows = sorted([(v['G'], k, ck, v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], v.get('reference_G'), v['level1_three_goals']) for k, r in res.items() for ck, v in r.items() if 'G' in v], reverse=True)
    for r in rows[:6]:
        print(r, flush=True)
    print('PASSERS:', passers or 'none', '| time', round(time.time() - t0), 's', flush=True)
    summ = {k: B.summarise(r) for k, r in res.items()}
    json.dump(dict(method='meta-labelling', cutoff=os.environ.get('S13_CUTOFF'), exits=EXITS, margins=MARGINS, diagnostics=diag, summary=summ, passers=passers,
                   top_by_G=[list(r[:3]) for r in rows[:6]], settings=res), open(f'{RES}/stage15_metalabel.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
