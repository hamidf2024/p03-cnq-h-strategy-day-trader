"""
Stage 15 library: one shared test bench for the methods on the Stage 14 research list
(conformal prediction, quantile forecasts, meta-labelling, hidden Markov regimes, Hawkes jumps, wavelets,
transfer entropy, a Kalman oil beta, model-predictive exits; pre-trained forecasters when their weights exist).

Training years only. Run with S13_CUTOFF=2023-12-29 (the Stage 15 data folder holds no row after that day).
Every method hands the bench, for each of the six stocks, an out-of-fold daily score (each day scored by a
model fitted only on earlier rows) and, optionally, a filter of allowed days or its own exit levels.
The bench turns that into trades with two fixed families and applies one gate. Nothing here is tuned on
2024-2026, and nothing in this file looks at those years.

FAMILIES (fixed before any Stage 15 method was computed)
 F1 monthly campaign (model R's family): each month the first allowed day whose trailing rank (share of the
    last 120 scores below today's) is >= q; two $1,000 buys at different times; target T, 15% stop,
    60 sessions.  q 0.5 / 0.7; T 3 / 4 %; buys "10:00 and 13:00 next session" or "close and 10:00 next
    session".  8 settings.
 F2 many trades a month, built for goal 4: buy $1,000 at the close of every allowed day whose trailing rank is
    >= q, at most K open at once; target T, stop s, time limit `hold` sessions; a month takes no new trade
    once the trades of that month that have already CLOSED have lost more than 2% in total (causal budget).
    q 0.5 / 0.7; T 2 / 3 %; s 2 / 3 %; hold 10 / 20; K 3 / 5.  32 settings.

GOALS (current owner definitions): G = average gross % per trade; WR = winners / trades; S = months whose
average trade made more than 1%; GM = months whose trades add up to 5% or more, and a year counts for GM
only with at most two losing months, each no worse than -3%. need = 8/12 of the months in which a signal
was possible, rounded up.

GATE (fixed before any Stage 15 method was computed; a method gets its one run on 2024-2026 only if a
setting passes A to E)
 A. CNQ, each of 2021, 2022, 2023: S >= need + 1, GM >= need + 1, at most two losing months, none worse
    than -3%; over the three years G >= 1.25% and WR >= 55%.
 B. The method must add something: average trade minus "enter on every day, same exit" above zero in every
    training year.
 C. Peers: the same setting on each of the six stocks with that stock's own scores reaches level 1 on S
    and GM (with the losing-month rule) in at least 14 of 18 stock-years, and at least 1.0% per trade.
 D. Entry shift: F1 with the other buy pattern, F2 with buys at 10:00 the next session instead of the
    close, still reaches level 1 on S and GM in every year with G >= 1.0%.
 E. Better than the reference: the same setting driven by the Stage 14 20-session forecast (model R's
    forecast) has a lower G.
Reported for every setting: the three-goal view (G, WR, S), losing months, worst month, break-even win rate.
"""
import json
import os
import pickle
import numpy as np
import pandas as pd
import s13_lib as L
import stage13_peer_fusion as P
import stage14_lib as S14
from stage13_two_buys import Tape

RES = os.environ.get('S13_OUT', 'results/experiments')
YEARS = [2021, 2022, 2023]
GM_MAX_NEG, GM_WORST = 2, -3.0
F1_BUYS = {'next1000+next1300': [(1, '10:00'), (1, '13:00')], 'close+next1000': [(0, 'close'), (1, '10:00')]}
F1 = [dict(fam='F1', q=q, T=T, stop=15.0, hold=60, buys=b) for q in (0.5, 0.7) for T in (3.0, 4.0) for b in F1_BUYS]
F2 = [dict(fam='F2', q=q, T=T, stop=s, hold=h, K=K) for q in (0.5, 0.7) for T in (2.0, 3.0) for s in (2.0, 3.0) for h in (10, 20) for K in (3, 5)]
FAMILY = F1 + F2


