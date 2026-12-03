"""
One run on 2024-2026 for model AW's best setting, at the owner's request (2026-12-03: "run AW's best setting once
2024-2026"). AW did not pass its training gate (A: 2021 had no spare month of +5%; F: deflated Sharpe 0.88, PBO 0.70);
the run is logged with gate_passed = false. The setting is exactly the one reported on the training years:

  AW52_absorption_switch  (Stage 52: W 60, measure level, threshold 0.7, safe engine AT)
    Before each month (reading at the close of the previous session): the absorption ratio of the 26 local symbols
    (top-5 eigenvalue share of the last 60 sessions' correlation matrix), as a trailing percentile of the previous
    250 sessions. At least 0.7 -> "safe": the month's trades are model AT's (two slots, breakeven 1.5%, one 10% budget,
    refiners on any strong day, +3%, lock). Otherwise "bold": model AQ's (CNQ model Z + one buy a month in VLO, MPC,
    PSX, 15% stops) - exactly the trades of run 35.
    Forecasts: CNQ = model Z's frozen artefact (stage20_frozen_Z20.pkl); refiners = Stage 46's frozen artefact
    (stage46_frozen_AQ45_added.pkl). Nothing is refitted.
    Training years (Stage 52): 124 trades, +2.31%, 93.5% winners, months of +5% 7 / 10 / 9, worst months -10 / -10 / +0.1.

Modes:
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX  S13_CUTOFF=2023-12-29  (stage45 others + stage48 export first) ... nothing here
  default, S13_CUTOFF=2023-12-29, S45_ADDED, S48_ADDED     freeze   reproduce the training result; manifest; leak reference
  default, full data                                       leak     absorption ratio and CNQ regime age identical on 2020-2023
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX, full data                added    refiners' frozen ranks, validity, paths (scratch)
  default, full data, S53_ADDED                            blind    score and log, once
  (same)                                                   verify
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

RES = os.environ.get('S13_OUT', 'results/experiments')
NAME = 'AW52_absorption_switch'; MAN = 'stage53_frozen_manifest.json'
BEST = dict(W=60, measure='level', q=0.7, safe='AT'); AT_CFG = dict(B=1.5, start='any', T=3.0, lock=True)
REFINERS = ['VLO', 'MPC', 'PSX']; ADDED5 = ['ENB', 'TRP', 'VLO', 'MPC', 'PSX']
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()


def fragility():
    import stage52_absorption_switch as AW
    rets = AW.symbol_returns(); return AW.pct_rank(AW.absorption(rets, BEST['W'])), rets.shape[1]


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage30_lib as SL, stage51_engine_hedge as AV
    import stage52_absorption_switch as AW
    rec = json.load(open('results/experiments/stage52_absorption_switch.json'))['settings'][json.dumps(BEST, sort_keys=True)]
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    ex = AV.expert_trades(bench, pickle.load(open(os.environ['S45_ADDED'], 'rb')), pickle.load(open(os.environ['S48_ADDED'], 'rb')), 'base')
    frag, nsym = fragility(); cal = b.tapes['CNQ'].days; parts = []
    for m in pd.period_range(first, end, freq='M'):
        fd = min(d for d in cal if d.to_period('M') == m); v = frag[frag.index < fd]
        safe = bool(len(v) and not np.isnan(v.iloc[-1]) and v.iloc[-1] >= BEST['q'])
        t = ex['AT'] if safe else ex['AQ']; parts.append(t[t.entry_date.dt.to_period('M') == m])
    t = pd.concat(parts); t = t[(t.entry_date >= first) & (t.entry_date <= end)]
    assert (len(t), round(float(t.ret.mean()), 3)) == (rec['n'], rec['G']), (len(t), t.ret.mean(), rec['n'], rec['G'])
    print('training result reproduced:', len(t), round(float(t.ret.mean()), 3), '| symbols', nsym, flush=True)
    import stage20_blind as YB
    c = b.p14[b.p14.stock == 'CNQ'].set_index('date')
    pickle.dump(dict(frag=frag, age=YB.regime_age(c)), open(f'{RES}/stage53_leak_ref_LOCAL_ONLY.pkl', 'wb'))
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, setting=BEST, safe_engine=AT_CFG,
               note="run at the owner's request (2026-12-03: 'run AW's best setting once 2024-2026') without passing the gate",
               artefacts={'cnq_model_Z': dict(file='stage20_frozen_Z20.pkl', sha256=sha('results/experiments/stage20_frozen_Z20.pkl')),
                          'refiners_forecast': dict(file='stage46_frozen_AQ45_added.pkl', sha256=sha('results/experiments/stage46_frozen_AQ45_added.pkl'))},
               code={f: sha(f'src/{f}') for f in ('stage52_absorption_switch.py', 'stage49_two_slot.py', 'stage53_aw_blind.py')},
               training=dict(n=rec['n'], G=rec['G'], WR=rec['WR'], GM5=rec['GM5'], worst_month=rec['worst_month'], p_all_four=rec['p_year']['p_all_four']))
    json.dump(man, open(f'{RES}/{MAN}', 'w'), indent=1); print('manifest written', flush=True)


def full_panel():
    import stage14_lib as S14
    assert not os.environ.get('S13_CUTOFF'), 'needs the full data'
    panel, D, intr = P.get_panel(); p14, new = S14.build_panel14(panel, D)
    return p14, L.feature_names(panel) + new, D, intr


def leak():
    import stage20_blind as YB
    ref = pickle.load(open(os.environ['S53_LEAK_REF'], 'rb')); cut = pd.Timestamp('2023-12-29')
    frag, _ = fragility(); p14, feats, D, intr = full_panel(); age = YB.regime_age(p14[p14.stock == 'CNQ'].set_index('date'))
    d = lambda a, b0: float(np.nanmax(np.abs(a.reindex(b0.index)[b0.index <= cut].values - b0[b0.index <= cut].values)))
    res = dict(absorption_pct_max_diff=d(frag, ref['frag']), absorption_rows=int((ref['frag'].index <= cut).sum()), regime_age_max_diff=d(age, ref['age']))
    print('LEAK CHECK', res, flush=True); json.dump(res, open(f'{RES}/stage53_leak_check.json', 'w'), indent=1)


def added():
    assert set(L.STOCKS) == set(ADDED5)
    from stage13_two_buys import Tape
    man = json.load(open(f'{RES}/{MAN}')); bb = open('results/experiments/stage46_frozen_AQ45_added.pkl', 'rb').read()
    assert hashlib.sha256(bb).hexdigest() == man['artefacts']['refiners_forecast']['sha256']; fz = pickle.loads(bb)
    p14, feats, D, intr = full_panel(); assert fz['feats'] == feats; out = {}
    for s in REFINERS:
        c = p14[p14.stock == s].set_index('date'); rows = ((p14.stock == s) & (p14.date >= L.BLIND_START) & p14.valid).values
        idx = pd.DatetimeIndex(p14.date.values[rows])
        score = pd.concat([fz['oof'][s], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fz['models']], axis=0), index=idx)]).sort_index()
        out[s] = dict(rank=P.trailing_rank(score), valid=c.valid.to_dict(), tape=Tape(intr[s], D[s]))
    pickle.dump(out, open(os.environ['S53_ADDED_OUT'], 'wb')); print('added exported', list(out), flush=True)


class _B:
    pass


def run(verify=False):
    import stage20_blind as YB, stage25b as B, stage49_two_slot as AT
    from stage13_two_buys import Tape
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)); allres = json.load(open(resf))
    if (NAME in log) != verify:
        sys.exit(f'Refused: {NAME} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {NAME}.')
    man = json.load(open(f'{RES}/{MAN}')); W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END)
    p14, feats, D, intr = full_panel(); assert D['USO'].index.max() >= pd.Timestamp('2026-11-18')
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict(); tape = Tape(intr['CNQ'], D['CNQ'])
    age = YB.regime_age(c); allow = (age >= 20).to_dict()
    rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
    bb = open('results/experiments/stage20_frozen_Z20.pkl', 'rb').read(); assert hashlib.sha256(bb).hexdigest() == man['artefacts']['cnq_model_Z']['sha256']
    fzZ = pickle.loads(bb); assert fzZ['primary_feats'] == feats
    rankR = P.trailing_rank(pd.concat([fzZ['oof_primary_cnq'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fzZ['primary_models']], axis=0), index=idx)]).sort_index())
    add = pickle.load(open(os.environ['S53_ADDED'], 'rb')); sha_added = sha(os.environ['S53_ADDED'])
    # --- bold engine: model AQ (identical to run 35)
    zd = YB.signal_days(rankR, valid, allow, W0, W1)
    aq = [B.campaign(tape, zd, ZC, S25.atr20(tape)).assign(stock='CNQ')]
    for s in REFINERS:
        a = add[s]; ds = YB.signal_days(a['rank'], a['valid'], None, W0, W1)
        ts = B.campaign(a['tape'], ds, ZC, S25.atr20(a['tape'])); ts = ts.sort_values(['signal_day', 'entry_date', 'entry_time']).groupby('signal_day', as_index=False).head(1)
        aq.append(ts.assign(stock=s))
    aq = pd.concat(aq, ignore_index=True)
    # --- safe engine: model AT (frozen forecasts, ranks from the test window on)
    bench = _B(); bench.b = _B(); cut = lambda r: r[r.index >= W0]
    bench.b._rk = cut(rankR); bench.b.rank = lambda key, score: bench.b._rk; bench.b.ref = {'CNQ': None}
    bench.b.valid = {'CNQ': valid}; bench.b.tapes = {'CNQ': tape}; bench.b.end = {'CNQ': W1}; bench.ages = {'CNQ': age.to_dict()}
    addAT = {s: dict(rank=cut(add[s]['rank']), valid=add[s]['valid'], tape=add[s]['tape'], end=W1) for s in REFINERS}
    at = AT.make_engine(bench, addAT)(AT_CFG, 'close')
    # --- the switch
    frag, nsym = fragility(); cal = tape.days; parts, modes = [], {}
    for m in pd.period_range(W0, W1, freq='M'):
        fd = min(d for d in cal if d.to_period('M') == m); v = frag[frag.index < fd]
        safe = bool(len(v) and not np.isnan(v.iloc[-1]) and v.iloc[-1] >= BEST['q']); modes[str(m)] = 'safe' if safe else 'bold'
        src = at if safe else aq; parts.append(src[pd.to_datetime(src.entry_date).dt.to_period('M') == m].assign(mode=modes[str(m)]))
    t = pd.concat(parts, ignore_index=True); t['entry_date'] = pd.to_datetime(t.entry_date)
    t = t[(t.entry_date >= W0) & (t.entry_date <= W1)].sort_values('entry_date').reset_index(drop=True)
    per = YB.year_stats(t, YEARS_BLIND, MONTHS_BLIND); r = t.ret.values; rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
    mm = monthly(t, W0, W1)
    st = dict(n=int(len(t)), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YEARS_BLIND], GM=[per[y]['GM'] for y in YEARS_BLIND],
              losing_months=[per[y]['losing_months'] for y in YEARS_BLIND], worst_month=[per[y]['worst_month'] for y in YEARS_BLIND], per_year=per,
              G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
              exits=t.reason.value_counts().to_dict(), p_year=GF.p_year_passes(mm), modes=modes, safe_months=sum(v == 'safe' for v in modes.values()),
              by_stock={s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')},
              symbols_in_absorption=nsym)
    payload = json.dumps(st, sort_keys=True, default=str)
    if verify:
        print('VERIFY', NAME, 'identical' if json.dumps(allres[NAME], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); return
    allres[NAME] = json.loads(payload)
    log[NAME] = dict(frozen_manifest=MAN, frozen_sha256=sha(f'{RES}/{MAN}'), added_sha256=sha_added, ran_on=str(pd.Timestamp.now()),
                     blind_window=[L.BLIND_START, L.BLIND_END], blind_look_number=len(log) + 1,
                     project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                     result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                     note="run at the owner's request (2026-12-03) without passing the gate")
    print(NAME, 'run', log[NAME]['project_test_run_number'], {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'safe_months', 'by_stock')}, st['p_year'], flush=True)
    print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    print('   modes', modes, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t['entry_time'] = (t['entry_time'] if 'entry_time' in t else pd.Series(index=t.index, dtype=object)).fillna('16:00')     # AT buys at the close
    t.assign(model=NAME)[['model', 'stock', 'mode', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage53_blind_trades.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'leak': leak, 'added': added, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
