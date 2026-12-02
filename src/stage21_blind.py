"""
Stage 21: one run on 2024-2026 for model AA's closest setting, at the owner's request (2026-12-02: "run the closest
setting once on 2024-2026"). It did not pass the gate on the training years; the run is recorded that way. It is the
project's test run 28.

Setting (exactly the closest one reported in stage21_pyramid_selection.json; nothing re-selected):
  AA21_guarded_pyramid: each month, the first day on which the average trailing rank of three forecasts (model R's
  20-session trees, the Stage 20 LSTM's 5-session forecast, model T's wavelet-feature trees) is >= 0.5 and CNQ's price
  regime has lasted >= 20 sessions: buy $1,000 at the close; +3% target, 9.5% stop, 60 sessions. A second $1,000 buy
  only if the first reaches +2.5% in the same month (bought at that price); the first buy's stop then moves to its
  entry price. Training years: 51 trades, +1.48%, 82.4% winners, S 7/8/6, GM 5/8/6, losing months 2/1/3, worst
  months -9.5 / -9.5 / -9.9%.

Modes: freeze (S13_CUTOFF=2023-12-29; reproduces the training result exactly, then fits the final models on all of
2020-2023), dry (rehearsal on Jan-Sep 2023), blind (one run, full data; refuses a second), verify (identical re-run).
"""
import hashlib, json, os, pickle, sys, types
import numpy as np, pandas as pd, torch
import s13_lib as L, stage13_peer_fusion as P, stage14_lib as S14
from stage13_two_buys import Tape

RES = os.environ.get('S13_OUT', 'results/experiments')
NAME, ART = 'AA21_guarded_pyramid', 'stage21_frozen_AA21.pkl'
CFG = dict(q=0.5, regime=True, T=3.0, s=9.5, a=2.5)
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}


def final_rows(p, H):
    return p.valid & p[f'fwd{H}'].notna() & p.vol20.notna() & p.r60.notna()


def freeze():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29', 'freeze needs S13_CUTOFF=2023-12-29'
    import stage15_lib as S15, stage20_lib as TL, stage20_deep as DP, stage15_blind as SB, stage21_pyramid as AA
    b = S15.Bench(); assert b.cal.max() <= pd.Timestamp('2023-12-29'); p = b.p14
    cons, parts = AA.consensus(b); ages = AA.regime(b)
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, _ = b.run('CNQ', 'REF', b.ref['CNQ'], cfgM); AA.REF_G = float(tm.ret.mean())
    v = AA.score_setting(b, cons, ages, CFG)
    rec = json.load(open(f'{RES}/stage21_pyramid_selection.json'))['settings'][json.dumps(CFG, sort_keys=True)]
    assert (v['n'], v['G'], v['WR'], v['S'], v['GM5']) == (rec['n'], rec['G'], rec['WR'], rec['S'], rec['GM5']), (v, rec)
    print('model AA reproduces the training-year result:', v['n'], v['G'], v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], flush=True)
    # final models on all training rows
    trR = final_rows(p, 20); muR = float(p.loc[trR, 'fwd20'].mean()); msR = P.fit_gbm(p.loc[trR, b.feats], P.label(p, 20, muR)[trR])
    pw, wcols = SB.with_wavelets(p, b.D, b.cal); fW = b.feats + wcols
    trW = final_rows(pw, 20); muW = float(pw.loc[trW, 'fwd20'].mean()); msW = P.fit_gbm(pw.loc[trW, fW], P.label(pw, 20, muW)[trW])
    Xraw = TL.sequences(b, L_=DP.L_); trL = final_rows(p, 5).values
    flat = Xraw[trL].reshape(-1, Xraw.shape[-1]); mu = np.nanmean(flat, axis=0); sd = np.nanstd(flat, axis=0); sd[sd == 0] = 1
    X = np.nan_to_num(np.clip((Xraw - mu) / sd, -5, 5)).astype(np.float32); S = TL.stock_onehot(p)
    yl = P.label(p, 5, float(p.loc[trL, 'fwd5'].mean())).values
    nets = [DP.train_one(DP.MODELS['LSTM'], X[trL], S[trL], yl[trL], p.date.values[trL], 5, s_).state_dict() for s_ in (0, 1, 2)]
    oof = {k: parts['CNQ'][k] for k in ('R', 'LSTM', 'WAV')}            # trailing ranks; raw OOF scores below
    import stage20_deep as _d
    lstm_oof, _ = _d.run_model(b, Xraw, 'LSTM', 5)
    qw = S15.oof_gbm(b, fW, extra=pw[wcols])
    raw = dict(R=b.ref['CNQ'], LSTM=lstm_oof['CNQ'], WAV=S15.by_stock(qw)['CNQ'])
    blob = pickle.dumps(dict(name=NAME, setting=CFG, R=dict(models=msR, feats=b.feats), WAV=dict(models=msW, feats=fW),
                             LSTM=dict(nets=nets, channels=TL.SEQ_CHANNELS, L=DP.L_, mu=mu, sd=sd, H=5),
                             oof_raw_cnq=raw, train_last=str(p.loc[trR, 'date'].max().date()), gate_passed=False, training_result=v))
    open(f'{RES}/{ART}', 'wb').write(blob); sha = hashlib.sha256(blob).hexdigest()
    json.dump(dict(frozen_on=str(pd.Timestamp.now()), cutoff=cut, artefact=ART, sha256=sha, gate_passed=False,
                   note="run at the owner's request without passing the Stage 21 gate", training_result=v),
              open(f'{RES}/stage21_frozen_manifest.json', 'w'), indent=1, default=str)
    print('frozen', sha[:16], flush=True)


