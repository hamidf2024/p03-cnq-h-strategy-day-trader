"""
Stage 21: model AA, a "guarded pyramid" built from the strengths of the tested models (training years only).

Owner's request (2026-12-02): "design and develop new model/method based on advantages of each model to reach our
4 goals".

What each earlier model contributed, and what AA takes from it:
  M  (best profit per trade)    one campaign a month, entered at the close of the signal day, sold at a target
  Z  (best win rate, a 2026     trade only when CNQ's current price regime (Bayesian change points) has lasted
      that met goal 4)          at least 20 sessions
  E/R, Y, T (the forecasts)     the entry score is the average trailing rank of three different out-of-fold
                                forecasts: model R (trees, 20 sessions), the Stage 20 LSTM (5 sessions) and model T's
                                wavelet-feature trees (20 sessions)
  O  (most months of +5%)       a second $1,000 buy in the same month, so one month can reach +5%
  V  (shallow losing months)    losses capped by design, not by hedging (hedging removed the profit)
And the fix for what broke every one of them: a month in which both buys hit a 15% stop loses about 30%, far below
goal 4's -10% floor. In AA:
  * the stop is at most 9.5%, so one stopped trade keeps the month inside the floor;
  * the SECOND buy is made only after the first is already up a% (it is bought at that level, the same month), and at
    that moment the first buy's stop moves to its entry price. So a month can lose at most one stop (about -s%),
    while a month in which both reach the target makes 2T%.
  * after a stopped first buy, nothing more is bought that month.

Family (fixed before any result was computed, 72 settings): consensus rank q 0.5 / 0.6; regime filter on / off;
target T 3 / 4 / 5%; stop s 5 / 7 / 9.5%; pyramid trigger a 1.5 / 2.5%; time limit 60 sessions.
Gate (as Stages 15-20, goal 4 with the -10% floor): A margin of one month on S and GM in each of 2021-2023, at most two
losing months none below -10%, G >= 1.25%, WR >= 55%; B beats the same campaign entered on the first allowed day of each month
(no forecast) in every year;
C the same setting with each peer stock's own scores reaches level 1 on S and GM in >= 14 of 18 stock-years with
G >= 1%; D the first buy moved to 10:00 the next session still reaches level 1 on all four in every year with
G >= 1%; E beats model M's design (R forecast, one buy at the close, +4%, 15% stop) on the same years.

Usage: S13_CUTOFF=2023-12-29 python3 src/stage21_pyramid.py select
"""
import json, os, sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15, stage20_lib as TL

RES = TL.RES
HOLD = 60
FAMILY = [dict(q=q, regime=rg, T=T, s=s, a=a) for q in (0.5, 0.6) for rg in (True, False) for T in (3.0, 4.0, 5.0)
          for s in (5.0, 7.0, 9.5) for a in (1.5, 2.5)]
# AA2 (added after AA's result, same day, before computing it): up to 3 campaigns a month, a new one only once the
# month's trades so far have all closed with a positive total. Targets 2.5 / 3%, stops 5 / 7 / 9.5%, trigger 1.5 / 2.5%.
FAMILY2 = [dict(q=q, regime=rg, T=T, s=s, a=a, repeat=3) for q in (0.5, 0.6) for rg in (True, False) for T in (2.5, 3.0)
           for s in (5.0, 7.0, 9.5) for a in (1.5, 2.5)]


# ------------------------------------------------------------------ trade engine (5-minute bars)
def walk(tape, day, k, entry, T, stop_px, hold, trig=None, month=None):
    """Walk bars after bar k of `day`. Returns dict(exit_day, exit_px, reason, trig_day, trig_bar, trig_px).
    stop_px may be raised to `entry` once the pyramid trigger (price >= trig) is hit within `month`."""
    i = tape.pos[day]; tp = entry * (1 + T / 100); last = min(i + hold, len(tape.days) - 1); sl = stop_px; tr = None
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(k + 1 if j == i else 0, len(o)):
            if l[b] <= sl:
                return dict(exit_day=d, exit_px=min(o[b], sl), reason='stop' if sl < entry else 'breakeven', trig=tr)
            if h[b] >= tp:
                if trig is not None and tr is None and (d.year, d.month) == month:     # target bar also passes the trigger
                    tr = (d, b, max(o[b], trig))
                return dict(exit_day=d, exit_px=max(o[b], tp), reason='target', trig=tr)
            if trig is not None and tr is None and h[b] >= trig and (d.year, d.month) == month:
                tr = (d, b, max(o[b], trig)); sl = max(sl, entry)              # second buy; first buy's stop to entry
    d = tape.days[last]
    return dict(exit_day=d, exit_px=float(tape.bars[d][4][-1]), reason='time', trig=tr)


def walk_from(tape, day, b, entry, T, s, hold):
    """Second buy filled at `entry` during bar b of `day`; exit checked from the next bar."""
    return walk(tape, day, b, entry, T, entry * (1 - s / 100), hold)


