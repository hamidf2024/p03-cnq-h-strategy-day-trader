"""
Stage 17: model W, the three-engine ensemble with a hedge switch (new design, 2026-12-02).

Owner's request: "do your best to design and develop new and unique and innovative model to reach our goals".

Idea. CNQ's return over the next weeks has three separable parts, and the project has found one signal
for each, from different information:
  oil engine     CNQ lagging oil (Kalman beta on USO, residual over 20 sessions)        - Stage 15
  sector engine  CNQ lagging its sector (Kalman beta on XLE, residual over 20 sessions)  - Stage 16
  macro engine   model R's month-ahead forecast (curve, credit, dollar, refiners...)    - Stage 14
Their ranks correlate only 0.29-0.60, so an equal-weight average of the three trailing ranks (no fitted
weights) should be steadier than any one. The hedge switch decides HOW to hold: when the macro engine
expects the sector to be weak (its rank below 0.5) the trade is CNQ against XLE (sector swing removed,
as model V); otherwise CNQ alone (keeps the sector move the macro engine expects).

Model
  score     mean of the three trailing ranks (each: share of the last 120 values below today's), known at 15:50
  entry     at the close of every day whose score is >= q; at most 4 open; one new trade a day; a month takes
            no new trade once its closed trades have lost more than 2%
  hold      CNQ alone, or (switch on, macro rank < 0.5) long CNQ / short beta x XLE
  exit      target T, stop s on the trade's own result (5-minute bars), or after h sessions at the close

Family (fixed before computing; 48 settings): q 0.6 or 0.7; (T, s) = (2, 2), (3, 3), (3, 5), (4, 15);
h 5, 10 or 20; switch off or on.

GATE (as Stages 15-16): A. CNQ, each of 2021-2023: S >= need + 1, GM >= need + 1, at most two losing months,
none worse than -3%; G >= 1.25%, WR >= 55%. B. Above "enter every day, same exit" in every year.
C. Peers (SU, CVE, IMO, XOM, CVX, each with its own three engines): level 1 on S and GM in at least 14 of 18
stock-years (CNQ included), G >= 1.0%. D. Entry at 10:00 the next session still level 1 on S and GM with
G >= 1.0%. E. The ensemble must beat each engine alone (same setting, that engine's rank as the score).

Mode: select (training years only; S13_CUTOFF=2023-12-29; needs the Stage 14 out-of-fold forecasts).
"""
import json
import os
import sys
import time
import numpy as np
import pandas as pd
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B
import stage16_anchor as A

RES = os.environ.get('S13_OUT', 'results/experiments')
YEARS = [2021, 2022, 2023]
K_OPEN, BUDGET = 4, -2.0
FAMILY = [dict(q=q, T=T, s=s, h=h, switch=sw) for q in (0.6, 0.7) for (T, s) in ((2.0, 2.0), (3.0, 3.0), (3.0, 5.0), (4.0, 15.0))
          for h in (5, 10, 20) for sw in (False, True)]
STOCKS = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX']


class Engines:
    def __init__(self, b, dt):
        self.b, self.dt = b, dt; cal = b.cal; folds = [cal[cal.year == y][0] for y in YEARS]
        r = lambda s: np.log(b.D[s].p_dec).diff()
        z = lambda e, w=20: e.rolling(w).sum() / (e.rolling(60).std() * np.sqrt(w))
        self.ranks, self.beta = {}, {}
        for s in STOCKS:
            bu, eu = A.kalman(r(s), r('USO'), cal, folds); bx, ex = A.kalman(r(s), r('XLE'), cal, folds)
            raw = {'oil': -z(eu), 'sector': -z(ex), 'macro': b.ref[s]}
            rk = {k: P.trailing_rank(v.dropna().sort_index()) for k, v in raw.items()}
            df = pd.concat(rk, axis=1).dropna(); df['ensemble'] = df[['oil', 'sector', 'macro']].mean(axis=1)
            self.ranks[s] = df; self.beta[s] = bx