def run(verify=False, dry=False):
    import stage20_blind as YB, stage21_pyramid as AA, stage15_blind as SB
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)) if os.path.exists(logf) else {}; allres = json.load(open(resf)) if os.path.exists(resf) else {}
    if not dry and (NAME in log) != verify:
        sys.exit(f'Refused: {NAME} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {NAME}.')
    assert bool(os.environ.get('S13_CUTOFF')) == dry, 'blind/verify need the full data (unset S13_CUTOFF); dry needs S13_CUTOFF=2023-12-29'
    W0, W1, YRS, MAV = (L.BLIND_START, L.BLIND_END, YEARS_BLIND, MONTHS_BLIND) if not dry else ('2023-01-01', '2023-09-29', [2023], {2023: 9})
    W0, W1 = pd.Timestamp(W0), pd.Timestamp(W1)
    panel, D, intr = P.get_panel(); cal = D['USO'].index
    if not dry:
        assert cal.max() >= pd.Timestamp('2026-11-18'), 'full data needed'
    p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict(); tape = Tape(intr['CNQ'], D['CNQ'])
    blob = open(f'{RES}/{ART}', 'rb').read(); sha = hashlib.sha256(blob).hexdigest(); fz = pickle.loads(blob)
    rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
    scores = dict(fz['oof_raw_cnq'])
    if not dry:
        assert fz['R']['feats'] == feats
        scores['R'] = pd.concat([scores['R'], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fz['R']['models']], axis=0), index=idx)])
        pw, wcols = SB.with_wavelets(p14, D, cal); assert fz['WAV']['feats'] == feats + wcols
        scores['WAV'] = pd.concat([scores['WAV'], pd.Series(np.mean([m.predict(pw[rows][fz['WAV']['feats']]) for m in fz['WAV']['models']], axis=0), index=idx)])
        scores['LSTM'] = pd.concat([scores['LSTM'], pd.Series(YB.lstm_scores(dict(fz['LSTM'], nets=fz['LSTM']['nets']), p14, rows), index=idx)])
    ranks = pd.concat([P.trailing_rank(scores[k].sort_index()) for k in ('R', 'LSTM', 'WAV')], axis=1)
    cons = ranks.mean(axis=1, skipna=False)
    age = YB.regime_age(c)
    days = {}
    for d, v in cons.items():
        if W0 <= d <= W1 and valid.get(d, False) and d in tape.pos and not np.isnan(v) and v >= CFG['q'] and age.get(d, 0) >= 20:
            days.setdefault((d.year, d.month), d)
    trades = []
    for sd in days.values():
        trades += AA.month_campaign(tape, sd, CFG)
    t = pd.DataFrame(trades)
    t['pnl'] = t.entry_price * t.ret / 100
    t['entry_time'] = [f'{m // 60:02d}:{m % 60:02d}' for m in t.entry_min]
    t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
    per = YB.year_stats(t, YRS, MAV); r = t.ret.values
    rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)] if len(r) else [np.nan]
    msum = t.groupby(t.entry_date.dt.strftime('%Y-%m')).ret.sum()
    w = (cons.index >= W0) & (cons.index <= W1)
    ic = cons[w].corr(c['fwd20'].reindex(cons.index)[w], method='spearman')
    st = dict(setting=CFG, n=int(len(t)), signals=int(t.signal_day.nunique()), second_buys=int((t.leg == 2).sum()), G=round(float(r.mean()), 3),
              WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YRS], GM=[per[y]['GM'] for y in YRS],
              losing_months=[per[y]['losing_months'] for y in YRS], worst_month=[per[y]['worst_month'] for y in YRS], per_year=per,
              G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
              best_trade=round(float(r.max()), 2), exits=t.reason.value_counts().to_dict(), worst_month_total_pct=round(float(msum.min()), 1),
              consensus_rank_ic_20=round(float(ic), 3), share_of_days_regime_ok=round(float(np.mean([age.get(d, 0) >= 20 for d in cons.index[w]])), 3))
    payload = json.dumps(st, sort_keys=True, default=str)
    if dry:
        print('DRY', NAME, {k: st[k] for k in ('n', 'signals', 'second_buys', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'exits')}, flush=True); return
    if verify:
        print('VERIFY', NAME, 'identical' if json.dumps(allres[NAME], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); return
    allres[NAME] = json.loads(payload)
    log[NAME] = dict(frozen_artefact=ART, frozen_sha256=sha, ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END],
                     blind_look_number=len(log) + 1, project_test_run_number=28, result_sha256=hashlib.sha256(payload.encode()).hexdigest(),
                     gate_passed=False, note="run at the owner's request (2026-12-02) without passing the Stage 21 gate")
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    print(NAME, {k: st[k] for k in ('n', 'signals', 'second_buys', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'consensus_rank_ic_20')}, flush=True)
    print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    t.assign(model=NAME)[['model', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'leg']].to_csv(f'{RES}/stage21_blind_trades.csv', index=False)
    t.assign(method=NAME)[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage21_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'dry': lambda: run(dry=True), 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
