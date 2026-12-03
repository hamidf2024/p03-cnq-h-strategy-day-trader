"""
Model AX (Stage 54): a Monte-Carlo joint-tail gate on every new buy. Training years only.

Fields: risk management / conditional value-at-risk (CVaR-constrained trading, Alexander et al. arXiv 2109.14438;
conformal risk control, arXiv 2602.03903; the uncertainty-penalised controller of CAST, arXiv 2609.14205). Those papers
control the tail of the JOINT loss rather than each position's. Here the failure is exactly a joint tail: several
buys of CNQ and the refiners stopped in the same month (model AQ: July 2021 in training, April and October 2024 on the
test years).

Design (fixed before any result):
  Candidate buys: model AQ's best setting (CNQ model Z two buys + one buy a month in VLO, MPC, PSX; +3% / 15% / 60).
  Before each candidate buy (at its entry time), simulate the month it belongs to:
    - the month's trades already closed count at their actual result;
    - every open trade of the same month, plus the candidate, is valued from its current return (close of the
      previous session vs its entry) along N = 2,000 joint paths of the next H sessions, drawn by stationary block
      bootstrap (mean block 5) from the last L sessions of the four stocks' joint daily returns (so the stocks crash
      together when they did together); a path that reaches -15% stops at -15%, one that reaches +3% stops at +3%.
    - P(month total < -10%) is estimated; the buy is skipped if it is above alpha.
  Nothing after the decision is used (returns up to the previous close only).
Family (12): alpha 0.05 / 0.10 / 0.20  x  horizon H 10 / 20 sessions  x  lookback L 250 / 500 sessions (or all available).
Gates as Stage 49 (A-F; B: the refiners' own kept trades G >= 1% every year; C: dropping any one refiner leaves
  P(all four) above Z's; D: the other buy pattern; trials: ledger + loop AH-AW (296) + AX (12)).
Run: process B (stage45 others + stage48 export), then the default run with S45_ADDED and S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly

FAMILY = [dict(alpha=a, H=h, L=lb) for a in (0.05, 0.10, 0.20) for h in (10, 20) for lb in (250, 500)]
LOOP_TRIALS = 296
REFINERS = ['VLO', 'MPC', 'PSX']; STOCKS4 = ['CNQ'] + REFINERS
N_PATHS, BLOCK, STOP, TGT, CAP = 2000, 5, 15.0, 3.0, -10.0


def entry_price(tape, d, et):
    bars = tape.bars[d]
    if et in ('16:00', None) or (isinstance(et, float) and np.isnan(et)):
        return float(bars[4][-1])
    hh, mm = map(int, str(et).split(':')); mins = hh * 60 + mm - 5
    k = tape.bar_index(d, f'{mins // 60:02d}:{mins % 60:02d}'); return float(bars[4][k])


def gate(trades, closes, cfg, rng_seed=0):
    """trades: candidate list (stock, entry_date, entry_time, exit_date, ret, entry_price). Returns the kept trades."""
    rng = np.random.default_rng(rng_seed)
    R = np.log(closes).diff().dropna(how='all').fillna(0.0)
    days = R.index; pos = {d: i for i, d in enumerate(days)}
    t = trades.sort_values(['entry_date', 'entry_time']).reset_index(drop=True); kept = []
    for _, c in t.iterrows():
        d = c.entry_date; m = (d.year, d.month); i = pos.get(d)
        if i is None or i < 60:
            kept.append(c); continue
        hist = R.iloc[max(0, i - cfg['L']):i].values                         # returns up to the previous close
        same = [k for k in kept if (k.entry_date.year, k.entry_date.month) == m]
        closed = sum(k.ret for k in same if k.exit_date < d)
        open_ = [k for k in same if k.exit_date >= d]
        prev = days[i - 1]
        cur = [(STOCKS4.index(k.stock), (closes.at[prev, k.stock] / k.entry_price - 1) * 100) for k in open_ if not np.isnan(closes.at[prev, k.stock])]
        cur.append((STOCKS4.index(c.stock), 0.0))
        n, H = len(hist), cfg['H']
        idx = np.empty((N_PATHS, H), int); start = rng.integers(0, n, N_PATHS); idx[:, 0] = start
        for h in range(1, H):
            new = rng.random(N_PATHS) < 1.0 / BLOCK
            idx[:, h] = np.where(new, rng.integers(0, n, N_PATHS), (idx[:, h - 1] + 1) % n)
        sims = hist[idx]                                                      # [paths, H, 4]
        tot = np.full(N_PATHS, float(closed))
        for j, u in cur:
            path = u + np.cumsum(sims[:, :, j], axis=1) * 100
            hit_s = (path <= -STOP); hit_t = (path >= TGT)
            fs = np.where(hit_s.any(1), hit_s.argmax(1), H); ft = np.where(hit_t.any(1), hit_t.argmax(1), H)
            val = np.where((fs < ft) & (fs < H), -STOP, np.where((ft < fs) & (ft < H), TGT, path[:, -1]))
            tot += val
        if (tot < CAP).mean() <= cfg['alpha']:
            kept.append(c)
    return pd.DataFrame(kept, columns=trades.columns) if kept else trades.iloc[0:0].copy()


def select():
    import stage30_lib as SL, stage25b as B
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    add45 = pickle.load(open(os.environ['S45_ADDED'], 'rb')); add48 = pickle.load(open(os.environ['S48_ADDED'], 'rb'))
    tapes = {'CNQ': b.tapes['CNQ'], **{s: add48[s]['tape'] for s in REFINERS}}
    closes = pd.DataFrame({s: pd.Series({d: float(tp.bars[d][4][-1]) for d in tp.days}) for s, tp in tapes.items()}).sort_index()[STOCKS4]
    zc = dict(target='fix3', stop='fix15', be=False, decay=False); cols = ['stock', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason']

    def candidates(buys, drop=None):
        z = B.campaign(b.tapes['CNQ'], bench.sig['CNQ'][0], zc, bench.atr['CNQ'], buys).assign(stock='CNQ')[cols]
        t = pd.concat([z] + [add45[(s, False, 'one', 15, buys)][cols] for s in REFINERS if s != drop], ignore_index=True)
        t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        t = t[(t.entry_date >= first) & (t.entry_date <= end)].copy()
        t['entry_price'] = [entry_price(tapes[s], d, et) for s, d, et in zip(t.stock, t.entry_date, t.entry_time)]
        return t
    base = candidates('close+next1000'); shift = candidates('next1000+next1300')
    print('candidates', len(base), round(float(base.ret.mean()), 3), flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, candidates=dict(n=int(len(base)), G=round(float(base.ret.mean()), 3)), settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = gate(base, closes, cfg)
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        sk = base[~base.set_index(['stock', 'entry_date', 'entry_time']).index.isin(t.set_index(['stock', 'entry_date', 'entry_time']).index)]
        row['skipped'] = dict(n=int(len(sk)), G=round(float(sk.ret.mean()), 3) if len(sk) else None)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3)) for s, g in t.groupby('stock')}
        loo = {s: GF.p_year_passes(monthly(gate(candidates('close+next1000', s), closes, cfg), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = gate(shift, closes, cfg); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AX {key:40s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | skipped {row['skipped']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage54_joint_tail_gate.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
