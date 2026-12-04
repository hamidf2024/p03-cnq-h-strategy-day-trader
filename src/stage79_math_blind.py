"""
Runs 44-45: the two best mathematical designs of Stage 78 (by the training chance of a passing year), each run once on
2024-2026 at the owner's request (2026-12-04: "now run test M3 and M6 on unseen years, then publish the results").
Neither passed its training gate; both runs are logged with gate_passed = false.

  DC78_signature_typicality  M3 (DC) {"b": 0.04, "depth": 2, "points": "c2c3"}   training P4 0.680, floor held every year
  DF78_coexceedance_hawkes   M6 (DF) {"k": 3, "q": 1.5, "rule": "delay"}        training P4 0.630, July 2021 -20%

Same procedure as runs 40-43 (src/stage76_dl_blind.py, src/stage77_dl_blind2.py):
  - frozen: this code and the code it imports (hashes), the two settings, the signal artefacts of Stage 74 (model Z's
    forecast models stage20_frozen_Z20.pkl and the six stocks' 2020-2023 out-of-fold forecasts in stage74_frozen_RL.pkl)
    and a fingerprint of every training trade that was closed before the data cut;
  - both designs refit on schedule from data and outcomes known before each refit: every half year (2024-01, 2024-07,
    ..., 2026-07), exactly as in training (signature library and good-dip threshold; Hawkes fit and threshold);
  - real signal events may run to the data end (entry day + 4 sessions inside the data), as in runs 40-43; on the cut
    data this adds late-2023 events whose trades are cut at the data end, so the fingerprint uses closed trades only.
Run on the owner's Mac (GPU for signatures). Writes the priced trade list only to data/raw (git-ignored, local only).
Change recorded openly, approved by the owner: the first blind attempt stopped at the training-trade fingerprint check
before anything was scored or logged. Cause: World79 cached each event's outcome by object id and skipped events whose id
was already in the cache; ids of the freed Stage 78 events were reused, so some good-dip labels belonged to other events.
The cache is now always recomputed; the designs are unchanged; everything was re-frozen on the cut data.

Modes:  cut data (S13_CUTOFF=2023-12-29, S13_OUT with the cut Stage 14 forecasts)  freeze
        full data                                                               blind / verify
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L
import stage75_dl_lib as DL, stage75_deep_designs as S75, stage74_rl_blind as S74, stage76_dl_blind as S76
import stage78_math_lib as ML, stage78_math_designs as S78
from stage75_dl_lib import PROD

EXP = 'results/experiments'                      # frozen artefact, manifest, logs and results (no prices)
ART = 'stage79_frozen_MATH.pkl'; MAN = 'stage79_frozen_manifest.json'
MODELS = {
    'DC78_signature_typicality': dict(family='DC', setting={"b": 0.04, "depth": 2, "points": "c2c3"}),
    'DF78_coexceedance_hawkes': dict(family='DF', setting={"k": 3, "q": 1.5, "rule": "delay"}),
}
CODE = ['stage79_math_blind.py', 'stage78_math_lib.py', 'stage78_math_designs.py', 'stage75_dl_lib.py', 'stage75_deep_designs.py',
        'stage74_rl_blind.py', 'stage76_dl_blind.py', 'stage72_report_designs.py']
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
key = lambda c: json.dumps(c, sort_keys=True)


class World79(ML.World78):
    """Stage 78's world with real events allowed to run to the data end, optionally up to a last signal day."""
    def __init__(self, bench, last=None):
        super().__init__(bench)
        D = self.D; self.ev = {}
        for p in ('close+next1000', 'next1000+next1300'):
            ev = []
            for s in PROD:
                for sd in bench.sig[s][0]:
                    if sd in D.pos and D.pos[sd] + 4 < D.T and (last is None or sd <= last):
                        e = DL.Entry(D, s, D.pos[sd], p, sd)
                        if e.ok:
                            ev.append(e)
            self.ev[p] = ev
        # always recompute: the Stage 78 events built by the parent are freed above, and Python can reuse their object ids
        # for the new events (the first blind attempt stopped at the fingerprint check because of this; nothing was scored)
        for e in self.ev['close+next1000'] + self.ev['next1000+next1300']:
            self.act[id(e)] = np.array([e.total(a) for a in DL.ACTIONS], np.float32)
        ML.log('world79 events', {p: len(v) for p, v in self.ev.items()})


def models(W):
    sig = S78.SigTypicality(W); cfg = MODELS['DC78_signature_typicality']['setting']
    mkC, dgC, _ = S75.detection_make(W, 'DC', sig.score, [cfg], lambda c: c['points'], lambda c: c['b'])
    hk = S78.HawkesGate(W)
    return {'DC78_signature_typicality': (mkC, dgC, sig), 'DF78_coexceedance_hawkes': (hk.make_fn(), hk.diag, hk)}


