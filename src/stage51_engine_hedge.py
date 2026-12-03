"""
Model AV (Stage 51): learning which engine to run each month (online learning / exponential weights). Training years only.

Field: reinforcement and online learning (owner, 2026-12-03: "... design and develop infinite RL ..."). Stage 20's RL
agents learned buy/sell actions from prices and did not beat the tree model. AV learns something smaller and better
posed: at the start of each month, which of four already-defined engines to run. The engines ("experts"):
  Z   model Z alone (CNQ, two buys, 15% stops)
  AQ  model AQ's best setting (CNQ model Z + one buy a month in VLO, MPC, PSX; 15% stops)     - many +5% months, broke the floor
  AT  model AT's best setting (two slots, breakeven 1.5%, one 10% budget)                      - held the floor
  AS  model AS's best setting (one slot across CNQ and refiners, loss budget)                   - held the floor
Each expert's month result = the sum of its trades opened that month (% of $1,000 per trade). A month's results are
used only once every trade opened in it (by every expert) has closed before the new month begins - nothing unknown
at the decision is used. Weights w_e = exp(eta x sum of the expert's past month scores); the month is run by the
expert with the highest weight (the default when no month is known yet: model Z).
  Month score "goal": +1 if the month made at least +5%, -2 if it lost more than 10%, 0 otherwise (the goal-4 rules)
  Month score "raw": the month's total / 10
Family (16): eta 0.5 / 2  x  score goal / raw  x  memory all known months / last 12 known months  x  experts all four /
  AQ + AT only.
Gates (as Stage 49): A combined list each year; B the refiners' own trades G >= 1% every year; C the same with the
  default expert AT instead of Z: P(all four) still above Z's; D the other buy pattern for every expert, level 1 on S
  and GM every year with G >= 1.0%; E P(all four) above Z's; F E against the better of Z and M, PBO <= 0.05, deflated
  Sharpe >= 0.95 (trials: ledger + loop AH-AU (264) + AV (16)).
Modes: process B (S13_STOCKS=ENB,TRP,VLO,MPC,PSX): run stage45_basket.py others and stage48_single_slot_basket.py export
  first; then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FAMILY = [dict(eta=e, score=sc, memory=m, experts=x) for e in (0.5, 2.0) for sc in ('goal', 'raw') for m in ('all', 12) for x in ('all4', 'AQ_AT')]
LOOP_TRIALS = 264
EXPERTS = {'all4': ['Z', 'AQ', 'AT', 'AS'], 'AQ_AT': ['AQ', 'AT']}
REFINERS = ['VLO', 'MPC', 'PSX']


def expert_trades(bench, add45, add48, pattern):
    import stage25b as B, stage48_single_slot_basket as AS, stage49_two_slot as AT
    b = bench.b; zc = dict(target='fix3', stop='fix15', be=False, decay=False)
    zb = 'close+next1000' if pattern == 'base' else 'next1000+next1300'
    z = B.campaign(b.tapes['CNQ'], bench.sig['CNQ'][0], zc, bench.atr['CNQ'], zb).assign(stock='CNQ')
    cols = ['stock', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason']
    aq = pd.concat([z[cols]] + [add45[(s, False, 'one', 15, zb)][cols] for s in REFINERS], ignore_index=True)
    one = 'close' if pattern == 'base' else 'next1000'
    at = AT.make_engine(bench, add48)(dict(B=1.5, start='any', T=3.0, lock=True), one)
    as_ = AS.make_engine(bench, add48)(dict(sources='refiners', start='any', T=3.0, lock=True), one)
    out = {}
    for k, t in (('Z', z), ('AQ', aq), ('AT', at), ('AS', as_)):
        t = t[cols].copy(); t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date); out[k] = t
    return out


def hedge(ex, cfg, months, default='Z'):
    names = EXPERTS[cfg['experts']]; dflt = default if default in names else names[0]
    res = {k: ex[k].groupby(ex[k].entry_date.dt.to_period('M')).ret.sum() for k in names}
    last_exit = pd.concat([ex[k][['entry_date', 'exit_date']] for k in names]).assign(m=lambda x: x.entry_date.dt.to_period('M')).groupby('m').exit_date.max()
    sc = (lambda o: 1.0 if o >= 5 else (-2.0 if o < -10 else 0.0)) if cfg['score'] == 'goal' else (lambda o: o / 10.0)
    chosen, parts = {}, []
    for m in months:
        start = m.start_time
        known = [k for k in months if k < m and (k not in last_exit.index or last_exit[k] < start)]
        if cfg['memory'] != 'all':
            known = known[-cfg['memory']:]
        if not known:
            pick = dflt
        else:
            tot = {e: sum(sc(float(res[e].get(k, 0.0))) for k in known) for e in names}
            w = {e: np.exp(cfg['eta'] * (v - max(tot.values()))) for e, v in tot.items()}
            pick = max(names, key=lambda e: (w[e], e == dflt))
        chosen[str(m)] = pick
        t = ex[pick]; parts.append(t[t.entry_date.dt.to_period('M') == m].assign(expert=pick))
    return pd.concat(parts, ignore_index=True), chosen


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    ex = expert_trades(bench, add45, add48, 'base'); exs = expert_trades(bench, add45, add48, 'shift')
    for k in ex:
        ex[k] = ex[k][(ex[k].entry_date >= first) & (ex[k].entry_date <= end)]; exs[k] = exs[k][(exs[k].entry_date >= first) & (exs[k].entry_date <= end)]
    months = list(pd.period_range(first, end, freq='M'))
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={},
               experts={k: dict(n=int(len(t)), G=round(float(t.ret.mean()), 3), p_all_four=GF.p_year_passes(monthly(t, first, end))['p_all_four']) for k, t in ex.items()})
    print('experts', out['experts'], flush=True); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, chosen = hedge(ex, cfg, months)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        row['chosen'] = chosen; row['months_by_expert'] = pd.Series(chosen).value_counts().to_dict()
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        t2, _ = hedge(ex, cfg, months, default='AT'); p_alt = GF.p_year_passes(monthly(t2, first, end))['p_all_four']; row['p4_default_AT'] = p_alt
        tsh, _ = hedge(exs, cfg, months); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(p_alt > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AV {key:66s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | months {row['months_by_expert']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage51_engine_hedge.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