def month_campaign(tape, sd, cfg, shift=False):
    """The month's trades for signal day sd: first buy at the close (or 10:00 next session if shift), second buy if triggered."""
    i = tape.pos[sd]
    if shift:
        if i + 1 >= len(tape.days) - 1:
            return []
        d1 = tape.days[i + 1]; k1 = tape.bar_index(d1, '10:00')
    else:
        d1, k1 = sd, len(tape.bars[sd][0]) - 1
    e1 = float(tape.bars[d1][4][k1]); month = (d1.year, d1.month)
    r1 = walk(tape, d1, k1, e1, cfg['T'], e1 * (1 - cfg['s'] / 100), HOLD, trig=e1 * (1 + cfg['a'] / 100), month=month)
    rows = [dict(signal_day=sd, entry_date=d1, exit_date=r1['exit_day'], ret=(r1['exit_px'] / e1 - 1) * 100, reason=r1['reason'], leg=1,
                 entry_price=e1, entry_min=int(tape.bars[d1][0][k1]) + 5)]
    if r1['trig'] is not None:
        d2, b2, e2 = r1['trig']
        if b2 < len(tape.bars[d2][0]) - 1 or tape.pos[d2] < len(tape.days) - 1:
            r2 = walk_from(tape, d2, b2, e2, cfg['T'], cfg['s'], HOLD)
            rows.append(dict(signal_day=sd, entry_date=d2, exit_date=r2['exit_day'], ret=(r2['exit_px'] / e2 - 1) * 100, reason=r2['reason'], leg=2,
                             entry_price=float(e2), entry_min=int(tape.bars[d2][0][b2]) + 5))
    return rows


# ------------------------------------------------------------------ scores
def consensus(bench):
    """Average trailing rank of three out-of-fold forecasts per stock (model R 20d, LSTM 5d, wavelet trees 20d)."""
    import stage20_deep as DP, stage15_blind as SB
    lstm, _ = DP.run_model(bench, TL.sequences(bench, L_=DP.L_), 'LSTM', 5)
    pw, wcols = SB.with_wavelets(bench.p14, bench.D, bench.cal)
    qw = S15.oof_gbm(bench, bench.feats + wcols, extra=pw[wcols]); wav = S15.by_stock(qw)
    out, parts = {}, {}
    for s in L.STOCKS:
        r = [P.trailing_rank(x[s].sort_index()) for x in (bench.ref, lstm, wav)]
        parts[s] = pd.concat(r, axis=1, keys=['R', 'LSTM', 'WAV'])
        out[s] = parts[s].mean(axis=1, skipna=False)
    return out, parts


def regime(bench):
    from stage20_blind import regime_age
    return {s: regime_age(bench.p14[bench.p14.stock == s].set_index('date')) for s in L.STOCKS}


# ------------------------------------------------------------------ evaluation
def trades_for(bench, s, score, age, cfg, shift=False, every_day=False):
    """One campaign a month (AA); with cfg['repeat'] (AA2) a further campaign may start in the same month, on a later
    signal day, only after every trade of the month so far has closed and the month's closed total is above zero
    (so the month can still lose at most about one stop)."""
    tape = bench.tapes[s]; valid = bench.valid[s]; end = bench.end[s]; first = score.dropna().index[0]
    months = {}
    for d, v in score.items():
        if d < first or d > end or not valid.get(d, False) or d not in tape.pos:
            continue
        if cfg['regime'] and not (age.get(d, 0) >= 20):
            continue
        if every_day or (not np.isnan(v) and v >= cfg['q']):
            months.setdefault((d.year, d.month), []).append(d)
    rows = []
    for days in months.values():
        done, last_exit, total = 0, None, 0.0
        for sd in days:
            if done and (not cfg.get('repeat') or done >= cfg.get('repeat', 1) or sd <= last_exit or total <= 0):
                continue
            r = month_campaign(tape, sd, cfg, shift)
            if not r:
                continue
            rows += r; done += 1; last_exit = max(x['exit_date'] for x in r); total += sum(x['ret'] for x in r)
            if done == 1 and not cfg.get('repeat'):
                break
    t = pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'leg', 'entry_price', 'entry_min'])
    return t, first


