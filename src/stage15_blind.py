"""
Stage 15: one run on 2024-2026 for the two Stage 15 methods closest to the goals, at the owner's request
(2026-12-02: "Run the best one (top 2 of stage 15) once on 2024-2026 anyway, like model O earlier ...
recorded as 'run without passing the gate'"). Neither passed the Stage 15 gate on the training years; both
runs are recorded that way. They are the project's test runs 23 and 24.

The two settings are exactly the ones reported on the training years (stage15_wavelet.json and
stage15_metalabel.json); nothing is re-selected:

 T15_wavelet_campaign   (model T) the Stage 14 pooled forecast with the Stage 15 wavelet features added
                        (WVX): each month the first day whose trailing rank is >= 0.5; buys at that day's
                        close and at 10:00 the next session; +4% target, 15% stop, 60 sessions.
                        Training years: +2.79% per trade, 92.9% winners, S 8/10/8, GM 8/10/8, losing months
                        1/1/0 (two of -30%).
 U15_meta_label_campaign (model U) model R's forecast as the primary; a second model (meta-labelling, exit
                        +4% / 15% / 60 sessions) gives each day's chance of reaching the target; a signal is
                        taken only if that chance is at least the training hit rate + 0.10; same campaign.
                        Training years: +2.18%, 89.7% winners, S 8/9/8, GM 8/9/8, losing months 1/2/1.

Modes
  freeze   training data only (S13_CUTOFF=2023-12-29, a data folder with no row after that day):
           rebuilds the out-of-fold scores, checks they reproduce the training-year results exactly,
           fits the final models on all of 2020-2023 and writes hash-stamped artefacts
  dry      rehearses the blind code on Jan-Sep 2023 with the training data; writes nothing
  blind    one run on 2024-2026 per model (full data); refuses to run a model twice
  verify   re-runs and checks the stored result is identical
"""
import hashlib
import json
import os
import pickle
import sys
import numpy as np
import pandas as pd
import lightgbm as lgb
import s13_lib as L
import stage13_peer_fusion as P
import stage14_lib as S14
from stage13_two_buys import Tape

RES = os.environ.get('S13_OUT', 'results/experiments')
H, T, STOP, HOLD, Q, MARGIN = 20, 4.0, 15.0, 60, 0.5, 0.10
BUYS = [(0, 'close'), (1, '10:00')]
NAMES = {'T15_wavelet_campaign': 'stage15_frozen_T15.pkl', 'U15_meta_label_campaign': 'stage15_frozen_U15.pkl'}
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}
CLF = dict(P.GBM); CLF.update(objective='binary')


# ------------------------------------------------------------------ features (identical to stage15_others.wavelet)
def wavelet_frames(D, cal):
    lp = lambda x: np.log(D[x].p_dec.reindex(cal))
    frames = {}
    for s in L.STOCKS:
        vol = lp(s).diff().rolling(20).std(); f = pd.DataFrame(index=cal)
        for x, tag in ((s, 's'), ('USO', 'uso'), ('XLE', 'xle')):
            p = lp(x); A = [p] + [p.rolling(2 ** j).mean() for j in range(1, 7)]
            for j in range(1, 7):
                f[f'wv_{tag}_d{j}'] = (A[j - 1] - A[j]) / vol
            if tag == 's':
                e = pd.concat([f[f'wv_s_d{j}'] ** 2 for j in range(1, 7)], axis=1).rolling(60).mean()
                f['wv_s_short_energy'] = e.iloc[:, :2].sum(axis=1) / e.sum(axis=1)
        frames[s] = f
    return frames


def with_wavelets(p14, D, cal):
    fr = wavelet_frames(D, cal)
    ext = pd.concat([f.assign(stock=s).rename_axis('date').reset_index() for s, f in fr.items()])
    e = p14[['date', 'stock']].merge(ext, on=['date', 'stock'], how='left').drop(columns=['date', 'stock']); e.index = p14.index
    return pd.concat([p14, e], axis=1), list(e.columns)


def final_rows(p):
    return p.valid & p[f'fwd{H}'].notna() & p.vol20.notna() & p.r60.notna()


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
                cache[(d, k)] = tape.buy(d, k, HOLD, T, STOP)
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
                      gm_counts=bool(int((tot >= 5).sum()) >= need and neg <= 2 and worst >= -3.0), total_pct=round(float(ty.ret.sum()), 1))
    return per


