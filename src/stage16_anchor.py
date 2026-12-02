"""
Stage 16: model V, the Sector-Anchored Hedged Reversion ladder (new design, 2026-12-02).

Why this design (lessons from the top five and Stage 15):
 1. Every near-miss failed goal 4 on the SIZE of losing months: CNQ-only trades carry the oil sector's
    swings, and two 15% stops in one month cost about 30%.
 2. The strongest signal found in the project was CNQ lagging oil with a beta that changes daily (Kalman,
    rank IC 0.40 with the next 20 sessions). On the training years the same measurement against the
    sector fund XLE predicts CNQ's HEDGED return (CNQ minus beta x XLE) over the next 5 sessions with a rank
    correlation of 0.34, 0.46 and 0.29 in 2021, 2022 and 2023, while the hedged return's spread is about
    half that of CNQ alone (5-session spread 2.2-2.8% vs 4.3-6.4%).
 3. Earlier hedges failed because they hedged away the very move the model was betting on (a forecast of
    CNQ's own direction). Here the bet IS the gap between CNQ and its sector, so the hedge removes only
    the part of the swing the model does not bet on.
 4. High win rates come from exits that are small next to the move being traded (first passage).

The model
  pair       buy $1,000 of CNQ and sell short beta x $1,000 of the anchor (XLE, or the best of several
             anchors that day), beta from a Kalman filter on daily returns (past only; noise levels from
             the rows before each walk-forward year)
  signal     at 15:50: z = (sum of the Kalman residuals over the last w sessions) / (their 60-session
             spread x sqrt(w)); a long-CNQ trade when z <= -k (CNQ has fallen behind its anchor); with
             'both' sides also a short-CNQ trade when z >= +k
  entry      at the close (both legs); at most one new trade a day (the anchor with the largest |z|);
             at most 4 open at once; a month takes no new trade once its closed trades have lost more than 2%
  exit       on the hedged result (% of the $1,000 CNQ leg), checked at every 5-minute bar close of both
             legs: target T, stop s, or after 10 sessions at the close
  trade %    (CNQ leg return - beta x anchor return) x 100, i.e. on the $1,000 CNQ leg; the short leg needs
             a margin account (owner's broker), which the goals do not price

Family (fixed before computing; 48 settings): anchors XLE alone, or XLE, XOP, SU, CVE, IMO; w 10 or 20;
k 1.0 or 1.5; (T, s) = (2, 2), (3, 3) or (3, 2); sides long only or both.

GATE (as Stage 15): A. CNQ, each of 2021-2023: S >= need + 1, GM >= need + 1, at most two losing months,
none worse than -3%; G >= 1.25%, WR >= 55%. B. Above "enter every day with the same pair and exit" in every
year. C. The same setting with each peer (SU, CVE, IMO, XOM, CVX) as the traded stock against XLE: level 1
on S and GM in at least 14 of 18 stock-years (CNQ included), G >= 1.0%. D. Entries moved to 10:00 the next
session still level 1 on S and GM with G >= 1.0%. E. The hedge earns its place: the same entries without the
hedge have more losing months in their worst year or a deeper worst month.
Also reported: what goal 4 demands of any model (the monthly mean and spread it implies).

Modes: select (training years only; S13_CUTOFF=2023-12-29).
"""
import json
import os
import sys
import time
import numpy as np
import pandas as pd
import s13_lib as L

RES = os.environ.get('S13_OUT', 'results/experiments')
YEARS = [2021, 2022, 2023]
HOLD, K_OPEN, BUDGET = 10, 4, -2.0
ANCHOR_SETS = {'XLE': ['XLE'], 'five': ['XLE', 'XOP', 'SU', 'CVE', 'IMO']}
FAMILY = [dict(anchors=a, w=w, k=k, T=T, s=s, sides=sd) for a in ANCHOR_SETS for w in (10, 20) for k in (1.0, 1.5)
          for (T, s) in ((2.0, 2.0), (3.0, 3.0), (3.0, 2.0)) for sd in ('long', 'both')]