def fingerprint(t, last, closed_before):
    """Training trades (signal day <= last) that were closed before `closed_before` (the cut data's last day)."""
    t = t.copy(); t['signal_day'] = pd.to_datetime(t.signal_day); t['exit_date'] = pd.to_datetime(t.exit_date)
    t = t[(t.signal_day <= last) & (t.exit_date < closed_before)]
    return sorted((str(r.signal_day.date()), str(pd.Timestamp(r.entry_date).date()), str(r.entry_time), round(float(r.ret), 6)) for r in t.itertuples())


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage30_lib as SL
    from stage24_accounting import monthly
    from gate_f import p_year_passes
    bench = SL.Bench30(); W = World79(bench); mk = models(W); end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    st78 = json.load(open(f'{EXP}/stage78_math_designs.json')); fps, train = {}, {}
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000'); mm = monthly(t, first, end); rec = st78[m['family']]['settings'][key(m['setting'])]
        train[n] = dict(n=int(len(t)), G=round(float(t.ret.mean()), 3), p_all_four=p_year_passes(mm)['p_all_four'],
                        worst_month=[round(float(x), 2) for x in mm.assign(y=mm.month.str[:4]).groupby('y').sum_gross_pct.min().values],
                        stage78=dict(n=rec['n'], G=rec['G'], p_all_four=rec['p_year']['p_all_four'], worst_month=rec['worst_month']))
        fps[n] = fingerprint(t, end, end); ML.log('training result', n, train[n], 'closed trades fingerprinted', len(fps[n]))
    pickle.dump(dict(fingerprints=fps, train_end={s: bench.b.end[s] for s in L.STOCKS}, models=MODELS, training=train), open(f'{EXP}/{ART}', 'wb'))
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, models=MODELS, training=train,
               note="runs at the owner's request (2026-12-04: M3 and M6 of Stage 78 on the unseen years) without passing the gate",
               artefacts={'z20': dict(file='stage20_frozen_Z20.pkl', sha256=sha(f'{EXP}/stage20_frozen_Z20.pkl')),
                          'signals_stage74': dict(file='stage74_frozen_RL.pkl', sha256=sha(f'{EXP}/stage74_frozen_RL.pkl')),
                          'frozen_math': dict(file=ART, sha256=sha(f'{EXP}/{ART}'))},
               code={f: sha(f'src/{f}') for f in CODE})
    json.dump(man, open(f'{EXP}/{MAN}', 'w'), indent=1); ML.log('artefact + manifest written')


def run(verify=False):
    assert not os.environ.get('S13_CUTOFF'), 'needs the full data'
    logf = f'{EXP}/stage13_BLIND_RUN_LOG.json'; resf = f'{EXP}/stage13_blind_results.json'
    log = json.load(open(logf)); allres = json.load(open(resf)); done = [n for n in MODELS if n in log]
    if verify != bool(done) or (done and len(done) != len(MODELS)):
        sys.exit('Refused: these models have already had their one run on 2024-2026 (use verify).' if not verify else 'Nothing to verify.')
    man = json.load(open(f'{EXP}/{MAN}'))
    for f, h in man['code'].items():
        assert sha(f'src/{f}') == h, f'code changed since freeze: {f}'
    for a in man['artefacts'].values():
        assert sha(f"{EXP}/{a['file']}") == a['sha256'], a['file']
    art = pickle.load(open(f'{EXP}/{ART}', 'rb')); art74 = pickle.load(open(f'{EXP}/stage74_frozen_RL.pkl', 'rb'))
    zb = pickle.load(open(f'{EXP}/stage20_frozen_Z20.pkl', 'rb'))
    bench, checks = S74.full_bench(art74, zb); assert all(v['training_signals_identical'] for v in checks.values()), checks
    DL.REFITS.extend(S76.EXTRA_REFITS)
    W = World79(bench, last=pd.Timestamp(L.BLIND_END)); mk = models(W)
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END); results, frames = {}, []
    te = art['train_end']['CNQ']
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000')
        same = fingerprint(t, te, te) == art['fingerprints'][n]
        assert same, f'{n}: training-year trades differ on the full data'
        st, tb = S74.score(t, W0, W1); st['training_trades_identical_on_full_data'] = same; st['signal_checks'] = checks; st['training'] = art['training'][n]
        st['decisions'] = {k[1]: v for k, v in mk[n][1].items() if k[0] == key(m['setting']) and k[1] >= L.BLIND_START}
        if n.startswith('DC'):
            st['model_exits'] = sum(v['exit'] is not None for v in st['decisions'].values())
        else:
            st['stake2_withheld'] = sum(not v['stake2'] for v in st['decisions'].values()); st['stake2_delayed'] = sum(v['delayed'] is not None for v in st['decisions'].values())
            st['hawkes_refits'] = {f'{k[2].date()}': dict(mk[n][2].fits[k].par, branching=round(mk[n][2].fits[k].branching, 3)) for k in mk[n][2].fits if k[2] >= pd.Timestamp('2024-01-01')}
        results[n] = json.loads(json.dumps(st, sort_keys=True, default=str)); frames.append(tb.assign(model=n))
    if verify:
        for n in MODELS:
            print('VERIFY', n, 'identical' if json.dumps(allres[n], sort_keys=True, default=str) == json.dumps(results[n], sort_keys=True, default=str) else 'DIFFERENT', flush=True)
        return
    for n in MODELS:
        payload = json.dumps(results[n], sort_keys=True, default=str); allres[n] = results[n]
        log[n] = dict(frozen_manifest=MAN, frozen_sha256=sha(f'{EXP}/{MAN}'), ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END],
                      blind_look_number=len(log) + 1, project_test_run_number=max([v.get('project_test_run_number', 0) for v in log.values()] + [0]) + 1,
                      result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                      note="run at the owner's request (2026-12-04: M3 and M6 of Stage 78) without passing the gate")
        r = results[n]
        print(n, 'run', log[n]['project_test_run_number'], {k: r[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits')}, r['p_year'],
              r.get('model_exits'), r.get('stake2_withheld'), r.get('stake2_delayed'), flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in r['per_year'].items()}, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t = pd.concat(frames, ignore_index=True)
    t[['model', 'stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{EXP}/stage79_blind_trades.csv', index=False)
    pr = pd.DataFrame(dict(method=t.model, stock=t.stock, entry_date=pd.to_datetime(t.entry_date).dt.strftime('%Y-%m-%d'), entry_time=t.entry_time,
                           entry_price=t.entry_price, pnl=t.entry_price * t.ret / 100))
    pr.to_csv('data/raw/stage79_blind_trades_LOCAL_ONLY.csv', index=False)          # prices: local only (git-ignored)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
