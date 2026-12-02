"""
Stage 28: labels matched to the exit (triple barrier) and a drift switch (plan in docs/20). Training years only.

Until now every forecast (model R and its relatives) was trained on the 20-session forward return, while the trades
exit at a target, a stop or a time limit. Here the pooled tree model (model R's features, settings and seeds, walk-
forward on 2021, 2022, 2023) is trained on the triple-barrier label of the trade it will drive:
  label = 1 if a buy at the day's close reaches the target before the stop within the time limit, else 0
(5-minute highs and lows; a day that touches both counts as the stop). Training rows are purged by the full time
limit. Optionally each row is weighted by its label's average uniqueness (overlapping labels share weight, Lopez de
Prado). The drift switch stands aside on days when the forecast's rank correlation with the finished labels of the
last 120 sessions (only labels already complete on that day) is below zero.
Trades: model Z's campaign rules (first day a month the forecast's trailing rank >= 0.5; $1,000 at that close and at
10:00 the next session) with the SAME exit as the label.

Pre-registered family (24 settings, fixed before any result):
  barrier   +3% / 15% / 60 sessions (model Z's exit) / +3% / 5% / 20 / +2% / 3% / 10
  weights   none / label uniqueness
  drift     off / on
  regime    off / on (price regime at least 20 sessions old)
Each setting is compared with its twin driven by model R's 20-session forecast (same barrier, drift and regime).
Gates as Stage 15 with the -10% floor: A margin; B beats the same exit entered on every allowed day; C the same setting
on the six stocks; D the other buy pattern; E chance of a passing year above the model-R twin; F Gate F (reference:
the better of model Z's setting and M's design on the same months; PBO <= 0.05; deflated Sharpe >= 0.95).
"""
import json, os, sys, time
import numpy as np, pandas as pd
import lightgbm as lgb
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15, stage20_lib as TL, gate_f as GF
from stage24_accounting import monthly
from stage26_eia_engine import walk
import stage25_adaptive_exits as S25

BARRIERS = {'z': (3.0, 15.0, 60), 'mid': (3.0, 5.0, 20), 'short': (2.0, 3.0, 10)}
FAMILY = [dict(barrier=b, weights=w, drift=dr, regime=rg) for b in BARRIERS for w in ('none', 'unique') for dr in (False, True) for rg in (False, True)]
BUYS = {'close+next1000': [(0, 'close'), (1, '10:00')], 'next1000+next1300': [(1, '10:00'), (1, '13:00')]}


def tb_labels(tape, T, st, H):
    """For every day: label (1 target first, 0 stop or time), end position, entry at the close."""
    days = tape.days; n = len(days); hi = np.array([tape.bars[d][2].max() for d in days]); lo = np.array([tape.bars[d][3].min() for d in days])
    cl = np.array([tape.bars[d][4][-1] for d in days]); lab = np.full(n, np.nan); end = np.full(n, -1)
    for i in range(n - 1):
        up, dn = cl[i] * (1 + T / 100), cl[i] * (1 - st / 100); last = min(i + H, n - 1); res = 0.0; e = last
        for j in range(i + 1, last + 1):
            if lo[j] <= dn:
                res, e = 0.0, j; break
            if hi[j] >= up:
                res, e = 1.0, j; break
        if i + H <= n - 1 or res == 1.0 or e < last:
            lab[i], end[i] = res, e
    return pd.DataFrame(dict(date=days, tb=lab, tb_end=end, pos=np.arange(n)))


def uniqueness(lb):
    n = len(lb); conc = np.zeros(n + 1)
    for i, e in zip(lb.pos, lb.tb_end):
        if e >= 0:
            conc[i + 1:e + 1] += 1
    w = np.full(n, np.nan)
    for k, (i, e) in enumerate(zip(lb.pos, lb.tb_end)):
        if e > i:
            w[k] = float(np.mean(1.0 / conc[i + 1:e + 1]))
    return w


def oof_tb(bench, labels, H, weights):
    p = bench.p14.merge(labels, on=['date', 'stock'], how='left'); cal = bench.cal; feats = bench.feats; parts = []
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]; pos = cal.get_indexer([days[0]])[0]; last = cal[pos - H - 1]
        tr = (p.valid & p.tb.notna() & p.vol20.notna() & p.r60.notna() & (p.date <= last)).values
        if tr.sum() < 300:                                       # too little purged history (60-session labels in 2021): no forecast that year
            continue
        sw = p.loc[tr, 'w'].values if weights == 'unique' else None
        ms = [lgb.LGBMRegressor(random_state=sd, **P.GBM).fit(p.loc[tr, feats], p.loc[tr, 'tb'], sample_weight=sw) for sd in P.SEEDS]
        te = p[p.date.isin(days) & p.valid]
        parts.append(te[['date', 'stock', 'tb', 'fwd20']].assign(pred=np.mean([m.predict(te[feats]) for m in ms], axis=0)))
    q = pd.concat(parts)
    return {s: q[q.stock == s].set_index('date').pred.sort_index() for s in L.STOCKS}, q


