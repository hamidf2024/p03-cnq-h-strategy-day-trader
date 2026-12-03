"""
One run on 2024-2026 for model AQ's best setting, at the owner's request (2026-12-03: "Run the CNQ + refiners setting
once on 2024-2026"). It did not pass its training-years gate (A, D and F failed); the run is logged with
gate_passed = false. The setting is exactly the one reported on the training years; nothing is re-selected:

  AQ45_cnq_refiners_basket
    CNQ: model Z (frozen artefact stage20_frozen_Z20.pkl: model R's forecast, regime age >= 20, first strong day of the
         month, buys at the close and at 10:00 the next session, +3% / 15% / 60 sessions).
    VLO, MPC, PSX: one buy at the close of each stock's first strong day of the month (its own forecast at trailing rank
         >= 0.5; no regime filter), +3% / 15% / 60 sessions. The forecast: the same features and gradient-boosting
         ensemble as model R, trained on the five symbols ENB, TRP, VLO, MPC, PSX (frozen here on data cut at 2023-12-29).
    Training years (Stage 45): 143 trades, +2.24%, 94.4% winners, months of +5% 8 / 11 / 9, P(all four) 0.67.

Modes (two processes, because the panel builder works on one group of symbols at a time):
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX S13_CUTOFF=2023-12-29  freeze       reproduce the refiners' training trades; fit and save the final models
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX (full data)            leak         features on 2020-2023 identical with or without the test years
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX (full data)            added        the refiners' 2024-2026 trades (written, not scored)
  default six-stock run (full data)                     blind        CNQ's model Z trades + the refiners' trades -> scored and logged, once
  (both processes again)                                verify       recompute and compare with the logged result
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, gate_f as GF
import stage25_adaptive_exits as S25, stage25b as B
from stage24_accounting import monthly

RES = os.environ.get('S13_OUT', 'results/experiments')
NAME = 'AQ45_cnq_refiners_basket'
ART = 'stage46_frozen_AQ45_added.pkl'; MAN = 'stage46_frozen_manifest.json'
ADDED5 = ['ENB', 'TRP', 'VLO', 'MPC', 'PSX']; REFINERS = ['VLO', 'MPC', 'PSX']
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)
SETTING = dict(engine='one', group='refiners', regime=False, stop=15)
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}


def one_buy(tape, days, atr):
    t = B.campaign(tape, days, ZC, atr, 'close+next1000')
    return t.sort_values(['signal_day', 'entry_date', 'entry_time']).groupby('signal_day', as_index=False).head(1)


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29' and set(L.STOCKS) == set(ADDED5)
    import stage15_lib as S15
    b = S15.Bench(); p = b.p14; rec = json.load(open('results/experiments/stage45_basket.json'))['settings'][json.dumps(SETTING, sort_keys=True)]['by_stock']
    for s in REFINERS:
        days, first = b.signal_days(s, 'REF', b.ref[s], dict(fam='F1', q=0.5), None)
        t = one_buy(b.tapes[s], days, S25.atr20(b.tapes[s]))
        t = t[(t.entry_date >= first) & (t.entry_date <= b.end[s])]      # same calendar as CNQ: same window as Stage 45
        assert (len(t), round(float(t.ret.mean()), 3)) == (rec[s]['n'], rec[s]['G']), (s, len(t), t.ret.mean(), rec[s])
        print(s, 'training trades', len(t), round(float(t.ret.mean()), 3), '| Stage 45 (within CNQ window):', rec[s]['n'], rec[s]['G'], flush=True)
    H = 20; tr = p.valid & p[f'fwd{H}'].notna() & p.vol20.notna() & p.r60.notna()
    mu = float(p.loc[tr, f'fwd{H}'].mean()); ms = P.fit_gbm(p.loc[tr, b.feats], P.label(p, H, mu)[tr])
    blob = pickle.dumps(dict(name=NAME, setting=SETTING, models=ms, feats=b.feats, mu=mu, symbols=ADDED5, train_last=str(p.loc[tr, 'date'].max().date()),
                             oof={s: b.ref[s] for s in ADDED5}, gate_passed=False))
    open(f'{RES}/{ART}', 'wb').write(blob)
    pickle.dump({s: p[p.stock == s].set_index('date')[b.feats] for s in REFINERS}, open(f'{RES}/stage46_leak_ref_LOCAL_ONLY.pkl', 'wb'))
    shaZ = hashlib.sha256(open('results/experiments/stage20_frozen_Z20.pkl', 'rb').read()).hexdigest()
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, setting=SETTING,
               note="run at the owner's request (2026-12-03: 'Run the CNQ + refiners setting once on 2024-2026') without passing the gate",
               artefacts={'added_forecast': dict(file=ART, sha256=hashlib.sha256(blob).hexdigest(), train_last=str(p.loc[tr, 'date'].max().date())),
                          'cnq_model_Z': dict(file='stage20_frozen_Z20.pkl', sha256=shaZ)},
               training=dict(n=143, G=2.238, WR=94.4, GM5=[8, 11, 9], p_all_four=0.6675))
    json.dump(man, open(f'{RES}/{MAN}', 'w'), indent=1); print('frozen', man['artefacts']['added_forecast']['sha256'][:16], flush=True)


def full_panel():
    import stage14_lib as S14
    assert not os.environ.get('S13_CUTOFF'), 'needs the full data'
    panel, D, intr = P.get_panel(); p14, new = S14.build_panel14(panel, D)
    return p14, L.feature_names(panel) + new, D, intr


def leak():
    assert set(L.STOCKS) == set(ADDED5)
    ref = pickle.load(open(os.environ['S46_LEAK_REF'], 'rb')); p14, feats, D, intr = full_panel(); res = {}
    for s in REFINERS:
        f0 = ref[s]; f1 = p14[p14.stock == s].set_index('date').loc[f0.index, f0.columns]
        res[s] = dict(rows=len(f0), inputs=len(f0.columns), inputs_max_diff=float(np.nanmax(np.abs(f1.values.astype(float) - f0.values.astype(float)))),
                      same_missing=bool((f1.isna().values == f0.isna().values).all()))
    print('LEAK CHECK', res, flush=True); json.dump(res, open(f'{RES}/stage46_leak_check.json', 'w'), indent=1)


def added():
    assert set(L.STOCKS) == set(ADDED5)
    from stage13_two_buys import Tape
    import stage20_blind as YB
    man = json.load(open(f'{RES}/{MAN}')); bb = open(f'results/experiments/{ART}', 'rb').read()
    assert hashlib.sha256(bb).hexdigest() == man['artefacts']['added_forecast']['sha256']; fz = pickle.loads(bb)
    p14, feats, D, intr = full_panel(); assert fz['feats'] == feats and D['USO'].index.max() >= pd.Timestamp('2026-11-18')
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END); out = {}
    for s in REFINERS:
        c = p14[p14.stock == s].set_index('date'); rows = ((p14.stock == s) & (p14.date >= L.BLIND_START) & p14.valid).values
        idx = pd.DatetimeIndex(p14.date.values[rows])
        score = pd.concat([fz['oof'][s], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fz['models']], axis=0), index=idx)]).sort_index()
        tape = Tape(intr[s], D[s]); days = YB.signal_days(P.trailing_rank(score), c.valid.to_dict(), None, W0, W1)
        out[s] = one_buy(tape, days, S25.atr20(tape)).assign(stock=s)
        print(s, 'trades written:', len(out[s]), flush=True)
    t = pd.concat(out.values(), ignore_index=True)
    pickle.dump(t, open(f"{os.environ['S46_ADDED_OUT']}", 'wb'))            # holds entry prices: scratch only, deleted after use


def run(verify=False):
    import stage14_lib as S14, stage20_blind as YB
    from stage13_two_buys import Tape
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)); allres = json.load(open(resf)) if os.path.exists(resf) else {}
    if (NAME in log) != verify:
        sys.exit(f'Refused: {NAME} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {NAME}.')
    man = json.load(open(f'{RES}/{MAN}')); W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END)
    p14, feats, D, intr = full_panel(); assert D['USO'].index.max() >= pd.Timestamp('2026-11-18')
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict(); tape = Tape(intr['CNQ'], D['CNQ'])
    atr = S25.atr20(tape); age = YB.regime_age(c); allow = (age >= 20).to_dict()
    rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
    bb = open('results/experiments/stage20_frozen_Z20.pkl', 'rb').read(); assert hashlib.sha256(bb).hexdigest() == man['artefacts']['cnq_model_Z']['sha256']
    fzZ = pickle.loads(bb); assert fzZ['primary_feats'] == feats
    scoreR = pd.concat([fzZ['oof_primary_cnq'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fzZ['primary_models']], axis=0), index=idx)]).sort_index()
    zd = YB.signal_days(P.trailing_rank(scoreR), valid, allow, W0, W1)
    tz = B.campaign(tape, zd, ZC, atr).assign(stock='CNQ')
    ta = pickle.load(open(os.environ['S46_ADDED'], 'rb')); sha_added = hashlib.sha256(open(os.environ['S46_ADDED'], 'rb').read()).hexdigest()
    t = pd.concat([tz, ta], ignore_index=True); t = t[(t.entry_date >= W0) & (t.entry_date <= W1)].sort_values(['entry_date', 'entry_time']).reset_index(drop=True)
    per = YB.year_stats(t, YEARS_BLIND, MONTHS_BLIND); r = t.ret.values; rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
    mm = monthly(t, W0, W1)
    st = dict(n=int(len(t)), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YEARS_BLIND], GM=[per[y]['GM'] for y in YEARS_BLIND],
              losing_months=[per[y]['losing_months'] for y in YEARS_BLIND], worst_month=[per[y]['worst_month'] for y in YEARS_BLIND], per_year=per,
              G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
              exits=t.reason.value_counts().to_dict(), p_year=GF.p_year_passes(mm),
              by_stock={s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')},
              cnq_part_equals_model_Z_trades=int(len(tz[(tz.entry_date >= W0) & (tz.entry_date <= W1)])))
    payload = json.dumps(st, sort_keys=True, default=str)
    if verify:
        print('VERIFY', NAME, 'identical' if json.dumps(allres[NAME], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); return
    allres[NAME] = json.loads(payload)
    log[NAME] = dict(frozen_manifest=MAN, frozen_sha256=hashlib.sha256(open(f'{RES}/{MAN}', 'rb').read()).hexdigest(), added_trades_sha256=sha_added,
                     ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END], blind_look_number=len(log) + 1,
                     project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                     result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                     note="run at the owner's request (2026-12-03) without passing the gate")
    print(NAME, 'run', log[NAME]['project_test_run_number'], {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'by_stock')}, st['p_year'], flush=True)
    print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t.assign(model=NAME)[['model', 'stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage46_blind_trades.csv', index=False)
    t.assign(method=NAME, pnl=(t.ret / 100) * t.entry_price)[['method', 'stock', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage46_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'leak': leak, 'added': added, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
