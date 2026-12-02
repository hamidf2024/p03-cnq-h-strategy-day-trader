"""
Stage 23: forward test of the frozen models (plan in docs/20). The only clean evidence left: trades OPENED AFTER the
data end of the test (first forward session 2026-11-23), scored with the frozen artefacts, nothing changed.

How it works: each model's own blind code is re-used unchanged, in a separate working folder (results/forward/work)
that holds copies of the frozen artefacts and an empty run log, so the project's blind run log is never touched. The
predictions are rebuilt from 2024-01-02 exactly as in the blind runs (the trailing ranks need that history); only
trades whose entry date is on or after the forward start are kept. Trades still open at the data end are flagged
"open" and left out of the goal figures until they close.

Pre-registration (written once to results/forward/preregistration.json): the models and their artefact hashes, the
goals as they stand, the reporting rule (monthly figures, the bootstrap chance of a passing year from gate_f, a
binomial interval on the monthly pass rate) and the minimum horizon of 12 full months before any level counts.

Usage, after the owner refreshes the price files (python3 src/stage13_download_peer_oil_data.py all):
    python3 src/stage23_forward.py preregister      (once; refuses to overwrite)
    python3 src/stage23_forward.py score            (each month; appends to results/forward/forward_log.json)
    python3 src/stage23_forward.py check            (mechanics check on the existing data; writes nothing)
    python3 src/stage23_forward.py addendum         (Stage 35, once: adds the Stage 25b models; refuses to overwrite)
"""
import glob, hashlib, importlib, json, os, shutil, sys
import numpy as np, pandas as pd

ROOT = os.environ.get('S13_FORWARD_ROOT', 'results/forward')
EXP = 'results/experiments'
FORWARD_START = '2026-11-23'
MODELS = [  # id, module, call, artefact, trade file written by that module
    ('R9_one_a_month_stop15', 'stage13_peer_fusion', ('blind', 'stage13_frozen_R9.pkl'), 'stage13_frozen_R9.pkl', 'stage13_blind_trades.csv'),
    ('R8_peer_fusion_stop5', 'stage13_peer_fusion', ('blind', 'stage13_frozen_R8.pkl'), 'stage13_frozen_R8.pkl', 'stage13_blind_trades.csv'),
    ('R13_two_buys_stop15', 'stage13_two_buys', ('blind',), 'stage13_frozen_R13.pkl', 'stage13_round13_blind_trades.csv'),
    ('T15_wavelet_campaign', 'stage15_blind', ('run',), 'stage15_frozen_T15.pkl', 'stage15_blind_trades.csv'),
    ('U15_meta_label_campaign', 'stage15_blind', ('run',), 'stage15_frozen_U15.pkl', 'stage15_blind_trades.csv'),
    ('V16_sector_anchor', 'stage16_anchor', ('run_blind',), 'stage16_frozen_V16.json', 'stage16_blind_trades.csv'),
    ('Y20_lstm_campaign', 'stage20_blind', ('run',), 'stage20_frozen_Y20.pkl', 'stage20_blind_trades.csv'),
    ('Z20_regime_age_campaign', 'stage20_blind', ('run',), 'stage20_frozen_Z20.pkl', 'stage20_blind_trades.csv'),
    ('AA21_guarded_pyramid', 'stage21_blind', ('run',), 'stage21_frozen_AA21.pkl', 'stage21_blind_trades.csv'),
    # added by the Stage 35 addendum (frozen in Stage 25b on 2026-12-02, before any forward data was scored)
    ('AB25_vol_target_campaign', 'stage25b', ('run',), 'stage25b_frozen_manifest.json', 'stage25b_blind_trades.csv'),
    ('AC25_capped_daily', 'stage25b', ('run',), 'stage25b_frozen_manifest.json', 'stage25b_blind_trades.csv'),
    ('AD25_vol_sized', 'stage25b', ('run',), 'stage25b_frozen_manifest.json', 'stage25b_blind_trades.csv'),
]
ADDENDUM = ('AB25_vol_target_campaign', 'AC25_capped_daily', 'AD25_vol_sized')
HOLD = {'R8_peer_fusion_stop5': 5, 'V16_sector_anchor': 10, 'AC25_capped_daily': 10}            # others: 60 sessions


