"""
Stage 25: exits that adapt to volatility (plan in docs/20). Training years only (data cut at 2023-12-29).

Engine (unchanged, model Z's campaign): each month, the first day model R's 20-session forecast ranks in its top half
(trailing rank >= 0.5) while CNQ's price regime is at least 20 sessions old; $1,000 at that close and $1,000 at 10:00
the next session; 60-session time limit. Only the EXIT changes.

ATR20 = average daily range (high - low, as % of the close) over the 20 sessions up to the signal day (known at entry).

Pre-registered family (24 settings, fixed before any result):
  target     fixed +3% (Z) / 1.25 x ATR20 (clipped 1.5-6%) / 1.75 x ATR20 (clipped 2-8%)
  stop       fixed 15% (Z) / 2.5 x ATR20 clipped 3-5% (two stopped buys then lose at most about 10%: the goal-4 floor)
  breakeven  off / on (stop moves to entry once price reaches entry + 0.6 x target)
  decay      off / on (after 20 sessions the target falls to half, at least +1%)
Gates as Stage 15 with the -10% floor (A margin; B beats the same exit on every allowed day in every year; C the same
setting on the six stocks, each with its own forecast and regime filter, reaches level 1 on S and GM with the
losing-month rule in at least 14 of 18 stock-years at >= 1.0% a trade; D the other buy pattern (10:00 and 13:00 next
session) keeps level 1 on S and GM every year at >= 1.0%; E profit per trade above model Z's own exit on the same
months) plus Gate F (bootstrap chance of a passing year above the better of model Z's setting and model M's design on
the same months, PBO <= 0.05 across the 24, deflated Sharpe >= 0.95 with all trials counted).
"""
import json, os, sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage15_lib as S15, stage20_lib as TL, gate_f as GF
from stage24_accounting import monthly

TARGETS = {'fix3': None, 'atr1.25': (1.25, 1.5, 6.0), 'atr1.75': (1.75, 2.0, 8.0)}
STOPS = {'fix15': None, 'atr2.5': (2.5, 3.0, 5.0)}
FAMILY = [dict(target=t, stop=s, be=b, decay=dc) for t in TARGETS for s in STOPS for b in (False, True) for dc in (False, True)]
BUYS = {'close+next1000': [(0, 'close'), (1, '10:00')], 'next1000+next1300': [(1, '10:00'), (1, '13:00')]}
Q, HOLD, AGE, BE_AT, DECAY_AFTER = 0.5, 60, 20, 0.6, 20


def atr20(tape):
    rng = pd.Series({d: (tape.bars[d][2].max() - tape.bars[d][3].min()) / tape.bars[d][4][-1] * 100 for d in tape.days})
    return rng.rolling(20, min_periods=15).mean().to_dict()


def levels(cfg, atr):
    t = TARGETS[cfg['target']]; s = STOPS[cfg['stop']]
    T = 3.0 if t is None else float(np.clip(t[0] * atr, t[1], t[2]))
    st = 15.0 if s is None else float(np.clip(s[0] * atr, s[1], s[2]))
    return T, st


def walk(tape, day, k, T, st, be, decay):
    i = tape.pos[day]; e = float(tape.bars[day][4][k]); tp = e * (1 + T / 100); sl = e * (1 - st / 100)
    trig = e * (1 + BE_AT * T / 100); last = min(i + HOLD, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        if decay and j - i == DECAY_AFTER:
            tp = e * (1 + max(1.0, T / 2) / 100)
        for b in range(k + 1 if j == i else 0, len(o)):
            if l[b] <= sl:
                return d, min(o[b], sl), ('stop' if sl < e else 'breakeven'), j - i, e
            if h[b] >= tp:
                return d, max(o[b], tp), 'target', j - i, e
            if be and h[b] >= trig:
                sl = max(sl, e)
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time', last - i, e


def trades(bench, s, days, cfg, atr, buys='close+next1000'):
    tape = bench.tapes[s]; rows = []
    for sd in days:
        i = tape.pos[sd]; a = atr.get(sd, np.nan)
        if np.isnan(a):
            continue
        T, st = levels(cfg, a); seen = set()
        for off, when in BUYS[buys]:
            if i + off >= len(tape.days) - 1:
                continue
            d = tape.days[i + off]; k = tape.bar_index(d, when)
            if (d, k) in seen:
                continue
            seen.add((d, k)); xd, px, why, n, e = walk(tape, d, k, T, st, cfg['be'], cfg['decay'])
            rows.append(dict(signal_day=sd, entry_date=d, exit_date=xd, ret=(px / e - 1) * 100, reason=why, days=n, T=T, stop=st))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'days', 'T', 'stop'])


def score(bench, t, first, s='CNQ'):
    avail = bench.months_avail(first, bench.end[s]); per = bench.year_stats(t, avail)
    G = float(t.ret.mean()) if len(t) else np.nan; WR = float((t.ret > 0).mean() * 100) if len(t) else np.nan
    row = dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()],
               losing_months=[p['neg'] for p in per.values()], worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()],
               G_by_year=[p['G'] for p in per.values()])
    row['years_all_four'] = TL.years_all_four(row)
    return row, per


def l1_years(per):
    return sum(p['S'] >= p['need'] and p['gm_ok'] for p in per.values())


