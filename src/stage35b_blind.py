"""
One run on 2024-2026 for the best model of each of Stages 28, 30 and 32, at the owner's request (2026-12-02: "test top
of 3 models from stage 28 to 35 on unseen years"; choice: "Best of 3 stages"). None passed its training-years gate;
the runs are logged with gate_passed = false. Settings exactly as reported on the training years; nothing re-selected:

 AE28_triple_barrier_campaign  model Z's campaign driven by the Stage 28 forecast: the pooled tree model trained on the
                               triple-barrier label (+3% before -15% within 60 sessions), rows weighted by label
                               uniqueness; regime filter on; +3% / 15% / 60. Training (2022-2023 only): 36 trades, +2.99%.
 AF30_oilvol_filter_campaign   model Z with the Stage 30 oil-volatility filter: when USO's 20-day volatility is in its
                               worst 20% (trailing 250 sessions), the month's signal moves to the next allowed day.
                               Training: 52 trades, +2.13%.
 AG32_semivar_filter_campaign  model Z with the Stage 32 tail filter: a signal is skipped when CNQ's 20-day downside
                               semi-deviation is in its worst 20%. Training: 54 trades, +2.10%.
Modes: freeze (S13_CUTOFF=2023-12-29; reproduces the three training results, fits the AE28 final models on all purged
training rows, writes artefacts and a leak reference) | leak (full data) | blind (full data; once) | verify
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import lightgbm as lgb
import s13_lib as L, stage13_peer_fusion as P, gate_f as GF
import stage25_adaptive_exits as S25, stage25b as B
from stage24_accounting import monthly

RES = os.environ.get('S13_OUT', 'results/experiments')
NAMES = ['AE28_triple_barrier_campaign', 'AF30_oilvol_filter_campaign', 'AG32_semivar_filter_campaign']
ART = 'stage35b_frozen_AE28.pkl'; MAN = 'stage35b_frozen_manifest.json'
CFG28 = dict(barrier='z', weights='unique', drift=False, regime=True)
CFG30 = dict(measure='oilvol', mode='next', worst=0.2)
CFG32 = dict(level=0.2, measure='semivar', stop='fix15')
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}


def pct_rank(x, win=250):
    return x.rolling(win, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)


def oilvol_pct(closes_uso):
    return pct_rank(np.log(closes_uso).diff().rolling(20).std().dropna())


def semivar_pct(closes):
    r = np.log(closes).diff(); return pct_rank(r.clip(upper=0).pow(2).rolling(20).mean().pow(0.5).dropna())


def first_allowed(rank, valid, allow, w0=None, w1=None, tape=None, end=None):
    out = {}
    for d, v in rank.items():
        if (w0 is not None and d < w0) or (w1 is not None and d > w1) or (end is not None and d > end):
            continue
        if tape is not None and d not in tape.pos:
            continue
        if not np.isnan(v) and v >= 0.5 and valid.get(d, False) and allow.get(d, False):
            out.setdefault((d.year, d.month), d)
    return list(out.values())


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage15_lib as S15, stage21_pyramid as AA, stage28_triple_barrier as T28
    b = S15.Bench(); ages = AA.regime(b); tape = b.tapes['CNQ']; end = b.end['CNQ']
    allow = (ages['CNQ'] >= 20).to_dict(); atr = S25.atr20(tape)
    # --- AE28: rebuild the Stage 28 forecast and reproduce its training result
    T, st, H = T28.BARRIERS['z']; rows = []
    for s in L.STOCKS:
        lb = T28.tb_labels(b.tapes[s], T, st, H); lb['w'] = T28.uniqueness(lb); rows.append(lb.assign(stock=s))
    allb = pd.concat(rows)[['date', 'stock', 'tb', 'tb_end', 'w']]
    sc, _ = T28.oof_tb(b, allb, H, 'unique'); labs = {('CNQ', 'z'): allb[allb.stock == 'CNQ'].drop(columns='stock')}
    t28, f28 = T28.run_setting(b, sc['CNQ'], 'CNQ', CFG28, labs, ages)
    rec28 = json.load(open(f'{RES}/stage28_triple_barrier.json'))['settings'][json.dumps(CFG28, sort_keys=True)]
    assert (len(t28), round(float(t28.ret.mean()), 3)) == (rec28['n'], rec28['G']), (len(t28), t28.ret.mean(), rec28['n'], rec28['G'])
    p = b.p14.merge(allb, on=['date', 'stock'], how='left'); last = b.cal[len(b.cal) - H - 2]
    tr = (p.valid & p.tb.notna() & p.vol20.notna() & p.r60.notna() & (p.date <= last)).values
    ms = [lgb.LGBMRegressor(random_state=sd, **P.GBM).fit(p.loc[tr, b.feats], p.loc[tr, 'tb'], sample_weight=p.loc[tr, 'w'].values) for sd in P.SEEDS]
    blob = pickle.dumps(dict(name=NAMES[0], setting=CFG28, models=ms, feats=b.feats, oof_cnq=sc['CNQ'], train_last=str(last.date()), gate_passed=False))
    open(f'{RES}/{ART}', 'wb').write(blob)
    # --- AF30 and AG32 on model Z's signals
    uso = L.daily(L.load_5min('USO')).close; ov = oilvol_pct(uso)
    allow30 = {d: ok and not (ov.get(d, np.nan) >= 0.8) for d, ok in allow.items()}
    d30 = first_allowed(b.rank(('CNQ', 'REF'), b.ref['CNQ'].sort_index()), b.valid['CNQ'], allow30, tape=tape, end=end)
    t30 = B.campaign(tape, d30, ZC, atr)
    rec30 = json.load(open(f'{RES}/stage30_oil_filters.json'))['settings'][json.dumps(CFG30, sort_keys=True)]
    assert (len(t30), round(float(t30.ret.mean()), 3)) == (rec30['n'], rec30['G']), (len(t30), t30.ret.mean(), rec30)
    zd, _ = b.signal_days('CNQ', 'REF', b.ref['CNQ'], dict(fam='F1', q=0.5), allow)
    sv = semivar_pct(b.D['CNQ'].close); d32 = [d for d in zd if not (sv.get(d, np.nan) >= 0.8)]
    t32 = B.campaign(tape, d32, ZC, atr)
    rec32 = json.load(open(f'{RES}/stage32_tail_filters.json'))['settings'][json.dumps(CFG32, sort_keys=True)]
    assert (len(t32), round(float(t32.ret.mean()), 3)) == (rec32['n'], rec32['G']), (len(t32), t32.ret.mean(), rec32)
    print('training results reproduced:', {n: (len(t), round(float(t.ret.mean()), 3)) for n, t in zip(NAMES, (t28, t30, t32))}, flush=True)
    c = b.p14[b.p14.stock == 'CNQ'].set_index('date')
    pickle.dump(dict(feats=c[b.feats], ov=ov, sv=sv, age=ages['CNQ'], score28=sc['CNQ']), open(f'{RES}/stage35b_leak_ref_LOCAL_ONLY.pkl', 'wb'))
    sha = lambda f: hashlib.sha256(open(f'results/experiments/{f}', 'rb').read()).hexdigest()
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False,
               note="run at the owner's request (2026-12-02: 'test top of 3 models from stage 28 to 35 on unseen years'; 'Best of 3 stages') without passing the gate",
               models={NAMES[0]: dict(artefact=ART, sha256=hashlib.sha256(blob).hexdigest(), setting=CFG28, training=dict(n=rec28['n'], G=rec28['G'], WR=rec28['WR'])),
                       NAMES[1]: dict(base_artefact='stage20_frozen_Z20.pkl', base_sha256=sha('stage20_frozen_Z20.pkl'), setting=CFG30, training=dict(n=rec30['n'], G=rec30['G'], WR=rec30['WR'])),
                       NAMES[2]: dict(base_artefact='stage20_frozen_Z20.pkl', base_sha256=sha('stage20_frozen_Z20.pkl'), setting=CFG32, training=dict(n=rec32['n'], G=rec32['G'], WR=rec32['WR']))})
    json.dump(man, open(f'{RES}/{MAN}', 'w'), indent=1, default=str); print('frozen', man['models'][NAMES[0]]['sha256'][:16], flush=True)


def leak():
    import stage14_lib as S14, stage20_blind as YB
    assert not os.environ.get('S13_CUTOFF')
    ref = pickle.load(open(os.environ['S35B_LEAK_REF'], 'rb')); cut = pd.Timestamp('2023-12-29')
    panel, D, intr = P.get_panel(); p14, new = S14.build_panel14(panel, D); c = p14[p14.stock == 'CNQ'].set_index('date')
    f0 = ref['feats']; f1 = c.loc[f0.index, f0.columns]
    ov = oilvol_pct(D['USO'].close); sv = semivar_pct(D['CNQ'].close); age = YB.regime_age(c)
    d = lambda a, b0: float((a.reindex(b0.index)[b0.index <= cut] - b0[b0.index <= cut]).abs().max())
    res = dict(inputs=len(f0.columns), rows=len(f0), inputs_max_diff=float(np.nanmax(np.abs(f1.values.astype(float) - f0.values.astype(float)))),
               same_missing=bool((f1.isna().values == f0.isna().values).all()), oilvol_pct_max_diff=d(ov, ref['ov']), semivar_pct_max_diff=d(sv, ref['sv']),
               regime_age_max_diff=d(age, ref['age']))
    print('LEAK CHECK', res, flush=True); json.dump(res, open(f'{RES}/stage35b_leak_check.json', 'w'), indent=1)


def run(verify=False):
    import stage14_lib as S14, stage20_blind as YB, stage28_triple_barrier as T28
    from stage13_two_buys import Tape
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)) if os.path.exists(logf) else {}; allres = json.load(open(resf)) if os.path.exists(resf) else {}
    for n in NAMES:
        if (n in log) != verify:
            sys.exit(f'Refused: {n} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {n}.')
    assert not os.environ.get('S13_CUTOFF'), 'blind needs the full data'
    man = json.load(open(f'{RES}/{MAN}')); W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END)
    panel, D, intr = P.get_panel(); assert D['USO'].index.max() >= pd.Timestamp('2026-11-18')
    p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict(); tape = Tape(intr['CNQ'], D['CNQ'])
    atr = S25.atr20(tape); age = YB.regime_age(c); allow = (age >= 20).to_dict()
    rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
    def art(f):
        bb = open(f'results/experiments/{f}', 'rb').read(); return hashlib.sha256(bb).hexdigest(), pickle.loads(bb)
    shaZ, fzZ = art('stage20_frozen_Z20.pkl'); assert shaZ == man['models'][NAMES[1]]['base_sha256'] and fzZ['primary_feats'] == feats
    scoreR = pd.concat([fzZ['oof_primary_cnq'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fzZ['primary_models']], axis=0), index=idx)]).sort_index()
    rankR = P.trailing_rank(scoreR)
    sha28, fz28 = art(ART); assert sha28 == man['models'][NAMES[0]]['sha256'] and fz28['feats'] == feats
    s28 = pd.concat([fz28['oof_cnq'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fz28['models']], axis=0), index=idx)]).sort_index()
    d28 = first_allowed(P.trailing_rank(s28), valid, allow, W0, W1, tape)
    t28 = T28.campaign(tape, d28, 3.0, 15.0, 60)
    ov = oilvol_pct(D['USO'].close); allow30 = {d: ok and not (ov.get(d, np.nan) >= 0.8) for d, ok in allow.items()}
    t30 = B.campaign(tape, first_allowed(rankR, valid, allow30, W0, W1, tape), ZC, atr)
    zd = YB.signal_days(rankR, valid, allow, W0, W1); sv = semivar_pct(D['CNQ'].close)
    t32 = B.campaign(tape, [d for d in zd if not (sv.get(d, np.nan) >= 0.8)], ZC, atr)
    zt = B.campaign(tape, zd, ZC, atr)
    out = {}
    for name, t in zip(NAMES, (t28, t30, t32)):
        t = t.copy()
        if 'entry_price' not in t:                       # T28.campaign has no prices: add them from the tape
            t['entry_price'] = [float(tape.bars[d][4][tape.bar_index(d, '10:00') if (d != sd) else len(tape.bars[d][0]) - 1]) for d, sd in zip(t.entry_date, t.signal_day)]
            t['entry_time'] = ['16:00' if d == sd else '10:00' for d, sd in zip(t.entry_date, t.signal_day)]
        per = YB.year_stats(t, YEARS_BLIND, MONTHS_BLIND); r = t.ret.values
        rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
        mm = monthly(t, W0, W1); zs = set(zt.signal_day)
        st = dict(n=int(len(t)), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YEARS_BLIND], GM=[per[y]['GM'] for y in YEARS_BLIND],
                  losing_months=[per[y]['losing_months'] for y in YEARS_BLIND], worst_month=[per[y]['worst_month'] for y in YEARS_BLIND], per_year=per,
                  G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
                  exits=t.reason.value_counts().to_dict(), p_year=GF.p_year_passes(mm), signal_months_shared_with_Z=int(len(set(t.signal_day) & zs)), signal_months=int(t.signal_day.nunique()))
        payload = json.dumps(st, sort_keys=True, default=str)
        if verify:
            print('VERIFY', name, 'identical' if json.dumps(allres[name], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); continue
        allres[name] = json.loads(payload)
        log[name] = dict(frozen_manifest=MAN, frozen_sha256=hashlib.sha256(open(f'{RES}/{MAN}', 'rb').read()).hexdigest(), ran_on=str(pd.Timestamp.now()),
                         blind_window=[L.BLIND_START, L.BLIND_END], blind_look_number=len(log) + 1,
                         project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                         result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                         note="run at the owner's request (2026-12-02) without passing the gate")
        out[name] = t.assign(model=name)
        print(name, 'run', log[name]['project_test_run_number'], {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits')}, st['p_year'], flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    if out:
        json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
        t = pd.concat(out.values())
        t[['model', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage35b_blind_trades.csv', index=False)
        t = t.assign(pnl=(t.ret / 100) * t.entry_price)
        t.rename(columns={'model': 'method'})[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage35b_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'leak': leak, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
