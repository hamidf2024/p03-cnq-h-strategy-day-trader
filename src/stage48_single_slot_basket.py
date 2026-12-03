"""
Model AS (Stage 48): one trade at a time across CNQ and the refiners, with a monthly loss budget. Training years only.

Model AQ (CNQ + refiners) had the best training result of the project, and run 35 confirmed the extra +5% months on
2024-2026, but both broke goal 4's -10% floor the same way: several energy buys stopped in the same month (July 2021
in training; April and October 2024 on the test years). Model AI held the floor on CNQ alone with a loss budget, one
trade at a time, but found too few trades. AS combines them: the signals of several stocks feed ONE trade slot.

Engine (fixed before any result):
  - Candidates on a day: CNQ (model R forecast rank >= 0.5 and price regime >= 20 sessions, as in model Z) and each
    added stock (its Stage 45 forecast, rank >= 0.5, no regime filter, as in model AQ's best setting).
    Start rule "first": a stock is a candidate only on its first strong day of the month; "any": on any strong day.
  - If no trade is open, buy $1,000 of the candidate with the highest forecast rank (CNQ first on a tie) at the close.
  - Stop = min(15%, 10% + the month's closed profit); no buy with a stop under 3%; with the lock on, no new buy once
    the month's closed trades reach +5%; target T; time limit 60 sessions. Every buy counts in the month it is made.
  So at most one trade is open, and a month can lose about 10% at most (gaps aside).
Family (16): sources CNQ + refiners (VLO, MPC, PSX) / CNQ + refiners + pipelines (ENB, TRP)  x  start first / any
  x  target 3% / 3.5%  x  lock on / off.
Gates (as Stage 45): A combined list each year (S and GM >= need + 1, <= 2 losing months, none below -10%, G >= 1.25%,
  WR >= 55%); B the added stocks' own trades G >= 1% every year; C dropping any one added stock leaves P(all four)
  above Z's; D the other buy pattern (10:00 next session) level 1 on S and GM every year with G >= 1.0%; E P(all four)
  above Z's; F E against the better of Z and M, PBO <= 0.05, deflated Sharpe >= 0.95 (trials: ledger + loop AH-AR
  (224) + AS (16)).
Modes: S13_STOCKS=ENB,TRP,VLO,MPC,PSX ... export (ranks, validity and 5-minute paths of the added stocks to a scratch
  file, deleted after use) | default run with S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
from stage26_eia_engine import walk

ADDED5 = ['ENB', 'TRP', 'VLO', 'MPC', 'PSX']
SOURCES = {'refiners': ['VLO', 'MPC', 'PSX'], 'refiners_pipelines': ['VLO', 'MPC', 'PSX', 'ENB', 'TRP']}
FAMILY = [dict(sources=sc, start=st, T=T, lock=lk) for sc in SOURCES for st in ('first', 'any') for T in (3.0, 3.5) for lk in (True, False)]
LOOP_TRIALS = 224


def export():
    assert set(L.STOCKS) == set(ADDED5), 'run with S13_STOCKS=ENB,TRP,VLO,MPC,PSX'
    import stage15_lib as S15
    b = S15.Bench(); out = {}
    for s in ADDED5:
        out[s] = dict(rank=b.rank((s, 'REF'), b.ref[s]), valid=b.valid[s], tape=b.tapes[s], end=b.end[s])
    pickle.dump(out, open(os.environ['S48_OUT'], 'wb'))           # holds 5-minute paths: scratch only, deleted after use
    print('exported', list(out), flush=True)


def make_engine(bench, added):
    b = bench.b

    def strong_days(s):
        if s == 'CNQ':
            rk = b.rank(('CNQ', 'REF'), b.ref['CNQ']); valid = b.valid['CNQ']; ages = bench.ages['CNQ']; tape = b.tapes['CNQ']; end = b.end['CNQ']
            ok = lambda d, v: valid.get(d, False) and ages.get(d, 0) >= 20
        else:
            a = added[s]; rk = a['rank']; valid = a['valid']; tape = a['tape']; end = a['end']
            ok = lambda d, v: valid.get(d, False)
        days = {d: float(v) for d, v in rk.items() if not np.isnan(v) and v >= 0.5 and d <= end and d in tape.pos and ok(d, v)}
        first = {}
        for d in sorted(days):
            first.setdefault((d.year, d.month), d)
        return days, set(first.values()), tape

    cache = {}

    def make(cfg, buys, drop=None):
        names = ['CNQ'] + [s for s in SOURCES[cfg['sources']] if s != drop]
        for s in names:
            if s not in cache:
                cache[s] = strong_days(s)
        cal = b.tapes['CNQ'].days; end = b.end['CNQ']; rows, busy = [], None
        for d in cal:
            if d > end or (busy is not None and d <= busy):
                continue
            cands = []
            for s in names:
                days, firsts, tape = cache[s]
                if d in days and (cfg['start'] == 'any' or d in firsts):
                    cands.append((-days[d], names.index(s), s))
            if not cands:
                continue
            m = (d.year, d.month); closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)
            if cfg['lock'] and closed >= 5.0:
                continue
            st = min(15.0, 10.0 + closed)
            if st < 3.0:
                continue
            s = sorted(cands)[0][2]; tape = cache[s][2]; i = tape.pos[d]
            if buys == 'close':
                ed, k = d, len(tape.bars[d][0]) - 1
            else:
                if i + 1 >= len(tape.days) - 1:
                    continue
                ed = tape.days[i + 1]; k = tape.bar_index(ed, '10:00')
            xd, px, why, e = walk(tape, ed, k, cfg['T'], st, 60)
            rows.append(dict(stock=s, signal_day=d, entry_date=ed, exit_date=xd, ret=(px / e - 1) * 100, reason=why, stop=st)); busy = xd
        return pd.DataFrame(rows, columns=['stock', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'stop'])
    return make


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    added = pickle.load(open(os.environ['S48_ADDED'], 'rb')); make = make_engine(bench, added)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = make(cfg, 'close'); t = t[t.entry_date >= first]
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        row['per_month'] = round(len(t) / 32, 2); row['exits'] = t.reason.value_counts().to_dict()
        row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')}
        row['added_G_by_year'] = {int(y): round(float(v), 2) for y, v in byy.items()}
        loo = {s: GF.p_year_passes(monthly((lambda x: x[x.entry_date >= first])(make(cfg, 'close', drop=s)), first, end))['p_all_four'] for s in SOURCES[cfg['sources']]}
        row['leave_one_out_p4'] = loo
        tsh = make(cfg, 'next1000'); tsh = tsh[tsh.entry_date >= first]; rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AS {key[:64]:64s} | n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | {row['by_stock']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    out['closest'] = [dict(setting=k, **{x: r[x] for x in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'p_year', 'gate', 'by_stock', 'shift', 'dsr')})
                      for k, r in sorted(rows, key=lambda kr: (kr[1]['years_all_four'], kr[1]['p_year']['p_all_four'], kr[1]['G']), reverse=True)[:4]]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage48_single_slot_basket.json', out)


if __name__ == '__main__':
    {'export': export, 'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