def score_setting(bench, cons, ages, cfg):
    t, first = trades_for(bench, 'CNQ', cons['CNQ'], ages['CNQ'], cfg)
    if len(t) < 10:
        return dict(n=int(len(t)), passes=False)
    avail = bench.months_avail(first, bench.end['CNQ']); per = bench.year_stats(t, avail)
    G, WR = float(t.ret.mean()), float((t.ret > 0).mean() * 100)
    row = dict(n=int(len(t)), second_buys=int((t.leg == 2).sum()), G=round(G, 3), WR=round(WR, 1), stops=int((t.reason == 'stop').sum()),
               S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()], losing_months=[p['neg'] for p in per.values()],
               worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()], G_by_year=[p['G'] for p in per.values()],
               worst_trade=round(float(t.ret.min()), 2))
    row['years_all_four'] = TL.years_all_four(row)
    row['level1_all_four'] = bool(G >= 1 and WR >= 50 and row['years_all_four'] == 3)
    a_ok = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and G >= 1.25 and WR >= 55)
    te, _ = trades_for(bench, 'CNQ', cons['CNQ'], ages['CNQ'], cfg, every_day=True)
    by = te.groupby(te.entry_date.dt.year).ret.mean()
    ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - by.get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in S15.YEARS}
    gate = dict(A=a_ok, B=all(v is not None and v > 0 for v in ex.values()))
    gate['E'] = bool(G > REF_G)
    row['excess_vs_every_day'] = ex
    if a_ok and gate['B']:
        passed, allr = 0, []
        for s in L.STOCKS:
            ts, fs = trades_for(bench, s, cons[s], ages[s], cfg)
            if len(ts):
                ps = bench.year_stats(ts, bench.months_avail(fs, bench.end[s])); allr.append(ts.ret)
                passed += sum(p['s_ok'] and p['gm_ok'] for p in ps.values())
        gx = float(pd.concat(allr).mean()); gate['C'] = bool(passed >= 14 and gx >= 1.0); row['peers'] = dict(stock_years=passed, G=round(gx, 3))
        tsft, _ = trades_for(bench, 'CNQ', cons['CNQ'], ages['CNQ'], cfg, shift=True); ps = bench.year_stats(tsft, avail)
        gate['D'] = bool(len(tsft) and tsft.ret.mean() >= 1.0 and all(p['s_ok'] and p['gm_ok'] for p in ps.values()))
        row['entry_shift'] = dict(G=round(float(tsft.ret.mean()), 3), S=[p['S'] for p in ps.values()], GM5=[p['GM5'] for p in ps.values()])
    row['gate'] = gate; row['passes'] = bool(all(gate.get(k, False) for k in 'ABCDE'))
    return row


REF_G = None


def select(family=None, fname='stage21_pyramid_selection.json'):
    global REF_G
    family = family or FAMILY
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench(); cons, parts = consensus(bench); ages = regime(bench)
    print(f'scores ready ({time.time() - t0:.0f}s)', flush=True)
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, _ = bench.run('CNQ', 'REF', bench.ref['CNQ'], cfgM)
    REF_G = float(tm.ret.mean())
    c = parts['CNQ'].dropna(); corr = c.corr(method='spearman').round(2).to_dict()
    ic = {k: round(float(c[k].corr(bench.p14[bench.p14.stock == 'CNQ'].set_index('date').fwd20.reindex(c.index), method='spearman')), 3) for k in c}
    cons_ic = round(float(cons['CNQ'].dropna().corr(bench.p14[bench.p14.stock == 'CNQ'].set_index('date').fwd20.reindex(cons['CNQ'].dropna().index), method='spearman')), 3)
    print('rank correlation between the three forecasts (CNQ):', corr, '| IC with 20-session return:', ic, 'consensus', cons_ic, flush=True)
    out = dict(cutoff=cut, family_size=len(family), reference_M_design_G=round(REF_G, 3), forecast_rank_corr_CNQ=corr, forecast_ic20_CNQ=ic,
               consensus_ic20_CNQ=cons_ic, settings={})
    for cfg in family:
        r = score_setting(bench, cons, ages, cfg); out['settings'][json.dumps(cfg, sort_keys=True)] = r
        if 'G' in r:
            print(f"rep{cfg.get('repeat', 1)} q{cfg['q']} reg{int(cfg['regime'])} T{cfg['T']} s{cfg['s']} a{cfg['a']} | n {r['n']} (2nd {r['second_buys']}) G {r['G']:5.2f} WR {r['WR']:5.1f} "
                  f"S {r['S']} GM {r['GM5']} neg {r['losing_months']} worst {r['worst_month']} need {r['need']} | yrs4 {r['years_all_four']} | "
                  f"{''.join(k if v else '-' for k, v in r['gate'].items())}", flush=True)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items() if 'G' in v]
    out['summary'] = dict(passes=sum(r['passes'] for r in rows), gate_A=sum(r['gate']['A'] for r in rows),
                          level1_all_four=sum(r['level1_all_four'] for r in rows),
                          most_years_all_four=max(r['years_all_four'] for r in rows),
                          settings_with_3_years=sum(r['years_all_four'] == 3 for r in rows),
                          settings_with_2_years=sum(r['years_all_four'] == 2 for r in rows),
                          worst_month_min_over_settings=min(min(r['worst_month']) for r in rows))
    out['closest'] = sorted(rows, key=lambda r: (r['passes'], r['years_all_four'], r['G'] >= 1 and r['WR'] >= 50, r['G']), reverse=True)[:5]
    print('SUMMARY', out['summary'], flush=True)
    for r in out['closest']:
        print('  closest', r['cfg'], r['n'], r['G'], r['WR'], r['S'], r['GM5'], r['losing_months'], r['worst_month'], r['years_all_four'], r['gate'], r.get('peers'), r.get('entry_shift'), flush=True)
    TL.save(fname, out)


if __name__ == '__main__':
    {'select': select, 'select2': lambda: select(FAMILY2, 'stage21_pyramid2_selection.json')}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
