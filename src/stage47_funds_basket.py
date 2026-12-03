"""
Model AR (Stage 47): CNQ plus non-energy funds (GLD, TLT, SPY, HYG). Training years only.

Owner's choice (2026-12-03): "data for non-energy stocks (GLD, TLT, SPY, HYG)" (data already on the Mac). Goals scored
the same way on the combined trade list (as confirmed for Stage 45).

Why: in model AQ (Stage 45) the refiners added good trades (+2.3% a trade) but their months moved with CNQ's
(correlation 0.76); in July 2021 four energy buys were stopped on one day (-57%). Gold, long Treasuries, the S&P 500
and high-yield bonds are driven by other things (rates, risk appetite, the dollar), so their bad months should
rarely coincide with an oil crash.

Design (fixed before any result):
  CNQ: model Z's campaign, unchanged (15% stop).
  Added funds: the same campaign on each fund with its OWN forecast: the same features and walk-forward method as
    model R, trained on the four funds together (peers = the other funds; oil and sector inputs identical) and its own
    price regime. These funds move much less than CNQ, so the family includes a target scaled to each fund's recent
    range: T = 1.25 x ATR20, clipped to 1.5-6% (the scaled target of Stage 25). Stop 15%, 60 sessions.
  Group "funds + refiners" adds model AQ's best refiner setting unchanged (VLO, MPC, PSX: one buy, no regime filter,
    +3%, 15%), from the five-symbol forecast of Stage 45.
  Family (32): group GLD+TLT+SPY+HYG / GLD+TLT / SPY+HYG / all four funds + refiners  x  fund engine two buys / one buy
    x  fund regime filter on / off  x  fund target +3% / scaled.
Gates (as Stage 45): A combined list each year (S and GM >= need + 1, <= 2 losing months, none below -10%, G >= 1.25%,
  WR >= 55%); B the funds' own trades G >= 1% every year; C dropping any one added symbol leaves P(all four) above Z's;
  D the other buy pattern level 1 on S and GM every year with G >= 1.0%; E P(all four) above Z's; F E against the
  better of Z and M, PBO <= 0.05, deflated Sharpe >= 0.95 (trials: ledger + loop AH-AQ (192) + AR (32)).
Modes: S13_STOCKS=GLD,TLT,SPY,HYG ... others (fund trades to S13_OUT) | default run with S47_FUNDS and S45_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FUNDS = ['GLD', 'TLT', 'SPY', 'HYG']; REFINERS = ['VLO', 'MPC', 'PSX']
GROUPS = {'funds4': FUNDS, 'gld_tlt': ['GLD', 'TLT'], 'spy_hyg': ['SPY', 'HYG'], 'funds4_refiners': FUNDS + REFINERS}
FAMILY = [dict(group=g, engine=e, regime=r, target=tg) for g in GROUPS for e in ('two', 'one') for r in (True, False) for tg in ('fix3', 'atr1.25')]
LOOP_TRIALS = 192
COLS = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']
BUYS = ('close+next1000', 'next1000+next1300')


def campaign(tape, days, target, engine, buys, atr):
    import stage25b as B
    t = B.campaign(tape, days, dict(target=target, stop='fix15', be=False, decay=False), atr, buys)
    if engine == 'one' and len(t):
        t = t.sort_values(['signal_day', 'entry_date', 'entry_time']).groupby('signal_day', as_index=False).head(1)
    return t


def others():
    assert set(L.STOCKS) == set(FUNDS), 'run with S13_STOCKS=GLD,TLT,SPY,HYG'
    import stage15_lib as S15, stage21_pyramid as AA
    b = S15.Bench(); ages = AA.regime(b); out = {}
    for s in FUNDS:
        atr = S25.atr20(b.tapes[s]); rk = b.rank((s, 'REF'), b.ref[s]); fwd = b.p14[b.p14.stock == s].set_index('date').fwd20; w = rk.index >= '2021-01-01'
        out[('ic', s)] = round(float(rk[w].corr(fwd.reindex(rk.index)[w], method='spearman')), 3)
        out[('atr_median', s)] = round(float(np.nanmedian(list(atr.values()))), 2)
        for rg in (True, False):
            days, first = b.signal_days(s, 'REF', b.ref[s], dict(fam='F1', q=0.5), (ages[s] >= 20).to_dict() if rg else None)
            for eng in ('two', 'one'):
                for tg in ('fix3', 'atr1.25'):
                    for buys in BUYS:
                        out[(s, rg, eng, tg, buys)] = campaign(b.tapes[s], days, tg, eng, buys, atr).assign(stock=s)[COLS]
        print(s, 'forecast IC', out[('ic', s)], '| median ATR20 %', out[('atr_median', s)], flush=True)
    pickle.dump(out, open(f"{os.environ['S13_OUT']}/stage47_fund_trades.pkl", 'wb'))       # returns and dates only


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]; days = bench.sig['CNQ'][0]
    fund = pickle.load(open(os.environ['S47_FUNDS'], 'rb')); ref = pickle.load(open(os.environ['S45_ADDED'], 'rb'))
    cnq = {buys: campaign(b.tapes['CNQ'], days, 'fix3', 'two', buys, bench.atr['CNQ']).assign(stock='CNQ')[COLS] for buys in BUYS}
    assert abs(cnq['close+next1000'].ret.mean() - bench.ZG) < 1e-3

    def basket(cfg, buys, drop=None):
        parts = [cnq[buys]]
        for s in GROUPS[cfg['group']]:
            if s == drop:
                continue
            parts.append(fund[(s, cfg['regime'], cfg['engine'], cfg['target'], buys)] if s in FUNDS else ref[(s, False, 'one', 15, buys)])
        t = pd.concat(parts, ignore_index=True)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].sort_values(['entry_date', 'entry_time']).reset_index(drop=True)

    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, fund_forecast_ic={s: fund[('ic', s)] for s in FUNDS},
               fund_median_atr20_pct={s: fund[('atr_median', s)] for s in FUNDS}, settings={})
    mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = basket(cfg, 'close+next1000')
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        tf = t[t.stock.isin(FUNDS)]; byy = tf.groupby(tf.entry_date.dt.year).ret.mean()
        row['funds'] = dict(n=int(len(tf)), G=round(float(tf.ret.mean()), 3) if len(tf) else None, WR=round(float((tf.ret > 0).mean() * 100), 1) if len(tf) else None,
                            G_by_year={int(y): round(float(v), 2) for y, v in byy.items()})
        row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')}
        mc = monthly(t[t.stock == 'CNQ'], first, end).set_index('month').sum_gross_pct
        row['corr_month_CNQ_vs_funds'] = round(float(mc.corr(monthly(tf, first, end).set_index('month').sum_gross_pct.reindex(mc.index).fillna(0))), 2) if len(tf) else None
        row['july_2021_total'] = round(float(t[t.entry_date.dt.to_period('M') == pd.Period('2021-07')].ret.sum()), 2)
        loo = {s: GF.p_year_passes(monthly(basket(cfg, 'close+next1000', drop=s), first, end))['p_all_four'] for s in GROUPS[cfg['group']]}
        row['leave_one_out_p4'] = loo
        tsh = basket(cfg, 'next1000+next1300'); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AR {key[:68]:68s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | funds G {row['funds']['G']} WR {row['funds']['WR']} {row['funds']['G_by_year']} corr {row['corr_month_CNQ_vs_funds']} jul21 {row['july_2021_total']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    out['closest'] = [dict(setting=k, **{x: r[x] for x in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'p_year', 'gate', 'funds', 'shift', 'dsr')})
                      for k, r in sorted(rows, key=lambda kr: (kr[1]['years_all_four'], kr[1]['p_year']['p_all_four'], kr[1]['G']), reverse=True)[:4]]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage47_funds_basket.json', out)


if __name__ == '__main__':
    {'others': others, 'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
