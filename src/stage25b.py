"""
Stage 25b: the three tests the owner asked to finish before Stage 26 (2026-12-02), then one run each on 2024-2026
at the owner's request ("and test on unseen years"), recorded as runs made without passing the gate.

1. AB  checks on the Stage 25 closest setting (model Z's campaign with a target of 1.25 x ATR20, 15% stop): each year
       with a bootstrap range, neighbouring multipliers 1.0 / 1.125 / 1.375 / 1.5 (robustness only, nothing is
       re-selected), the regime filter switched off, the six stocks one by one, the shifted entry, the no-skill line.
2. AC  the many-trade engine of Stage 24 with open risk capped (the fix promised after Stage 24). Pre-registered
       family, 24 settings: score model R / three-forecast consensus x exit +2/2, +3/3, +3/5 (10 sessions) x cap
       "at most 2 open" / "open stops add up to at most 10%" x +5% profit lock off / on. Every setting also has a
       floor guard: no new trade if the month's closed result minus all open stops minus the new stop would pass -10%.
3. AD  constant risk (volatility-scaled size): each trade's size = $1,000 x median(ATR20 over the past 250 sessions) /
       ATR20 today, clipped to 0.5-1.5x or 0.5-2.0x, so a stop costs about the same in calm and wild months. Applied
       to model Z's campaign, to AB, and to the AC setting chosen below: 6 settings. Results are stated per $1,000
       of stake ("% of $1,000"): a $1,500 trade that makes 3% counts as +4.5%. Win rate is unchanged by size.
Choice of the setting to run (fixed before any result): most training years meeting level 1 on all four goals, then
the bootstrap chance of a year passing all four, then profit per trade.

Modes:  train (S13_CUTOFF=2023-12-29)  ->  results/experiments/stage25b_training.json
        freeze (cut data) reproduces the three chosen settings exactly and writes stage25b_frozen_manifest.json
        blind (full data) one run per model on 2024-2026; refuses a second run;  verify  re-runs and compares
        leak  (full data) checks ATR20, regime age and the 108 inputs on 2020-2023 against the cut-data copy
"""
import hashlib, json, os, pickle, sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly, trade as d_trade

RES = os.environ.get('S13_OUT', 'results/experiments')
NAMES = {'AB25_vol_target_campaign': 'AB', 'AC25_capped_daily': 'AC', 'AD25_vol_sized': 'AD'}
AB_CFG = dict(target='atr1.25', stop='fix15', be=False, decay=False)
AC_FAMILY = [dict(score=sc, T=T, s=s, cap=cp, lock=lk, scale=False) for sc in ('R', 'CONS') for (T, s) in ((2.0, 2.0), (3.0, 3.0), (3.0, 5.0))
             for cp in ('K2', 'stops10') for lk in (False, True)]
AD_CAPS = ((0.5, 1.5), (0.5, 2.0))
Q_D, HOLD_D, LOCK_AT, FLOOR = 0.6, 10, 5.0, -10.0
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}


# ------------------------------------------------------------------ engines (tape based, used on both data sets)
def campaign(tape, days, cfg, atr, buys='close+next1000'):
    rows = []
    for sd in days:
        if sd not in tape.pos or np.isnan(atr.get(sd, np.nan)):
            continue
        i = tape.pos[sd]; T, st = S25.levels(cfg, atr[sd]); seen = set()
        for off, when in S25.BUYS[buys]:
            if i + off >= len(tape.days) - 1:
                continue
            d = tape.days[i + off]; k = tape.bar_index(d, when)
            if (d, k) in seen:
                continue
            seen.add((d, k)); xd, px, why, n, e = S25.walk(tape, d, k, T, st, cfg['be'], cfg['decay'])
            mins = tape.bars[d][0][k] + 5
            rows.append(dict(signal_day=sd, entry_date=d, entry_time=f'{mins // 60:02d}:{mins % 60:02d}', exit_date=xd, entry_price=e, exit_price=px,
                             ret=(px / e - 1) * 100, reason=why, days=n, T=T, stop=st))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'exit_price', 'ret', 'reason', 'days', 'T', 'stop'])