def select():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench()
    import stage21_pyramid as AA
    ages = AA.regime(bench); atr = {s: atr20(bench.tapes[s]) for s in L.STOCKS}
    allow = {s: (ages[s] >= AGE).to_dict() for s in L.STOCKS}
    base = dict(fam='F1', q=Q)
    sig = {s: bench.signal_days(s, 'REF', bench.ref[s], base, allow[s]) for s in L.STOCKS}
    print(f'ready ({time.time() - t0:.0f}s); CNQ signal days {len(sig["CNQ"][0])}', flush=True)
    led = json.load(open('results/experiments/stage22_validation.json'))
    n_trials = led['trials_total'] + 24 + len(FAMILY); var_sr = led['variance_of_monthly_sharpe_across_models']
    # references on the same months
    refs = {}
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, fm = bench.run('CNQ', 'REF', bench.ref['CNQ'], cfgM)
    refs['M design'] = dict(G=round(float(tm.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tm, fm, bench.end['CNQ'])))
    zc = dict(target='fix3', stop='fix15', be=False, decay=False)
    tz = trades(bench, 'CNQ', sig['CNQ'][0], zc, atr['CNQ'])
    refs['Z setting'] = dict(G=round(float(tz.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tz, sig['CNQ'][1], bench.end['CNQ'])))
    ref_p = max(v['p_year']['p_all_four'] for v in refs.values()); REF_G = refs['Z setting']['G']
    print('references', {k: (v['G'], v['p_year']['p_all_four']) for k, v in refs.items()}, flush=True)
    every = [d for d in bench.tapes['CNQ'].days if bench.valid['CNQ'].get(d, False) and sig['CNQ'][1] <= d <= bench.end['CNQ']]
    out = dict(cutoff=cut, family=FAMILY, references=refs, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        t = trades(bench, 'CNQ', sig['CNQ'][0], cfg, atr['CNQ']); row, per = score(bench, t, sig['CNQ'][1])
        mm = monthly(t, sig['CNQ'][1], bench.end['CNQ']); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr)
        row['mean_target'] = round(float(t['T'].mean()), 2); row['mean_stop'] = round(float(t['stop'].mean()), 2)
        row['exits'] = t.reason.value_counts().to_dict()
        te = trades(bench, 'CNQ', every, cfg, atr['CNQ']); by = te.groupby(te.entry_date.dt.year).ret.mean()
        ex = {y: (round(float(t[t.entry_date.dt.year == y].ret.mean() - by.get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None) for y in S15.YEARS}
        peers = {}
        for s in L.STOCKS:
            ts = trades(bench, s, sig[s][0], cfg, atr[s]); _, ps = score(bench, ts, sig[s][1], s)
            peers[s] = dict(l1_years=l1_years(ps), G=round(float(ts.ret.mean()), 3) if len(ts) else None)
        tsft = trades(bench, 'CNQ', sig['CNQ'][0], cfg, atr['CNQ'], 'next1000+next1300'); rs, pss = score(bench, tsft, sig['CNQ'][1])
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        B = all(v is not None and v > 0 for v in ex.values())
        C = bool(sum(v['l1_years'] for v in peers.values()) >= 14 and np.nanmean([v['G'] for v in peers.values() if v['G'] is not None]) >= 1.0)
        D = bool(l1_years(pss) == 3 and rs['G'] >= 1.0)
        E = bool(row['G'] > REF_G)
        row.update(excess_vs_every_day=ex, peers=peers, peer_l1_stock_years=sum(v['l1_years'] for v in peers.values()), shift=dict(G=rs['G'], l1_years=l1_years(pss)),
                   gate=dict(A=A, B=B, C=C, D=D, E=E))
        out['settings'][key] = row
        print(f"{cfg['target']:7s} {cfg['stop']:6s} be{int(cfg['be'])} dec{int(cfg['decay'])} | T {row['mean_target']} s {row['mean_stop']} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} "
              f"S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} need {row['need']} | yrs4 {row['years_all_four']} "
              f"P4 {row['p_year']['p_all_four']} P3 {row['p_year']['p_g_wr_s']} DSR {row['dsr']['dsr']} | peers {row['peer_l1_stock_years']}/18 shift {rs['G']:.2f}/{l1_years(pss)} | "
              f"{''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    mat = pd.DataFrame(mats).fillna(0)
    out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items()]
    for r in rows:
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
        out['settings'][json.dumps(r['cfg'], sort_keys=True)]['gate'] = r['gate']
    eff = {}
    for knob, off in (('target', 'fix3'), ('stop', 'fix15'), ('be', False), ('decay', False)):
        d = []
        for r in rows:
            if r['cfg'][knob] == off:
                continue
            tw = [x for x in rows if x['cfg'] == {**r['cfg'], knob: off}][0]
            d.append(dict(dG=r['G'] - tw['G'], dWR=r['WR'] - tw['WR'], dP4=r['p_year']['p_all_four'] - tw['p_year']['p_all_four'],
                          dP3=r['p_year']['p_g_wr_s'] - tw['p_year']['p_g_wr_s'], dneg=sum(r['losing_months']) - sum(tw['losing_months']),
                          dworst=min(r['worst_month']) - min(tw['worst_month']), dGM=sum(r['GM5']) - sum(tw['GM5'])))
        eff[knob] = {k: round(float(np.mean([x[k] for x in d])), 3) for k in d[0]}
    out['paired_effects'] = eff
    out['summary'] = dict(passes=sum(all(r['gate'][k] for k in 'ABCDEF') for r in rows), passes_A_to_E=sum(all(r['gate'][k] for k in 'ABCDE') for r in rows),
                          gate_A=sum(r['gate']['A'] for r in rows), floor_all_years=sum(min(r['worst_month']) >= -10 for r in rows),
                          most_years_all_four=max(r['years_all_four'] for r in rows), best_p_all_four=max(r['p_year']['p_all_four'] for r in rows),
                          reference_p_all_four=ref_p, pbo=out['pbo']['pbo'])
    out['closest'] = sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[:4]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('effects', eff); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage25_adaptive_exits.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