def labels_close(tape, valid):
    rows = []
    for d in tape.days:
        if not valid.get(d, False) or tape.pos[d] >= len(tape.days) - 2:
            continue
        e, xd, px, why = tape.buy(d, len(tape.bars[d][0]) - 1, HOLD, T, STOP)
        if why == 'time' and tape.pos[xd] - tape.pos[d] < HOLD:
            continue
        rows.append((d, int(why == 'target'), xd))
    return rows


# ------------------------------------------------------------------ freeze
def freeze():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29', 'freeze needs S13_CUTOFF=2023-12-29'
    import stage15_lib as B
    b = B.Bench(); assert b.cal.max() <= pd.Timestamp('2023-12-29')
    # --- model T: reproduce the training-year result, then fit the final model
    pw, wcols = with_wavelets(b.p14, b.D, b.cal)
    import stage15_others as O
    fr_o = {s: f.drop(columns=['wv_trend_up']) for s, f in {s: f for s, f in _others_frames(b, O).items()}.items()}
    for s in L.STOCKS:
        pd.testing.assert_frame_equal(fr_o[s], wavelet_frames(b.D, b.cal)[s], check_names=False)
    q = B.oof_gbm(b, b.feats + wcols, extra=pw[wcols])
    cfg = dict(fam='F1', q=Q, T=T, stop=STOP, hold=HOLD, buys='close+next1000')
    rT = b.evaluate('T15', B.by_stock(q), family=[cfg], verbose=False, reference=False)
    vT = list(rT.values())[0]
    recorded = json.load(open(f'{RES}/stage15_wavelet.json'))['settings']['WVX'][json.dumps(cfg, sort_keys=True)]
    assert (vT['n'], vT['G'], vT['WR'], vT['S'], vT['GM5']) == (recorded['n'], recorded['G'], recorded['WR'], recorded['S'], recorded['GM5']), (vT, recorded)
    print('model T reproduces the training-year result:', vT['n'], vT['G'], vT['WR'], vT['S'], vT['GM5'], vT['losing_months'], vT['worst_month'], flush=True)
    feats_T = b.feats + wcols; tr = final_rows(pw); mu = float(pw.loc[tr, f'fwd{H}'].mean())
    msT = P.fit_gbm(pw.loc[tr, feats_T], P.label(pw, H, mu)[tr])
    blobT = pickle.dumps(dict(name='T15_wavelet_campaign', setting=cfg, models=msT, feats=feats_T, mu=mu, train_last=str(pw.loc[tr, 'date'].max().date()),
                              oof_cnq=q[q.stock == 'CNQ'].set_index('date').pred.sort_index(), gate_passed=False, training_result=vT))
    open(f'{RES}/{NAMES["T15_wavelet_campaign"]}', 'wb').write(blobT)
    # --- model U: primary = model R's forecast; secondary = meta-label classifier
    p = b.p14
    tr = final_rows(p); mu_p = float(p.loc[tr, f'fwd{H}'].mean())
    msP = P.fit_gbm(p.loc[tr, b.feats], P.label(p, H, mu_p)[tr])
    import stage15_metalabel as M
    mres = json.load(open(f'{RES}/stage15_metalabel.json'))
    key = f'T{T}_s{STOP}_h{HOLD} m{MARGIN}'
    recU = mres['settings'][key][json.dumps(cfg, sort_keys=True)]
    # rebuild the out-of-fold secondary probabilities exactly as stage15_metalabel did
    ref = pd.concat([s_.rename('prim').to_frame().assign(stock=k) for k, s_ in b.ref.items()]).reset_index().rename(columns={'index': 'date'})
    ref['prim_rank'] = np.nan
    for k in L.STOCKS:
        m = ref.stock == k; ref.loc[m, 'prim_rank'] = b.rank((k, 'REF'), b.ref[k]).reindex(ref.loc[m, 'date']).values
    pp = p[['date', 'stock', 'valid'] + b.feats].merge(ref, on=['date', 'stock'], how='left'); featsU = b.feats + ['prim', 'prim_rank']
    lab = M.labels(b, T, STOP, HOLD); dd = pp.merge(lab, on=['date', 'stock'], how='inner')
    prob = []
    for y in P.VAL_YEARS:
        start = b.cal[b.cal.year == y][0]; trn = dd[dd.exit_date < start]; te = dd[dd.date.dt.year == y]
        ms = [lgb.LGBMClassifier(random_state=sd, **CLF).fit(trn[featsU], trn.y) for sd in P.SEEDS]
        prob.append(te[['date', 'stock']].assign(p=np.mean([m_.predict_proba(te[featsU])[:, 1] for m_ in ms], axis=0), base=float(trn.y.mean())))
    qq = pd.concat(prob)
    allow = {st: (g.p >= g.base + MARGIN).set_axis(g.date).to_dict() for st, g in qq.groupby('stock')}
    rU = b.evaluate('U15', b.ref, allow=allow, family=[cfg], verbose=False, reference=False); vU = list(rU.values())[0]
    assert (vU['n'], vU['G'], vU['WR'], vU['S'], vU['GM5']) == (recU['n'], recU['G'], recU['WR'], recU['S'], recU['GM5']), (vU, recU)
    print('model U reproduces the training-year result:', vU['n'], vU['G'], vU['WR'], vU['S'], vU['GM5'], vU['losing_months'], vU['worst_month'], flush=True)
    msS = [lgb.LGBMClassifier(random_state=sd, **CLF).fit(dd[featsU], dd.y) for sd in P.SEEDS]      # every trade closed by 2023-12-29
    base = float(dd.y.mean())
    blobU = pickle.dumps(dict(name='U15_meta_label_campaign', setting=cfg, primary_models=msP, primary_feats=b.feats, primary_mu=mu_p,
                              secondary_models=msS, secondary_feats=featsU, base_rate=base, margin=MARGIN, train_last=str(dd.exit_date.max().date()),
                              oof_primary_cnq=b.ref['CNQ'], gate_passed=False, training_result=vU))
    open(f'{RES}/{NAMES["U15_meta_label_campaign"]}', 'wb').write(blobU)
    shas = {n: hashlib.sha256(open(f'{RES}/{a}', 'rb').read()).hexdigest() for n, a in NAMES.items()}
    json.dump(dict(frozen_on=str(pd.Timestamp.now()), cutoff=cut, artefacts=NAMES, sha256=shas, gate_passed=False,
                   note="run at the owner's request without passing the Stage 15 gate", training_results=dict(T15=vT, U15=vU)),
              open(f'{RES}/stage15_frozen_manifest.json', 'w'), indent=1, default=str)
    print('frozen', {n: s_[:16] for n, s_ in shas.items()}, '| secondary base rate', round(base, 3), flush=True)