def daily(tape, rank, valid, age, cfg, w0=None, w1=None, end=None):
    rows, open_ = [], []                                    # open_: list of (exit_date, stop%)
    for d, v in rank.items():
        if (w0 is not None and d < w0) or (w1 is not None and d > w1) or (end is not None and d > end):
            continue
        if np.isnan(v) or v < Q_D or not valid.get(d, False) or d not in tape.pos or age.get(d, 0) < 20:
            continue
        open_ = [o for o in open_ if o[0] > d]
        if cfg['cap'] == 'K2' and len(open_) >= 2:
            continue
        if cfg['cap'] == 'stops10' and sum(o[1] for o in open_) + cfg['s'] > 10:
            continue
        m = (d.year, d.month)
        closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m and r['exit_date'] < d)
        if closed - sum(o[1] for o in open_) - cfg['s'] < FLOOR:
            continue
        if cfg['lock'] and closed >= LOCK_AT:
            continue
        r = d_trade(tape, d, cfg); k = len(tape.bars[d][0]) - 1; e = float(tape.bars[d][4][k])
        rows.append(dict(signal_day=d, entry_date=d, entry_time='16:00', exit_date=r['exit_date'], entry_price=e, ret=r['ret'], reason=r['reason'],
                         days=tape.pos[r['exit_date']] - tape.pos[d]))
        open_.append((r['exit_date'], cfg['s']))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'ret', 'reason', 'days'])


def size_factor(atr, cap):
    s = pd.Series(atr).sort_index(); med = s.rolling(250, min_periods=60).median().shift(1)
    return (med / s).clip(*cap).to_dict()


def sized(t, fac):
    t = t.copy(); t['size'] = [fac.get(d, np.nan) for d in t.signal_day]; t['size'] = t['size'].fillna(1.0)
    t['ret_trade'] = t.ret; t['ret'] = t.ret * t['size']          # % of the $1,000 stake
    return t


# ------------------------------------------------------------------ training-year scoring
def row_of(bench, t, first, n_trials, var_sr, s='CNQ'):
    r, per = S25.score(bench, t, first, s)
    mm = monthly(t, first, bench.end[s]); r['p_year'] = GF.p_year_passes(mm); r['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr)
    r['l1_years'] = S25.l1_years(per)
    return r, per, mm.set_index('month').sum_gross_pct


def gate_a(per, G, WR):
    return bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and G >= 1.25 and WR >= 55)


def pick(rows):
    return sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[0]


def prepare(bench):
    import stage21_pyramid as AA
    ages = AA.regime(bench); atr = {s: S25.atr20(bench.tapes[s]) for s in L.STOCKS}
    allow = {s: (ages[s] >= 20).to_dict() for s in L.STOCKS}
    sig = {s: bench.signal_days(s, 'REF', bench.ref[s], dict(fam='F1', q=0.5), allow[s]) for s in L.STOCKS}
    cons, _ = AA.consensus(bench)
    return ages, atr, allow, sig, cons


