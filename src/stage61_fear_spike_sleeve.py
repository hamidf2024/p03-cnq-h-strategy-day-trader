"""
Model BE (Stage 61): a "buy the fear spike" sleeve in SPY next to the CNQ engine. Training years only.

Field: volatility and investor fear. Whaley (2000) called the VIX the "investor fear gauge"; Giot (2005) and Banerjee,
Doran & Peterson (2007) found that high or sharply rising implied volatility is followed by ABOVE-average stock-index
returns over the next weeks (a risk premium paid for bearing fear). The signal comes from the volatility market, not oil,
and fires in different months from the oil-driven CNQ trades.

Design (fixed before any result):
  CNQ engine: model Z or model AT (as model BD).
  Fear signal at the 15:50 decision price: VIXY's 5-session return (15:50 price against the close 5 sessions earlier) is
    at or above the q quantile of its previous 250 close-to-close 5-session returns.
  Sleeve: when the signal fires and no SPY sleeve trade is open, SPY is bought at that day's close. Exit +3% target,
    stop S%, 60 sessions (5-minute bars).
Family (8): CNQ engine Z / AT  x  q 0.90 / 0.80  x  stop 5% / 10%.
Gates as Stage 49, with B = the sleeve's own trades make >= 1% a trade in every year; C = (one fund only) the sleeve
  alone must make >= 1% a trade with entry one day later; D = the other buy pattern (CNQ engine shifted, SPY bought the
  next day at 10:00).
Trials: ledger + loop AH-BD (356) + BE (8).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
from stage13_two_buys import Tape
import stage51_engine_hedge as AV

FAMILY = [dict(engine=e, q=q, stop=s) for e in ('Z', 'AT') for q in (0.9, 0.8) for s in (5.0, 10.0)]
LOOP_TRIALS = 356
COLS = ['stock', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason']


def fear_days(vt, VD, q, first, end):
    cl = VD.close; r5 = cl / cl.shift(5) - 1; days = list(VD.index); out = []
    for i, d in enumerate(days):
        if d < first or d > end or i < 260:
            continue
        hist = r5.iloc[i - 250:i].dropna()
        now = VD.p_dec.iloc[i] / cl.iloc[i - 5] - 1
        if len(hist) >= 200 and now >= hist.quantile(q):
            out.append(d)
    return out


def sleeve(tape, days, cfg, when='close'):
    rows, busy = [], None
    for d in days:
        if d not in tape.pos or (busy is not None and d <= busy):
            continue
        i = tape.pos[d]
        if when == 'close':
            ed, k = d, len(tape.bars[d][0]) - 1
        else:
            if i + 1 >= len(tape.days):
                continue
            ed = tape.days[i + 1]; k = tape.bar_index(ed, '10:00')
        xd, px, why, n, e = S25.walk(tape, ed, k, 3.0, cfg['stop'], False, False)
        rows.append(dict(signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why)); busy = xd
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason'])


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    ex = AV.expert_trades(bench, add45, add48, 'base'); exs = AV.expert_trades(bench, add45, add48, 'shift')
    for k in ex:
        ex[k] = ex[k][(ex[k].entry_date >= first) & (ex[k].entry_date <= end)]; exs[k] = exs[k][(exs[k].entry_date >= first) & (exs[k].entry_date <= end)]
    intr = L.load_5min('SPY'); SD = L.daily(intr); spy = Tape(intr, SD)
    vi = L.load_5min('VIXY'); VD = L.daily(vi)
    fd = {q: fear_days(None, VD, q, first, end) for q in (0.9, 0.8)}
    print('fear days', {q: len(v) for q, v in fd.items()}, flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={},
               engines={k: dict(n=int(len(ex[k])), G=round(float(ex[k].ret.mean()), 3), p_all_four=GF.p_year_passes(monthly(ex[k], first, end))['p_all_four']) for k in ('Z', 'AT')})
    print('engines', out['engines'], flush=True); mats = {}

    def build(cfg, pattern='base', drop=None):
        e = (ex if pattern == 'base' else exs)[cfg['engine']]
        ft = sleeve(spy, fd[cfg['q']], cfg, 'close' if pattern == 'base' else 'next1000').assign(stock='SPY')
        t = pd.concat([e[COLS], ft[COLS]], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)

    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = build(cfg)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ft = t[t.stock == 'SPY']; byy = ft.groupby(ft.entry_date.dt.year).ret.mean()
        row['funds'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1), stops=int((g.reason == 'stop').sum()))
                        for s, g in ft.groupby('stock')}
        row['funds_by_year'] = {int(y): round(float(v), 3) for y, v in byy.items()}
        cm = t[t.stock != 'SPY'].groupby(t.entry_date.dt.strftime('%Y-%m')).ret.sum(); fm = ft.groupby(ft.entry_date.dt.strftime('%Y-%m')).ret.sum()
        both = pd.concat([cm, fm], axis=1).fillna(0.0); row['corr_engine_funds_monthly'] = round(float(both.corr().iloc[0, 1]), 3) if len(both) > 3 else None
        row['july_2021'] = round(float(mm.set_index('month').sum_gross_pct.get('2021-07', np.nan)), 2)
        late = sleeve(spy, fd[cfg['q']], cfg, 'next1000'); row['sleeve_next_day'] = dict(n=int(len(late)), G=round(float(late.ret.mean()), 3) if len(late) else None)
        loo = {'sleeve_next_day_G': row['sleeve_next_day']['G']}; row['leave_one_out_p4'] = loo
        tsh = build(cfg, 'shift'); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool((row['sleeve_next_day']['G'] or 0) >= 1.0),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"BE {key:40s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | funds {row['funds']} by yr {row['funds_by_year']} corr {row['corr_engine_funds_monthly']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage61_fear_spike_sleeve.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
