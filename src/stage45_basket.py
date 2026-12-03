"""
Model AQ (Stage 45): a CNQ-based basket with pipelines and refiners. Training years only.

Owner's decision (2026-12-03): "you can consider several stocks, but CNQ base"; stocks: the data already on the Mac
(pipelines ENB, TRP; refiners VLO, MPC, PSX); the four goals scored the same way on the combined trade list (every
trade $1,000 from any stock; month total = sum of every trade opened that month; trades in different stocks may be
open at the same time; two buys of the same stock at the same moment count once).

Why: AH-AP showed CNQ gives about one high-quality trade a month (its first strong day), which model Z already takes.
Stage 19 showed that the other oil producers move with CNQ. Pipelines (fee-based) and refiners (crack spreads, often
helped by cheaper crude) are energy names whose months are driven by different things.

Design (fixed before any result):
  CNQ: model Z's campaign, unchanged: first strong day of the month (model R forecast, trailing rank >= 0.5; price
    regime >= 20 sessions), buys at the close and at 10:00 the next session, +3% target, stop S, 60 sessions.
  Added stocks: the same campaign on each added stock, with its OWN forecast: the same features and walk-forward
    method as model R, trained on the five added symbols together (each stock's "peers" = the other added symbols;
    oil and sector inputs identical), and its own price regime.
  Family (24): group pipelines (ENB, TRP) / refiners (VLO, MPC, PSX) / all five  x  added-stock engine two buys (Z) /
    one buy at the close  x  added-stock regime filter on / off  x  stop S for every trade (CNQ included) 15% / 10%.
Gates (training years 2021-2023):
  A  combined list, each year: S and GM >= need + 1, at most two losing months, none below -10%; G >= 1.25%, WR >= 55%
  B  the added stocks add, not dilute: their own trades have G >= 1% in every year
  C  no single added stock carries it: dropping any one added stock still leaves P(year passes all four) above Z's
  D  the other buy pattern (10:00 and 13:00 next session, every stock): level 1 on S and GM every year, G >= 1.0%
  E  P(year passes all four) (block bootstrap) above model Z's on the same months
  F  E against the better of model Z and model M, PBO <= 0.05 across the family, deflated Sharpe >= 0.95
     (trials: ledger + loop families AH-AP (168) + AQ (24))
Two processes (the panel builder works on one group of symbols at a time):
  S13_STOCKS=ENB,TRP,VLO,MPC,PSX ... stage45_basket.py others   -> trades of the added stocks (no prices) to S13_OUT
  (default six-stock run)          ... stage45_basket.py select   -> combines them with CNQ and scores
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

S25.STOPS['fix10'] = (0.0, 10.0, 10.0)                  # a fixed 10% stop through the same level function
GROUPS = {'pipelines': ['ENB', 'TRP'], 'refiners': ['VLO', 'MPC', 'PSX'], 'all5': ['ENB', 'TRP', 'VLO', 'MPC', 'PSX']}
ADDED = GROUPS['all5']
FAMILY = [dict(group=g, engine=e, regime=r, stop=s) for g in GROUPS for e in ('two', 'one') for r in (True, False) for s in (15, 10)]
LOOP_TRIALS = 168
COLS = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']


def zcfg(stop):
    return dict(target='fix3', stop='fix15' if stop == 15 else 'fix10', be=False, decay=False)


def campaign(b, sig_days, s, stop, engine, buys, atr):
    import stage25b as B
    t = B.campaign(b.tapes[s], sig_days, zcfg(stop), atr, buys)
    if engine == 'one' and len(t):
        t = t.sort_values(['signal_day', 'entry_date', 'entry_time']).groupby('signal_day', as_index=False).head(1)
    return t.assign(stock=s)


def others():
    """Process B: S13_STOCKS = the five added symbols. Writes their trades for every setting and buy pattern."""
    assert set(L.STOCKS) == set(ADDED), 'run with S13_STOCKS=ENB,TRP,VLO,MPC,PSX'
    import stage15_lib as S15, stage21_pyramid as AA
    b = S15.Bench(); ages = AA.regime(b); atr = {s: S25.atr20(b.tapes[s]) for s in L.STOCKS}
    out = {}
    for s in L.STOCKS:
        rk = b.rank((s, 'REF'), b.ref[s]); fwd = b.p14[b.p14.stock == s].set_index('date').fwd20
        w = rk.index >= '2021-01-01'
        ic = float(rk[w].corr(fwd.reindex(rk.index)[w], method='spearman'))
        for rg in (True, False):
            allow = (ages[s] >= 20).to_dict() if rg else None
            days, first = b.signal_days(s, 'REF', b.ref[s], dict(fam='F1', q=0.5), allow)
            for eng in ('two', 'one'):
                for st in (15, 10):
                    for buys in ('close+next1000', 'next1000+next1300'):
                        out[(s, rg, eng, st, buys)] = campaign(b, days, s, st, eng, buys, atr[s])[COLS]
        out[('ic', s)] = round(ic, 3); out[('end', s)] = b.end[s]
        print(s, 'forecast IC (20 sessions, 2021-2023)', round(ic, 3), flush=True)
    pickle.dump(out, open(f"{os.environ['S13_OUT']}/stage45_added_trades.pkl", 'wb'))       # trade returns and dates only, no prices


def select():
    """Process A: default six-stock run (CNQ = model Z exactly)."""
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]; days = bench.sig['CNQ'][0]
    add = pickle.load(open(os.environ['S45_ADDED'], 'rb'))
    cnq = {(st, buys): campaign(b, days, 'CNQ', st, 'two', buys, bench.atr['CNQ'])[COLS] for st in (15, 10) for buys in ('close+next1000', 'next1000+next1300')}
    assert abs(cnq[(15, 'close+next1000')].ret.mean() - bench.ZG) < 1e-3, 'CNQ part must be model Z exactly'

    def basket(cfg, buys, drop=None):
        parts = [cnq[(cfg['stop'], buys)]]
        for s in GROUPS[cfg['group']]:
            if s != drop:
                parts.append(add[(s, cfg['regime'], cfg['engine'], cfg['stop'], buys)])
        t = pd.concat(parts, ignore_index=True)
        t = t[(t.entry_date >= first) & (t.entry_date <= end)].sort_values(['entry_date', 'entry_time']).reset_index(drop=True)
        return t

    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, added_forecast_ic={s: add[('ic', s)] for s in ADDED}, settings={})
    mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = basket(cfg, 'close+next1000')
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        row['added'] = dict(n=int(len(ta)), G=round(float(ta.ret.mean()), 3) if len(ta) else None, WR=round(float((ta.ret > 0).mean() * 100), 1) if len(ta) else None,
                            G_by_year={int(y): round(float(v), 2) for y, v in byy.items()})
        row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')}
        mc = monthly(t[t.stock == 'CNQ'], first, end).set_index('month').sum_gross_pct; ma = monthly(ta, first, end).set_index('month').sum_gross_pct if len(ta) else None
        row['corr_month_CNQ_vs_added'] = round(float(mc.corr(ma.reindex(mc.index).fillna(0))), 2) if ma is not None else None
        loo = {s: GF.p_year_passes(monthly(basket(cfg, 'close+next1000', drop=s), first, end))['p_all_four'] for s in GROUPS[cfg['group']]}
        row['leave_one_out_p4'] = loo
        tsh = basket(cfg, 'next1000+next1300'); rsh, psh = S25.score(b, tsh, first)
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AQ {key[:66]:66s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | added G {row['added']['G']} {row['added']['G_by_year']} corr {row['corr_month_CNQ_vs_added']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    out['closest'] = [dict(setting=k, **{x: r[x] for x in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'p_year', 'gate', 'added', 'shift')})
                      for k, r in sorted(rows, key=lambda kr: (kr[1]['years_all_four'], kr[1]['p_year']['p_all_four'], kr[1]['G']), reverse=True)[:4]]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage45_basket.json', out)


if __name__ == '__main__':
    {'others': others, 'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