def simulate(b, dt, E, stock, cfg, score_col='ensemble', every=False, shift=False, last_day=None, cache=None):
    rk = E.ranks[stock]; tp = b.tapes[stock]; rows = []; open_x = []
    for d, row in rk.iterrows():
        if d.year not in YEARS or (last_day is not None and d > last_day) or d not in tp.pos or not b.valid[stock].get(d, False):
            continue
        if tp.pos[d] >= len(tp.days) - 2:
            continue
        if not every:
            if row[score_col] < cfg['q']:
                continue
            open_x = [x for x in open_x if x > d]
            if len(open_x) >= K_OPEN:
                continue
            closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == (d.year, d.month) and r['exit_date'] < d)
            if closed < BUDGET:
                continue
        hedged = bool(cfg['switch'] and row['macro'] < 0.5)
        key = (stock, d, hedged, shift, cfg['T'], cfg['s'], cfg['h'])
        if cache is not None and key in cache:
            tr = cache[key]
        else:
            if hedged:
                beta = float(E.beta[stock].get(d, np.nan))
                if np.isnan(beta) or d not in dt.pos:
                    continue
                A.HOLD = cfg['h']
                t = A.hedged_trade(dt, stock, 'XLE', d, beta, 1, cfg['T'], cfg['s'], 'next1000' if shift else 'close')
                tr = None if t is None else dict(entry_date=(dt.days[dt.pos[d] + 1] if shift else d), exit_date=t['exit_date'], ret=t['ret'], reason=t['reason'], entry=t['entry'])
            else:
                i = tp.pos[d]
                if shift:
                    dd = tp.days[i + 1]; k = tp.bar_index(dd, '10:00')
                else:
                    dd = d; k = len(tp.bars[d][0]) - 1
                e, xd, px, why = tp.buy(dd, k, cfg['h'], cfg['T'], cfg['s'])
                tr = dict(entry_date=dd, exit_date=xd, ret=(px / e - 1) * 100, reason=why, entry=e)
            if cache is not None:
                cache[key] = tr
        if tr is None:
            continue
        rows.append(dict(signal_day=d, hedged=hedged, **tr)); open_x.append(tr['exit_date'])
    return pd.DataFrame(rows)


def stats(t, avail):
    per = {}
    for y in YEARS:
        ty = t[t.entry_date.dt.year == y] if len(t) else t; need = int(np.ceil(8 / 12 * avail[y]))
        if len(ty) == 0:
            per[y] = dict(n=0, S=0, GM=0, neg=0, worst=0.0, need=need, s_ok=False, gm_ok=False); continue
        g = ty.groupby(ty.entry_date.dt.month).ret; tot = g.sum(); neg = int((tot.round(2) < 0).sum()); worst = round(float(tot.min()), 2)
        S, GM = int((g.mean() > 1).sum()), int((tot >= 5).sum())
        per[y] = dict(n=int(len(ty)), G=round(float(ty.ret.mean()), 3), S=S, GM=GM, neg=neg, worst=worst, need=need, s_ok=S >= need,
                      gm_ok=bool(GM >= need and neg <= 2 and worst >= -3.0))
    return per