class Data:
    def __init__(self, syms):
        self.intr = {s: L.load_5min(s) for s in syms}
        self.D = {s: L.daily(self.intr[s]) for s in syms}
        self.cal = self.D['XLE'].index
        for s in syms:
            self.D[s] = self.D[s].reindex(self.cal)
        self.bars = {}
        for s in syms:
            b = {}
            for d, x in self.intr[s].groupby('date'):
                b[d] = pd.Series(x.Close.values, index=(x.Datetime.dt.hour * 60 + x.Datetime.dt.minute).values)
            self.bars[s] = b
        self.days = [d for d in self.cal if all(d in self.bars[s] for s in syms)]
        self.pos = {d: i for i, d in enumerate(self.days)}

    def r(self, s):
        return np.log(self.D[s].p_dec).diff()


def kalman(y, x, cal, fold_starts):
    """Daily Kalman beta of y on x. Noise levels re-estimated from the rows before each fold start; the filter
    itself always runs forward (past only). Returns beta (known at the close of each day) and the one-step residual."""
    beta = pd.Series(np.nan, cal); resid = pd.Series(np.nan, cal)
    edges = list(fold_starts) + [cal[-1] + pd.Timedelta(days=1)]
    for a, bnd in zip(edges[:-1], edges[1:]):
        m = (cal < a) & y.notna().values & x.notna().values
        bo = np.polyfit(x.values[m], y.values[m], 1)[0]; R = float(np.var(y.values[m] - bo * x.values[m])); q = R * 1e-3
        b, P = 1.0, 1.0
        for i, d in enumerate(cal):
            if d >= bnd:
                break
            yi, xi = y.iloc[i], x.iloc[i]
            if np.isnan(yi) or np.isnan(xi):
                continue
            P += q; e = yi - b * xi; S = xi * xi * P + R; K = P * xi / S; b += K * e; P = (1 - K * xi) * P
            if d >= a:
                beta.iloc[i] = b; resid.iloc[i] = e
    return beta, resid


_PAIR = {}


def pair_day(dt, stock, anchor, d):
    key = (stock, anchor, d)
    if key not in _PAIR:
        bs, ba = dt.bars[stock][d], dt.bars[anchor][d]
        idx = bs.index.union(ba.index)
        _PAIR[key] = (idx.values, bs.reindex(idx).ffill().bfill().values, ba.reindex(idx).ffill().bfill().values)
    return _PAIR[key]


def hedged_trade(dt, stock, anchor, d, beta, side, T, s, start_bar='close'):
    """Enter at the close of `d` (or 10:00 next session), exit on the hedged result at bar closes."""
    i = dt.pos[d]
    if start_bar == 'next1000':
        if i + 1 >= len(dt.days):
            return None
        i += 1; d = dt.days[i]
        tm, cs, ca = pair_day(dt, stock, anchor, d); k = np.where(tm <= 595)[0]; k = int(k[-1]) if len(k) else 0
        c0, a0, skip = float(cs[k]), float(ca[k]), k + 1
    else:
        tm, cs, ca = pair_day(dt, stock, anchor, d); c0, a0, skip = float(cs[-1]), float(ca[-1]), len(tm)
    last = min(i + HOLD, len(dt.days) - 1)
    for j in range(i, last + 1):
        dd = dt.days[j]; tm, cs, ca = pair_day(dt, stock, anchor, dd)
        st = skip if j == i else 0
        if st >= len(tm):
            continue
        pnl = side * ((cs[st:] / c0 - 1) - beta * (ca[st:] / a0 - 1)) * 100
        hit = np.where((pnl >= T) | (pnl <= -s))[0]
        if len(hit):
            v = float(pnl[hit[0]])
            return dict(exit_date=dd, ret=v, reason='target' if v >= T else 'stop', entry=c0)
    tm, cs, ca = pair_day(dt, stock, anchor, dt.days[last])
    return dict(exit_date=dt.days[last], ret=float(side * ((cs[-1] / c0 - 1) - beta * (ca[-1] / a0 - 1)) * 100), reason='time', entry=c0)


def unhedged_trade(dt, stock, d, side, T, s):
    i = dt.pos[d]; c0 = float(dt.bars[stock][d].iloc[-1]); last = min(i + HOLD, len(dt.days) - 1)
    for j in range(i + 1, last + 1):
        dd = dt.days[j]; v = dt.bars[stock][dd].values; pnl = side * (v / c0 - 1) * 100
        hit = np.where((pnl >= T) | (pnl <= -s))[0]
        if len(hit):
            x = float(pnl[hit[0]])
            return dict(exit_date=dd, ret=x, reason='target' if x >= T else 'stop', entry=c0)
    dd = dt.days[last]
    return dict(exit_date=dd, ret=side * (float(dt.bars[stock][dd].iloc[-1]) / c0 - 1) * 100, reason='time', entry=c0)


