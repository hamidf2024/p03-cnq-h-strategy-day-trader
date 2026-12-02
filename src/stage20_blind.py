"""
Stage 20: one run on 2024-2026 for the two Stage 20 designs closest to the goals, at the owner's request
(2026-12-02: "run either one once on 2024-2026", answered "Both (runs 26 and 27)"). Neither passed the gate on
the training years; both runs are recorded as runs made without passing it. They are the project's test runs 26 and 27.

The settings are exactly the ones reported on the training years (stage20_deep.json, stage20_others.json);
nothing is re-selected:

 Y20_lstm_campaign       (model Y) the Stage 20 LSTM with the 5-session target (pooled over six stocks, last 60 days
                         of 20 daily channels, three seeds): each month the first day whose trailing rank is >= 0.5;
                         buys at that day's close and at 10:00 the next session; +3% target, 15% stop, 60 sessions.
                         Training years: 58 trades, +2.01% per trade, 93.1% winners, S 9/9/7, GM 9/9/7, losing months
                         0/2/0, worst months +6 / -30 / +1.2%.
 Z20_regime_age_campaign (model Z) model R's 20-session forecast, traded only on days when CNQ's current price regime
                         (Bayesian online change-point detection on its daily return scaled by past volatility) has
                         lasted at least 20 sessions; same campaign (q 0.5, +3%, 15%, 60, close and 10:00 next session).
                         Training years: 56 trades, +2.13%, 94.6% winners, S 7/9/10, GM 7/9/10, losing months 2/0/0,
                         worst months -30 / +6 / +6%.

Modes
  freeze   training data only (S13_CUTOFF=2023-12-29): rebuilds the out-of-fold scores, checks they reproduce the
           training-year results exactly, fits the final models on all of 2020-2023, writes hash-stamped artefacts
  dry      rehearses the blind code on Jan-Sep 2023 with the training data; writes nothing
  blind    one run on 2024-2026 per model (full data); refuses to run a model twice
  verify   re-runs and checks the stored result is identical
"""
import hashlib, json, os, pickle, sys, types
import numpy as np, pandas as pd, torch
import s13_lib as L, stage13_peer_fusion as P, stage14_lib as S14
from stage13_two_buys import Tape

RES = os.environ.get('S13_OUT', 'results/experiments')
T_, STOP, HOLD, Q, K_AGE = 3.0, 15.0, 60, 0.5, 20
BUYS = [(0, 'close'), (1, '10:00')]
NAMES = {'Y20_lstm_campaign': 'stage20_frozen_Y20.pkl', 'Z20_regime_age_campaign': 'stage20_frozen_Z20.pkl'}
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}
CFG = dict(fam='F1', q=Q, T=T_, stop=STOP, hold=HOLD, buys='close+next1000')


def regime_age(c):
    import stage20_others as O
    z = c.sort_index()
    x = (z['r1'] / z['r1'].rolling(60, min_periods=20).std().shift(1)).values
    return pd.Series(O.bocpd(x), index=z.index)


def signal_days(rank, valid, allow=None, first=None, last=None):
    out = {}
    for d, v in rank.items():
        if (first is not None and d < first) or (last is not None and d > last):
            continue
        if not np.isnan(v) and v >= Q and valid.get(d, False) and (allow is None or allow.get(d, False)):
            out.setdefault((d.year, d.month), d)
    return list(out.values())


def campaign(tape, days, cache):
    rows = []
    for sd in days:
        if sd not in tape.pos:
            continue
        i = tape.pos[sd]; seen = set()
        for off, when in BUYS:
            if i + off >= len(tape.days) - 1:
                continue
            d = tape.days[i + off]; k = tape.bar_index(d, when)
            if (d, k) in seen:
                continue
            seen.add((d, k))
            if (d, k) not in cache:
                cache[(d, k)] = tape.buy(d, k, HOLD, T_, STOP)
            e, xd, px, why = cache[(d, k)]; mins = tape.bars[d][0][k] + 5
            rows.append(dict(signal_day=sd, entry_date=d, entry_time=f'{mins // 60:02d}:{mins % 60:02d}', exit_date=xd, entry_price=e, exit_price=px,
                             pnl=px - e, ret=(px / e - 1) * 100, reason=why, days=tape.pos[xd] - tape.pos[d]))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'entry_price', 'exit_price', 'pnl', 'ret', 'reason', 'days'])