def drift_ok(score, lab, H, win=120):
    """Day d allowed unless the rank correlation of score and finished labels over the last `win` sessions is < 0."""
    s = score.sort_index(); lb = lab.set_index('date').reindex(s.index); out = {}
    idx = list(s.index)
    for k, d in enumerate(idx):
        lo = max(0, k - win - H); hi = k - H                    # labels started >= H sessions ago are complete
        if hi - lo < 40:
            out[d] = True; continue
        a, b = s.iloc[lo:hi], lb.tb.iloc[lo:hi]; m = b.notna()
        out[d] = bool(a[m].corr(b[m], method='spearman') >= 0) if m.sum() >= 40 else True
    return out


def campaign(tape, days, T, st, H, buys='close+next1000'):
    rows = []
    for sd in days:
        i = tape.pos[sd]; seen = set()
        for off, when in BUYS[buys]:
            if i + off >= len(tape.days) - 1:
                continue
            d = tape.days[i + off]; k = tape.bar_index(d, when)
            if (d, k) in seen:
                continue
            seen.add((d, k)); xd, px, why, e = walk(tape, d, k, T, st, H)
            rows.append(dict(signal_day=sd, entry_date=d, exit_date=xd, ret=(px / e - 1) * 100, reason=why))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason'])


def run_setting(bench, score, s, cfg, labs, ages, allow_extra=None, buys='close+next1000'):
    T, st, H = BARRIERS[cfg['barrier']]
    allow = {}
    dr = drift_ok(score, labs[(s, cfg['barrier'])], H) if cfg['drift'] else None
    for d in score.index:
        ok = True
        if cfg['regime']:
            ok &= ages[s].get(d, 0) >= 20
        if dr is not None:
            ok &= dr.get(d, True)
        allow[d] = ok
    key = (s, id(score))
    days, first = bench.signal_days(s, f'TB{key}', score, dict(fam='F1', q=0.5), allow)
    return campaign(bench.tapes[s], days, T, st, H, buys), first