class Model:
    def __init__(self, dt, stock, fold_starts):
        self.dt = dt; self.stock = stock; self.k = {}
        for a in set(sum(ANCHOR_SETS.values(), [])) | {'XLE'}:
            if a == stock:
                continue
            self.k[a] = kalman(dt.r(stock), dt.r(a), dt.cal, fold_starts)
        self.cache = {}

    def z(self, a, w):
        e = self.k[a][1]
        return e.rolling(w).sum() / (e.rolling(60).std() * np.sqrt(w))

    def run(self, cfg, years=YEARS, start_bar='close', hedge=True, every_day=False, last_day=None):
        dt = self.dt; anchors = [a for a in ANCHOR_SETS[cfg['anchors']] if a != self.stock]
        Z = {a: self.z(a, cfg['w']) for a in anchors}; rows = []; open_x = []
        for d in dt.days:
            if d.year not in years or (last_day is not None and d > last_day) or dt.pos[d] >= len(dt.days) - 2:
                continue
            cand = []
            for a in anchors:
                zz = Z[a].get(d, np.nan); b = self.k[a][0].get(d, np.nan)
                if np.isnan(zz) or np.isnan(b):
                    continue
                if every_day:
                    cand.append((0.0, a, 1, b)); break
                if zz <= -cfg['k']:
                    cand.append((abs(zz), a, 1, b))
                elif cfg['sides'] == 'both' and zz >= cfg['k']:
                    cand.append((abs(zz), a, -1, b))
            if not cand:
                continue
            if not every_day:
                open_x = [x for x in open_x if x > d]
                if len(open_x) >= K_OPEN:
                    continue
                closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == (d.year, d.month) and r['exit_date'] < d)
                if closed < BUDGET:
                    continue
            _, a, side, b = max(cand)
            key = (d, a, side, cfg['T'], cfg['s'], start_bar, hedge)
            if key not in self.cache:
                self.cache[key] = (hedged_trade(dt, self.stock, a, d, b, side, cfg['T'], cfg['s'], start_bar) if hedge
                                   else unhedged_trade(dt, self.stock, d, side, cfg['T'], cfg['s']))
            tr = self.cache[key]
            if tr is None:
                continue
            ed = d if start_bar == 'close' else dt.days[dt.pos[d] + 1]
            rows.append(dict(signal_day=d, entry_date=ed, anchor=a, side=side, beta=round(b, 3), **tr)); open_x.append(tr['exit_date'])
        return pd.DataFrame(rows)


def stats(t, avail):
    per = {}
    for y in YEARS:
        ty = t[t.entry_date.dt.year == y] if len(t) else t
        need = int(np.ceil(8 / 12 * avail[y]))
        if len(ty) == 0:
            per[y] = dict(n=0, S=0, GM=0, neg=0, worst=0.0, need=need, s_ok=False, gm_ok=False); continue
        g = ty.groupby(ty.entry_date.dt.month).ret; tot = g.sum(); neg = int((tot.round(2) < 0).sum()); worst = round(float(tot.min()), 2)
        S, GM = int((g.mean() > 1).sum()), int((tot >= 5).sum())
        per[y] = dict(n=int(len(ty)), G=round(float(ty.ret.mean()), 3), S=S, GM=GM, neg=neg, worst=worst, need=need, s_ok=S >= need,
                      gm_ok=bool(GM >= need and neg <= 2 and worst >= -3.0))
    return per


