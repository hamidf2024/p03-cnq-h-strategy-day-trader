"""
Model BD (Stage 60): a time-series momentum sleeve in non-oil funds next to the CNQ engine. Training years only.

Field: cross-asset trend following. Moskowitz, Ooi & Pedersen (2012), "Time series momentum": an asset's own past
12-month (also 1-, 3-, 6-month) excess return predicts its next month in 58 futures and forwards across equities, bonds,
currencies and commodities; the strategy did best in extreme markets. Hurst, Ooi & Pedersen (2017) found the same
over a century. Model AR traded the same funds with forecasts built from oil data and found no skill. The loop's lesson
is that a second source of trades must not depend on oil; trend in a fund's OWN price is the best-documented signal that
does not.

Design (fixed before any result):
  CNQ engine: model Z (CNQ only, +3% / 15% / 60 sessions), or model AT (owner's middle design: CNQ + one refiner,
    second trade only at breakeven; the floor-safe engine).
  Fund sleeve: SPY, GLD and TLT. On the first trading day of each month, at the 15:50 decision price, a fund is bought at
    that day's close if its own return over the last L sessions (15:50 price against the close L sessions earlier) is
    positive. Exit: +3% target, stop S%, 60 sessions (5-minute bars, as every campaign).
  Months and scoring as every model (trades counted by entry month; $1,000 a trade).
Family (8): CNQ engine Z / AT  x  fund stop 5% / 10%  x  lookback L 63 / 126 sessions.
Gates as Stage 49, with: B = the funds' own trades make >= 1% a trade in every year; C = dropping any one fund leaves
  P(all four) above Z's; D = the other buy pattern (CNQ engine shifted, funds bought the next day at 10:00).
Trials: ledger + loop AH-BC (348) + BD (8).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
from stage13_two_buys import Tape
import stage51_engine_hedge as AV

FAMILY = [dict(engine=e, stop=s, L=lb) for e in ('Z', 'AT') for s in (5.0, 10.0) for lb in (63, 126)]
LOOP_TRIALS = 348
FUNDS = ['SPY', 'GLD', 'TLT']
COLS = ['stock', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason']


def fund_trades(tape, D, cfg, first, end, when='close'):
    days = [d for d in tape.days if first <= d <= end]
    firsts = {}
    for d in days:
        firsts.setdefault((d.year, d.month), d)
    rows = []
    for d in sorted(firsts.values()):
        i = tape.pos[d]
        if i < cfg['L']:
            continue
        mom = D.p_dec.get(d, np.nan) / D.close.get(tape.days[i - cfg['L']], np.nan) - 1
        if not (mom > 0):
            continue
        if when == 'close':
            ed, k = d, len(tape.bars[d][0]) - 1
        else:
            if i + 1 >= len(tape.days):
                continue
            ed = tape.days[i + 1]; k = tape.bar_index(ed, '10:00')
        xd, px, why, n, e = S25.walk(tape, ed, k, 3.0, cfg['stop'], False, False)
        rows.append(dict(signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why, mom=round(float(mom) * 100, 2)))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'mom'])


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    ex = AV.expert_trades(bench, add45, add48, 'base'); exs = AV.expert_trades(bench, add45, add48, 'shift')
    for k in ex:
        ex[k] = ex[k][(ex[k].entry_date >= first) & (ex[k].entry_date <= end)]; exs[k] = exs[k][(exs[k].entry_date >= first) & (exs[k].entry_date <= end)]
    fund = {}
    for s in FUNDS:
        intr = L.load_5min(s); D = L.daily(intr); fund[s] = (Tape(intr, D), D)
    print('funds loaded', {s: len(v[0].days) for s, v in fund.items()}, flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={},
               engines={k: dict(n=int(len(ex[k])), G=round(float(ex[k].ret.mean()), 3), p_all_four=GF.p_year_passes(monthly(ex[k], first, end))['p_all_four']) for k in ('Z', 'AT')})
    print('engines', out['engines'], flush=True); mats = {}

    def build(cfg, pattern='base', drop=None):
        e = (ex if pattern == 'base' else exs)[cfg['engine']]
        parts = [e[COLS]]
        for s in FUNDS:
            if s == drop:
                continue
            ft = fund_trades(fund[s][0], fund[s][1], cfg, first, end, 'close' if pattern == 'base' else 'next1000').assign(stock=s)
            parts.append(ft[COLS])
        t = pd.concat(parts, ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)

    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = build(cfg)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ft = t[t.stock.isin(FUNDS)]; byy = ft.groupby(ft.entry_date.dt.year).ret.mean()
        row['funds'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1), stops=int((g.reason == 'stop').sum()))
                        for s, g in ft.groupby('stock')}
        row['funds_by_year'] = {int(y): round(float(v), 3) for y, v in byy.items()}
        cm = t[~t.stock.isin(FUNDS)].groupby(t.entry_date.dt.strftime('%Y-%m')).ret.sum(); fm = ft.groupby(ft.entry_date.dt.strftime('%Y-%m')).ret.sum()
        both = pd.concat([cm, fm], axis=1).fillna(0.0); row['corr_engine_funds_monthly'] = round(float(both.corr().iloc[0, 1]), 3) if len(both) > 3 else None
        row['july_2021'] = round(float(mm.set_index('month').sum_gross_pct.get('2021-07', np.nan)), 2)
        loo = {s: GF.p_year_passes(monthly(build(cfg, drop=s), first, end))['p_all_four'] for s in FUNDS}; row['leave_one_out_p4'] = loo
        tsh = build(cfg, 'shift'); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"BD {key:44s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | funds {row['funds']} by yr {row['funds_by_year']} corr {row['corr_engine_funds_monthly']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage60_tsmom_sleeve.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