def year_stats(t, years, avail):
    per = {}
    for y in years:
        ty = t[t.entry_date.dt.year == y]; g = ty.groupby(ty.entry_date.dt.month).ret; tot = g.sum()
        need = int(np.ceil(8 / 12 * avail[y])); neg = int((tot.round(2) < 0).sum()); worst = round(float(tot.min()), 2) if len(tot) else 0.0
        per[y] = dict(n=int(len(ty)), G=round(float(ty.ret.mean()), 3) if len(ty) else None, WR=round(float((ty.ret > 0).mean() * 100), 1) if len(ty) else None,
                      S=int((g.mean() > 1).sum()), GM=int((tot >= 5).sum()), losing_months=neg, worst_month=worst, need=need,
                      gm_counts=bool(int((tot >= 5).sum()) >= need and neg <= 2 and worst >= -10.0), total_pct=round(float(ty.ret.sum()), 1))
    return per


# ------------------------------------------------------------------ freeze
def freeze():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29', 'freeze needs S13_CUTOFF=2023-12-29'
    import stage15_lib as B, stage20_lib as TL, stage20_deep as DP
    b = B.Bench(); assert b.cal.max() <= pd.Timestamp('2023-12-29'); p = b.p14
    # --- model Y: reproduce the out-of-fold LSTM (5 sessions) and its training-year result
    Xraw = TL.sequences(b, L_=DP.L_)
    scores, q = DP.run_model(b, Xraw, 'LSTM', 5)
    vY = list(b.evaluate('Y20', scores, family=[CFG], verbose=False, reference=False).values())[0]
    rec = [r for r in json.load(open(f'{RES}/stage20_deep.json'))['LSTM H5']['closest_to_goal4'] if r['cfg'] == CFG][0]
    assert (vY['n'], vY['G'], vY['WR'], vY['S'], vY['GM5']) == (rec['n'], rec['G'], rec['WR'], rec['S'], rec['GM5']), (vY, rec)
    print('model Y reproduces the training-year result:', vY['n'], vY['G'], vY['WR'], vY['S'], vY['GM5'], vY['losing_months'], vY['worst_month'], flush=True)
    H = 5; tr = (p.valid & p[f'fwd{H}'].notna() & p.vol20.notna() & p.r60.notna()).values
    flat = Xraw[tr].reshape(-1, Xraw.shape[-1]); mu = np.nanmean(flat, axis=0); sd = np.nanstd(flat, axis=0); sd[sd == 0] = 1
    X = np.nan_to_num(np.clip((Xraw - mu) / sd, -5, 5)).astype(np.float32); S = TL.stock_onehot(p)
    ylab = P.label(p, H, float(p.loc[tr, f'fwd{H}'].mean())).values
    nets = [DP.train_one(DP.MODELS['LSTM'], X[tr], S[tr], ylab[tr], p.date.values[tr], H, s_).state_dict() for s_ in (0, 1, 2)]
    blobY = pickle.dumps(dict(name='Y20_lstm_campaign', setting=CFG, nets=nets, channels=TL.SEQ_CHANNELS, L=DP.L_, mu=mu, sd=sd, H=H,
                              train_last=str(p.loc[tr, 'date'].max().date()), oof_cnq=scores['CNQ'], gate_passed=False, training_result=vY))
    open(f'{RES}/{NAMES["Y20_lstm_campaign"]}', 'wb').write(blobY)
    # --- model Z: model R's forecast + regime-age filter
    import stage20_others as O
    c = p[p.stock == 'CNQ'].set_index('date'); age = regime_age(c)
    runs_others = O.bocpd((c['r1'] / c['r1'].rolling(60, min_periods=20).std().shift(1)).values)
    assert np.array_equal(age.values, runs_others)
    allow = {s_: None for s_ in L.STOCKS}
    for s_ in L.STOCKS:
        cs = p[p.stock == s_].set_index('date'); allow[s_] = (regime_age(cs) >= K_AGE).to_dict()
    vZ = list(b.evaluate('Z20', b.ref, allow=allow, family=[CFG], verbose=False, reference=False).values())[0]
    rec = [r for r in json.load(open(f'{RES}/stage20_others.json'))['changepoint ret k20']['closest_to_goal4'] if r['cfg'] == CFG][0]
    assert (vZ['n'], vZ['G'], vZ['WR'], vZ['S'], vZ['GM5']) == (rec['n'], rec['G'], rec['WR'], rec['S'], rec['GM5']), (vZ, rec)
    print('model Z reproduces the training-year result:', vZ['n'], vZ['G'], vZ['WR'], vZ['S'], vZ['GM5'], vZ['losing_months'], vZ['worst_month'], flush=True)
    H = 20; tr = p.valid & p[f'fwd{H}'].notna() & p.vol20.notna() & p.r60.notna()
    mu_p = float(p.loc[tr, f'fwd{H}'].mean()); msP = P.fit_gbm(p.loc[tr, b.feats], P.label(p, H, mu_p)[tr])
    blobZ = pickle.dumps(dict(name='Z20_regime_age_campaign', setting=CFG, primary_models=msP, primary_feats=b.feats, primary_mu=mu_p, min_regime_age=K_AGE,
                              train_last=str(p.loc[tr, 'date'].max().date()), oof_primary_cnq=b.ref['CNQ'], gate_passed=False, training_result=vZ))
    open(f'{RES}/{NAMES["Z20_regime_age_campaign"]}', 'wb').write(blobZ)
    shas = {n: hashlib.sha256(open(f'{RES}/{a}', 'rb').read()).hexdigest() for n, a in NAMES.items()}
    json.dump(dict(frozen_on=str(pd.Timestamp.now()), cutoff=cut, artefacts=NAMES, sha256=shas, gate_passed=False,
                   note="run at the owner's request without passing the Stage 20 gate", training_results=dict(Y20=vY, Z20=vZ)),
              open(f'{RES}/stage20_frozen_manifest.json', 'w'), indent=1, default=str)
    print('frozen', {n: s_[:16] for n, s_ in shas.items()}, flush=True)


