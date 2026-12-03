"""
Runs 42-43: two more Stage 75 deep-learning settings, each run once on 2024-2026 at the owner's request
(2026-12-03: "also do the same thing on CC (real events, full objective) and CB (Deep SAD, group, session-1 close)").
Neither passed its training gate; both runs are logged with gate_passed = false. The owner chose the settings
because they held the -10% floor in every training year:
  CC75_soft_scorecard_real   CC (M3) {"menu": "base", "objective": "full", "train": "real+pseudo"}   training: floor held, +2.71%, P4 0.42
  CB75_contagion_mae_dsad    CB (M2) {"head": "deep_sad", "mask": "group", "points": "c2"}           training: floor held, July 2021 -2.1%, P4 0.53

Same procedure as runs 40-41 (src/stage76_dl_blind.py): frozen code and Stage 74 signal artefacts, training-trade
fingerprints, refits on schedule from data known before each refit (CB every half year; CC every January: 2024, 2025,
2026). CB's group masks are seeded per refit as in run 41. CC's base menu never uses fallback entries, so the
fallback search (which needs the training bench's rank tables) is skipped; that cannot change any decision.

Modes:  cut data (S13_CUTOFF=2023-12-29, after stage14_information_test.py)  freeze
        full data                                                         blind / verify
"""
import hashlib, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L
import stage75_dl_lib as DL, stage75_deep_designs as S75, stage74_rl_blind as S74, stage76_dl_blind as S76

RES = os.environ.get('S13_OUT', 'results/experiments')
ART = 'stage77_frozen_DL.pkl'; MAN = 'stage77_frozen_manifest.json'
MODELS = {
    'CC75_soft_scorecard_real': dict(family='CC', setting={"menu": "base", "objective": "full", "train": "real+pseudo"}),
    'CB75_contagion_mae_dsad': dict(family='CB', setting={"head": "deep_sad", "mask": "group", "points": "c2"}),
}
CODE = ['stage77_dl_blind2.py', 'stage76_dl_blind.py', 'stage75_dl_lib.py', 'stage75_deep_designs.py', 'stage74_rl_blind.py', 'stage72_report_designs.py']
EXTRA_YEARS = [pd.Timestamp(x) for x in ('2024-01-01', '2025-01-01', '2026-01-01')]
sha = S76.sha; key = S76.key; fingerprint = S76.fingerprint


class M3B(S75.M3):
    def fallbacks(self):
        return {'close+next1000': [], 'next1000+next1300': []}


def models(W):
    m3 = M3B(W); m2 = S76.M2S(W)
    mk3, dg3 = m3.make_fn()
    mk2, dg2, _ = S75.detection_make(W, 'CB', m2.score, S75.M2_FAMILY, lambda c: c['points'], lambda c: 0.04)
    return {'CC75_soft_scorecard_real': (mk3, dg3, m3), 'CB75_contagion_mae_dsad': (mk2, dg2, m2)}


def freeze():
    assert os.environ.get('S13_CUTOFF') == '2023-12-29'
    import stage30_lib as SL
    from stage24_accounting import monthly
    from gate_f import p_year_passes
    bench = SL.Bench30(); W = S76.World(bench); mk = models(W); end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    st75 = json.load(open('results/experiments/stage75_deep_designs.json')); fps, train = {}, {}
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000'); mm = monthly(t, first, end); rec = st75[m['family']]['settings'][key(m['setting'])]
        train[n] = dict(n=int(len(t)), G=round(float(t.ret.mean()), 3), p_all_four=p_year_passes(mm)['p_all_four'],
                        worst_month=[round(float(x), 2) for x in mm.assign(y=mm.month.str[:4]).groupby('y').sum_gross_pct.min().values],
                        stage75=dict(n=rec['n'], G=rec['G'], p_all_four=rec['p_year']['p_all_four'], worst_month=rec['worst_month']))
        fps[n] = fingerprint(t); S75.log('training result', n, train[n])
    pickle.dump(dict(fingerprints=fps, train_end={s: bench.b.end[s] for s in L.STOCKS}, models=MODELS, training=train), open(f'{RES}/{ART}', 'wb'))
    man = dict(frozen_on=str(pd.Timestamp.now(tz='UTC')), cutoff='2023-12-29', gate_passed=False, models=MODELS, training=train,
               note="runs at the owner's request (2026-12-03: CC real events full objective, CB Deep SAD group session-1 close) without passing the gate",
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
    DL.REFITS.extend(S76.EXTRA_REFITS); S75.YEAR_REFITS.extend(EXTRA_YEARS)
    W = S76.World(bench, last=pd.Timestamp(L.BLIND_END)); mk = models(W)
    W0, W1 = pd.Timestamp(L.BLIND_START), pd.Timestamp(L.BLIND_END); results, frames = {}, []
    for n, m in MODELS.items():
        t, _ = mk[n][0](m['setting'], 'CNQ', 'close+next1000')
        same = fingerprint(t, art['train_end']['CNQ']) == art['fingerprints'][n]
        assert same, f'{n}: training-year trades differ on the full data'
        st, tb = S74.score(t, W0, W1); st['training_trades_identical_on_full_data'] = same; st['signal_checks'] = checks; st['training'] = art['training'][n]
        if n.startswith('CB'):
            st['decisions'] = {k[1]: v for k, v in mk[n][1].items() if k[0] == key(m['setting']) and k[1] >= L.BLIND_START}
            st['model_exits'] = sum(v['exit'] is not None for v in st['decisions'].values())
        else:
            ev = [e for e in W.ev['close+next1000'] if e.s == 'CNQ' and e.sd >= W0]
            st['actions'] = {str(e.sd.date()): mk[n][2].choose(m['setting'], S75.year_refit(e.sd), e) for e in ev}
            st['action_counts'] = pd.Series(list(st['actions'].values())).value_counts().to_dict()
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
                      note="run at the owner's request (2026-12-03: owner-chosen floor-holding settings) without passing the gate")
        r = results[n]
        print(n, 'run', log[n]['project_test_run_number'], {k: r[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits')}, r['p_year'], r.get('model_exits'), r.get('action_counts'), flush=True)
        print('   by year', {y: (p_['n'], p_['G'], p_['WR'], p_['S'], p_['GM'], p_['losing_months'], p_['worst_month'], p_['total_pct']) for y, p_ in r['per_year'].items()}, flush=True)
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t = pd.concat(frames, ignore_index=True)
    t[['model', 'stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']].to_csv(f'{RES}/stage77_blind_trades.csv', index=False)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'freeze': freeze, 'blind': run, 'verify': lambda: run(verify=True)}.get(mode, lambda: print(__doc__))()
