"""
Runs 37-39: the three best reinforcement-learning models, each run once on 2024-2026 at the owner's request
(2026-12-03: "choose top 3 RL models we gained so far and test them on unseen years and then publish results").
None passed its training gate; every run is logged with gate_passed = false.

Selection rule (fixed before any run): the RL models with their own trade rules, ranked by the training chance of a
passing year (P4, bootstrap on 2021-2023 months), best setting of each family:
  BM69_constrained_rl  BM (Stage 69) {"actions": "base", "eta": 0.5, "explore": 1.0}     P4 0.618  (all 4 base settings identical)
  BW73_esper_clone     BW (Stage 73) {"feats": "signal", "k": 4, "lam": 2.0}              P4 0.602
  BT73_scorecard_es    BT2 (Stage 73b) {"L": 30, "fam": "conditional", "fit": "q20"}      P4 0.586  (tie with structural L10 broken by profit per trade)
AV (exponential weights over engines, up to 0.67) is not counted: it chose model AQ, which already had its run (35).

What is frozen: this code and the code it imports (hashes), the three settings, model Z's forecast artefact
(stage20_frozen_Z20.pkl, pooled models trained to 2023), the six stocks' out-of-fold forecasts for 2020-2023 from the
cut-data bench (stage74_frozen_RL.pkl), BT2's rules for 2021-2023, and a fingerprint of every training trade.
The learners are online by design: BM updates its value and floor price, BW refits its clusters each month, BT2 refits
its rule each January, always from data and outcomes known before the decision. That continues in 2024-2026, exactly as
in training; no setting is changed.

Modes:
  cut data (S13_CUTOFF=2023-12-29, after stage14_information_test.py)   freeze   reproduce the 3 training results; artefact + manifest
  full data                                                            blind    rebuild signals from frozen forecasts; check the
                                                                                2021-2023 signals and trades are identical; score
                                                                                2024-2026 once and log runs 37-39
  full data                                                            verify   re-run and compare
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, gate_f as GF
from stage24_accounting import monthly
import stage73_latest_rl_designs as S73, stage73b_scorecard_es_event_sim as S73B, stage69_constrained_rl as S69
from stage72_report_designs import STK, frame

RES = os.environ.get('S13_OUT', 'results/experiments')
ART = 'stage74_frozen_RL.pkl'; MAN = 'stage74_frozen_manifest.json'
MODELS = {
    'BM69_constrained_rl': dict(family='BM', setting={"actions": "base", "eta": 0.5, "explore": 1.0}, src='stage69_constrained_rl.json'),
    'BW73_esper_clone': dict(family='BW', setting={"feats": "signal", "k": 4, "lam": 2.0}, src='stage73_latest_rl_designs.json'),
    'BT73_scorecard_es': dict(family='BT2', setting={"L": 30, "fam": "conditional", "fit": "q20"}, src='stage73b_scorecard_es_event_sim.json'),
}
YEARS_BLIND = [2024, 2025, 2026]; MONTHS_BLIND = {2024: 12, 2025: 12, 2026: 11}
CODE = ['stage74_rl_blind.py', 'stage73_latest_rl_designs.py', 'stage73b_scorecard_es_event_sim.py', 'stage72_report_designs.py',
        'stage69_constrained_rl.py', 'stage62_limit_entry.py', 'stage66_common_stop_dip.py']
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
key = lambda c: json.dumps(c, sort_keys=True)


# ---------------------------------------------------------------- the three models (identical logic to Stages 69/73)
def bm_trades(bench):
    make, _ = S69.make_fn(bench, S69.run_rcpo)
    t, _ = make(MODELS['BM69_constrained_rl']['setting'], 'CNQ', 'close+next1000')
    return t.drop(columns=['action', 'leg'])


def bw_trades(bench, bank):
    from sklearn.cluster import KMeans
    from sklearn.linear_model import LogisticRegression
    cfg = MODELS['BW73_esper_clone']['setting']; buys = 'close+next1000'; prof = set(S73.BW_MODES + S73.BV_LADDER); ev = []
    for s in STK:
        for sd in bank.days(s):
            tot = {p: sum(t['ret'] for t in bank.profile(s, sd, buys, p)) for p in prof}
            known = max(t['exit_date'] for p in prof for t in bank.profile(s, sd, buys, p))
            ev.append(dict(f0=bank.features(s, sd, 0), tot=tot, known=pd.Timestamp(known)))
    cache = {}

    def policy(month):
        if month in cache:
            return cache[month]
        tr = [e for e in ev if e['known'] < pd.Timestamp(month + '-01')]
        if len(tr) < 30:
            cache[month] = None; return None
        X = np.array([e['f0'] for e in tr]); mu, sdv = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sdv
        lab = KMeans(n_clusters=min(cfg['k'], len(tr) // 5), n_init=5, random_state=0).fit(Z).labels_; choice = {}
        for c in np.unique(lab):
            idx = np.where(lab == c)[0]; best, bscore = 'P1', -1e9
            for mo in S73.BW_MODES:
                tots = np.array([tr[i]['tot'][mo] for i in idx]); n = len(tots); p5 = (tots >= 5).mean(); pb = (tots < -10).mean()
                sc = (p5 - 1.645 * np.sqrt(p5 * (1 - p5) / n)) - cfg['lam'] * (pb + 1.645 * np.sqrt(max(pb * (1 - pb), 1 / n) / n))
                if sc > bscore:
                    best, bscore = mo, sc
            choice[c] = best
        y = np.array([S73.BW_MODES.index(choice[c]) for c in lab])
        pol = (lambda m: (lambda z: np.full(len(z), m)))(int(y[0])) if len(np.unique(y)) == 1 else LogisticRegression(max_iter=1000).fit(Z, y).predict
        cache[month] = (mu, sdv, pol); return cache[month]
    rows, modes = [], {}
    for sd in bank.days('CNQ'):
        Pq = policy(str(sd)[:7])
        mode = 'Z10' if Pq is None else S73.BW_MODES[int(Pq[2](((bank.features('CNQ', sd, 0) - Pq[0]) / Pq[1])[None, :])[0])]
        modes[str(pd.Timestamp(sd).date())] = mode; rows += bank.profile('CNQ', sd, buys, mode)
    return frame(rows), modes


def bt2_trades(bench, bank, theta):
    rows = []
    for sd in bank.days('CNQ'):
        rows += S73.bt_real(bank, 'CNQ', sd, 'close+next1000', theta[max(2021, pd.Timestamp(sd).year)])
    return frame(rows)


def bt2_fit(bank, year):
    pooled = sorted((s, pd.Timestamp(d)) for s in STK for d in bank.days(s))
    starts = [(s, d) for s, d in pooled if d < pd.Timestamp(f'{year}-01-01')]
    return S73B.optimize(bank.real.history(year), starts, MODELS['BT73_scorecard_es']['setting'], seed=year)


def fingerprint(t, last=None):
    t = t.copy(); t['signal_day'] = pd.to_datetime(t.signal_day)
    if last is not None:
        t = t[t.signal_day <= last]
    return sorted((str(r.signal_day.date()), str(pd.Timestamp(r.entry_date).date()), str(r.entry_time), round(float(r.ret), 6)) for r in t.itertuples())


# ---------------------------------------------------------------- freeze (cut data)
def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage30_lib as SL
    bench = SL.Bench30(); bank = S73.Bank(bench); first = bench.sig['CNQ'][1]; end = bench.b.end['CNQ']
    def rec(m):
        j = json.load(open(f"results/experiments/{m['src']}")); j = j.get(m['family'], j)
        return j['settings'][key(m['setting'])]
    recs = {n: rec(m) for n, m in MODELS.items()}
    theta_tr = {y: json.load(open('results/experiments/stage73b_scorecard_es_event_sim.json'))['BT2']['theta_by_year'][f"{key(MODELS['BT73_scorecard_es']['setting'])}|{y}"]['theta'] for y in (2021, 2022, 2023)}
    out = {'BM69_constrained_rl': bm_trades(bench), 'BW73_esper_clone': bw_trades(bench, bank)[0], 'BT73_scorecard_es': bt2_trades(bench, bank, theta_tr)}
    fps = {}
    for n, t in out.items():
        got = (len(t), round(float(t.ret.mean()), 3)); want = (recs[n]['n'], round(recs[n]['G'], 3))
        assert got == want, (n, got, want); fps[n] = fingerprint(t)
        print('training result reproduced:', n, got, flush=True)
    art = dict(oof={s: bench.b.ref[s] for s in L.STOCKS}, train_end={s: bench.b.end[s] for s in L.STOCKS},
               train_signals={s: [str(d.date()) for d in bench.sig[s][0]] for s in L.STOCKS}, bt2_theta_train=theta_tr, fingerprints=fps, models=MODELS)
    pickle.dump(art, open(f'{RES}/{ART}', 'wb'))
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, models=MODELS,
               note="runs at the owner's request (2026-12-03: 'choose top 3 RL models ... test them on unseen years') without passing the gate",
               artefacts={'cnq_and_peer_forecast_models_Z20': dict(file='stage20_frozen_Z20.pkl', sha256=sha('results/experiments/stage20_frozen_Z20.pkl')),
                          'frozen_rl': dict(file=ART, sha256=sha(f'{RES}/{ART}'))},
               code={f: sha(f'src/{f}') for f in CODE},
               training={n: dict(n=r['n'], G=r['G'], WR=r['WR'], GM5=r['GM5'], worst_month=r['worst_month'], p_all_four=r['p_year']['p_all_four']) for n, r in recs.items()})
    json.dump(man, open(f'{RES}/{MAN}', 'w'), indent=1); print('artefact + manifest written', flush=True)


# ---------------------------------------------------------------- full-data bench built from frozen forecasts
class _O:
    pass


def full_bench(art, fzZ):
    import stage14_lib as S14
    import stage20_blind as YB
    from stage13_two_buys import Tape
    assert not os.environ.get('S13_CUTOFF'), 'needs the full data'
    panel, D, intr = P.get_panel(); p14, new = S14.build_panel14(panel, D); feats = L.feature_names(panel) + new
    assert fzZ['primary_feats'] == feats and D['USO'].index.max() >= pd.Timestamp('2026-11-18')
    assert np.allclose(art['oof']['CNQ'].sort_index().values, fzZ['oof_primary_cnq'].sort_index().values)
    b = _O(); b.D = D; b.intr = intr; b.tapes = {s: Tape(intr[s], D[s]) for s in L.STOCKS}; W1 = pd.Timestamp(L.BLIND_END)
    b.end = {s: W1 for s in L.STOCKS}; bench = _O(); bench.b = b; bench.sig = {}; checks = {}
    for s in L.STOCKS:
        c = p14[p14.stock == s].set_index('date'); valid = panel[panel.stock == s].set_index('date').valid.to_dict()
        rows = ((p14.stock == s) & (p14.date >= L.BLIND_START) & p14.valid).values; idx = pd.DatetimeIndex(p14.date.values[rows])
        score = pd.concat([art['oof'][s], pd.Series(np.mean([m.predict(p14[rows][feats]) for m in fzZ['primary_models']], axis=0), index=idx)]).sort_index()
        rk = P.trailing_rank(score); age = YB.regime_age(c); allow = (age >= 20).to_dict(); tape = b.tapes[s]
        ok = [d for d, v in rk.items() if not np.isnan(v) and v >= 0.5 and valid.get(d, False) and d <= W1 and d in tape.pos and bool(allow.get(d, False))]
        m = {}
        for d in ok:
            m.setdefault((d.year, d.month), d)
        days = list(m.values()); bench.sig[s] = (days, rk.dropna().index[0])
        tr = [str(d.date()) for d in days if d <= art['train_end'][s]]
        checks[s] = dict(training_signals_identical=tr == art['train_signals'][s], n_train=len(tr), n_test=sum(d >= pd.Timestamp(L.BLIND_START) for d in days))
    return bench, checks


def score(t, W0, W1):
    import stage20_blind as YB
    t = t.copy(); t['entry_date'] = pd.to_datetime(t.entry_date); t = t[(t.entry_date >= W0) & (t.entry_date <= W1)].sort_values(['entry_date', 'entry_time']).reset_index(drop=True)
    per = YB.year_stats(t, YEARS_BLIND, MONTHS_BLIND); r = t.ret.values; rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
    mm = monthly(t, W0, W1)
    st = dict(n=int(len(t)), G=round(float(r.mean()), 3), WR=round(float((r > 0).mean() * 100), 1), S=[per[y]['S'] for y in YEARS_BLIND], GM=[per[y]['GM'] for y in YEARS_BLIND],
              losing_months=[per[y]['losing_months'] for y in YEARS_BLIND], worst_month=[per[y]['worst_month'] for y in YEARS_BLIND], per_year=per,
              G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)], worst_trade=round(float(r.min()), 2),
              exits=t.reason.value_counts().to_dict(), p_year=GF.p_year_passes(mm))
    return st, t


def run(verify=False):
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)); allres = json.load(open(resf))
    done = [n for n in MODELS if n in log]
    if verify != bool(done) or (done and len(done) != len(MODELS)):
        sys.exit('Refused: these models have already had their one run on 2024-2026 (use verify).' if not verify else 'Nothing to verify.')
    man = json.load(open(f'{RES}/{MAN}'))
    bb = open(f'{RES}/{ART}', 'rb').read(); assert hashlib.sha256(bb).hexdigest() == man['artefacts']['frozen_rl']['sha256']; art = pickle.loads(bb)
    zb = open('results/experiments/stage20_frozen_Z20.pkl', 'rb').read(); assert hashlib.sha256(zb).hexdigest() == man['artefacts']['cnq_and_peer_forecast_models_Z20']['sha256']
    for f, h in man['code'].items():
        assert sha(f'src/{f}') == h, f'code changed since freeze: {f}'
    bench, checks = full_bench(art, pickle.loads(zb)); bank = S73.Bank(bench)
    assert all(v['training_signals_identical'] for v in checks.values()), checks
    theta = dict(art['bt2_theta_train']); fits = {}
    for y in YEARS_BLIND:
        fits[y] = bt2_fit(bank, y); theta[y] = fits[y]['theta']
        print('BT2 rule for', y, fits[y], flush=True)
    bw_t, bw_modes = bw_trades(bench, bank)
    trades = {'BM69_constrained_rl': bm_trades(bench), 'BW73_esper_clone': bw_t, 'BT73_scorecard_es': bt2_trades(bench, bank, theta)}
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END); results, frames = {}, []
    for n, t in trades.items():
        same = fingerprint(t, art['train_end']['CNQ']) == art['fingerprints'][n]
        assert same, f'{n}: training-year trades differ on the full data'
        st, tb = score(t, W0, W1); st['training_trades_identical_on_full_data'] = same; st['signal_checks'] = checks
        if n == 'BW73_esper_clone':
            st['modes'] = {d: m for d, m in bw_modes.items() if d >= L.BLIND_START}; st['mode_counts'] = pd.Series(list(st['modes'].values())).value_counts().to_dict()
        if n == 'BT73_scorecard_es':
            st['rules_by_year'] = {str(y): fits[y] for y in YEARS_BLIND}
        if n == 'BM69_constrained_rl':
            ev, _ = S69.signal_actions(bench, 'CNQ', 'close+next1000'); ch, mus = S69.run_rcpo(ev, MODELS[n]['setting'])
            st['actions'] = {str(pd.Timestamp(d).date()): int(a) for d, a in ch.items() if pd.Timestamp(d) >= W0}; st['final_floor_price'] = mus[-1] if mus else None
        results[n] = json.loads(json.dumps(st, sort_keys=True, default=str)); frames.append(tb.assign(model=n))
    if verify:
        for n in MODELS:
            print('VERIFY', n, 'identical' if json.dumps(allres[n], sort_keys=True, default=str) == json.dumps(results[n], sort_keys=True, default=str) else 'DIFFERENT', flush=True)
        return
    for n in MODELS:
        payload = json.dumps(results[n], sort_keys=True, default=str); allres[n] = results[n]
        log[n] = dict(frozen_manifest=MAN, frozen_sha256=sha(f'{RES}/{MAN}'), ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END],
                      blind_look_number=len(log) + 1, project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                      result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                      note="run at the owner's request (2026-12-03: top 3 RL models) without passing the gate")
        r = results[n]
        print(n, 'run', log[n]['project_test_run_number'], {k: r[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits')}, r['p_year'], flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in r['per_year'].items()}, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t = pd.concat(frames, ignore_index=True)
    t[['model', 'stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage74_blind_trades.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