# ------------------------------------------------------------------ blind / dry / verify
def lstm_scores(fz, p14, rows):
    import stage20_lib as TL, stage20_deep as DP
    Xraw = TL.sequences(types.SimpleNamespace(p14=p14), channels=fz['channels'], L_=fz['L'])
    X = np.nan_to_num(np.clip((Xraw - fz['mu']) / fz['sd'], -5, 5)).astype(np.float32); S = TL.stock_onehot(p14)
    preds = []
    for st in fz['nets']:
        m = DP.LSTMNet(X.shape[-1]); m.load_state_dict(st); m.eval()
        with torch.no_grad():
            preds.append(m(torch.tensor(X[rows]), torch.tensor(S[rows])).numpy())
    return np.mean(preds, 0)


def run(verify=False, dry=False):
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)) if os.path.exists(logf) else {}; allres = json.load(open(resf)) if os.path.exists(resf) else {}
    if not dry:
        for n in NAMES:
            if (n in log) != verify:
                sys.exit(f'Refused: {n} has already had its one run on 2024-2026 (use verify).' if not verify else f'Nothing to verify for {n}.')
    assert bool(os.environ.get('S13_CUTOFF')) == dry, 'blind/verify need the full data (unset S13_CUTOFF); dry needs S13_CUTOFF=2023-12-29'
    W0, W1, YRS, MAV = (L.BLIND_START, L.BLIND_END, YEARS_BLIND, MONTHS_BLIND) if not dry else ('2023-01-01', '2023-09-29', [2023], {2023: 9})
    W0, W1 = pd.Timestamp(W0), pd.Timestamp(W1)
    panel, D, intr = P.get_panel(); cal = D['USO'].index
    if not dry:
        assert cal.max() >= pd.Timestamp('2026-11-18'), 'full data needed'
    p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    c = p14[p14.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict()
    tape = Tape(intr['CNQ'], D['CNQ']); cache = {}
    vd = [d for d in tape.days if valid.get(d, False) and W0 <= d <= W1]
    bench_t = campaign(tape, vd, cache); bench_by = bench_t.groupby(bench_t.entry_date.dt.year).ret.mean()
    age = regime_age(c)
    out = {}
    for name, art in NAMES.items():
        blob = open(f'{RES}/{art}', 'rb').read(); sha = hashlib.sha256(blob).hexdigest(); fz = pickle.loads(blob)
        rows = ((p14.stock == 'CNQ') & (p14.date >= L.BLIND_START) & p14.valid).values
        if name == 'Y20_lstm_campaign':
            Hs = fz['H']
            score = fz['oof_cnq'] if dry else pd.concat([fz['oof_cnq'], pd.Series(lstm_scores(fz, p14, rows), index=pd.DatetimeIndex(p14.date.values[rows]))])
            allow = None
        else:
            Hs = 20; assert fz['primary_feats'] == feats
            te = p14[rows]
            score = fz['oof_primary_cnq'] if dry else pd.concat([fz['oof_primary_cnq'], pd.Series(np.mean([m.predict(te[feats]) for m in fz['primary_models']], axis=0),
                                                                                                   index=pd.DatetimeIndex(te.date.values))])
            allow = (age >= fz['min_regime_age']).to_dict()
        score = score.sort_index(); rank = P.trailing_rank(score)
        days = signal_days(rank, valid, allow, W0, W1)
        t = campaign(tape, days, cache)
        per = year_stats(t, YRS, MAV); r = t.ret.values
        rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)] if len(r) else [np.nan]
        ev = sorted([(a, 1) for a in t.entry_date] + [(x, -1) for x in t.exit_date], key=lambda z: (z[0], -z[1])); cur = mx = 0
        for _, s_ in ev:
            cur += s_; mx = max(mx, cur)
        msum = t.groupby(t.entry_date.dt.strftime('%Y-%m')).ret.sum()
        excess = float(np.mean([x - bench_by[y] for x, y in zip(t.ret, t.entry_date.dt.year)])) if len(t) else None
        w = (score.index >= W0) & (score.index <= W1)
        ic = score[w].corr(c[f'fwd{Hs}'].reindex(score.index)[w], method='spearman')
        st = dict(setting=fz['setting'], n=int(len(t)), signals=int(t.signal_day.nunique()), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1),
                  S=[per[y]['S'] for y in YRS], GM=[per[y]['GM'] for y in YRS], losing_months=[per[y]['losing_months'] for y in YRS],
                  worst_month=[per[y]['worst_month'] for y in YRS], per_year=per,
                  G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], median=round(float(np.median(r)), 3),
                  worst_trade=round(float(r.min()), 2), best_trade=round(float(r.max()), 2), exits=t.reason.value_counts().to_dict(),
                  net_after_1c=round(float(((t.pnl - 0.01) / t.entry_price * 100).mean()), 3), avg_days_held=round(float(t.days.mean()), 1),
                  excess_over_every_day=round(excess, 3) if excess is not None else None, no_skill_line_by_year={int(k): round(float(v), 3) for k, v in bench_by.items()},
                  max_open_at_once=int(mx), worst_month_total_pct=round(float(msum.min()), 1), forecast_rank_ic=round(float(ic), 3), forecast_horizon=Hs,
                  share_of_days_allowed=round(float(np.mean([v for d, v in allow.items() if W0 <= d <= W1])), 3) if allow else None)
        payload = json.dumps(st, sort_keys=True, default=str)
        if dry:
            print('DRY', name, {k: st[k] for k in ('n', 'signals', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'exits', 'excess_over_every_day')}, flush=True); continue
        if verify:
            print('VERIFY', name, 'identical' if json.dumps(allres[name], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); continue
        allres[name] = json.loads(payload)
        log[name] = dict(frozen_artefact=art, frozen_sha256=sha, ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END],
                         blind_look_number=len(log) + 1, project_test_run_number=25 + len([k for k in log if k in NAMES]) + 1,
                         result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                         note="run at the owner's request (2026-12-02) without passing the Stage 20 gate")
        out[name] = t.assign(model=name)
        print(name, {k: st[k] for k in ('n', 'signals', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits',
                                       'excess_over_every_day', 'max_open_at_once', 'forecast_rank_ic', 'share_of_days_allowed')}, flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    if out:
        json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
        t = pd.concat(out.values())
        t[['model', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'days']].to_csv(f'{RES}/stage20_blind_trades.csv', index=False)
        t.rename(columns={'model': 'method'})[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage20_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'dry': lambda: run(dry=True), 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
