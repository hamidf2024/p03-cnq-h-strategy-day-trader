"""
Stage 19: would trading a basket of six oil stocks (CNQ, SU, CVE, IMO, XOM, CVX) in one account help reach
the goals? Training years only (S13_CUTOFF=2023-12-29). Each stock is traded on its OWN signals (its macro
forecast, its oil-lag and sector-lag Kalman residuals, and their ensemble; all out of fold / past only); all
trades go into one account and the goals are scored on that account ($1,000 per trade; a month's total is the
sum of all trades opened in it, in any stock). Settings are chosen and scored on the same years, so this is an
upper bound; each setting is also scored on CNQ alone for comparison.

 C1 monthly  each stock: first day of the month whose rank >= q; buy at the close; target T, stop s, h sessions
 C2 daily    each stock: every day whose rank >= q, at most one open per stock; target T, stop s, h sessions;
             optional account budget: no new trade in a month once that month's closed trades lost 5%
Goal 4 current form: 8 months of +5% a year, at most two losing months, none worse than -10%.
"""
import json, os, time
import numpy as np, pandas as pd
import stage15_lib as B, stage16_anchor as A, stage17_three_engine as W, stage13_peer_fusion as P

RES = os.environ.get('S13_OUT', 'results/experiments')
STOCKS = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX']; YEARS = [2021, 2022, 2023]


def month_stats(t):
    if len(t) == 0:
        return None
    t = t.copy(); t['ym'] = t.entry_date.dt.to_period('M')
    first = t.ym.min(); months = pd.period_range(first, '2023-12', freq='M')
    g = t.groupby('ym').ret; tot = g.sum().reindex(months, fill_value=0.0); avg = g.mean().reindex(months)
    per = {}; ok = 0
    for y in YEARS:
        my = [m for m in months if m.year == y]
        if not my:
            per[y] = None; continue
        need = int(np.ceil(8 / 12 * len(my)))
        ty, ay = tot[my], avg[my]
        S = int((ay > 1).sum()); GM = int((ty >= 5).sum()); neg = int((ty.round(2) < 0).sum()); worst = round(float(ty.min()), 2)
        good = S >= need and GM >= need and neg <= 2 and worst >= -10
        per[y] = (S, GM, neg, worst, need, len(my)); ok += good
    G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
    four_years = ok if (G >= 1 and WR >= 50) else 0
    return dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), years_all_four=int(four_years), per=per,
                monthly_mean=round(float(tot.mean()), 2), monthly_sd=round(float(tot.std()), 2), ratio=round(float(tot.mean() / tot.std()), 2) if tot.std() > 0 else None,
                months=len(months))