def select():
    t0 = time.time(); cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29'
    b = B.Bench(); dt = A.Data(STOCKS + ['XLE', 'USO']); assert b.cal.max() <= pd.Timestamp('2023-12-29')
    E = Engines(b, dt); last_day = b.tapes['CNQ'].days[-22]
    first = E.ranks['CNQ'].index[E.ranks['CNQ'].index >= '2021-01-01'][0]
    avail = {2021: 12 - first.month + 1, 2022: 12, 2023: 12}
    print('first scored day', first.date(), 'months', avail, '| CNQ engine rank correlations', E.ranks['CNQ'][['oil', 'sector', 'macro']].corr().round(2).values.tolist(), flush=True)
    cache = {}; res = {}; every = {}
    for cfg in FAMILY:
        t = simulate(b, dt, E, 'CNQ', cfg, last_day=last_day, cache=cache); ck = json.dumps(cfg, sort_keys=True)
        if len(t) < 10:
            res[ck] = dict(n=int(len(t)), passes=False); continue
        per = stats(t, avail); G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
        a_ok = all(p['S'] >= p['need'] + 1 and p['GM'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -3 for p in per.values()) and G >= 1.25 and WR >= 55
        three = G >= 1 and WR >= 50 and all(p['s_ok'] for p in per.values()); four = three and all(p['gm_ok'] for p in per.values())
        ek = (cfg['T'], cfg['s'], cfg['h'], cfg['switch'])
        if ek not in every:
            ev = simulate(b, dt, E, 'CNQ', cfg, every=True, last_day=last_day, cache=cache); every[ek] = ev.groupby(ev.entry_date.dt.year).ret.mean()
        ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - every[ek].get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in YEARS}
        singles = {}
        for eng in ('oil', 'sector', 'macro'):
            ts = simulate(b, dt, E, 'CNQ', cfg, score_col=eng, last_day=last_day, cache=cache); singles[eng] = round(float(ts.ret.mean()), 3) if len(ts) else None
        row = dict(n=int(len(t)), hedged_share=round(float(t.hedged.mean()), 2), G=round(G, 3), WR=round(WR, 1), stops=int((t.reason == 'stop').sum()),
                   worst_trade=round(float(t.ret.min()), 2), S=[p['S'] for p in per.values()], GM=[p['GM'] for p in per.values()],
                   losing_months=[p['neg'] for p in per.values()], worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()],
                   trades_by_year=[p['n'] for p in per.values()], level1_three_goals=bool(three), level1_four_goals=bool(four),
                   excess_vs_every_day=ex, single_engines_G=singles,
                   gate=dict(A=bool(a_ok), B=bool(all(v is not None and v > 0 for v in ex.values())),
                             E=bool(all(v is None or G > v for v in singles.values()))))
        if row['gate']['A'] and row['gate']['B']:
            passed = 0; allr = []
            for s in STOCKS:
                ts = simulate(b, dt, E, s, cfg, last_day=last_day, cache=cache); ps = stats(ts, avail); allr.append(ts.ret); passed += sum(p['s_ok'] and p['gm_ok'] for p in ps.values())
            row['gate']['C'] = bool(passed >= 14 and float(pd.concat(allr).mean()) >= 1.0)
            tsh = simulate(b, dt, E, 'CNQ', cfg, shift=True, last_day=last_day, cache=cache); psh = stats(tsh, avail)
            row['gate']['D'] = bool(len(tsh) and tsh.ret.mean() >= 1.0 and all(p['s_ok'] and p['gm_ok'] for p in psh.values()))
        row['passes'] = all(row['gate'].get(k, False) for k in 'ABCDE')
        res[ck] = row
        print(f"q{cfg['q']} T{cfg['T']} s{cfg['s']} h{cfg['h']:2d} sw{int(cfg['switch'])} | n {row['n']:3d} {row['trades_by_year']} hedged {row['hedged_share']} G {row['G']:5.2f} WR {row['WR']:5.1f} | "
              f"S {row['S']} GM {row['GM']} neg {row['losing_months']} worst {row['worst_month']} | singles {singles} | {''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    rows = [v for v in res.values() if 'G' in v]
    summ = dict(settings=len(res), passes=sum(v['passes'] for v in rows), gate_A=sum(v['gate']['A'] for v in rows),
                level1_three=sum(v['level1_three_goals'] for v in rows), level1_four=sum(v['level1_four_goals'] for v in rows),
                beats_every_engine=sum(v['gate']['E'] for v in rows),
                keep_losing_month_rule_all_years=sum(all(n <= 2 for n in v['losing_months']) and min(v['worst_month']) >= -3 for v in rows),
                most_GM_months_worst_year=max(min(v['GM']) for v in rows), best_G=max(v['G'] for v in rows))
    print('SUMMARY', summ, '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(model='W. Three-engine ensemble with a hedge switch (Stage 17)', cutoff=cut, months_available=avail, family_size=len(FAMILY),
                   gate=__doc__.split('GATE (as Stages 15-16):')[1].split('Mode:')[0].strip(), summary=summ, settings=res),
              open(f'{RES}/stage17_three_engine_selection.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