class Bench:
    def __init__(self):
        cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31', 'Stage 15 research runs with S13_CUTOFF=2023-12-29'
        self.panel, self.D, self.intr = P.get_panel(); self.cal = self.D['USO'].index
        assert self.cal.max() <= pd.Timestamp('2023-12-31'), 'test years found in the data'
        f = f'{RES}/stage15_panel14_cache_LOCAL_ONLY.pkl'
        if os.path.exists(f):
            self.p14, self.new = pickle.load(open(f, 'rb'))
        else:
            self.p14, self.new = S14.build_panel14(self.panel, self.D); pickle.dump((self.p14, self.new), open(f, 'wb'))
        self.old = L.feature_names(self.panel); self.feats = self.old + self.new
        self.tapes = {s: Tape(self.intr[s], self.D[s]) for s in L.STOCKS}
        self.cache = {s: {} for s in L.STOCKS}
        self.valid = {s: self.panel[self.panel.stock == s].set_index('date').valid.to_dict() for s in L.STOCKS}
        oof = pickle.load(open(f'{RES}/stage14_oof_predictions_LOCAL_ONLY.pkl', 'rb'))
        self.ref = {s: (lambda q: q[q.stock == s].set_index('date').pred.sort_index())(oof[(20, 'NEW')]) for s in L.STOCKS}
        self.ref5 = {s: (lambda q: q[q.stock == s].set_index('date').pred.sort_index())(oof[(5, 'NEW')]) for s in L.STOCKS}
        self.oof = oof
        self.end = {s: self.tapes[s].days[-62] for s in L.STOCKS}          # a 60-session hold still fits
        self._rank_cache = {}

    # ------------------------------------------------------------ helpers
    def rank(self, key, score):
        if key not in self._rank_cache:
            self._rank_cache[key] = P.trailing_rank(score.sort_index())
        return self._rank_cache[key]

    def months_avail(self, first_day, end):
        return {2021: 12 - first_day.month + 1 if first_day.year == 2021 else 12, 2022: 12, 2023: int(end.month)}

    def buy(self, s, d, k, T, stop, hold):
        key = (d, k, T, stop, hold)
        c = self.cache[s]
        if key not in c:
            c[key] = self.tapes[s].buy(d, k, hold, T, stop)
        return c[key]

    def _row(self, s, sd, d, k, T, stop, hold):
        e, xd, px, why = self.buy(s, d, k, T, stop, hold); tp = self.tapes[s]
        return dict(signal_day=sd, entry_date=d, entry_bar=k, exit_date=xd, ret=(px / e - 1) * 100, reason=why, entry_price=e, pnl=px - e,
                    days=tp.pos[xd] - tp.pos[d])

    # ------------------------------------------------------------ the two families
    def f1_trades(self, s, days, cfg, buys=None, exits=None):
        tp = self.tapes[s]; rows = []
        for sd in days:
            T, st = exits.get(sd, (cfg['T'], cfg['stop'])) if exits else (cfg['T'], cfg['stop'])
            i = tp.pos[sd]; seen = set()
            for off, when in F1_BUYS[buys or cfg['buys']]:
                if i + off >= len(tp.days) - 1:
                    continue
                d = tp.days[i + off]; k = tp.bar_index(d, when)
                if (d, k) in seen:
                    continue
                seen.add((d, k)); rows.append(self._row(s, sd, d, k, T, st, cfg['hold']))
        return pd.DataFrame(rows)

    def f2_trades(self, s, days, cfg, shift=False, exits=None):
        """exits: optional dict day -> (T, stop) from the method (quantile forecasts)."""
        tp = self.tapes[s]; rows = []; open_x = []
        for sd in days:
            if shift:
                i = tp.pos[sd]
                if i + 1 >= len(tp.days) - 1:
                    continue
                d = tp.days[i + 1]; k = tp.bar_index(d, '10:00')
            else:
                d = sd; k = len(tp.bars[d][0]) - 1
            open_x = [x for x in open_x if x > d]
            if len(open_x) >= cfg['K']:
                continue
            m = (d.year, d.month)
            closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m and r['exit_date'] < d)
            if closed < -2.0:
                continue
            T, st = exits.get(sd, (cfg['T'], cfg['stop'])) if exits else (cfg['T'], cfg['stop'])
            r = self._row(s, sd, d, k, T, st, cfg['hold']); rows.append(r); open_x.append(r['exit_date'])
        return pd.DataFrame(rows)

    def signal_days(self, s, key, score, cfg, allow=None):
        rk = self.rank((s, key), score); valid = self.valid[s]; end = self.end[s]
        ok = [d for d, v in rk.items() if not np.isnan(v) and v >= cfg['q'] and valid.get(d, False) and d <= end and d in self.tapes[s].pos
              and (allow is None or bool(allow.get(d, False)))]
        if cfg['fam'] == 'F1':
            out = {}
            for d in ok:
                out.setdefault((d.year, d.month), d)
            ok = list(out.values())
        first = rk.dropna().index[0] if rk.notna().any() else self.cal[0]
        return ok, first

    def every_day(self, s, cfg, first, exits=None):
        """No-skill line: the same exit (the method's own exit levels, if it sets them) entered on every valid day (F1: same buys)."""
        days = [d for d in self.tapes[s].days if self.valid[s].get(d, False) and first <= d <= self.end[s]]
        ex = (exits(s, days, cfg) if callable(exits) else exits) or {}
        if cfg['fam'] == 'F1':
            t = self.f1_trades(s, days, cfg, exits=ex)
        else:
            t = pd.DataFrame([self._row(s, d, d, len(self.tapes[s].bars[d][0]) - 1, *ex.get(d, (cfg['T'], cfg['stop'])), cfg['hold']) for d in days])
        return t.groupby(t.entry_date.dt.year).ret.mean()

    # ------------------------------------------------------------ scoring
    @staticmethod
    def year_stats(t, avail):
        per = {}
        for y in YEARS:
            ty = t[t.entry_date.dt.year == y] if len(t) else t
            g = ty.groupby(ty.entry_date.dt.month).ret if len(ty) else None
            need = int(np.ceil(8 / 12 * avail[y]))
            if g is None:
                per[y] = dict(n=0, G=None, WR=None, S=0, GM5=0, neg=0, worst=0.0, need=need, s_ok=False, gm_ok=False); continue
            tot = g.sum(); neg = int((tot.round(2) < 0).sum()); worst = round(float(tot.min()), 2)
            S, GM5 = int((g.mean() > 1).sum()), int((tot >= 5).sum())
            per[y] = dict(n=int(len(ty)), G=round(float(ty.ret.mean()), 3), WR=round(float((ty.ret > 0).mean() * 100), 1), S=S, GM5=GM5, neg=neg,
                          worst=worst, need=need, s_ok=S >= need, gm_ok=bool(GM5 >= need and neg <= GM_MAX_NEG and worst >= GM_WORST))
        return per

    def run(self, s, key, score, cfg, allow=None, exits=None, shift=False, buys=None):
        days, first = self.signal_days(s, key, score, cfg, allow)
        ex = exits(s, days, cfg) if callable(exits) else exits
        if cfg['fam'] == 'F1':
            t = self.f1_trades(s, days, cfg, buys, ex)
        else:
            t = self.f2_trades(s, days, cfg, shift, ex)
        return t, first

    def evaluate(self, name, scores, allow=None, exits=None, family=FAMILY, verbose=True, reference=True):
        """scores: dict stock -> Series (out of fold, higher = buy). allow: dict stock -> {day: bool} or None.
        exits: None, or a function (stock, signal_days, cfg) -> {signal day: (T, stop)} that replaces the fixed exit levels."""
        out = {}
        for cfg in family:
            ck = json.dumps(cfg, sort_keys=True)
            t, first = self.run('CNQ', name, scores['CNQ'], cfg, (allow or {}).get('CNQ'), exits)
            if len(t) < 10:
                out[ck] = dict(n=int(len(t)), passes=False, note='fewer than 10 trades'); continue
            avail = self.months_avail(first, self.end['CNQ']); per = self.year_stats(t, avail)
            G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
            margin_ok = all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= GM_MAX_NEG and p['worst'] >= GM_WORST for p in per.values())
            a_ok = bool(margin_ok and G >= 1.25 and WR >= 55)
            three = bool(G >= 1 and WR >= 50 and all(p['s_ok'] for p in per.values()))
            four = bool(three and all(p['gm_ok'] for p in per.values()))
            bench = self.every_day('CNQ', cfg, first, exits)
            ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - bench.get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in YEARS}
            b_ok = all(v is not None and v > 0 for v in ex.values())
            row = dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), stops=int((t.reason == 'stop').sum()), worst_trade=round(float(t.ret.min()), 2),
                       S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()], losing_months=[p['neg'] for p in per.values()],
                       worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()], G_by_year=[p['G'] for p in per.values()],
                       level1_three_goals=three, level1_four_goals=four, excess_vs_every_day=ex, break_even_wr=round(100 * cfg['stop'] / (cfg['stop'] + cfg['T']), 1))
            gate = dict(A=a_ok, B=b_ok)
            if reference:
                tr, _ = self.run('CNQ', 'REF', self.ref['CNQ'], cfg)          # the plain Stage 14 forecast, fixed exits, no filter
                row['reference_G'] = round(float(tr.ret.mean()), 3) if len(tr) else None
                gate['E'] = bool(row['reference_G'] is None or G > row['reference_G'])
            if a_ok and b_ok:                       # the expensive checks only for settings that clear A and B
                passed = 0; allr = []
                for s in L.STOCKS:
                    ts, fs = self.run(s, name, scores[s], cfg, (allow or {}).get(s), exits)
                    if len(ts) == 0:
                        continue
                    ps = self.year_stats(ts, self.months_avail(fs, self.end[s])); allr.append(ts.ret)
                    passed += sum(p['s_ok'] and p['gm_ok'] for p in ps.values())
                gx = float(pd.concat(allr).mean()); gate['C'] = bool(passed >= 14 and gx >= 1.0); row['peers'] = dict(stock_years=passed, G=round(gx, 3))
                if cfg['fam'] == 'F1':
                    ob = [b for b in F1_BUYS if b != cfg['buys']][0]; ts, fs = self.run('CNQ', name, scores['CNQ'], cfg, (allow or {}).get('CNQ'), exits, buys=ob)
                else:
                    ts, fs = self.run('CNQ', name, scores['CNQ'], cfg, (allow or {}).get('CNQ'), exits, shift=True)
                ps = self.year_stats(ts, avail)
                gate['D'] = bool(len(ts) and ts.ret.mean() >= 1.0 and all(p['s_ok'] and p['gm_ok'] for p in ps.values()))
                row['entry_shift'] = dict(G=round(float(ts.ret.mean()), 3) if len(ts) else None, S=[p['S'] for p in ps.values()], GM5=[p['GM5'] for p in ps.values()])
            row['gate'] = gate; row['passes'] = bool(all(gate.get(k, False) for k in 'ABCDE'))
            out[ck] = row
            if verbose:
                print(f"{name:14s} {cfg['fam']} q{cfg['q']} T{cfg['T']} s{cfg['stop']} {cfg.get('buys', '') or 'h' + str(cfg['hold']) + ' K' + str(cfg['K'])} | n {row['n']:3d} "
                      f"G {row['G']:5.2f} (ref {row.get('reference_G')}) WR {row['WR']:5.1f} | S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
                      f"need {row['need']} | 3g {int(three)} 4g {int(four)} | {''.join(k if v else '-' for k, v in gate.items())}", flush=True)
        return out