def select():
    t0 = time.time(); cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29', 'select needs S13_CUTOFF=2023-12-29'
    syms = ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX', 'XLE', 'XOP']
    dt = Data(syms); assert dt.cal.max() <= pd.Timestamp('2023-12-29')
    folds = [dt.cal[dt.cal.year == y][0] for y in YEARS]
    models = {s: Model(dt, s, folds) for s in ['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX']}
    m = models['CNQ']
    first = m.z('XLE', 20).loc['2021-01-01':].dropna().index[0]
    avail = {2021: 12 - first.month + 1, 2022: 12, 2023: 12}
    last_day = dt.days[-HOLD - 2]
    print('first signal day', first.date(), 'months', avail, flush=True)
    res = {}
    for cfg in FAMILY:
        t = m.run(cfg, last_day=last_day)
        ck = json.dumps(cfg, sort_keys=True)
        if len(t) < 10:
            res[ck] = dict(n=int(len(t)), passes=False); continue
        per = stats(t, avail); G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
        a_ok = all(p['S'] >= p['need'] + 1 and p['GM'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -3 for p in per.values()) and G >= 1.25 and WR >= 55
        three = G >= 1 and WR >= 50 and all(p['s_ok'] for p in per.values()); four = three and all(p['gm_ok'] for p in per.values())
        ev = m.run(cfg, every_day=True, last_day=last_day); evy = ev.groupby(ev.entry_date.dt.year).ret.mean()
        ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - evy.get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in YEARS}
        b_ok = all(v is not None and v > 0 for v in ex.values())
        un = m.run(cfg, hedge=False, last_day=last_day); pu = stats(un, avail)
        e_ok = max(p['neg'] for p in pu.values()) > max(p['neg'] for p in per.values()) or min(p['worst'] for p in pu.values()) < min(p['worst'] for p in per.values())
        row = dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), stops=int((t.reason == 'stop').sum()), worst_trade=round(float(t.ret.min()), 2),
                   S=[p['S'] for p in per.values()], GM=[p['GM'] for p in per.values()], losing_months=[p['neg'] for p in per.values()],
                   worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()], trades_by_year=[p['n'] for p in per.values()],
                   level1_three_goals=bool(three), level1_four_goals=bool(four), excess_vs_every_day=ex,
                   unhedged=dict(G=round(float(un.ret.mean()), 3) if len(un) else None, losing_months=[p['neg'] for p in pu.values()], worst_month=[p['worst'] for p in pu.values()]),
                   gate=dict(A=bool(a_ok), B=bool(b_ok), E=bool(e_ok)))
        if a_ok and b_ok:
            passed = 0; allr = []
            for s, ms in models.items():
                ts = ms.run(cfg, last_day=last_day); ps = stats(ts, avail); allr.append(ts.ret); passed += sum(p['s_ok'] and p['gm_ok'] for p in ps.values())
            row['gate']['C'] = bool(passed >= 14 and float(pd.concat(allr).mean()) >= 1.0)
            tsh = m.run(cfg, start_bar='next1000', last_day=last_day); psh = stats(tsh, avail)
            row['gate']['D'] = bool(len(tsh) and tsh.ret.mean() >= 1.0 and all(p['s_ok'] and p['gm_ok'] for p in psh.values()))
        row['passes'] = all(row['gate'].get(k, False) for k in 'ABCDE')
        res[ck] = row
        print(f"{cfg['anchors']:4s} w{cfg['w']} k{cfg['k']} T{cfg['T']} s{cfg['s']} {cfg['sides']:4s} | n {row['n']:3d} G {row['G']:5.2f} WR {row['WR']:5.1f} | S {row['S']} GM {row['GM']} "
              f"neg {row['losing_months']} worst {row['worst_month']} | unhedged G {row['unhedged']['G']} neg {row['unhedged']['losing_months']} worst {row['unhedged']['worst_month']} | "
              f"{''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    rows = [v for v in res.values() if 'G' in v]
    # what goal 4 demands: best observed monthly mean and spread of trade totals, and what would be needed
    summ = dict(settings=len(res), passes=sum(v['passes'] for v in rows), gate_A=sum(v['gate']['A'] for v in rows),
                level1_three=sum(v['level1_three_goals'] for v in rows), level1_four=sum(v['level1_four_goals'] for v in rows),
                keep_losing_month_rule_all_years=sum(all(n <= 2 for n in v['losing_months']) and min(v['worst_month']) >= -3 for v in rows),
                most_GM_months_worst_year=max(min(v['GM']) for v in rows), best_G=max(v['G'] for v in rows))
    print('SUMMARY', summ, '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(model='V. Sector-anchored hedged reversion (Stage 16)', cutoff=cut, family_size=len(FAMILY), months_available=avail,
                   gate=__doc__.split('GATE (as Stage 15):')[1].split('Also reported')[0].strip(), summary=summ, settings=res),
              open(f'{RES}/stage16_anchor_selection.json', 'w'), indent=1, default=str)


