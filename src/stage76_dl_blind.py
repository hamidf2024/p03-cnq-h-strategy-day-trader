"""
Runs 40-41: the two best deep-learning designs of Stage 75, each run once on 2024-2026 at the owner's request
(2026-12-03: "then do test on unseen year for top 2 of them and publish the results"). Neither passed its training
gate; both runs are logged with gate_passed = false.

Selection rule (fixed before any run, as for runs 37-39): the families ranked by their best training chance of a
passing year (P4); ties inside a family broken by profit per trade, then by family order:
  CG75_slide_prior_pfn  CG (M7) {"b": 0.04, "context": "plus_pseudo", "points": "c2c3", "rho": "uniform", "share": "x2"}  P4 0.645
  CB75_contagion_mae    CB (M2) {"head": "mahalanobis", "mask": "group", "points": "c2c3"}                             P4 0.628
CG's chosen setting made no exit on the training years (its trades equal model Z with 10% stops); the run shows whether
it acts on 2024-2026.

Frozen: this code and the code it imports (hashes), the two settings, the signal artefacts of Stage 74 (model Z's
forecast models stage20_frozen_Z20.pkl and the six stocks' 2020-2023 out-of-fold forecasts in stage74_frozen_RL.pkl),
and a fingerprint of every training trade. Both designs refit on schedule, as in training, from data known before
each refit: every half year (2024-01, 2024-07, ..., 2026-07). One change is recorded openly: CB's group masks drew from
numpy's unseeded global generator in Stage 75, so its training run was not exactly repeatable; here every refit seeds
it (year x 100 + month). The re-frozen training result of CB is logged next to Stage 75's.
Second change, approved by the owner after the first blind attempt crashed before scoring anything (nothing logged):
CG's context builder assumed at most 256 earlier real signals, which first happens in 2024. The fix keeps the 256 most
recent ones (the PFN was trained on contexts of 40-256 items). It cannot change any 2020-2023 decision; the training
trades are re-checked against the fingerprint.

Modes:  cut data (S13_CUTOFF=2023-12-29, after stage14_information_test.py)  freeze
        full data                                                         blind / verify
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L
import stage75_dl_lib as DL, stage75_deep_designs as S75, stage74_rl_blind as S74
from stage72_report_designs import frame

RES = os.environ.get('S13_OUT', 'results/experiments')
ART = 'stage76_frozen_DL.pkl'; MAN = 'stage76_frozen_manifest.json'
MODELS = {
    'CG75_slide_prior_pfn': dict(family='CG', setting={"b": 0.04, "context": "plus_pseudo", "points": "c2c3", "rho": "uniform", "share": "x2"}),
    'CB75_contagion_mae': dict(family='CB', setting={"head": "mahalanobis", "mask": "group", "points": "c2c3"}),
}
CODE = ['stage76_dl_blind.py', 'stage75_dl_lib.py', 'stage75_deep_designs.py', 'stage74_rl_blind.py', 'stage72_report_designs.py']
EXTRA_REFITS = [pd.Timestamp(x) for x in ('2024-01-01', '2024-07-01', '2025-01-01', '2025-07-01', '2026-01-01', '2026-07-01')]
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
key = lambda c: json.dumps(c, sort_keys=True)


class M2S(S75.M2):
    def fit(self, r, mask):
        if (r, mask) not in self.models:
            np.random.seed(int(r.year) * 100 + int(r.month))
        return super().fit(r, mask)


class World:
    """Stage 75's world restricted to what CB and CG need (no related symbols); real events may run to the data end."""
    def __init__(self, bench, last=None):
        self.bench = bench; self.D = D = DL.Data(bench, related=False); self.rel = []
        self.ev = {}
        for p in ('close+next1000', 'next1000+next1300'):
            ev = []
            for s in DL.PROD:
                for sd in bench.sig[s][0]:
                    if sd in D.pos and D.pos[sd] + 4 < D.T and (last is None or sd <= last):
                        e = DL.Entry(D, s, D.pos[sd], p, sd)
                        if e.ok:
                            ev.append(e)
            self.ev[p] = ev
        self.ps = DL.pseudo_entries(D, DL.PROD)
        self.act = {id(e): np.array([e.total(a) for a in DL.ACTIONS], np.float32) for e in self.ev['close+next1000'] + self.ev['next1000+next1300'] + self.ps}
        self.first = {s: bench.sig[s][1] for s in DL.PROD}
        S75.log('world', {p: len(v) for p, v in self.ev.items()}, 'pseudo', len(self.ps))

    good_dips = S75.World.good_dips


def models(W):
    m7 = S75.M7(W); m2 = M2S(W)
    mk7, dg7, _ = S75.detection_make(W, 'CG', m7.score, S75.M7_FAMILY, lambda c: c['points'], lambda c: c['b'])
    mk2, dg2, _ = S75.detection_make(W, 'CB', m2.score, S75.M2_FAMILY, lambda c: c['points'], lambda c: 0.04)
    return {'CG75_slide_prior_pfn': (mk7, dg7, m7), 'CB75_contagion_mae': (mk2, dg2, m2)}


