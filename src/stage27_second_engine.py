"""
Stage 27: a second, different CNQ engine and its combination with model Z (plan in docs/20). Training years only.

The second engine is a short-horizon reversal rule (the RSI(2) family): buy CNQ at the close after a sharp 1-3 day
drop while the longer trend is up, and sell on the bounce. It trades on different days from model Z's monthly
campaign, so it could add the independent trades goal 4 needs.

Pre-registered family (24 settings, fixed before any result):
  trigger   RSI(2) <= 10 at the close / 3-day return <= -1.5 x ATR20 (about -3.5%)
  trend     close above its 100-day average / CNQ price regime at least 20 sessions old
  exit      bounce: sell at the first close above the 5-day average, 8% stop, 10 sessions
            +3% target / 5% stop / 10 sessions
            +2% target / 3% stop / 5 sessions
  mode      the reversal engine alone / added to model Z's campaign (one account; a reversal buy at the same time as a Z
            buy is skipped, by the same-time rule)
Gates as Stage 15 with the -10% floor. A margin; B (alone) beats the same exit entered at every close; C the same
setting on the six stocks (level 1 on S and GM with the losing-month rule in at least 14 of 18 stock-years); D entry at
10:00 the next session keeps level 1 on S and GM every year at >= 1.0%; E (alone) profit per trade above model M's
design; E (added to Z) chance of a passing year above model Z alone; F Gate F (reference: the better of model Z's
setting and M's design on the same months; PBO <= 0.05 over the 24; deflated Sharpe >= 0.95).
Also reported: the correlation of the reversal engine's monthly results with model Z's (independence).
"""
import json, os, sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage15_lib as S15, stage20_lib as TL, gate_f as GF
from stage24_accounting import monthly
import stage25_adaptive_exits as S25, stage25b as B

FAMILY = [dict(trigger=tg, trend=tr, exit=ex, mode=md) for tg in ('rsi2', 'drop3') for tr in ('sma100', 'regime')
          for ex in ('bounce', 't3s5', 't2s3') for md in ('alone', 'with_Z')]
EXITS = {'bounce': (None, 8.0, 10), 't3s5': (3.0, 5.0, 10), 't2s3': (2.0, 3.0, 5)}


def daily_close(tape):
    return pd.Series({d: float(tape.bars[d][4][-1]) for d in tape.days})


def rsi2(c):
    d = c.diff(); up = d.clip(lower=0); dn = (-d).clip(lower=0)
    au = up.ewm(alpha=0.5, adjust=False).mean(); ad = dn.ewm(alpha=0.5, adjust=False).mean()
    return 100 - 100 / (1 + au / ad.replace(0, np.nan))


def signals(tape, age, atr, cfg, valid, first=None, end=None):
    c = daily_close(tape); r = rsi2(c); sma100 = c.rolling(100, min_periods=100).mean(); r3 = c / c.shift(3) - 1
    a = pd.Series(atr)
    out = []
    for d in c.index:
        if (first is not None and d < first) or (end is not None and d > end) or not valid.get(d, False):
            continue
        trig = r.get(d, np.nan) <= 10 if cfg['trigger'] == 'rsi2' else r3.get(d, np.nan) * 100 <= -1.5 * a.get(d, np.nan)
        trend = c[d] > sma100.get(d, np.nan) if cfg['trend'] == 'sma100' else age.get(d, 0) >= 20
        if bool(trig) and bool(trend):
            out.append(d)
    return out, c


def walk(tape, day, k, cfg, c):
    T, st, hold = EXITS[cfg['exit']]
    sma5 = c.rolling(5).mean()
    i = tape.pos[day]; e = float(tape.bars[day][4][k]); sl = e * (1 - st / 100); tp = e * (1 + T / 100) if T else None
    last = min(i + hold, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, cl = tape.bars[d]
        for b in range(k + 1 if j == i else 0, len(o)):
            if l[b] <= sl:
                return d, min(o[b], sl), 'stop', e
            if tp is not None and h[b] >= tp:
                return d, max(o[b], tp), 'target', e
        if T is None and j > i and cl[-1] > sma5.get(d, np.inf):
            return d, float(cl[-1]), 'bounce', e
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time', e


def trades(tape, days, cfg, c, shift=False, one_open=True):
    rows, busy_until = [], None
    for sd in days:
        if one_open and busy_until is not None and sd <= busy_until:
            continue
        i = tape.pos[sd]
        if shift:
            if i + 1 >= len(tape.days) - 1:
                continue
            d = tape.days[i + 1]; k = tape.bar_index(d, '10:00')
        else:
            d = sd; k = len(tape.bars[d][0]) - 1
        xd, px, why, e = walk(tape, d, k, cfg, c); busy_until = xd
        mins = tape.bars[d][0][k] + 5
        rows.append(dict(signal_day=sd, entry_date=d, entry_time=f'{mins // 60:02d}:{mins % 60:02d}', exit_date=xd, ret=(px / e - 1) * 100, reason=why, engine='reversal'))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'engine'])


def combine(tz, tr):
    tz = tz.assign(engine='Z')[['signal_day', 'entry_date', 'entry_time', 'exit_date', 'ret', 'reason', 'engine']]
    keys = set(zip(tz.entry_date, tz.entry_time))
    tr = tr[[(a, b) not in keys for a, b in zip(tr.entry_date, tr.entry_time)]]
    return pd.concat([tz, tr]).sort_values('entry_date').reset_index(drop=True)


