"""
Stage 20 library: shared pieces for the second research list (deep sequence models, reinforcement learning,
chart-image CNN, symbolic regression, Gaussian processes, bandits, change points, synthetic data, new information).

Training years only (S13_CUTOFF=2023-12-29; the data copies hold no row after that day). Every method produces,
for each of the six stocks, an out-of-fold daily score (2021, 2022 and 2023 each scored by a model fitted only on
earlier rows, labels purged) and hands it to the Stage 15 bench: the same two trade families (F1 monthly campaign,
F2 many trades a month) and the same gate A-E, with one change: goal 4's losing-month floor is the owner's current
-10% (2026-12-02), not -3%. A method gets its one run on 2024-2026 only if a setting passes A-E (or the owner asks).
"""
import json, os
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15

S15.GM_WORST = -10.0                      # goal 4 as it now stands: at most two losing months, none worse than -10%
RES = os.environ.get('S13_OUT', 'results/experiments')
SEQ_CHANNELS = ['r1', 'overnight', 'intraday', 'last_hour', 'rv1', 'range', 'closeloc', 'volz', 'rel1', 'z20', 'peer_res20',
                'oil1', 'oil_overnight', 'oil_intraday', 'oil_res20', 'xle1', 'spy1', 'vix1', 'ung1', 'credit5']


def folds(bench, H):
    """Yields (year, train mask, test mask) on bench.p14: train rows end H sessions before the year starts."""
    p, cal = bench.p14, bench.cal
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]
        tr = P.train_rows(p, cal, days[0], H)
        te = p.date.isin(days) & p.valid
        yield y, tr, te


def labels(p, tr, H):
    mu = float(p.loc[tr, f'fwd{H}'].mean())
    return P.label(p, H, mu)


def sequences(bench, channels=SEQ_CHANNELS, L_=60):
    """Array X[row] = the stock's last L_ daily rows of `channels` ending on that row's day (causal: every channel is
    known at the 15:50 decision time of its own day). Returns X (n, L_, c) aligned with bench.p14 rows, raw (not scaled)."""
    p = bench.p14; X = np.full((len(p), L_, len(channels)), np.nan, dtype=np.float32)
    for s in L.STOCKS:
        idx = np.where(p.stock.values == s)[0]
        idx = idx[np.argsort(p.date.values[idx])]
        v = p.iloc[idx][channels].values.astype(np.float32)
        for j, row in enumerate(idx):
            lo = max(0, j - L_ + 1); w = v[lo:j + 1]
            X[row, L_ - len(w):] = w
    return X


def scale(X, tr):
    mu = np.nanmean(X[tr].reshape(-1, X.shape[-1]), axis=0); sd = np.nanstd(X[tr].reshape(-1, X.shape[-1]), axis=0)
    sd[sd == 0] = 1
    Z = (X - mu) / sd
    return np.nan_to_num(np.clip(Z, -5, 5)).astype(np.float32)


def stock_onehot(p):
    return np.stack([(p.stock.values == s).astype(np.float32) for s in L.STOCKS], axis=1)


def to_scores(p, pred_frames):
    q = pd.concat(pred_frames)
    return {s: q[q.stock == s].set_index('date').pred.sort_index() for s in L.STOCKS}, q


def report(bench, name, scores, q, H, extra=None, family=None):
    """Bench + gate for one method; returns a dict for the results file."""
    res = bench.evaluate(name, scores, family=family or S15.FAMILY, verbose=False)
    summ = S15.summarise(res)
    rows = [dict(cfg=json.loads(k), **v) for k, v in res.items() if 'G' in v]
    for r in rows:
        r['years_all_four'] = years_all_four(r)
    closest = sorted(rows, key=lambda r: (r['years_all_four'], r['G'] >= 1 and r['WR'] >= 50, r['G']), reverse=True)[:3]
    rows.sort(key=lambda r: (r['level1_three_goals'], r['G']), reverse=True)
    ic = S15.ic_report(q, H) if f'fwd{H}' in q else None
    summ['most_training_years_with_all_four_goals'] = max([r['years_all_four'] for r in rows], default=0)
    out = dict(method=name, horizon=H, ic=ic, summary=summ, best=rows[:3], closest_to_goal4=closest, passes=[r for r in rows if r['passes']])
    q.to_pickle(f'{RES}/stage20_oof_{name}_LOCAL_ONLY.pkl')
    if extra:
        out.update(extra)
    print(f"{name:28s} H{H:2d} IC CNQ {ic['CNQ'] if ic else None} | passes {summ.get('passes')} gateA {summ.get('gate_A')} 3g {summ.get('level1_three_goals')} "
          f"4g {summ.get('level1_four_goals')} bestG {summ.get('best_G')} beatsRef {summ.get('beats_reference')}", flush=True)
    if rows:
        b = rows[0]
        print(f"   best: {b['cfg']} n {b['n']} G {b['G']} WR {b['WR']} S {b['S']} GM {b['GM5']} neg {b['losing_months']} worst {b['worst_month']}", flush=True)
    return out


def years_all_four(r):
    """Training years in which this setting meets level 1 of S and of goal 4 (8 months of +5%, at most two losing
    months, none below -10%) on CNQ; G and WR are checked over all three years separately."""
    return int(sum(r['S'][i] >= r['need'][i] and r['GM5'][i] >= r['need'][i] and r['losing_months'][i] <= 2 and r['worst_month'][i] >= S15.GM_WORST
                   for i in range(len(r['S']))))


def save(fname, obj):
    json.dump(obj, open(f'{RES}/{fname}', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
