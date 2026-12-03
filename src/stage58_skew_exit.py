"""
Model BB (Stage 58): keep every buy, but use a smaller stop when crash risk (negative skew) is high. Training years only.

Field: crash-risk econometrics (as model BA: "Taming momentum crashes", Daniel & Moskowitz 2016) combined with
volatility-dependent stop placement. Model BA showed that skipping buys when skew is high protects the floor but
removes good trades; the buys it skipped were only slightly worse than the ones it kept. BB keeps all of model AQ's
buys and changes only the exit of the buys made in high-skew periods.

Design (fixed before any result):
  Candidate buys: model AQ's best setting (CNQ model Z + one buy a month in VLO, MPC, PSX; +3% / 15% / 60 sessions).
  Stress reading at the previous close (as BA): "skew" = trailing percentile (previous 250 sessions) of minus the
    60-session skewness of the equal-weight CNQ + refiners daily return; "skewdd" = its average with the percentile of
    the 20-session downside semi-deviation.
  If the reading is at least th, the buy is re-walked on the 5-minute bars with a stop of S_hi% (target +3%, 60
    sessions unchanged); otherwise it keeps the 15% stop. Re-walking with 15% reproduces every candidate exactly.
Family (8): measure skew / skewdd  x  th 0.50 / 0.67  x  S_hi 10% / 5%.
Gates as Stage 49. Trials: ledger + loop AH-BA (332) + BB (8).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FAMILY = [dict(measure=m, th=th, s_hi=sh) for m in ('skew', 'skewdd') for th in (0.5, 0.67) for sh in (10.0, 5.0)]
LOOP_TRIALS = 332
REFINERS = ['VLO', 'MPC', 'PSX']; STOCKS4 = ['CNQ'] + REFINERS


def pct_rank(x, win=250):
    return x.rolling(win + 1, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)


def rewalk(t, tapes, stress, cfg, cal):
    prev = {d: cal[i - 1] for i, d in enumerate(cal) if i > 0}; t = t.copy(); hi = []
    for i, c in t.iterrows():
        p = stress.get(prev.get(c.entry_date), np.nan)
        if np.isnan(p) or p < cfg['th']:
            hi.append(False); continue
        tp = tapes[c.stock]; d = c.entry_date; k = tp.bar_index(d, c.entry_time)
        xd, px, why, n, e = S25.walk(tp, d, k, 3.0, cfg['s_hi'], False, False)
        t.at[i, 'exit_date'] = pd.Timestamp(xd); t.at[i, 'ret'] = (px / e - 1) * 100; t.at[i, 'reason'] = why; hi.append(True)
    t['high'] = hi
    return t


def select():
    import stage30_lib as SL, stage25b as B
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    tapes = {'CNQ': b.tapes['CNQ'], **{s: add48[s]['tape'] for s in REFINERS}}
    closes = pd.DataFrame({s: pd.Series({d: float(tp.bars[d][4][-1]) for d in tp.days}) for s, tp in tapes.items()}).sort_index()[STOCKS4]
    lr = np.log(closes).diff()
    br = lr.mean(axis=1); ps = pct_rank(-br.rolling(60).skew()); pd_ = pct_rank(np.sqrt((br.clip(upper=0) ** 2).rolling(20).mean()))
    stress = {'skewdd': ((ps + pd_) / 2).to_dict(), 'skew': ps.to_dict()}
    cal = list(closes.index)
    zc = dict(target='fix3', stop='fix15', be=False, decay=False); cols = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']

    def candidates(buys, drop=None):
        z = B.campaign(b.tapes['CNQ'], bench.sig['CNQ'][0], zc, bench.atr['CNQ'], buys).assign(stock='CNQ')[cols]
        t = pd.concat([z] + [add45[(s, False, 'one', 15, buys)][cols] for s in REFINERS if s != drop], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)
    base = candidates('close+next1000'); shift = candidates('next1000+next1300')
    chk = rewalk(base, tapes, {d: 1.0 for d in cal}, dict(th=0.0, s_hi=15.0), cal)
    assert np.allclose(chk.ret.values, base.ret.values, atol=1e-9), 'rewalk does not reproduce the candidates'
    print('rewalk check ok', len(base), flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); st = stress[cfg['measure']]
        t = rewalk(base, tapes, st, cfg, cal)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        h = t[t.high]; hb = base[t.high.values]
        row['high_buys'] = dict(n=int(len(h)), G_new=round(float(h.ret.mean()), 3) if len(h) else None, G_with_15=round(float(hb.ret.mean()), 3) if len(hb) else None,
                                stops_new=int((h.reason == 'stop').sum()), stops_with_15=int((hb.reason == 'stop').sum()))
        row['july_2021'] = round(float(mm.set_index('month').sum_gross_pct.get('2021-07', np.nan)), 2)
        jd = [d for d in cal if d.year == 2021 and d.month == 7]; row['stress_july_2021_first_day'] = round(float(st.get(cal[cal.index(jd[0]) - 1], np.nan)), 3)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        loo = {s: GF.p_year_passes(monthly(rewalk(candidates('close+next1000', s), tapes, st, cfg, cal), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = rewalk(shift, tapes, st, cfg, cal); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"BB {key:48s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | high {row['high_buys']} jul21 stress {row['stress_july_2021_first_day']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage58_skew_exit.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