def train():
    import stage15_lib as S15
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench(); ages, atr, allow, sig, cons = prepare(bench)
    print(f'ready ({time.time() - t0:.0f}s)', flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); var_sr = led['variance_of_monthly_sharpe_across_models']
    n_trials = led['trials_total'] + 24 + 24 + 4 + 1 + len(AC_FAMILY) + 2 * 3     # Stages 24, 25, AB checks, AC, AD
    first, end, tape = sig['CNQ'][1], bench.end['CNQ'], bench.tapes['CNQ']
    out = dict(cutoff=cut, n_trials=n_trials)
    zc = dict(target='fix3', stop='fix15', be=False, decay=False)
    tz = campaign(tape, sig['CNQ'][0], zc, atr['CNQ']); rz, _, _ = row_of(bench, tz, first, n_trials, var_sr)
    out['Z_setting'] = rz; ref_p = rz['p_year']['p_all_four']
    # ---------------- 1. AB checks
    tab = campaign(tape, sig['CNQ'][0], AB_CFG, atr['CNQ']); rab, pab, _ = row_of(bench, tab, first, n_trials, var_sr)
    rng = np.random.default_rng(0)
    rab['G_ci95_by_year'] = {int(y): [round(float(np.percentile([rng.choice(g.values, len(g)).mean() for _ in range(4000)], q)), 2) for q in (2.5, 97.5)]
                             for y, g in tab.groupby(tab.entry_date.dt.year).ret}
    rab['G_ci95'] = [round(float(np.percentile([rng.choice(tab.ret.values, len(tab)).mean() for _ in range(4000)], q)), 2) for q in (2.5, 97.5)]
    neigh = {}
    for mlt in (1.0, 1.125, 1.375, 1.5):
        key = f'atr{mlt}'; S25.TARGETS[key] = (mlt, 1.5, 6.0)
        tn = campaign(tape, sig['CNQ'][0], dict(AB_CFG, target=key), atr['CNQ']); rn, _, _ = row_of(bench, tn, first, n_trials, var_sr)
        neigh[mlt] = {k: rn[k] for k in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four')} | dict(p4=rn['p_year']['p_all_four'], p3=rn['p_year']['p_g_wr_s'])
    days_nr, first_nr = bench.signal_days('CNQ', 'REF', bench.ref['CNQ'], dict(fam='F1', q=0.5), None)
    tnr = campaign(tape, days_nr, AB_CFG, atr['CNQ']); rnr, _, _ = row_of(bench, tnr, first_nr, n_trials, var_sr)
    peers = {}
    for s in L.STOCKS:
        ts = campaign(bench.tapes[s], sig[s][0], AB_CFG, atr[s]); rs, ps = S25.score(bench, ts, sig[s][1], s)
        peers[s] = dict(n=rs['n'], G=rs['G'], WR=rs['WR'], S=rs['S'], GM5=rs['GM5'], losing_months=rs['losing_months'], worst_month=rs['worst_month'], l1_years=S25.l1_years(ps))
    tsh = campaign(tape, sig['CNQ'][0], AB_CFG, atr['CNQ'], 'next1000+next1300'); rsh, psh = S25.score(bench, tsh, first)
    every = [d for d in tape.days if bench.valid['CNQ'].get(d, False) and first <= d <= end]
    te = campaign(tape, every, AB_CFG, atr['CNQ']); by = te.groupby(te.entry_date.dt.year).ret.mean()
    ex = {int(y): round(float(g.mean() - by[y]), 2) for y, g in tab.groupby(tab.entry_date.dt.year).ret}
    out['AB'] = dict(setting=AB_CFG, result=rab, gate=dict(A=gate_a(pab, rab['G'], rab['WR']), B=all(v > 0 for v in ex.values()),
                     C=bool(sum(v['l1_years'] for v in peers.values()) >= 14), D=bool(S25.l1_years(psh) == 3 and rsh['G'] >= 1.0), E=bool(rab['G'] > rz['G']),
                     F=bool(rab['p_year']['p_all_four'] > ref_p and (rab['dsr']['dsr'] or 0) >= 0.95)),
                     neighbours=neigh, no_regime_filter={k: rnr[k] for k in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four')} | dict(p4=rnr['p_year']['p_all_four']),
                     peers=peers, shift={k: rsh[k] for k in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month')}, excess_vs_every_day=ex)
    print('AB', {k: rab[k] for k in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'G_ci95')}, rab['p_year'], '| neighbours', neigh,
          '| no regime', out['AB']['no_regime_filter'], '| peers', {s: (v['G'], v['l1_years']) for s, v in peers.items()}, '| shift', out['AB']['shift'], '| excess', ex, out['AB']['gate'], flush=True)
    # ---------------- 2. AC capped many-trade engine
    scores = {'R': bench.ref, 'CONS': cons}; ac_rows = []; mats = {}
    for cfg in AC_FAMILY:
        rk = bench.rank(('CNQ', cfg['score']), scores[cfg['score']]['CNQ']) if cfg['score'] == 'R' else scores['CONS']['CNQ']
        t = daily(tape, rk, bench.valid['CNQ'], ages['CNQ'], cfg, end=end); f0 = rk.dropna().index[0]
        r, per, ms = row_of(bench, t, f0, n_trials, var_sr); mats[json.dumps(cfg, sort_keys=True)] = ms
        r['per_month'] = round(len(t) / 32, 2); r['gate'] = dict(A=gate_a(per, r['G'], r['WR'])); r['cfg'] = cfg; ac_rows.append(r)
        print(f"AC {cfg['score']:4s} T{cfg['T']} s{cfg['s']} {cfg['cap']:7s} lock{int(cfg['lock'])} | n {r['n']} ({r['per_month']}/mo) G {r['G']:5.2f} WR {r['WR']:5.1f} S {r['S']} GM {r['GM5']} "
              f"neg {r['losing_months']} worst {r['worst_month']} | yrs4 {r['years_all_four']} P4 {r['p_year']['p_all_four']} P3 {r['p_year']['p_g_wr_s']}", flush=True)
    pb = GF.pbo(pd.DataFrame(mats).fillna(0), 8, 'mean'); ac = pick(ac_rows)
    out['AC'] = dict(family=AC_FAMILY, settings=ac_rows, pbo=pb, chosen=ac['cfg'], chosen_result=ac,
                     summary=dict(gate_A=sum(r['gate']['A'] for r in ac_rows), floor_all_years=sum(min(r['worst_month']) >= -10 for r in ac_rows),
                                  best_p4=max(r['p_year']['p_all_four'] for r in ac_rows), most_years_all_four=max(r['years_all_four'] for r in ac_rows)))
    print('AC chosen', ac['cfg'], '| PBO', pb, '|', out['AC']['summary'], flush=True)
    # ---------------- 3. AD constant risk
    ad_rows = []
    rk_ac = bench.rank(('CNQ', ac['cfg']['score']), scores[ac['cfg']['score']]['CNQ']) if ac['cfg']['score'] == 'R' else scores['CONS']['CNQ']
    t_ac = daily(tape, rk_ac, bench.valid['CNQ'], ages['CNQ'], ac['cfg'], end=end); f_ac = rk_ac.dropna().index[0]
    for eng, tb, f0 in (('Z campaign', tz, first), ('AB', tab, first), ('AC chosen', t_ac, f_ac)):
        for cap in AD_CAPS:
            ts = sized(tb, size_factor(atr['CNQ'], cap)); r, per, _ = row_of(bench, ts, f0, n_trials, var_sr)
            r.update(engine=eng, cap=list(cap), mean_size=round(float(ts['size'].mean()), 2), G_per_trade_unsized=round(float(ts.ret_trade.mean()), 3))
            r['gate'] = dict(A=gate_a(per, r['G'], r['WR'])); ad_rows.append(r)
            print(f"AD {eng:10s} cap {cap} | size {r['mean_size']} | G(stake) {r['G']:5.2f} WR {r['WR']:5.1f} S {r['S']} GM {r['GM5']} neg {r['losing_months']} worst {r['worst_month']} "
                  f"| yrs4 {r['years_all_four']} P4 {r['p_year']['p_all_four']} P3 {r['p_year']['p_g_wr_s']}", flush=True)
    ad = pick(ad_rows)
    out['AD'] = dict(settings=ad_rows, chosen=dict(engine=ad['engine'], cap=ad['cap']), chosen_result=ad)
    print('AD chosen', out['AD']['chosen'], flush=True)
    json.dump(out, open(f'{RES}/stage25b_training.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))


# ------------------------------------------------------------------ freeze / leak / blind
def freeze():
    import stage15_lib as S15
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    tr = json.load(open(f'{RES}/stage25b_training.json'))
    bench = S15.Bench(); ages, atr, allow, sig, cons = prepare(bench); tape = bench.tapes['CNQ']; end = bench.end['CNQ']
    tab = campaign(tape, sig['CNQ'][0], AB_CFG, atr['CNQ']); assert round(float(tab.ret.mean()), 3) == tr['AB']['result']['G'] and len(tab) == tr['AB']['result']['n']
    acfg = tr['AC']['chosen']; sc = bench.ref if acfg['score'] == 'R' else cons
    rk = bench.rank(('CNQ', acfg['score']), sc['CNQ']) if acfg['score'] == 'R' else sc['CNQ']
    tac = daily(tape, rk, bench.valid['CNQ'], ages['CNQ'], acfg, end=end); assert round(float(tac.ret.mean()), 3) == tr['AC']['chosen_result']['G'] and len(tac) == tr['AC']['chosen_result']['n']
    adc = tr['AD']['chosen']; base = {'Z campaign': campaign(tape, sig['CNQ'][0], dict(target='fix3', stop='fix15', be=False, decay=False), atr['CNQ']), 'AB': tab, 'AC chosen': tac}[adc['engine']]
    tad = sized(base, size_factor(atr['CNQ'], tuple(adc['cap']))); assert round(float(tad.ret.mean()), 3) == tr['AD']['chosen_result']['G']
    print('training results reproduced: AB', len(tab), round(tab.ret.mean(), 3), '| AC', acfg, len(tac), round(tac.ret.mean(), 3), '| AD', adc, round(tad.ret.mean(), 3), flush=True)
    c = bench.p14[bench.p14.stock == 'CNQ'].set_index('date')
    pickle.dump(dict(atr=atr['CNQ'], age=ages['CNQ'], feats=c[bench.feats]), open(f'{RES}/stage25b_leak_ref_LOCAL_ONLY.pkl', 'wb'))
    sha = lambda f: hashlib.sha256(open(f'results/experiments/{f}', 'rb').read()).hexdigest()
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False,
               note="run at the owner's request (2026-12-02: 'and test on unseen years') without passing the gate",
               models={'AB25_vol_target_campaign': dict(base_artefact='stage20_frozen_Z20.pkl', base_sha256=sha('stage20_frozen_Z20.pkl'), exit=AB_CFG, training=tr['AB']['result']),
                       'AC25_capped_daily': dict(base_artefact='stage20_frozen_Z20.pkl' if acfg['score'] == 'R' else 'stage21_frozen_AA21.pkl',
                                                 base_sha256=sha('stage20_frozen_Z20.pkl' if acfg['score'] == 'R' else 'stage21_frozen_AA21.pkl'), setting=acfg, training=tr['AC']['chosen_result']),
                       'AD25_vol_sized': dict(engine=adc['engine'], cap=adc['cap'], ac_setting=acfg if adc['engine'] == 'AC chosen' else None, training=tr['AD']['chosen_result'])})
    json.dump(man, open(f'{RES}/stage25b_frozen_manifest.json', 'w'), indent=1, default=str); print('frozen manifest written', flush=True)


def leak():
    import stage14_lib as S14, stage20_blind as YB
    from stage13_two_buys import Tape
    assert not os.environ.get('S13_CUTOFF')
    ref = pickle.load(open(os.environ['S25B_LEAK_REF'], 'rb'))
    panel, D, intr = P.get_panel(); p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    c = p14[p14.stock == 'CNQ'].set_index('date'); tape = Tape(intr['CNQ'], D['CNQ'])
    atr = pd.Series(S25.atr20(tape)); age = YB.regime_age(c); cut = pd.Timestamp('2023-12-29')
    a0 = pd.Series(ref['atr']); d_atr = float((atr.reindex(a0.index) - a0).abs().max())
    d_age = float((age[age.index <= cut] - ref['age'][ref['age'].index <= cut]).abs().max())
    f0 = ref['feats']; f1 = c.loc[f0.index, f0.columns]; d_feat = float(np.nanmax(np.abs(f1.values.astype(float) - f0.values.astype(float))))
    same_nan = bool((f1.isna().values == f0.isna().values).all())
    res = dict(atr20_max_diff=d_atr, regime_age_max_diff=d_age, inputs=len(f0.columns), rows=len(f0), inputs_max_diff=d_feat, same_missing=same_nan)
    print('LEAK CHECK', res, flush=True); json.dump(res, open(f'{RES}/stage25b_leak_check.json', 'w'), indent=1)


def run(verify=False):
    import stage14_lib as S14, stage20_blind as YB, stage15_blind as SB
    from stage13_two_buys import Tape
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)) if os.path.exists(logf) else {}; allres = json.load(open(resf)) if os.path.exists(resf) else {}
    for n in NAMES:
        if (n in log) != verify:
            sys.exit(f'Refused: {n} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {n}.')
    assert not os.environ.get('S13_CUTOFF'), 'blind needs the full data'
    man = json.load(open(f'{RES}/stage25b_frozen_manifest.json'))
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END)
    panel, D, intr = P.get_panel(); cal = D['USO'].index; assert cal.max() >= pd.Timestamp('2026-11-18')
    p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict(); tape = Tape(intr['CNQ'], D['CNQ'])
    atr = S25.atr20(tape); age = YB.regime_age(c)
    rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
    def art(f):
        b = open(f'results/experiments/{f}', 'rb').read(); return hashlib.sha256(b).hexdigest(), pickle.loads(b)
    shaZ, fzZ = art('stage20_frozen_Z20.pkl'); assert shaZ == man['models']['AB25_vol_target_campaign']['base_sha256'] and fzZ['primary_feats'] == feats
    scoreR = pd.concat([fzZ['oof_primary_cnq'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fzZ['primary_models']], axis=0), index=idx)]).sort_index()
    rankR = P.trailing_rank(scoreR)
    zdays = YB.signal_days(rankR, valid, (age >= 20).to_dict(), W0, W1)
    t_ab = campaign(tape, zdays, AB_CFG, atr)
    acfg = man['models']['AC25_capped_daily']['setting']
    if acfg['score'] == 'R':
        rk = rankR
    else:
        shaA, fz = art('stage21_frozen_AA21.pkl'); assert shaA == man['models']['AC25_capped_daily']['base_sha256']
        sc = dict(fz['oof_raw_cnq'])
        sc['R'] = pd.concat([sc['R'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fz['R']['models']], axis=0), index=idx)])
        pw, wcols = SB.with_wavelets(p14, D, cal); assert fz['WAV']['feats'] == feats + wcols
        sc['WAV'] = pd.concat([sc['WAV'], pd.Series(np.mean([m.predict(pw[rows][fz['WAV']['feats']]) for m in fz['WAV']['models']], axis=0), index=idx)])
        sc['LSTM'] = pd.concat([sc['LSTM'], pd.Series(YB.lstm_scores(dict(fz['LSTM']), p14, rows), index=idx)])
        rk = pd.concat([P.trailing_rank(sc[k].sort_index()) for k in ('R', 'LSTM', 'WAV')], axis=1).mean(axis=1, skipna=False)
    t_ac = daily(tape, rk, valid, age, acfg, W0, W1)
    adc = man['models']['AD25_vol_sized']
    base = {'Z campaign': campaign(tape, zdays, dict(target='fix3', stop='fix15', be=False, decay=False), atr), 'AB': t_ab, 'AC chosen': t_ac}[adc['engine']]
    t_ad = sized(base, size_factor(atr, tuple(adc['cap'])))
    out = {}
    for name, t in (('AB25_vol_target_campaign', t_ab), ('AC25_capped_daily', t_ac), ('AD25_vol_sized', t_ad)):
        per = YB.year_stats(t, YEARS_BLIND, MONTHS_BLIND); r = t.ret.values
        rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
        mm = monthly(t, W0, W1)
        st = dict(n=int(len(t)), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YEARS_BLIND], GM=[per[y]['GM'] for y in YEARS_BLIND],
                  losing_months=[per[y]['losing_months'] for y in YEARS_BLIND], worst_month=[per[y]['worst_month'] for y in YEARS_BLIND], per_year=per,
                  G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
                  exits=t.reason.value_counts().to_dict(), p_year=GF.p_year_passes(mm), mean_size=round(float(t['size'].mean()), 2) if 'size' in t else 1.0)
        payload = json.dumps(st, sort_keys=True, default=str)
        if verify:
            print('VERIFY', name, 'identical' if json.dumps(allres[name], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); continue
        allres[name] = json.loads(payload)
        log[name] = dict(frozen_manifest='stage25b_frozen_manifest.json', frozen_sha256=hashlib.sha256(open(f'{RES}/stage25b_frozen_manifest.json', 'rb').read()).hexdigest(),
                         ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END], blind_look_number=len(log) + 1,
                         project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                         result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                         note="run at the owner's request (2026-12-02: 'and test on unseen years') without passing the gate")
        out[name] = t.assign(model=name)
        print(name, 'run', log[name]['project_test_run_number'], {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'mean_size')},
              st['p_year'], flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    if out:
        json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
        t = pd.concat(out.values())
        t[['model', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'days']].to_csv(f'{RES}/stage25b_blind_trades.csv', index=False)
        t = t.assign(pnl=(t.ret / 100) * t.entry_price)     # per share, scaled by size for AD so that pnl / entry price = % of the $1,000 stake
        t.rename(columns={'model': 'method'})[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage25b_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'train': train, 'freeze': freeze, 'leak': leak, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
