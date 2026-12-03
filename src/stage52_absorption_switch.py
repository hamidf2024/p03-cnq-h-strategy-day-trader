"""
Model AW (Stage 52): a market-fragility switch from random-matrix physics (the absorption ratio). Training years only.

Field: physics / maths (research map item 24: market-mode eigenvalue / absorption ratio). Model AV showed that
learning from finished months cannot avoid the first crash: a switch must act on information from BEFORE the crash.
The absorption ratio (Kritzman, Li, Page & Rigobon 2011) measures how much of the co-movement of many assets is
"absorbed" by a few common factors; markets are fragile (shocks spread to everything) when it is high or rising fast.

Measure (causal, computed at each close from the 26 local symbols' daily close-to-close returns):
  AR_t = share of the variance of the correlation matrix of the last W sessions explained by its top 5 eigenvectors
  level: AR_t ; shift: (15-session mean of AR - 250-session mean of AR) / 250-session std of AR
  fragility percentile = trailing rank of the measure among the previous 250 sessions (today excluded)
Switch: before each month (reading at the close of the previous session), if the fragility percentile is at least q the month is run "safe",
  otherwise "bold". Bold = model AQ's best setting (CNQ model Z + one buy a month in each refiner, 15% stops).
  Safe = model AT's best setting (two slots, breakeven 1.5%, one 10% budget), or no new trade that month.
Family (16): window W 60 / 120 sessions  x  measure level / shift  x  threshold q 0.5 / 0.7  x  safe engine AT / none.
Gates as Stage 49 (A-F; B: the refiners' own trades G >= 1% every year; C: dropping any one refiner from the bold
  engine leaves P(all four) above Z's; trials: ledger + loop AH-AV (280) + AW (16)).
Run: process B as Stage 51 (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import glob, json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
import stage51_engine_hedge as AV

FAMILY = [dict(W=w, measure=m, q=q, safe=sf) for w in (60, 120) for m in ('level', 'shift') for q in (0.5, 0.7) for sf in ('AT', 'none')]
LOOP_TRIALS = 280
REFINERS = ['VLO', 'MPC', 'PSX']


def symbol_returns():
    syms = sorted({os.path.basename(f).split('_5min')[0] for f in glob.glob(f'{L.DATA}/*_5min_sip_*.csv')})
    cl = pd.DataFrame({s: L.daily(L.load_5min(s)).close for s in syms})
    return np.log(cl).diff().dropna(how='all')


def absorption(rets, W, k=5):
    out = {}
    vals = rets.values; idx = rets.index
    for i in range(W, len(idx) + 1):
        x = vals[i - W:i]; x = x[:, ~np.isnan(x).any(axis=0)]
        if x.shape[1] < 10:
            continue
        c = np.corrcoef(x, rowvar=False); ev = np.sort(np.linalg.eigvalsh(c))[::-1]
        out[idx[i - 1]] = float(ev[:k].sum() / ev.sum())
    return pd.Series(out)


def pct_rank(x, win=250):
    return x.rolling(win + 1, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    ex = AV.expert_trades(bench, add45, add48, 'base'); exs = AV.expert_trades(bench, add45, add48, 'shift')
    rets = symbol_returns(); print('symbols', rets.shape[1], 'days', len(rets), flush=True)
    frag = {}
    for W in (60, 120):
        ar = absorption(rets, W); sh = (ar.rolling(15).mean() - ar.rolling(250, min_periods=120).mean()) / ar.rolling(250, min_periods=120).std()
        frag[(W, 'level')] = pct_rank(ar); frag[(W, 'shift')] = pct_rank(sh.dropna())
    months = list(pd.period_range(first, end, freq='M')); cal = b.tapes['CNQ'].days
    first_day = {m: min(d for d in cal if d.to_period('M') == m) for m in months}
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}

    def build(e, cfg, drop=None):
        f = frag[(cfg['W'], cfg['measure'])]; parts, modes = [], {}
        for m in months:
            v = f[f.index < first_day[m]]                 # the reading at the close of the previous month's last session
            safe = bool(len(v) and not np.isnan(v.iloc[-1]) and v.iloc[-1] >= cfg['q'])
            modes[str(m)] = 'safe' if safe else 'bold'
            t = (e['AT'] if cfg['safe'] == 'AT' else e['AT'].iloc[0:0]) if safe else e['AQ']
            if drop and not safe:
                t = t[t.stock != drop]
            parts.append(t[t.entry_date.dt.to_period('M') == m])
        t = pd.concat(parts, ignore_index=True)
        return t[(t.entry_date >= first) & (t.entry_date <= end)], modes

    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, modes = build(ex, cfg)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        row['modes'] = modes; row['safe_months'] = sum(v == 'safe' for v in modes.values()); row['july_2021_mode'] = modes.get('2021-07')
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        loo = {s: GF.p_year_passes(monthly(build(ex, cfg, drop=s)[0], first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh, _ = build(exs, cfg); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AW {key:58s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | safe months {row['safe_months']} jul21 {row['july_2021_mode']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage52_absorption_switch.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