def main():
    t0 = time.time(); b = B.Bench(); dt = A.Data(STOCKS + ['XLE', 'USO']); W.STOCKS = STOCKS
    E = W.Engines(b, dt)
    ranks = {s: E.ranks[s] for s in STOCKS}
    corr = pd.concat({s: ranks[s]['ensemble'] for s in STOCKS}, axis=1).corr().round(2)
    print('ensemble-rank correlation between stocks (mean off-diagonal):', round(float((corr.values.sum() - 6) / 30), 2), flush=True)
    res = []

    def trades(s, sig, q, T, st, h, mode, budget=False):
        tp = b.tapes[s]; valid = b.valid[s]; end = tp.days[-62]; rk = ranks[s]; rows = []; open_until = None; seen = set()
        for d in rk.index:
            if d.year not in YEARS or d > end or d not in tp.pos or not valid.get(d, False):
                continue
            v = rk.at[d, sig] if sig != 'calendar' else 1.0
            if np.isnan(v) or v < q:
                continue
            if mode == 'C1':
                if (d.year, d.month) in seen:
                    continue
                seen.add((d.year, d.month))
            else:
                if open_until is not None and d <= open_until:
                    continue
            e, xd, px, why = b.buy(s, d, len(tp.bars[d][0]) - 1, T, st, h)
            rows.append(dict(stock=s, entry_date=d, exit_date=xd, ret=(px / e - 1) * 100)); open_until = xd
        return rows

    def apply_budget(t):
        t = t.sort_values('entry_date'); keep = []
        for r in t.itertuples():
            m = (r.entry_date.year, r.entry_date.month)
            closed = sum(k.ret for k in keep if (k.entry_date.year, k.entry_date.month) == m and k.exit_date < r.entry_date)
            if closed < -5:
                continue
            keep.append(r)
        return pd.DataFrame([k._asdict() for k in keep]) if keep else t.iloc[:0]

    grid = []
    for sig in ('macro', 'ensemble', 'sector', 'calendar'):
        for q in ((0.0,) if sig == 'calendar' else (0.5, 0.7)):
            for T in (3.0, 4.0, 5.0):
                for st in (5.0, 8.0, 10.0, 15.0):
                    for h in (20, 60):
                        grid.append(('C1', sig, q, T, st, h, False))
    for sig in ('macro', 'ensemble', 'sector'):
        for q in (0.6, 0.75):
            for T in (2.0, 3.0, 4.0):
                for st in (2.0, 3.0, 5.0):
                    for h in (10, 20):
                        for bud in (False, True):
                            grid.append(('C2', sig, q, T, st, h, bud))
    for i, (mode, sig, q, T, st, h, bud) in enumerate(grid):
        allt = pd.DataFrame(sum((trades(s, sig, q, T, st, h, mode) for s in STOCKS), []))
        if bud:
            allt = apply_budget(allt)
        cnq = allt[allt.stock == 'CNQ']
        rb, rc = month_stats(allt), month_stats(cnq)
        if rb is None:
            continue
        res.append(dict(mode=mode, signal=sig, q=q, T=T, stop=st, hold=h, budget=bud, basket=rb, cnq_alone=rc))
        if i % 60 == 0:
            print(i, 'of', len(grid), round(time.time() - t0), 's', flush=True)
    bk = pd.DataFrame([dict(mode=r['mode'], signal=r['signal'], q=r['q'], T=r['T'], stop=r['stop'], hold=r['hold'], budget=r['budget'],
                            b_years=r['basket']['years_all_four'], b_ratio=r['basket']['ratio'], b_G=r['basket']['G'], b_WR=r['basket']['WR'], b_n=r['basket']['n'],
                            c_years=(r['cnq_alone'] or {}).get('years_all_four', 0), c_ratio=(r['cnq_alone'] or {}).get('ratio'), b_per=r['basket']['per']) for r in res])
    print('\nsettings', len(bk), '| basket: years meeting all four goals', bk.b_years.value_counts().to_dict(), '| CNQ alone:', bk.c_years.value_counts().to_dict(), flush=True)
    print('monthly mean/spread ratio: basket median', round(bk.b_ratio.median(), 2), 'best', bk.b_ratio.max(), '| CNQ alone median', round(bk.c_ratio.median(), 2), 'best', bk.c_ratio.max(), flush=True)
    print(bk.sort_values(['b_years', 'b_ratio'], ascending=False).head(12).drop(columns=['b_per']).to_string(index=False), flush=True)
    top = bk.sort_values(['b_years', 'b_ratio'], ascending=False).head(5)
    for r in top.itertuples():
        print(r.mode, r.signal, r.q, r.T, r.stop, r.hold, r.budget, 'per year (S, GM, losing, worst, need, months):', r.b_per, flush=True)
    json.dump(dict(study='six-stock basket, training years, upper bound', stocks=STOCKS, n_settings=len(res),
                   basket_years_all_four=bk.b_years.value_counts().to_dict(), cnq_years_all_four=bk.c_years.value_counts().to_dict(),
                   ratio_basket_median=float(bk.b_ratio.median()), ratio_basket_best=float(bk.b_ratio.max()),
                   ratio_cnq_median=float(bk.c_ratio.median()), ratio_cnq_best=float(bk.c_ratio.max()),
                   ensemble_rank_corr_between_stocks=corr.to_dict(), settings=res), open(f'{RES}/stage19_basket_probe.json', 'w'), indent=1, default=str)
    print('time', round(time.time() - t0), 's')


if __name__ == '__main__':
    main()