def select():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench()
    import stage21_pyramid as AA
    ages = AA.regime(bench)
    labs, scores, info = {}, {}, {}
    for b, (T, st, H) in BARRIERS.items():
        rows = []
        for s in L.STOCKS:
            lb = tb_labels(bench.tapes[s], T, st, H); lb['w'] = uniqueness(lb); labs[(s, b)] = lb; rows.append(lb.assign(stock=s))
        allb = pd.concat(rows)[['date', 'stock', 'tb', 'tb_end', 'w']]
        cnq = allb[allb.stock == 'CNQ']
        print(f'labels {b}: base rate CNQ {cnq.tb.mean():.3f}, mean uniqueness {cnq.w.mean():.3f} ({time.time() - t0:.0f}s)', flush=True)
        for w in ('none', 'unique'):
            sc, q = oof_tb(bench, allb, H, w); scores[(b, w)] = sc
            qc = q[q.stock == 'CNQ']; qr = bench.ref['CNQ'].reindex(qc.date.values)
            info[f'{b}/{w}'] = dict(base_rate=round(float(cnq.tb.mean()), 3),
                                    ic_vs_label={int(y): round(float(g.pred.corr(g.tb, method='spearman')), 3) for y, g in qc.groupby(qc.date.dt.year)},
                                    modelR_ic_vs_label={int(y): round(float(pd.Series(qr.values, index=qc.index)[g.index].corr(g.tb, method='spearman')), 3) for y, g in qc.groupby(qc.date.dt.year)},
                                    ic_vs_fwd20={int(y): round(float(g.pred.corr(g.fwd20, method='spearman')), 3) for y, g in qc.groupby(qc.date.dt.year)})
            print(f'  {b}/{w}', info[f'{b}/{w}'], flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); var_sr = led['variance_of_monthly_sharpe_across_models']
    n_trials = led['trials_total'] + 24 + 24 + len(FAMILY) + 12               # Stages 26, 27, this family, model-R twins
    end = bench.end['CNQ']; tape = bench.tapes['CNQ']
    refs = {}
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, fm = bench.run('CNQ', 'REF', bench.ref['CNQ'], cfgM); refs['M design'] = dict(G=round(float(tm.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tm, fm, end)))
    tz, fz = run_setting(bench, bench.ref['CNQ'], 'CNQ', dict(barrier='z', weights='none', drift=False, regime=True), labs, ages)
    refs['Z setting'] = dict(G=round(float(tz.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tz, fz, end)))
    ref_p = max(v['p_year']['p_all_four'] for v in refs.values())
    print('references', {k: (v['G'], v['p_year']['p_all_four']) for k, v in refs.items()}, flush=True)
    twins = {}
    for b in BARRIERS:
        for dr in (False, True):
            for rg in (False, True):
                c = dict(barrier=b, weights='none', drift=dr, regime=rg); t, f = run_setting(bench, bench.ref['CNQ'], 'CNQ', c, labs, ages)
                r, _ = S25.score(bench, t, f); r['p_year'] = GF.p_year_passes(monthly(t, f, end)); twins[(b, dr, rg)] = r
    out = dict(cutoff=cut, family=FAMILY, information=info, references=refs, n_trials=n_trials, settings={},
               modelR_twins={f'{b}/drift{int(dr)}/regime{int(rg)}': dict(G=v['G'], WR=v['WR'], n=v['n'], p4=v['p_year']['p_all_four'], GM5=v['GM5'], worst=v['worst_month'])
                             for (b, dr, rg), v in twins.items()})
    mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); sc = scores[(cfg['barrier'], cfg['weights'])]
        t, first = run_setting(bench, sc['CNQ'], 'CNQ', cfg, labs, ages); row, per = S25.score(bench, t, first)
        mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr); row['exits'] = t.reason.value_counts().to_dict()
        T, st, H = BARRIERS[cfg['barrier']]
        every = [d for d in tape.days if bench.valid['CNQ'].get(d, False) and first <= d <= end and (not cfg['regime'] or ages['CNQ'].get(d, 0) >= 20)]
        te = campaign(tape, every, T, st, H); by = te.groupby(te.entry_date.dt.year).ret.mean()
        ex = {int(y): round(float(g.mean() - by[y]), 2) for y, g in t.groupby(t.entry_date.dt.year).ret if y in S15.YEARS}
        peers = {}
        for s in L.STOCKS:
            ts, fs_ = run_setting(bench, sc[s], s, cfg, labs, ages); rs, ps = S25.score(bench, ts, fs_, s); peers[s] = dict(G=rs['G'], l1_years=S25.l1_years(ps))
        tsh, _ = run_setting(bench, sc['CNQ'], 'CNQ', cfg, labs, ages, buys='next1000+next1300'); rsh, psh = S25.score(bench, tsh, first)
        tw = twins[(cfg['barrier'], cfg['drift'], cfg['regime'])]
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row.update(excess_vs_every_day=ex, peers=peers, peer_l1_stock_years=sum(v['l1_years'] for v in peers.values()), shift=dict(G=rsh['G'], l1_years=S25.l1_years(psh)),
                   modelR_twin=dict(G=tw['G'], p4=tw['p_year']['p_all_four']),
                   gate=dict(A=A, B=bool(len(ex) == 3 and all(v > 0 for v in ex.values())), C=bool(sum(v['l1_years'] for v in peers.values()) >= 14),
                             D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > tw['p_year']['p_all_four'])))
        out['settings'][key] = row
        print(f"{cfg['barrier']:5s} {cfg['weights']:6s} drift{int(cfg['drift'])} reg{int(cfg['regime'])} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} "
              f"neg {row['losing_months']} worst {row['worst_month']} need {row['need']} | yrs4 {row['years_all_four']} P4 {row['p_year']['p_all_four']} P3 {row['p_year']['p_g_wr_s']} "
              f"| R-twin G {tw['G']} P4 {tw['p_year']['p_all_four']} | ex {ex} | peers {row['peer_l1_stock_years']}/18 | {''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items()]
    for r in rows:
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
        out['settings'][json.dumps(r['cfg'], sort_keys=True)]['gate'] = r['gate']
    eff = {}
    for knob, off in (('weights', 'none'), ('drift', False), ('regime', False)):
        d = [dict(dG=r['G'] - tw['G'], dP4=r['p_year']['p_all_four'] - tw['p_year']['p_all_four']) for r in rows if r['cfg'][knob] != off
             for tw in [x for x in rows if x['cfg'] == {**r['cfg'], knob: off}]]
        eff[knob] = {k: round(float(np.mean([x[k] for x in d])), 3) for k in d[0]}
    eff['tb_vs_modelR'] = dict(dG=round(float(np.mean([r['G'] - r['modelR_twin']['G'] for r in rows if r['cfg']['weights'] == 'none'])), 3),
                               dP4=round(float(np.mean([r['p_year']['p_all_four'] - r['modelR_twin']['p4'] for r in rows if r['cfg']['weights'] == 'none'])), 3))
    out['paired_effects'] = eff
    out['summary'] = dict(passes=sum(all(r['gate'][k] for k in 'ABCDEF') for r in rows), gate_A=sum(r['gate']['A'] for r in rows), beats_modelR_twin=sum(r['gate']['E'] for r in rows),
                          best_p4=max(r['p_year']['p_all_four'] for r in rows), reference_p4=ref_p, pbo=out['pbo']['pbo'])
    out['closest'] = sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[:4]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('effects', eff); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage28_triple_barrier.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