def fingerprint(t, last=None):
    t = t.copy(); t['signal_day'] = pd.to_datetime(t.signal_day)
    if last is not None:
        t = t[t.signal_day <= last]
    return sorted((str(r.signal_day.date()), str(pd.Timestamp(r.entry_date).date()), str(r.entry_time), round(float(r.ret), 6)) for r in t.itertuples())


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage30_lib as SL
    from stage24_accounting import monthly
    from gate_f import p_year_passes
    bench = SL.Bench30(); W = World(bench); mk = models(W); end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    st75 = json.load(open('results/experiments/stage75_deep_designs.json')); fps, train = {}, {}
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000'); mm = monthly(t, first, end)
        rec = st75[m['family']]['settings'][key(m['setting'])]
        train[n] = dict(n=int(len(t)), G=round(float(t.ret.mean()), 3), p_all_four=p_year_passes(mm)['p_all_four'],
                        stage75=dict(n=rec['n'], G=rec['G'], p_all_four=rec['p_year']['p_all_four']))
        fps[n] = fingerprint(t); S75.log('training result', n, train[n])
    art74 = pickle.load(open('results/experiments/stage74_frozen_RL.pkl', 'rb'))
    pickle.dump(dict(fingerprints=fps, train_end={s: bench.b.end[s] for s in L.STOCKS}, models=MODELS, training=train), open(f'{RES}/{ART}', 'wb'))
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, models=MODELS, training=train,
               note="runs at the owner's request (2026-12-03: top 2 deep-learning designs on the unseen years) without passing the gate",
               artefacts={'z20': dict(file='stage20_frozen_Z20.pkl', sha256=sha('results/experiments/stage20_frozen_Z20.pkl')),
                          'signals_stage74': dict(file='stage74_frozen_RL.pkl', sha256=sha('results/experiments/stage74_frozen_RL.pkl')),
                          'frozen_dl': dict(file=ART, sha256=sha(f'{RES}/{ART}'))},
               code={f: sha(f'src/{f}') for f in CODE})
    json.dump(man, open(f'{RES}/{MAN}', 'w'), indent=1); S75.log('artefact + manifest written')


def run(verify=False):
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)); allres = json.load(open(resf)); done = [n for n in MODELS if n in log]
    if verify != bool(done) or (done and len(done) != len(MODELS)):
        sys.exit('Refused: these models have already had their one run on 2024-2026 (use verify).' if not verify else 'Nothing to verify.')
    man = json.load(open(f'{RES}/{MAN}'))
    for f, h in man['code'].items():
        assert sha(f'src/{f}') == h, f'code changed since freeze: {f}'
    for a in man['artefacts'].values():
        p = f"{RES}/{a['file']}" if a['file'] == ART else f"results/experiments/{a['file']}"
        assert sha(p) == a['sha256'], a['file']
    art = pickle.load(open(f'{RES}/{ART}', 'rb')); art74 = pickle.load(open('results/experiments/stage74_frozen_RL.pkl', 'rb'))
    zb = pickle.load(open('results/experiments/stage20_frozen_Z20.pkl', 'rb'))
    bench, checks = S74.full_bench(art74, zb); assert all(v['training_signals_identical'] for v in checks.values()), checks
    DL.REFITS.extend(EXTRA_REFITS)
    W = World(bench, last=pd.Timestamp(L.BLIND_END)); mk = models(W)
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END); results, frames = {}, []
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000')
        same = fingerprint(t, art['train_end']['CNQ']) == art['fingerprints'][n]
        assert same, f'{n}: training-year trades differ on the full data'
        st, tb = S74.score(t, W0, W1); st['training_trades_identical_on_full_data'] = same; st['signal_checks'] = checks
        st['decisions'] = {k[1]: v for k, v in mk[n][1].items() if k[0] == key(m['setting']) and k[1] >= L.BLIND_START}
        st['model_exits'] = sum(v['exit'] is not None for v in st['decisions'].values())
        if n == 'CG75_slide_prior_pfn':
            st['p_rho_above_0_3'] = {f'{k[1]}|{k[2]}': v for k, v in mk[n][2].rho_log.items() if k[0] == key(m['setting'])}
        st['training'] = art['training'][n]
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
                      note="run at the owner's request (2026-12-03: top 2 deep-learning designs) without passing the gate")
        r = results[n]
        print(n, 'run', log[n]['project_test_run_number'], {k: r[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'model_exits')}, r['p_year'], flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in r['per_year'].items()}, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t = pd.concat(frames, ignore_index=True)
    t[['model', 'stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage76_blind_trades.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