def summarise(res):
    rows = [v for v in res.values() if 'G' in v]
    if not rows:
        return dict(settings=len(res))
    best3 = max(rows, key=lambda v: (v['level1_three_goals'], v['G']))
    return dict(settings=len(res), passes=sum(v['passes'] for v in rows), gate_A=sum(v['gate']['A'] for v in rows),
                level1_three_goals=sum(v['level1_three_goals'] for v in rows), level1_four_goals=sum(v['level1_four_goals'] for v in rows),
                beats_reference=sum(v['gate'].get('E', False) for v in rows), best_G=max(v['G'] for v in rows),
                fewest_losing_months_worst_year=min(max(v['losing_months']) for v in rows),
                best_F1_G=max([v['G'] for k, v in res.items() if '"F1"' in k and 'G' in v], default=None),
                best_F2_G=max([v['G'] for k, v in res.items() if '"F2"' in k and 'G' in v], default=None))


def oof_gbm(bench, feats, H=20, extra=None, label_fn=None, objective=None, alpha=None):
    """Out-of-fold pooled GBM forecast (Stage 13 settings and seeds), walk-forward on 2021, 2022, 2023.
    extra: DataFrame with extra feature columns aligned to bench.p14 rows. Returns DataFrame date, stock, fwd, pred."""
    import lightgbm as lgb
    p = bench.p14 if extra is None else pd.concat([bench.p14, extra], axis=1)
    cal = bench.cal; parts = []
    for y in P.VAL_YEARS:
        days = cal[cal.year == y]; tr = P.train_rows(p, cal, days[0], H)
        mu = float(p.loc[tr, f'fwd{H}'].mean())
        yl = label_fn(p, H, mu) if label_fn else P.label(p, H, mu)
        prm = dict(P.GBM)
        if objective:
            prm.update(objective=objective, alpha=alpha)
        ms = [lgb.LGBMRegressor(random_state=sd, **prm).fit(p.loc[tr, feats], yl[tr]) for sd in P.SEEDS]
        te = p[p.date.isin(days) & p.valid]
        parts.append(te[['date', 'stock', f'fwd{H}']].assign(pred=np.mean([m.predict(te[feats]) for m in ms], axis=0)))
    return pd.concat(parts)


def ic_report(q, H=20):
    out = {}
    for scope in ('CNQ', 'all six'):
        z = q[q.stock == 'CNQ'] if scope == 'CNQ' else q
        d = {int(y): round(float(g.pred.corr(g[f'fwd{H}'], method='spearman')), 3) for y, g in z.groupby(z.date.dt.year)}
        d['all'] = round(float(z.pred.corr(z[f'fwd{H}'], method='spearman')), 3)
        out[scope] = d
    return out


def by_stock(q):
    return {s: q[q.stock == s].set_index('date').pred.sort_index() for s in L.STOCKS}