# ------------------------------------------------------------------ V2: the same pair, checked four times a day
CHECKS = [630, 750, 870, 950]          # 10:30, 12:30, 14:30, 15:50 (minutes after midnight, bar end)
FAMILY2 = [dict(w=w, k=k, T=T, s=s_, K=K) for w in (10, 20) for k in (1.0, 1.5) for (T, s_) in ((2.0, 2.0), (3.0, 3.0), (2.0, 1.5)) for K in (4, 6)]


def hedged_from_bar(dt, stock, anchor, d, k, beta, side, T, s):
    i = dt.pos[d]; tm, cs, ca = pair_day(dt, stock, anchor, d); c0, a0 = float(cs[k]), float(ca[k])
    last = min(i + HOLD, len(dt.days) - 1)
    for j in range(i, last + 1):
        dd = dt.days[j]; tm, cs, ca = pair_day(dt, stock, anchor, dd); st = k + 1 if j == i else 0
        if st >= len(tm):
            continue
        pnl = side * ((cs[st:] / c0 - 1) - beta * (ca[st:] / a0 - 1)) * 100
        hit = np.where((pnl >= T) | (pnl <= -s))[0]
        if len(hit):
            v = float(pnl[hit[0]])
            return dict(exit_date=dd, ret=v, reason='target' if v >= T else 'stop', entry=c0)
    tm, cs, ca = pair_day(dt, stock, anchor, dt.days[last])
    return dict(exit_date=dt.days[last], ret=float(side * ((cs[-1] / c0 - 1) - beta * (ca[-1] / a0 - 1)) * 100), reason='time', entry=c0)


def intraday_signals(dt, m, stock, anchor, w):
    """z at each checkpoint: (last w-1 daily residuals + today's residual so far) / (60-day spread x sqrt(w)).
    Uses only the beta and residuals known at the previous close and today's prices up to the checkpoint."""
    beta, e = m.k[anchor]; hist = e.rolling(w - 1).sum(); sd = e.rolling(60).std()
    out = []
    for i in range(1, len(dt.days)):
        d, p = dt.days[i], dt.days[i - 1]
        b, h, sg = beta.get(p, np.nan), hist.get(p, np.nan), sd.get(p, np.nan)
        cp, ap = dt.D[stock].p_dec.get(p, np.nan), dt.D[anchor].p_dec.get(p, np.nan)
        if np.isnan(b) or np.isnan(h) or np.isnan(sg) or np.isnan(cp) or np.isnan(ap):
            continue
        tm, cs, ca = pair_day(dt, stock, anchor, d)
        for t in CHECKS:
            kk = np.where(tm <= t - 5)[0]                     # the bar that ends at t
            if not len(kk):
                continue
            kk = int(kk[-1]); part = np.log(cs[kk] / cp) - b * np.log(ca[kk] / ap)
            out.append((d, t, kk, (h + part) / (sg * np.sqrt(w)), b))
    return pd.DataFrame(out, columns=['date', 'check', 'bar', 'z', 'beta'])


def run2(dt, m, stock, cfg, sig, years=YEARS, every=False, last_day=None, cache=None):
    rows = []; open_x = []
    q = sig if every else sig[(sig.z <= -cfg['k']) | (sig.z >= cfg['k'])]
    for r in q.itertuples():
        d = r.date
        if d.year not in years or (last_day is not None and d > last_day):
            continue
        side = 1 if (every or r.z <= -cfg['k']) else -1
        if not every:
            open_x = [x for x in open_x if x > (d, r.check)]
            if len(open_x) >= cfg['K']:
                continue
            closed = sum(x['ret'] for x in rows if (x['entry_date'].year, x['entry_date'].month) == (d.year, d.month) and x['exit_date'] < d)
            if closed < BUDGET:
                continue
        key = (d, r.bar, side, cfg['T'], cfg['s'])
        if cache is not None and key in cache:
            tr = cache[key]
        else:
            tr = hedged_from_bar(dt, stock, 'XLE', d, r.bar, r.beta, side, cfg['T'], cfg['s'])
            if cache is not None:
                cache[key] = tr
        rows.append(dict(signal_day=d, entry_date=d, check=r.check, side=side, beta=round(r.beta, 3), **tr))
        open_x.append((tr['exit_date'], 2000))
    return pd.DataFrame(rows)


