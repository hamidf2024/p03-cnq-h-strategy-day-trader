"""
Model BA (Stage 57): crash-risk-scaled number of open trades (negative skew and downside volatility). Training years only.

Field: econometrics of crash risk (Bianchi, De Polis & Petrella, "Taming momentum crashes": exposure scaled by a
time-varying negative-skew term on top of volatility; Daniel & Moskowitz 2016). Same engine as model AZ (Stage 56), but
the stress reading combines the two crash ingredients of the basket's daily returns:
  "skewdd": average of the trailing percentiles of (a) minus the 60-session skewness and (b) the 20-session downside
            semi-deviation;
  "skew":   the trailing percentile of minus the 60-session skewness alone.
Family (8): measure skewdd / skew  x  thresholds (0.50, 0.80) / (0.33, 0.67)  x  K_max 3 / 2.
Trials: ledger + loop AH-AZ (324) + BA (8).

Model AZ's description (Stage 56), reused:

Field: control / uncertainty-penalised trading (CAST, arXiv 2609.14205: the controller shrinks positions as forecast
uncertainty rises; without that penalty the NASDAQ basket's drawdown went from 11% to 81%) and volatility-managed
exposure (Barroso & Santa-Clara; Moreira & Muir). Here exposure is the number of $1,000 trades open at once, because
each trade is a fixed $1,000.

Design (fixed before any result):
  Candidate buys: model AQ's best setting (CNQ model Z + one buy a month in VLO, MPC, PSX; +3% / 15% / 60), taken in
  time order.
  Stress reading at the previous close: the trailing percentile (previous 250 sessions) of
    "basket": the 20-session realised volatility of the equal-weight CNQ + refiners daily return, or
    "cnq": CNQ's own 20-session realised volatility.
  Allowed open trades K: K_max when the percentile is below p_lo, 2 between p_lo and p_hi (1 if K_max = 2), 1 at or
    above p_hi. A candidate is bought only if fewer than K trades are open.
Family (8): measure basket / cnq  x  thresholds (p_lo, p_hi) (0.50, 0.80) / (0.33, 0.67)  x  K_max 3 / 2.
Gates as Stage 49 (trials: ledger + loop AH-AY (316) + AZ (8)).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FAMILY = [dict(measure=m, th=th, kmax=k) for m in ('skewdd', 'skew') for th in ((0.5, 0.8), (0.33, 0.67)) for k in (3, 2)]
LOOP_TRIALS = 324
REFINERS = ['VLO', 'MPC', 'PSX']; STOCKS4 = ['CNQ'] + REFINERS


def pct_rank(x, win=250):
    return x.rolling(win + 1, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)


def slots(t, stress, cfg, cal):
    prev = {d: cal[i - 1] for i, d in enumerate(cal) if i > 0}; lo, hi = cfg['th']
    t = t.sort_values(['entry_date', 'entry_time']).reset_index(drop=True); kept = []
    for i, c in t.iterrows():
        p = stress.get(prev.get(c.entry_date), np.nan)
        if np.isnan(p):
            K = cfg['kmax']
        else:
            K = cfg['kmax'] if p < lo else (1 if p >= hi else (2 if cfg['kmax'] == 3 else 1))
        n_open = sum(1 for k in kept if t.at[k, 'entry_date'] <= c.entry_date and t.at[k, 'exit_date'] >= c.entry_date)
        if n_open < K:
            kept.append(i)
    return t.loc[kept]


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
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=[{**c, 'th': list(c['th'])} for c in FAMILY], references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps({**cfg, 'th': list(cfg['th'])}, sort_keys=True); st = stress[cfg['measure']]
        t = slots(base, st, cfg, cal)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        kept_keys = set(zip(t.stock, t.entry_date, t.entry_time)); sk = base[[k not in kept_keys for k in zip(base.stock, base.entry_date, base.entry_time)]]
        row['skipped'] = dict(n=int(len(sk)), G=round(float(sk.ret.mean()), 3) if len(sk) else None)
        jd = [d for d in cal if d.year == 2021 and d.month == 7]; row['stress_july_2021_first_day'] = round(float(st.get(cal[cal.index(jd[0]) - 1], np.nan)), 3)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        loo = {s: GF.p_year_passes(monthly(slots(candidates('close+next1000', s), st, cfg, cal), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = slots(shift, st, cfg, cal); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"BA {key:52s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | skipped {row['skipped']} jul21 stress {row['stress_july_2021_first_day']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage57_crash_risk_slots.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
