"""
Model BC (Stage 59): month-level portfolio insurance (a CPPI-style kill switch) on the CNQ + refiners basket.
Training years only.

Field: portfolio insurance (constant-proportion portfolio insurance, Black & Jones 1987; Perold & Sharpe 1988) and
drawdown control (Grossman & Zhou 1993). These keep a portfolio above a floor by cutting exposure as the cushion above
the floor shrinks; with an all-or-nothing multiplier the rule becomes "close everything when the cushion is gone".
Here the floor is goal 4's -10% month. Models AX-BA tried to foresee the crash; BC does not forecast at all: it watches
the month's running total and acts when it gets close to the floor.

Design (fixed before any result):
  Candidate buys: model AQ's best setting (CNQ model Z + one buy a month in VLO, MPC, PSX; +3% / 15% / 60 sessions).
  Each month's buys form a group (by entry month, as goal 4 counts them). At the close of every 5-minute bar the
  group's running total = closed trades' results + open trades' marked results (bar close vs entry). If it is at or
  below -L, every open trade of that group is sold at that bar's close and no further buy is made in that month.
  "closed profit counts" yes: closed winners widen the cushion; no: only closed losses count.
Family (8): L 10 / 9 / 8 / 6  x  closed profit counts yes / no.
Gates as Stage 49. Trials: ledger + loop AH-BB (340) + BC (8).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FAMILY = [dict(L=lv, closed_profit=cp) for lv in (10.0, 9.0, 8.0, 6.0) for cp in (True, False)]
LOOP_TRIALS = 340
REFINERS = ['VLO', 'MPC', 'PSX']; STOCKS4 = ['CNQ'] + REFINERS
HOLD, TGT, STOP = 60, 3.0, 15.0


def path(tape, d, k, dord):
    """Marked result (%) at each bar close from the entry bar to the natural exit (+3% / 15% / 60), as S25.walk."""
    i = tape.pos[d]; e = float(tape.bars[d][4][k]); tp = e * (1 + TGT / 100); sl = e * (1 - STOP / 100)
    last = min(i + HOLD, len(tape.days) - 1); keys, vals = [], []
    for j in range(i, last + 1):
        dd = tape.days[j]; mins, o, h, l, c = tape.bars[dd]
        for b in range(k + 1 if j == i else 0, len(o)):
            key = dord[dd] * 10000 + int(mins[b])
            if l[b] <= sl:
                keys.append(key); vals.append((min(o[b], sl) / e - 1) * 100); return e, np.array(keys), np.array(vals), dd, 'stop'
            if h[b] >= tp:
                keys.append(key); vals.append((max(o[b], tp) / e - 1) * 100); return e, np.array(keys), np.array(vals), dd, 'target'
            keys.append(key); vals.append((c[b] / e - 1) * 100)
    return e, np.array(keys), np.array(vals), tape.days[last], 'time'


def insure(t, tapes, cfg, dord, days_of):
    """Apply the month kill switch to candidate trades t (with columns from candidates()). Returns kept / changed trades."""
    t = t.sort_values(['entry_date', 'entry_time']).reset_index(drop=True); out = []
    for m, g in t.groupby(t.entry_date.dt.strftime('%Y-%m'), sort=True):
        P = []
        for _, c in g.iterrows():
            tp = tapes[c.stock]; k = tp.bar_index(c.entry_date, c.entry_time)
            e, keys, vals, xd, why = path(tp, c.entry_date, k, dord)
            if len(keys) == 0:
                keys = np.array([dord[c.entry_date] * 10000 + int(tp.bars[c.entry_date][0][k])]); vals = np.array([0.0])
            start = dord[c.entry_date] * 10000 + int(tp.bars[c.entry_date][0][k])
            P.append((c, start, keys, vals, xd, why))
        grid = np.unique(np.concatenate([p[2] for p in P] + [np.array([p[1] for p in P])]))
        tot = np.zeros(len(grid)); cols = []
        for c, start, keys, vals, xd, why in P:
            idx = np.searchsorted(keys, grid, side='right') - 1
            v = np.where(idx >= 0, vals[np.clip(idx, 0, None)], 0.0); v[grid < start] = 0.0
            closed = grid >= keys[-1]
            if not cfg['closed_profit']:
                v = np.where(closed, np.minimum(v, 0.0), v)
            tot += v; cols.append((v, closed))
        hit = np.where(tot <= -cfg['L'] + 1e-9)[0]
        if len(hit) == 0:
            for c, start, keys, vals, xd, why in P:
                out.append(dict(c, exit_date=pd.Timestamp(xd), ret=float(vals[-1]), reason=why))
            continue
        tau = grid[hit[0]]; tday = days_of[tau // 10000]
        for c, start, keys, vals, xd, why in P:
            if start > tau:
                continue                                   # no new buy after the switch in this month
            if keys[-1] <= tau:
                out.append(dict(c, exit_date=pd.Timestamp(xd), ret=float(vals[-1]), reason=why))
            else:
                j = np.searchsorted(keys, tau, side='right') - 1
                out.append(dict(c, exit_date=pd.Timestamp(tday), ret=float(vals[j]) if j >= 0 else 0.0, reason='insured'))
    return pd.DataFrame(out, columns=list(t.columns)) if out else t.iloc[0:0].copy()


def select():
    import stage30_lib as SL, stage25b as B
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    tapes = {'CNQ': b.tapes['CNQ'], **{s: add48[s]['tape'] for s in REFINERS}}
    closes = pd.DataFrame({s: pd.Series({d: float(tp.bars[d][4][-1]) for d in tp.days}) for s, tp in tapes.items()}).sort_index()[STOCKS4]
    cal = list(closes.index)
    zc = dict(target='fix3', stop='fix15', be=False, decay=False); cols = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']

    def candidates(buys, drop=None):
        z = B.campaign(b.tapes['CNQ'], bench.sig['CNQ'][0], zc, bench.atr['CNQ'], buys).assign(stock='CNQ')[cols]
        t = pd.concat([z] + [add45[(s, False, 'one', 15, buys)][cols] for s in REFINERS if s != drop], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t[(t.entry_date >= first) & (t.entry_date <= end)].reset_index(drop=True)
    base = candidates('close+next1000'); shift = candidates('next1000+next1300')
    alld = sorted(set().union(*[set(tp.days) for tp in tapes.values()])); dord = {d: i for i, d in enumerate(alld)}; days_of = dict(enumerate(alld))
    chk = insure(base, tapes, dict(L=1e9, closed_profit=True), dord, days_of)
    b2 = base.sort_values(['entry_date', 'entry_time']).reset_index(drop=True)
    assert len(chk) == len(b2) and np.allclose(chk.ret.values, b2.ret.values, atol=1e-9), 'path does not reproduce the candidates'
    print('path check ok', len(base), flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        t = insure(base, tapes, cfg, dord, days_of)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ins = t[t.reason == 'insured']; row['insured'] = dict(n=int(len(ins)), G=round(float(ins.ret.mean()), 3) if len(ins) else None,
                                months=int(ins.entry_date.dt.strftime('%Y-%m').nunique()), dropped=int(len(base) - len(t)))
        row['july_2021'] = round(float(mm.set_index('month').sum_gross_pct.get('2021-07', np.nan)), 2)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        loo = {s: GF.p_year_passes(monthly(insure(candidates('close+next1000', s), tapes, cfg, dord, days_of), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = insure(shift, tapes, cfg, dord, days_of); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"BC {key:36s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | insured {row['insured']} jul21 {row['july_2021']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 4, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage59_month_insurance.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