def select():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench()
    import stage21_pyramid as AA
    ages = AA.regime(bench); atr = {s: S25.atr20(bench.tapes[s]) for s in L.STOCKS}
    allow = {s: (ages[s] >= 20).to_dict() for s in L.STOCKS}
    zsig = {s: bench.signal_days(s, 'REF', bench.ref[s], dict(fam='F1', q=0.5), allow[s]) for s in L.STOCKS}
    zc = dict(target='fix3', stop='fix15', be=False, decay=False)
    tz = {s: B.campaign(bench.tapes[s], zsig[s][0], zc, atr[s]) for s in L.STOCKS}
    print(f'ready ({time.time() - t0:.0f}s)', flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); var_sr = led['variance_of_monthly_sharpe_across_models']
    n_trials = led['trials_total'] + 24 + len(FAMILY)                 # Stage 26 + this family
    first, end, tape = zsig['CNQ'][1], bench.end['CNQ'], bench.tapes['CNQ']
    refs = {}
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, fm = bench.run('CNQ', 'REF', bench.ref['CNQ'], cfgM)
    refs['M design'] = dict(G=round(float(tm.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tm, fm, end)))
    mz = monthly(tz['CNQ'], first, end); refs['Z setting'] = dict(G=round(float(tz['CNQ'].ret.mean()), 3), p_year=GF.p_year_passes(mz))
    ref_p = max(v['p_year']['p_all_four'] for v in refs.values()); REF_G = refs['M design']['G']; ZP = refs['Z setting']['p_year']['p_all_four']
    print('references', {k: (v['G'], v['p_year']['p_all_four']) for k, v in refs.items()}, flush=True)
    out = dict(cutoff=cut, family=FAMILY, references=refs, n_trials=n_trials, settings={}); mats = {}
    zmon = mz.set_index('month').sum_gross_pct
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        days, c = signals(tape, ages['CNQ'], atr['CNQ'], cfg, bench.valid['CNQ'], first, end)
        tr = trades(tape, days, cfg, c)
        t = tr if cfg['mode'] == 'alone' else combine(tz['CNQ'], tr)
        row, per = S25.score(bench, t, first)
        mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['per_month'] = round(len(t) / len(mm), 2); row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr)
        rmon = monthly(tr, first, end).set_index('month').sum_gross_pct
        row['reversal_alone'] = dict(n=int(len(tr)), G=round(float(tr.ret.mean()), 3) if len(tr) else None, WR=round(float((tr.ret > 0).mean() * 100), 1) if len(tr) else None,
                                     corr_with_Z_monthly=round(float(rmon.corr(zmon)), 3), exits=tr.reason.value_counts().to_dict())
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        if cfg['mode'] == 'alone':
            every = [d for d in tape.days if bench.valid['CNQ'].get(d, False) and first <= d <= end]
            te = trades(tape, every, cfg, c, one_open=False); by = te.groupby(te.entry_date.dt.year).ret.mean()
            ex = {int(y): round(float(g.mean() - by[y]), 2) for y, g in t.groupby(t.entry_date.dt.year).ret if y in S15.YEARS}
            Bok = bool(len(ex) == 3 and all(v > 0 for v in ex.values())); E = bool(row['G'] > REF_G)
        else:
            ex = None; Bok = None; E = bool(row['p_year']['p_all_four'] > ZP)
        peers = {}
        for s in L.STOCKS:
            ds, cs = signals(bench.tapes[s], ages[s], atr[s], cfg, bench.valid[s], zsig[s][1], bench.end[s])
            ts = trades(bench.tapes[s], ds, cfg, cs); ts = ts if cfg['mode'] == 'alone' else combine(tz[s], ts)
            rs, ps = S25.score(bench, ts, zsig[s][1], s); peers[s] = dict(G=rs['G'], l1_years=S25.l1_years(ps), n=rs['n'])
        tsh = trades(tape, days, cfg, c, shift=True); tsh = tsh if cfg['mode'] == 'alone' else combine(tz['CNQ'], tsh)
        rsh, psh = S25.score(bench, tsh, first)
        row.update(excess_vs_every_day=ex, peers=peers, peer_l1_stock_years=sum(v['l1_years'] for v in peers.values()), shift=dict(G=rsh['G'], l1_years=S25.l1_years(psh)),
                   gate=dict(A=A, B=Bok, C=bool(row and sum(v['l1_years'] for v in peers.values()) >= 14), D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=E))
        out['settings'][key] = row
        ra = row['reversal_alone']
        print(f"{cfg['trigger']:5s} {cfg['trend']:6s} {cfg['exit']:6s} {cfg['mode']:6s} | rev n {ra['n']} G {ra['G']} WR {ra['WR']} corrZ {ra['corr_with_Z_monthly']} | "
              f"n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} need {row['need']} "
              f"| yrs4 {row['years_all_four']} P4 {row['p_year']['p_all_four']} P3 {row['p_year']['p_g_wr_s']} | ex {ex} | peers {row['peer_l1_stock_years']}/18 | "
              f"{''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items()]
    for r in rows:
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
        out['settings'][json.dumps(r['cfg'], sort_keys=True)]['gate'] = r['gate']
    comb = [r for r in rows if r['cfg']['mode'] == 'with_Z']
    out['summary'] = dict(passes=sum(all(r['gate'][k] for k in 'ACDEF') and r['gate']['B'] in (True, None) for r in rows), gate_A=sum(r['gate']['A'] for r in rows),
                          best_reversal_G=max(r['reversal_alone']['G'] or -9 for r in rows), combos_beating_Z_p4=sum(r['gate']['E'] for r in comb),
                          best_combo_p4=max(r['p_year']['p_all_four'] for r in comb), Z_alone_p4=ZP, pbo=out['pbo']['pbo'],
                          corr_with_Z_range=[min(r['reversal_alone']['corr_with_Z_monthly'] for r in rows), max(r['reversal_alone']['corr_with_Z_monthly'] for r in rows)])
    out['closest'] = sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[:4]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage27_second_engine.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
