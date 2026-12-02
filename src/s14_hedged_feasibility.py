"""
Stage 14, hedged-trade feasibility (training years only, test years removed; an upper bound).

Every earlier search failed goal 4 for one reason: a month's trades all fall together when CNQ falls with the
oil sector, and a stopped trade loses far more than the 3% a losing month may lose. A hedged trade removes most
of that shared move: buy $1,000 of CNQ and at the same time sell short b x $1,000 of a sector fund (XLE or
XOP), where b is CNQ's 60-session beta to the fund, known on the entry day. The trade's result, counted as a
percent of the $1,000 CNQ leg, is the CNQ return minus b times the fund return over the same holding period.

Entries: every day the out-of-fold forecast (5- or 20-session, old or old+new features) is in the top 50/30/15%;
up to K open; exit when the hedged result reaches +T or -s at a daily close, or after `hold` sessions.
Settings are chosen and scored on the same years (2021-2023), so a design that fails here cannot pass honestly.
Goal 4 in its current form: 8 months of +5% and at most two losing months, each no worse than -3%.
Run with S13_CUTOFF=2023-12-29.
"""
import json, os, pickle
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P

RES = os.environ.get('S13_OUT', 'results/experiments'); YEARS = [2021, 2022, 2023]


def main():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    D = {s: L.daily(L.load_5min(s)) for s in ('CNQ', 'XLE', 'XOP')}
    cal = D['CNQ'].index[D['CNQ'].close.notna()]; assert cal.max() <= pd.Timestamp('2023-12-31')
    c = {s: D[s].close.reindex(cal).ffill() for s in D}
    r = {s: np.log(c[s]).diff() for s in c}
    oof = pickle.load(open(f'{RES}/stage14_oof_predictions_LOCAL_ONLY.pkl', 'rb'))
    ranks = {k: P.trailing_rank(q[q.stock == 'CNQ'].set_index('date').pred.sort_index()) for k, q in oof.items()}
    pos = {d: i for i, d in enumerate(cal)}; end = cal[-21]
    res = []; cache = {}
    vol = {}
    for hedge in ('none', 'XLE', 'XOP'):
        beta = (r['CNQ'].rolling(60).cov(r[hedge]) / r[hedge].rolling(60).var()) if hedge != 'none' else pd.Series(0.0, index=cal)
        def trade(d, hold, T, s):
            k = (hedge, d, hold, T, s)
            if k in cache: return cache[k]
            i = pos[d]; b = float(beta.get(d, np.nan))
            if np.isnan(b): cache[k] = None; return None
            out = None
            for j in range(i + 1, min(i + hold, len(cal) - 1) + 1):
                rc = c['CNQ'].iloc[j] / c['CNQ'].iloc[i] - 1
                rh = (c[hedge].iloc[j] / c[hedge].iloc[i] - 1) if hedge != 'none' else 0.0
                v = (rc - b * rh) * 100
                if v >= T or v <= -s or j == min(i + hold, len(cal) - 1):
                    out = (v, cal[j], 'target' if v >= T else ('stop' if v <= -s else 'time')); break
            cache[k] = out; return out
        # spread volatility on training years, for the write-up
        sp = (r['CNQ'] - beta.shift(0) * (r[hedge] if hedge != 'none' else 0)).loc['2021':]
        vol[hedge] = round(float(sp.std() * np.sqrt(10) * 100), 2)
        for (H, name), rk in ranks.items():
            cand = [d for d, v in rk.items() if not np.isnan(v) and d in pos and d <= end and d.year in YEARS]
            first = min(cand); avail = {2021: 12 - first.month + 1, 2022: 12, 2023: int(end.month)}
            for q in (0.5, 0.7, 0.85):
                sig = [d for d in cand if rk[d] >= q]
                for T in (1.0, 2.0, 3.0):
                    for s in (1.0, 2.0, 3.0, 5.0):
                        for hold in (5, 10, 20):
                            for K in (1, 3, 5):
                                opens = []; rows = []
                                for d in sig:
                                    opens = [x for x in opens if x > d]
                                    if len(opens) >= K: continue
                                    t = trade(d, hold, T, s)
                                    if t is None: continue
                                    opens.append(t[1]); rows.append((d.year, d.month, t[0], t[2]))
                                if len(rows) < 20: continue
                                t = pd.DataFrame(rows, columns=['y', 'm', 'ret', 'why']); per = {}
                                for y in YEARS:
                                    g = t[t.y == y].groupby('m').ret; tot = g.sum(); need = int(np.ceil(8 / 12 * avail[y]))
                                    neg = int((tot.round(2) < 0).sum()); worst = round(float(tot.min()), 2) if len(tot) else 0.0
                                    per[y] = dict(S=int((g.mean() > 1).sum()), GM5=int((tot >= 5).sum()), neg=neg, worst=worst, need=need,
                                                  gm_ok=bool(int((tot >= 5).sum()) >= need and neg <= 2 and worst >= -3.0))
                                G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
                                l1 = G >= 1 and WR >= 50 and all(p['S'] >= p['need'] and p['gm_ok'] for p in per.values())
                                res.append(dict(hedge=hedge, src=f'H{H} {name}', q=q, T=T, stop=s, hold=hold, K=K, n=int(len(t)), G=round(G, 3), WR=round(WR, 1),
                                                S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()], neg=[p['neg'] for p in per.values()],
                                                worst=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()],
                                                years_gm_ok=int(sum(p['gm_ok'] for p in per.values())), level1_all_four=bool(l1)))
        print('done', hedge, len(res), flush=True)
    R = pd.DataFrame(res); R['maxneg'] = R.neg.apply(max); R['worstm'] = R.worst.apply(min)
    summ = {h: dict(settings=int((R.hedge == h).sum()), level1_all_four=int(R[(R.hedge == h)].level1_all_four.sum()),
                    keep_goal4_one_year=int(((R.hedge == h) & (R.years_gm_ok >= 1)).sum()), two_years=int(((R.hedge == h) & (R.years_gm_ok >= 2)).sum()),
                    three_years=int(((R.hedge == h) & (R.years_gm_ok == 3)).sum()), best_G=float(R[R.hedge == h].G.max()),
                    settings_with_G1=int(((R.hedge == h) & (R.G >= 1)).sum()), ten_day_volatility_pct=vol[h]) for h in ('none', 'XLE', 'XOP')}
    print(json.dumps(summ, indent=1))
    best = R.sort_values(['level1_all_four', 'years_gm_ok', 'maxneg', 'worstm', 'G'], ascending=[False, False, True, False, False]).head(12)
    print(best[['hedge', 'src', 'q', 'T', 'stop', 'hold', 'K', 'n', 'G', 'WR', 'S', 'GM5', 'neg', 'worst', 'years_gm_ok']].to_string(index=False))
    g1 = R[R.G >= 1].sort_values(['years_gm_ok', 'maxneg'], ascending=[False, True]).head(6)
    print('\nwith G >= 1%:'); print(g1[['hedge', 'src', 'q', 'T', 'stop', 'hold', 'K', 'n', 'G', 'WR', 'S', 'GM5', 'neg', 'worst', 'years_gm_ok']].to_string(index=False))
    json.dump(dict(cutoff=cut, rule='goal 4: 8 months of +5%, at most two losing months, each no worse than -3%', summary=summ,
                   best=best.drop(columns=['maxneg', 'worstm']).to_dict('records')), open(f'{RES}/stage14_hedged_feasibility.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    main()
