"""
Stage 15, method: hidden Markov regime models (rising, falling, choppy markets).

Training years only (S13_CUTOFF=2023-12-29). Design fixed before computing:

 Observations  per stock and day, known at 15:50: the stock's daily return, the oil fund's (USO) and the
               sector fund's (XLE) daily returns, and the log of the stock's 5-day realised volatility;
               standardised with the fitting rows' mean and spread.
 Model         Gaussian hidden Markov model with 2 or 3 states (full covariance), fitted for each
               walk-forward year (2021, 2022, 2023) on the rows before that year only; 10 random starts,
               the best likelihood kept. States are named by the stock's average return in them: the lowest
               is "falling", the highest "rising".
 Filtering     state probabilities by the forward algorithm only: the probability for a day uses that day
               and earlier days, never later ones (hmmlearn's predict_proba smooths with future days and is
               NOT used).
 Uses          HF   take the reference signals only when P(falling) < 0.3 (or < 0.5)
               HR   take them only when P(rising) >= 0.5
               HX   add the filtered probabilities as features to the Stage 14 forecast (new out-of-fold
                    forecast, used as the score)
 Checks        out-of-fold: CNQ's next-20-session return by most likely state; whether the months in which
               the reference campaign lost 10% or more had a high P(falling) at their entries; then gate A-E.
"""
import json
import os
import time
import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM
from scipy.special import logsumexp
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B

RES = os.environ.get('S13_OUT', 'results/experiments')
STATES = [2, 3]


def observations(b, s):
    D = b.D; cal = b.cal
    lp = lambda x: np.log(D[x].p_dec.reindex(cal))
    X = pd.DataFrame({'r': lp(s).diff(), 'uso': lp('USO').diff(), 'xle': lp('XLE').diff(),
                      'lrv': np.log(D[s].rv.reindex(cal).rolling(5).mean())}, index=cal)
    return X


def forward_filter(m, Xz):
    """Causal state probabilities: alpha_t ~ P(state_t | obs_1..t)."""
    ll = m._compute_log_likelihood(Xz); la = np.log(m.transmat_ + 1e-300); n, k = ll.shape
    out = np.zeros((n, k)); a = np.log(m.startprob_ + 1e-300) + ll[0]; a -= logsumexp(a); out[0] = a
    for t in range(1, n):
        a = logsumexp(out[t - 1][:, None] + la, axis=0) + ll[t]; a -= logsumexp(a); out[t] = a
    return np.exp(out)


def fit_hmm(Xz, k):
    best = None
    for seed in range(10):
        m = GaussianHMM(n_components=k, covariance_type='full', n_iter=200, random_state=seed, tol=1e-4)
        try:
            m.fit(Xz); sc = m.score(Xz)
        except Exception:
            continue
        if best is None or sc > best[0]:
            best = (sc, m)
    return best[1]