def sha(f):
    return hashlib.sha256(open(f, 'rb').read()).hexdigest()


def preregister():
    os.makedirs(ROOT, exist_ok=True); f = f'{ROOT}/preregistration.json'
    if os.path.exists(f):
        sys.exit('Refused: the forward test is already pre-registered; it must not be changed.')
    reg = dict(registered_on=str(pd.Timestamp.now(tz='UTC')), forward_start=FORWARD_START, minimum_horizon_months=12,
               models=[dict(id=m, artefact=a, sha256=sha(f'{EXP}/{a}')) for m, _, _, a, _ in MODELS],
               earlier_freeze='results/experiments/forward_test_manifest.json (M, O, L and the forward-only combination, 2026-11-23)',
               goals='G >= 1% per trade; WR >= 50%; S 8 of 12 months with average trade > 1%; GM 8 of 12 months summing to >= 5% with at most two losing months, each >= -10% (owner rules as of 2026-12-02)',
               reporting='monthly per model: trades, G, WR, month total, month average; cumulative: bootstrap P(year passes all four) with gate_f.p_year_passes, binomial 90% interval of the share of months meeting S and GM, losing months; open trades listed separately',
               rule='no model may be changed, re-selected or re-tuned on forward data; a model whose forward win rate falls below its break-even win rate after 24 closed trades is flagged as falsified')
    json.dump(reg, open(f, 'w'), indent=1); print('pre-registered', len(MODELS), 'models')


def addendum():
    """Stage 35: final freeze. Adds the three Stage 25b models to the forward test without touching the original record."""
    f = f'{ROOT}/preregistration_addendum_stage35.json'
    if os.path.exists(f):
        sys.exit('Refused: the Stage 35 addendum already exists; it must not be changed.')
    reg = json.load(open(f'{ROOT}/preregistration.json'))
    add = [dict(id=m, artefact=a, sha256=sha(f'{EXP}/{a}'), base_artefacts={'stage20_frozen_Z20.pkl': sha(f'{EXP}/stage20_frozen_Z20.pkl'), 'stage21_frozen_AA21.pkl': sha(f'{EXP}/stage21_frozen_AA21.pkl')})
           for m, _, _, a, _ in MODELS if m in ADDENDUM]
    out = dict(registered_on=str(pd.Timestamp.now(tz='UTC')), stage=35, forward_start=FORWARD_START, minimum_horizon_months=12,
               original_registration=dict(file='preregistration.json', registered_on=reg['registered_on'], sha256=sha(f'{ROOT}/preregistration.json')),
               added_models=add, final_frozen_set=[m for m, *_ in MODELS],
               note='Frozen in Stage 25b before any trade opened on or after the forward start had been scored. Stages 26-33 produced no model that passed its gate, so none is added. AD25 is scored per $1,000 of stake and breaks the 15% loss limit; it is followed but not ranked.',
               goals=reg['goals'], reporting=reg['reporting'], rule=reg['rule'])
    json.dump(out, open(f, 'w'), indent=1); print('addendum written:', [a['id'] for a in add])


def run_model(mid, module, call, art, tradefile, work, last_day):
    import s13_lib as L
    os.environ['S13_OUT'] = work
    for k in list(sys.modules):
        if k.startswith(('stage13_', 'stage14_', 'stage15_', 'stage16_', 'stage20_', 'stage21_', 'stage24_', 'stage25', 's13_lib')):
            del sys.modules[k]
    L = importlib.import_module('s13_lib'); L.BLIND_END = str(pd.Timestamp(last_day).date())
    mod = importlib.import_module(module)
    yrs = list(range(2024, pd.Timestamp(last_day).year + 1)); mons = {y: 12 for y in yrs}; mons[yrs[-1]] = pd.Timestamp(last_day).month
    for a in ('YEARS_BLIND', 'BLIND_YEARS'):
        if hasattr(mod, a):
            setattr(mod, a, yrs)
    for a in ('MONTHS_BLIND', 'BLIND_MONTHS'):
        if hasattr(mod, a):
            setattr(mod, a, mons)
    for f in glob.glob(f'{work}/stage13_BLIND_RUN_LOG.json') + glob.glob(f'{work}/stage13_blind_results.json') + glob.glob(f'{work}/*_blind_trades*.csv'):
        os.remove(f)
    if module == 'stage15_blind':                      # this module runs both of its models; keep only the asked one
        mod.NAMES = {mid: art}
    if module == 'stage20_blind':
        mod.NAMES = {mid: art}
    fn = getattr(mod, call[0])
    try:
        fn(*call[1:])
    except SystemExit as e:
        return None, str(e)
    t = pd.read_csv(f'{work}/{tradefile}', parse_dates=['entry_date', 'exit_date'])
    if 'model' in t.columns:
        t = t[t.model == mid]
    return t, None