def _others_frames(b, O):
    """The wavelet frames exactly as stage15_others.wavelet built them (for the identity check)."""
    frames = {}
    for s in L.STOCKS:
        vol = O.lp(b, s).diff().rolling(20).std(); f = pd.DataFrame(index=b.cal)
        for x, tag in ((s, 's'), ('USO', 'uso'), ('XLE', 'xle')):
            p = O.lp(b, x); A = [p] + [p.rolling(2 ** j).mean() for j in range(1, 7)]
            for j in range(1, 7):
                f[f'wv_{tag}_d{j}'] = (A[j - 1] - A[j]) / vol
            if tag == 's':
                e = pd.concat([f[f'wv_s_d{j}'] ** 2 for j in range(1, 7)], axis=1).rolling(60).mean()
                f['wv_s_short_energy'] = e.iloc[:, :2].sum(axis=1) / e.sum(axis=1)
                f['wv_trend_up'] = (A[5] > A[6]).astype(float)
        frames[s] = f
    return frames


# ------------------------------------------------------------------ blind / dry / verify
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
    pw, wcols = with_wavelets(p14, D, cal)
    c = pw[pw.stock == 'CNQ'].set_index('date'); valid = c.valid.to_dict()
    tape = Tape(intr['CNQ'], D['CNQ']); cache = {}
    vd = [d for d in tape.days if valid.get(d, False) and W0 <= d <= W1]
    bench_t = campaign(tape, vd, cache); bench_by = bench_t.groupby(bench_t.entry_date.dt.year).ret.mean()
    out = {}
    for name, art in NAMES.items():
        blob = open(f'{RES}/{art}', 'rb').read(); sha = hashlib.sha256(blob).hexdigest(); fz = pickle.loads(blob)
        te = c[(c.index >= L.BLIND_START) & c.valid] if not dry else None
        if name == 'T15_wavelet_campaign':
            assert fz['feats'] == feats + wcols
            score = fz['oof_cnq'] if dry else pd.concat([fz['oof_cnq'], pd.Series(np.mean([m.predict(te[fz['feats']]) for m in fz['models']], axis=0), index=te.index)])
            rank = P.trailing_rank(score.sort_index()); allow = None
        else:
            assert fz['primary_feats'] == feats
            score = fz['oof_primary_cnq'] if dry else pd.concat([fz['oof_primary_cnq'], pd.Series(np.mean([m.predict(te[feats]) for m in fz['primary_models']], axis=0), index=te.index)])
            rank = P.trailing_rank(score.sort_index())
            X = c[feats].copy(); X['prim'] = score.reindex(c.index); X['prim_rank'] = rank.reindex(c.index)
            sel = X.index[(X.index >= W0) & (X.index <= W1)]
            pr = pd.Series(np.mean([m.predict_proba(X.loc[sel, fz['secondary_feats']])[:, 1] for m in fz['secondary_models']], axis=0), index=sel)
            allow = (pr >= fz['base_rate'] + fz['margin']).to_dict()
        days = signal_days(rank, valid, allow, W0, W1)
        t = campaign(tape, days, cache)
        per = year_stats(t, YRS, MAV); r = t.ret.values
        rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)] if len(r) else [np.nan]
        ev = sorted([(a, 1) for a in t.entry_date] + [(x, -1) for x in t.exit_date], key=lambda z: (z[0], -z[1])); cur = mx = 0
        for _, s_ in ev:
            cur += s_; mx = max(mx, cur)
        msum = t.groupby(t.entry_date.dt.strftime('%Y-%m')).ret.sum()
        excess = float(np.mean([x - bench_by[y] for x, y in zip(t.ret, t.entry_date.dt.year)])) if len(t) else None
        ic = score[(score.index >= W0) & (score.index <= W1)].corr(c[f'fwd{H}'].reindex(score.index)[(score.index >= W0) & (score.index <= W1)], method='spearman')
        st = dict(setting=fz['setting'], n=int(len(t)), signals=int(t.signal_day.nunique()), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1),
                  S=[per[y]['S'] for y in YRS], GM=[per[y]['GM'] for y in YRS], losing_months=[per[y]['losing_months'] for y in YRS],
                  worst_month=[per[y]['worst_month'] for y in YRS], per_year=per,
                  G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], median=round(float(np.median(r)), 3),
                  worst_trade=round(float(r.min()), 2), best_trade=round(float(r.max()), 2), exits=t.reason.value_counts().to_dict(),
                  net_after_1c=round(float(((t.pnl - 0.01) / t.entry_price * 100).mean()), 3), avg_days_held=round(float(t.days.mean()), 1),
                  excess_over_every_day=round(excess, 3) if excess is not None else None, no_skill_line_by_year={int(k): round(float(v), 3) for k, v in bench_by.items()},
                  max_open_at_once=int(mx), worst_month_total_pct=round(float(msum.min()), 1), forecast_rank_ic_20=round(float(ic), 3),
                  share_of_days_allowed=round(float(np.mean(list(allow.values()))), 3) if allow else None)
        payload = json.dumps(st, sort_keys=True, default=str)
        if dry:
            print('DRY', name, {k: st[k] for k in ('n', 'signals', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'exits', 'excess_over_every_day')}, flush=True); continue
        if verify:
            print('VERIFY', name, 'identical' if json.dumps(allres[name], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); continue
        allres[name] = json.loads(payload)
        log[name] = dict(frozen_artefact=art, frozen_sha256=sha, ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END],
                         blind_look_number=len(log) + 1, project_test_run_number=22 + len([k for k in log if k in NAMES]) + 1,
                         result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                         note="run at the owner's request (2026-12-02) without passing the Stage 15 gate")
        out[name] = t.assign(model=name)
        print(name, {k: st[k] for k in ('n', 'signals', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits',
                                       'excess_over_every_day', 'max_open_at_once', 'forecast_rank_ic_20', 'share_of_days_allowed')}, flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in per.items()}, flush=True)
    if out:
        json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
        t = pd.concat(out.values())
        t[['model', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'days']].to_csv(f'{RES}/stage15_blind_trades.csv', index=False)
        t.rename(columns={'model': 'method'})[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage15_blind_trades_LOCAL_ONLY.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'dry': lambda: run(dry=True), 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