def main():
    t0 = time.time(); b = B.Bench(); cal = b.cal
    probs = {}; diag = {}
    for k in STATES:
        for s in L.STOCKS:
            X = observations(b, s).dropna(); parts = []
            for y in P.VAL_YEARS:
                start = cal[cal.year == y][0]; fit = X[X.index < start]
                mu, sd = fit.mean(), fit.std()
                m = fit_hmm(((fit - mu) / sd).values, k)
                order = np.argsort(m.means_[:, 0])                         # state with the lowest return first
                z = ((X[X.index <= cal[cal.year == y][-1]] - mu) / sd).values
                pr = forward_filter(m, z)[:, order]
                df = pd.DataFrame(pr, index=X.index[X.index <= cal[cal.year == y][-1]], columns=[f's{i}' for i in range(k)])
                parts.append(df[df.index.year == y].assign(fall_mean_ret=float(m.means_[order[0], 0] * sd['r'] + mu['r']) * 100,
                                                          rise_mean_ret=float(m.means_[order[-1], 0] * sd['r'] + mu['r']) * 100))
            probs[(k, s)] = pd.concat(parts)
        c = probs[(k, 'CNQ')].copy(); fwd = b.p14[b.p14.stock == 'CNQ'].set_index('date').fwd20.reindex(c.index)
        c['state'] = c[[f's{i}' for i in range(k)]].values.argmax(axis=1)
        dg = {int(st): dict(days=int((c.state == st).sum()), cnq_fwd20_mean=round(float(fwd[c.state == st].mean()), 2)) for st in range(k)}
        dg['state daily return %, falling / rising (by year)'] = {int(y): [round(float(g.fall_mean_ret.iloc[0]), 3), round(float(g.rise_mean_ret.iloc[0]), 3)] for y, g in c.groupby(c.index.year)}
        # the reference campaign's bad months: P(falling) at their entries
        tr, _ = b.run('CNQ', 'REF', b.ref['CNQ'], B.F1[2])
        tr['pfall'] = c['s0'].reindex(tr.entry_date).values
        mt = tr.groupby(tr.entry_date.dt.to_period('M')).agg(total=('ret', 'sum'), pfall=('pfall', 'mean'))
        dg['reference F1 months: mean P(falling) at entry'] = dict(losing_10pct_or_more=round(float(mt[mt.total <= -10].pfall.mean()), 3),
                                                                  other_months=round(float(mt[mt.total > -10].pfall.mean()), 3), n_bad=int((mt.total <= -10).sum()))
        diag[f'{k} states'] = dg; print(k, 'states', dg, flush=True)
    res = {}
    for k in STATES:
        for name, rule in (('HF0.3', lambda g: g.s0 < 0.3), ('HF0.5', lambda g: g.s0 < 0.5), ('HR0.5', lambda g, k=k: g[f's{k - 1}'] >= 0.5)):
            allow = {s: rule(probs[(k, s)]).to_dict() for s in L.STOCKS}
            share = round(float(np.mean(list(allow['CNQ'].values()))), 3)
            r = b.evaluate(f'HMM{k}-{name}', b.ref, allow=allow, verbose=False); res[f'{k} states {name}'] = r
            print(f'{k} states {name} (CNQ days allowed {share})', B.summarise(r), flush=True)
    # HX: filtered probabilities as features of the Stage 14 forecast
    for k in STATES:
        ext = []
        for s in L.STOCKS:
            pr = probs[(k, s)][[f's{i}' for i in range(k)]].add_prefix(f'hmm{k}_')
            ext.append(pr.assign(stock=s).rename_axis('date').reset_index())
        e = b.p14[['date', 'stock']].merge(pd.concat(ext), on=['date', 'stock'], how='left').drop(columns=['date', 'stock'])
        e.index = b.p14.index
        # probabilities exist only for the scored year (each from its own fold's model), so the forecast model
        # learns them from earlier scored years: 2022 from 2021, 2023 from 2021-2022; 2021 has none.
        q = B.oof_gbm(b, b.feats + list(e.columns), extra=e); ic = B.ic_report(q)
        r = b.evaluate(f'HMM{k}-HX', B.by_stock(q), verbose=False); res[f'{k} states HX'] = r
        diag[f'{k} states HX information'] = ic
        print(f'{k} states HX: rank IC', ic, '| reference IC CNQ 0.166, six 0.109 |', B.summarise(r), flush=True)
    passers = [(k, ck) for k, r in res.items() for ck, v in r.items() if v.get('passes')]
    rows = sorted([(v['G'], k, ck, v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], v.get('reference_G'), v['level1_three_goals']) for k, r in res.items() for ck, v in r.items() if 'G' in v], reverse=True)
    for r in rows[:6]:
        print(r, flush=True)
    by_neg = sorted([(max(v['losing_months']), -min(v['worst_month']), k, ck, v['G'], v['GM5']) for k, r in res.items() for ck, v in r.items() if 'G' in v])[:4]
    print('fewest losing months:', by_neg, flush=True)
    print('PASSERS:', passers or 'none', '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(method='hidden Markov regimes', cutoff=os.environ.get('S13_CUTOFF'), states=STATES, diagnostics=diag,
                   summary={k: B.summarise(r) for k, r in res.items()}, passers=passers, top_by_G=[list(r[:3]) for r in rows[:6]],
                   fewest_losing_months=by_neg, settings=res), open(f'{RES}/stage15_hmm.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