def select2():
    t0 = time.time(); cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29'
    dt = Data(['CNQ', 'SU', 'CVE', 'IMO', 'XOM', 'CVX', 'XLE', 'XOP']); assert dt.cal.max() <= pd.Timestamp('2023-12-29')
    folds = [dt.cal[dt.cal.year == y][0] for y in YEARS]
    m = Model(dt, 'CNQ', folds); last_day = dt.days[-HOLD - 2]
    sigs = {w: intraday_signals(dt, m, 'CNQ', 'XLE', w) for w in (10, 20)}
    first = sigs[20][sigs[20].date >= '2021-01-01'].date.min(); avail = {2021: 12 - first.month + 1, 2022: 12, 2023: 12}
    cache = {}; res = {}
    ev = {}
    for cfg in FAMILY2:
        t = run2(dt, m, 'CNQ', cfg, sigs[cfg['w']], last_day=last_day, cache=cache); ck = json.dumps(cfg, sort_keys=True)
        if len(t) < 10:
            res[ck] = dict(n=int(len(t)), passes=False); continue
        per = stats(t, avail); G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
        a_ok = all(p['S'] >= p['need'] + 1 and p['GM'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -3 for p in per.values()) and G >= 1.25 and WR >= 55
        three = G >= 1 and WR >= 50 and all(p['s_ok'] for p in per.values()); four = three and all(p['gm_ok'] for p in per.values())
        ek = (cfg['w'], cfg['T'], cfg['s'])
        if ek not in ev:
            e_ = run2(dt, m, 'CNQ', cfg, sigs[cfg['w']][sigs[cfg['w']].check == 950], every=True, last_day=last_day, cache=cache)
            ev[ek] = e_.groupby(e_.entry_date.dt.year).ret.mean()
        ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - ev[ek].get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in YEARS}
        row = dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), S=[p['S'] for p in per.values()], GM=[p['GM'] for p in per.values()],
                   losing_months=[p['neg'] for p in per.values()], worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()],
                   trades_by_year=[p['n'] for p in per.values()], level1_three_goals=bool(three), level1_four_goals=bool(four), excess_vs_every_day=ex,
                   gate=dict(A=bool(a_ok), B=bool(all(v is not None and v > 0 for v in ex.values()))))
        row['passes'] = False if not (row['gate']['A'] and row['gate']['B']) else None
        res[ck] = row
        print(f"V2 w{cfg['w']} k{cfg['k']} T{cfg['T']} s{cfg['s']} K{cfg['K']} | n {row['n']:3d} {row['trades_by_year']} G {row['G']:5.2f} WR {row['WR']:5.1f} | S {row['S']} GM {row['GM']} "
              f"neg {row['losing_months']} worst {row['worst_month']} | {''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    rows = [v for v in res.values() if 'G' in v]
    summ = dict(settings=len(res), gate_A=sum(v['gate']['A'] for v in rows), level1_three=sum(v['level1_three_goals'] for v in rows),
                level1_four=sum(v['level1_four_goals'] for v in rows),
                keep_losing_month_rule_all_years=sum(all(n <= 2 for n in v['losing_months']) and min(v['worst_month']) >= -3 for v in rows),
                most_GM_months_worst_year=max(min(v['GM']) for v in rows), best_G=max(v['G'] for v in rows))
    print('SUMMARY V2', summ, '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(model='V2. Sector-anchored hedged reversion, four checks a day (Stage 16)', cutoff=cut, family=FAMILY2, checks=CHECKS, summary=summ, settings=res),
              open(f'{RES}/stage16_anchor_v2_selection.json', 'w'), indent=1, default=str)


# ------------------------------------------------------------------ one run on 2024-2026 at the owner's request
NAME = 'V16_sector_anchor'
ART = 'stage16_frozen_V16.json'
BLIND_YEARS = [2024, 2025, 2026]; BLIND_MONTHS = {2024: 12, 2025: 12, 2026: 11}
# choice rule, stated to the owner before the run: among the settings that kept the losing-month rule in all
# three training years, the most months of +5% in the worst year, then the most S months in the worst year,
# then the highest G.


def _choose(res):
    keep = {k: v for k, v in res.items() if 'G' in v and all(n <= 2 for n in v['losing_months']) and min(v['worst_month']) >= -3}
    return max(keep, key=lambda k: (min(keep[k]['GM']), min(keep[k]['S']), keep[k]['G']))


def _noise(y, x, cal, start):
    m = (cal < start) & y.notna().values & x.notna().values
    bo = np.polyfit(x.values[m], y.values[m], 1)[0]
    return float(np.var(y.values[m] - bo * x.values[m]))


def freeze():
    import hashlib
    cut = os.environ.get('S13_CUTOFF', ''); assert cut == '2023-12-29'
    res = json.load(open(f'{RES}/stage16_anchor_selection.json'))['settings']; ck = _choose(res); cfg = json.loads(ck)
    dt = Data(['CNQ', 'XLE', 'XOP', 'SU', 'CVE', 'IMO']); assert dt.cal.max() <= pd.Timestamp('2023-12-29')
    folds = [dt.cal[dt.cal.year == y][0] for y in YEARS]; m = Model(dt, 'CNQ', folds)
    t = m.run(cfg, last_day=dt.days[-HOLD - 2]); first = m.z('XLE', 20).loc['2021-01-01':].dropna().index[0]
    per = stats(t, {2021: 12 - first.month + 1, 2022: 12, 2023: 12}); rec = res[ck]
    got = (int(len(t)), round(float(t.ret.mean()), 3), [p['S'] for p in per.values()], [p['GM'] for p in per.values()], [p['neg'] for p in per.values()])
    assert got == (rec['n'], rec['G'], rec['S'], rec['GM'], rec['losing_months']), (got, rec)
    R = _noise(dt.r('CNQ'), dt.r('XLE'), dt.cal, pd.Timestamp('2024-01-01'))
    art = dict(name=NAME, setting=cfg, choice_rule='keeps the losing-month rule in all training years; most GM months in the worst year, then S, then G',
               kalman_noise_R_for_2024_on=R, training_result=rec, gate_passed=False, frozen_on=str(pd.Timestamp.now()),
               note="run at the owner's request (2026-12-02) without passing the gate")
    blob = json.dumps(art, sort_keys=True, default=str).encode(); open(f'{RES}/{ART}', 'wb').write(blob)
    print('frozen', cfg, 'reproduces', got, 'R', R, 'sha', hashlib.sha256(blob).hexdigest()[:16], flush=True)


def run_blind(verify=False, dry=False):
    import hashlib
    logf = f'{RES}/stage13_BLIND_RUN_LOG.json'; resf = f'{RES}/stage13_blind_results.json'
    log = json.load(open(logf)) if os.path.exists(logf) else {}; allres = json.load(open(resf)) if os.path.exists(resf) else {}
    if not dry and (NAME in log) != verify:
        sys.exit('Refused: model V has already had its one run on 2024-2026 (use verify).' if not verify else 'Nothing to verify.')
    assert bool(os.environ.get('S13_CUTOFF')) == dry
    blob = open(f'{RES}/{ART}', 'rb').read(); sha = hashlib.sha256(blob).hexdigest(); fz = json.loads(blob); cfg = fz['setting']
    dt = Data(['CNQ', 'XLE', 'XOP', 'SU', 'CVE', 'IMO'])
    if dry:
        yrs, months, folds = [2023], {2023: 9}, [dt.cal[dt.cal.year == y][0] for y in YEARS]; last = pd.Timestamp('2023-09-29')
    else:
        assert dt.cal.max() >= pd.Timestamp('2026-11-18')
        assert abs(_noise(dt.r('CNQ'), dt.r('XLE'), dt.cal, pd.Timestamp('2024-01-01')) - fz['kalman_noise_R_for_2024_on']) < 1e-15, 'training rows differ'
        yrs, months = BLIND_YEARS, BLIND_MONTHS; last = pd.Timestamp(L.BLIND_END)
        folds = [dt.cal[dt.cal.year == y][0] for y in YEARS] + [dt.cal[dt.cal.year == 2024][0]]
    m = Model(dt, 'CNQ', folds)
    t = m.run(cfg, years=yrs, last_day=last)
    if dry:
        t = t[t.entry_date <= last]
    per = {}
    for y in yrs:
        ty = t[t.entry_date.dt.year == y]; g = ty.groupby(ty.entry_date.dt.month).ret; tot = g.sum(); need = int(np.ceil(8 / 12 * months[y]))
        per[y] = dict(n=int(len(ty)), G=round(float(ty.ret.mean()), 3) if len(ty) else None, WR=round(float((ty.ret > 0).mean() * 100), 1) if len(ty) else None,
                      S=int((g.mean() > 1).sum()), GM=int((tot >= 5).sum()), losing_months=int((tot.round(2) < 0).sum()),
                      worst_month=round(float(tot.min()), 2) if len(tot) else 0.0, months_with_trades=int(len(tot)), need=need, total_pct=round(float(ty.ret.sum()), 1))
    r = t.ret.values; rng = np.random.default_rng(0); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)] if len(r) else [np.nan]
    ev = m.run(cfg, years=yrs, every_day=True, last_day=last); evy = ev.groupby(ev.entry_date.dt.year).ret.mean()
    un = m.run(cfg, years=yrs, hedge=False, last_day=last)
    upm = un.groupby(un.entry_date.dt.to_period('M')).ret.sum() if len(un) else pd.Series(dtype=float)
    st = dict(setting=cfg, n=int(len(t)), G=round(float(r.mean()), 3) if len(r) else None, WR=round(float((r > 0).mean() * 100), 1) if len(r) else None,
              S=[per[y]['S'] for y in yrs], GM=[per[y]['GM'] for y in yrs], losing_months=[per[y]['losing_months'] for y in yrs],
              worst_month=[per[y]['worst_month'] for y in yrs], per_year=per, G_ci95=[round(float(np.percentile(bs, 2.5)), 2), round(float(np.percentile(bs, 97.5)), 2)],
              worst_trade=round(float(r.min()), 2) if len(r) else None, best_trade=round(float(r.max()), 2) if len(r) else None, exits=t.reason.value_counts().to_dict(),
              sides=t.side.value_counts().to_dict(), every_day_line_by_year={int(k): round(float(v), 3) for k, v in evy.items()},
              excess_over_every_day=round(float(np.mean([x - evy[y] for x, y in zip(t.ret, t.entry_date.dt.year)])), 3) if len(t) else None,
              unhedged_same_entries=dict(G=round(float(un.ret.mean()), 3) if len(un) else None, losing_months=int((upm.round(2) < 0).sum()), worst_month=round(float(upm.min()), 2) if len(upm) else None),
              cost_note='two legs: a 1-cent-per-share cost applies to each leg')
    payload = json.dumps(st, sort_keys=True, default=str)
    if dry:
        print('DRY 2023 Jan-Sep', {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'exits')}, flush=True); return
    if verify:
        print('VERIFY', NAME, 'identical' if json.dumps(allres[NAME], sort_keys=True, default=str) == payload else 'DIFFERENT', flush=True); return
    allres[NAME] = json.loads(payload)
    log[NAME] = dict(frozen_artefact=ART, frozen_sha256=sha, ran_on=str(pd.Timestamp.now()), blind_window=[L.BLIND_START, L.BLIND_END], blind_look_number=len(log) + 1,
                     project_test_run_number=25, result_sha256=hashlib.sha256(payload.encode()).hexdigest(), gate_passed=False,
                     note="run at the owner's request (2026-12-02) without passing the gate")
    json.dump(allres, open(resf, 'w'), indent=1); json.dump(log, open(logf, 'w'), indent=1)
    t = t.assign(model=NAME, entry_time='16:00')
    t[['model', 'signal_day', 'entry_date', 'entry_time', 'exit_date', 'anchor', 'side', 'beta', 'ret', 'reason']].to_csv(f'{RES}/stage16_blind_trades.csv', index=False)
    t.assign(method=NAME, entry_price=t.entry, pnl=t.ret / 100 * t.entry)[['method', 'entry_date', 'entry_time', 'entry_price', 'pnl']].to_csv(f'{RES}/stage16_blind_trades_LOCAL_ONLY.csv', index=False)
    print(NAME, {k: st[k] for k in ('n', 'G', 'WR', 'S', 'GM', 'losing_months', 'worst_month', 'G_ci95', 'worst_trade', 'exits', 'sides', 'excess_over_every_day', 'unhedged_same_entries')}, flush=True)
    print('   by year', {y: (p['n'], p['G'], p['WR'], p['S'], p['GM'], p['losing_months'], p['worst_month'], p['months_with_trades'], p['total_pct']) for y, p in per.items()}, flush=True)


if __name__ == '__main__':
    {'select': select, 'select2': select2, 'freeze': freeze, 'dry': lambda: run_blind(dry=True), 'blind': run_blind, 'verify': lambda: run_blind(verify=True)}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