def summarise(t, last_day, hold):
    t = t[t.entry_date >= FORWARD_START].copy()
    late = (t.exit_date >= pd.Timestamp(last_day)) & (t.reason == 'time')
    t['open'] = late & (t.days < hold) if 'days' in t.columns else late
    c = t[~t.open]
    m = c.groupby(c.entry_date.dt.strftime('%Y-%m')).agg(trades=('ret', 'size'), wins=('ret', lambda r: int((r > 0).sum())),
                                                          losses=('ret', lambda r: int((r < 0).sum())), sum_gross_pct=('ret', 'sum')).reset_index()
    m['avg_gross_pct_per_trade'] = m.sum_gross_pct / m.trades
    out = dict(closed=int(len(c)), open=int(t.open.sum()), G=round(float(c.ret.mean()), 3) if len(c) else None,
               WR=round(float((c.ret > 0).mean() * 100), 1) if len(c) else None, months=m.round(3).to_dict('records'))
    if len(m) >= 3:
        import gate_f as GF
        out['bootstrap_year'] = GF.p_year_passes(m)
    return out


def score(check=False):
    reg_f = f'{ROOT}/preregistration.json'
    if not check and not os.path.exists(reg_f):
        sys.exit('Pre-register first: python3 src/stage23_forward.py preregister')
    work = f'{ROOT}/work'; os.makedirs(work, exist_ok=True)
    for _, _, _, a, _ in MODELS:
        shutil.copy(f'{EXP}/{a}', work)
        assert sha(f'{work}/{a}') == sha(f'{EXP}/{a}')
    for extra in ('stage14_oof_predictions_LOCAL_ONLY.pkl', 'stage20_deep.json', 'stage20_others.json', 'stage21_pyramid_selection.json',
                  'stage15_wavelet.json', 'stage15_metalabel.json'):
        if os.path.exists(f'{EXP}/{extra}'):
            shutil.copy(f'{EXP}/{extra}', work)
    import s13_lib as L
    last_day = os.environ.get('S13_FORWARD_LAST', L.LAST_FULL_DAY)
    global FORWARD_START
    if check:
        FORWARD_START = os.environ.get('S13_CHECK_START', '2026-09-01')
    entry = dict(scored_on=str(pd.Timestamp.now(tz='UTC')), forward_start=FORWARD_START, data_last_day=last_day, mechanics_check=check, models={})
    only = [m for m in os.environ.get('S13_FORWARD_ONLY', '').split(',') if m]
    for mid, module, call, art, tf in MODELS:
        if only and mid not in only:
            continue
        t, err = run_model(mid, module, call, art, tf, work, last_day)
        entry['models'][mid] = dict(error=err) if t is None else summarise(t, last_day, HOLD.get(mid, 60))
        print(mid, entry['models'][mid] if t is None else {k: entry['models'][mid][k] for k in ('closed', 'open', 'G', 'WR')}, flush=True)
    if check:
        print('mechanics check only; nothing written'); return
    lf = f'{ROOT}/forward_log.json'; log = json.load(open(lf)) if os.path.exists(lf) else []
    log.append(entry); json.dump(log, open(lf, 'w'), indent=1, default=str)


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    {'preregister': preregister, 'addendum': addendum, 'score': score, 'check': lambda: score(check=True)}.get(mode, lambda: print(__doc__))()
