"""
Stage 26: an oil-event engine around the weekly EIA petroleum status report (plan in docs/20). Training years only.

No EIA download is needed (eia.gov is not reachable from the research machine): the release is placed on the
published schedule and the oil market's reaction stands in for the inventory surprise.
  release   Wednesday 10:30 ET; in a week whose Monday is a market holiday, Thursday 11:00 ET (EIA's practice).
            Checked against USO's volume in the first 5 minutes after the release (should be a spike).
  surprise  USO return over the 30 minutes after the release, divided by the spread of the previous 26 reactions
            (z; at least 10 earlier reactions).
  lag       CNQ's return over the same 30 minutes minus beta x USO's (beta from the previous 60 daily returns).
            A negative lag means CNQ has not yet followed oil.
  trade     buy $1,000 of CNQ at the end of the 30-minute window (11:00, or 11:30 on Thursday releases) when z >= k;
            target / stop / time limit as below. The regime filter uses the regime age at the PREVIOUS close.
Pre-registered family (24 settings, fixed before any result):
  k        0.5 / 1.0
  lag      any / only when CNQ lags oil (lag < 0)
  exit     +2% / 2% stop / 5 sessions, +3% / 3% / 10, +3% / 5% / 10
  regime   off / on (price regime at least 20 sessions old)
Gates as Stage 15 with the -10% floor: A margin; B beats the same exit entered after EVERY release; C the same setting
on SU, CVE, IMO, XOM and CVX (each with its own lag) reaches level 1 on S and GM with the losing-month rule in at least
14 of 18 stock-years with all six; D entry 30 minutes later keeps level 1 on S and GM every year with G >= 1.0%;
E profit per trade above model M's design on the same months; F Gate F (reference: the better of model Z's setting and
M's design on the same months; PBO <= 0.05 over the 24; deflated Sharpe >= 0.95 with all trials counted).
Also reported: the information test (rank correlation of z and of the lag with CNQ's return to the close 1, 3 and 5
sessions later) against a placebo on Tuesdays at the same clock time.
"""
import json, os, sys, time
import numpy as np, pandas as pd
from scipy.stats import spearmanr
import s13_lib as L, stage15_lib as S15, stage20_lib as TL, gate_f as GF
from stage24_accounting import monthly
import stage25_adaptive_exits as S25

FAMILY = [dict(k=k, lag=lg, T=T, s=s, hold=h, regime=rg) for k in (0.5, 1.0) for lg in ('any', 'lagging')
          for (T, s, h) in ((2.0, 2.0, 5), (3.0, 3.0, 10), (3.0, 5.0, 10)) for rg in (False, True)]


def bar_end(tape, d, hhmm):
    """Index of the bar that ends at hh:mm (bar start = hh:mm - 5), or None if missing."""
    h, m = map(int, hhmm.split(':')); stamp = h * 60 + m - 5
    ix = np.where(tape.bars[d][0] == stamp)[0]
    return int(ix[0]) if len(ix) else None


def releases(cal):
    """Release day and clock time for every week in the calendar."""
    days = pd.DatetimeIndex(cal); s = set(days); out = []
    for wk, g in pd.Series(days, index=days).groupby(days.to_period('W-FRI')):
        mon = wk.start_time.normalize() + pd.Timedelta(days=2)          # W-FRI weeks start on Saturday
        holiday_monday = mon not in s
        target = mon + pd.Timedelta(days=3 if holiday_monday else 2)
        if target in s:
            out.append((target, '11:00' if holiday_monday else '10:30'))
    return out


def addm(hhmm, mins):
    h, m = map(int, hhmm.split(':')); t = h * 60 + m + mins; return f'{t // 60:02d}:{t % 60:02d}'


def events(bench, s, shift=0, placebo=False):
    """One row per release: surprise z, lag of stock s, entry bar."""
    uso = bench.tapes.get('USO'); tp = bench.tapes[s]
    du = bench.D['USO'].close; dc = bench.D[s].close
    ru, rc = np.log(du).diff(), np.log(dc).diff()
    beta = (ru.rolling(60, min_periods=40).cov(rc) / ru.rolling(60, min_periods=40).var()).shift(1)
    rel = releases(bench.cal)
    if placebo:
        rel = [(d - pd.Timedelta(days=1), t) for d, t in rel if (d - pd.Timedelta(days=1)) in tp.pos]
    rows = []
    for d, t0 in rel:
        if d not in tp.pos or d not in uso.pos:
            continue
        a, b = bar_end(uso, d, t0), bar_end(uso, d, addm(t0, 30)); ac, bc = bar_end(tp, d, t0), bar_end(tp, d, addm(t0, 30))
        ke = bar_end(tp, d, addm(t0, 30 + shift))
        if None in (a, b, ac, bc, ke):
            continue
        r_o = uso.bars[d][4][b] / uso.bars[d][4][a] - 1; r_c = tp.bars[d][4][bc] / tp.bars[d][4][ac] - 1
        rows.append(dict(date=d, t0=t0, r_oil=r_o, r_cnq=r_c, beta=beta.get(d, np.nan), k_entry=ke))
    e = pd.DataFrame(rows)
    if not len(e):
        return e
    e['sd'] = e.r_oil.rolling(26, min_periods=10).std().shift(1)
    e['z'] = e.r_oil / e.sd
    e['lag'] = e.r_cnq - e.beta * e.r_oil
    return e


def volume_check(bench):
    uso = bench.tapes['USO']; raw = bench.intr['USO']
    v = raw.assign(t=raw.Datetime.dt.hour * 60 + raw.Datetime.dt.minute).set_index(['date', 't']).Volume
    rel = releases(bench.cal); ratios = []
    for d, t0 in rel:
        h, m = map(int, t0.split(':')); t = h * 60 + m
        try:
            x = v.loc[(d, t)]; base = np.median([v.loc[(d, t - 5 * j)] for j in range(2, 8)])
            ratios.append(x / base)
        except KeyError:
            pass
    r = np.array(ratios)
    return dict(releases=len(rel), checked=len(r), median_ratio=round(float(np.median(r)), 2), share_above_2x=round(float((r > 2).mean()), 3))


def walk(tape, day, k, T, st, hold):
    i = tape.pos[day]; e = float(tape.bars[day][4][k]); tp = e * (1 + T / 100); sl = e * (1 - st / 100); last = min(i + hold, len(tape.days) - 1)
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(k + 1 if j == i else 0, len(o)):
            if l[b] <= sl:
                return d, min(o[b], sl), 'stop', e
            if h[b] >= tp:
                return d, max(o[b], tp), 'target', e
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time', e


def trades(bench, s, ev, cfg, age, every=False):
    tape = bench.tapes[s]; end = bench.end[s]; rows = []
    agep = age.shift(1)
    for r in ev.itertuples():
        if r.date > end or not bench.valid[s].get(r.date, False):
            continue
        if not every:
            if np.isnan(r.z) or r.z < cfg['k']:
                continue
            if cfg['lag'] == 'lagging' and not (r.lag < 0):
                continue
            if cfg['regime'] and not agep.get(r.date, 0) >= 20:
                continue
        xd, px, why, e = walk(tape, r.date, r.k_entry, cfg['T'], cfg['s'], cfg['hold'])
        rows.append(dict(signal_day=r.date, entry_date=r.date, exit_date=xd, ret=(px / e - 1) * 100, reason=why, z=r.z, lag=r.lag))
    return pd.DataFrame(rows, columns=['signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'z', 'lag'])


def info_test(bench, ev, s='CNQ'):
    dc = bench.D[s].close; out = {}
    for h in (1, 3, 5):
        fwd = []
        for r in ev.itertuples():
            i = bench.tapes[s].pos.get(r.date)
            if i is None or i + h >= len(bench.tapes[s].days):
                fwd.append(np.nan); continue
            e = bench.tapes[s].bars[r.date][4][r.k_entry]; fwd.append(dc.iloc[dc.index.get_loc(bench.tapes[s].days[i + h])] / e - 1)
        f = pd.Series(fwd, index=ev.index); m = f.notna() & ev.z.notna()
        out[f'{h}d'] = dict(ic_z=round(float(spearmanr(ev.z[m], f[m])[0]), 3), ic_lag=round(float(spearmanr(ev.lag[m], f[m])[0]), 3), n=int(m.sum()),
                            mean_fwd_z_ge_1=round(float(f[m & (ev.z >= 1)].mean() * 100), 2), mean_fwd_all=round(float(f[m].mean() * 100), 2))
    return out


def select():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench()
    from stage13_two_buys import Tape
    bench.tapes['USO'] = Tape(bench.intr['USO'], bench.D['USO'])
    import stage21_pyramid as AA
    ages = AA.regime(bench)
    print(f'ready ({time.time() - t0:.0f}s)', flush=True)
    vc = volume_check(bench); print('release check (USO volume in the first 5 minutes vs the 30 minutes before):', vc, flush=True)
    ev = {s: events(bench, s) for s in L.STOCKS}; evs = events(bench, 'CNQ', shift=30); evp = events(bench, 'CNQ', placebo=True)
    e = ev['CNQ']; print('CNQ releases', len(e), '| z>=0.5', int((e.z >= 0.5).sum()), 'z>=1', int((e.z >= 1).sum()), flush=True)
    info = dict(release=info_test(bench, e), placebo_tuesday=info_test(bench, evp)); print('information test', info, flush=True)
    led = json.load(open('results/experiments/stage22_validation.json')); var_sr = led['variance_of_monthly_sharpe_across_models']
    n_trials = led['trials_total'] + len(FAMILY)
    first = e.date[e.z.notna()].iloc[0]; end = bench.end['CNQ']
    # references on the same months
    refs = {}
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
    tm, fm = bench.run('CNQ', 'REF', bench.ref['CNQ'], cfgM)
    refs['M design'] = dict(G=round(float(tm.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tm, fm, end)))
    allow = {s: (ages[s] >= 20).to_dict() for s in L.STOCKS}
    zd, zf = bench.signal_days('CNQ', 'REF', bench.ref['CNQ'], dict(fam='F1', q=0.5), allow['CNQ'])
    atr = S25.atr20(bench.tapes['CNQ'])
    import stage25b as B; tz = B.campaign(bench.tapes['CNQ'], zd, dict(target='fix3', stop='fix15', be=False, decay=False), atr)
    refs['Z setting'] = dict(G=round(float(tz.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tz, zf, end)))
    ref_p = max(v['p_year']['p_all_four'] for v in refs.values()); REF_G = refs['M design']['G']
    print('references', {k: (v['G'], v['p_year']['p_all_four']) for k, v in refs.items()}, flush=True)
    out = dict(cutoff=cut, family=FAMILY, release_check=vc, information_test=info, references=refs, n_trials=n_trials, settings={}); mats = {}
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True)
        t = trades(bench, 'CNQ', e, cfg, ages['CNQ']); row, per = S25.score(bench, t, first)
        mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['per_month'] = round(len(t) / len(mm), 2); row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr)
        row['exits'] = t.reason.value_counts().to_dict()
        te = trades(bench, 'CNQ', e, cfg, ages['CNQ'], every=True); by = te.groupby(te.entry_date.dt.year).ret.mean()
        ex = {int(y): round(float(g.mean() - by[y]), 2) for y, g in t.groupby(t.entry_date.dt.year).ret}
        peers = {}
        for s in L.STOCKS:
            ts = trades(bench, s, ev[s], cfg, ages[s]); fs_ = ev[s].date[ev[s].z.notna()].iloc[0]; rs, ps = S25.score(bench, ts, fs_, s)
            peers[s] = dict(G=rs['G'], l1_years=S25.l1_years(ps), n=rs['n'])
        tsh = trades(bench, 'CNQ', evs, cfg, ages['CNQ']); rsh, psh = S25.score(bench, tsh, first)
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row.update(excess_vs_every_release=ex, peers=peers, peer_l1_stock_years=sum(v['l1_years'] for v in peers.values()), shift=dict(G=rsh['G'], l1_years=S25.l1_years(psh)),
                   gate=dict(A=A, B=bool(len(ex) == 3 and all(v > 0 for v in ex.values())), C=bool(sum(v['l1_years'] for v in peers.values()) >= 14),
                             D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['G'] > REF_G)))
        out['settings'][key] = row
        print(f"k{cfg['k']} {cfg['lag']:7s} T{cfg['T']} s{cfg['s']} h{cfg['hold']:2d} reg{int(cfg['regime'])} | n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} "
              f"S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} need {row['need']} | P4 {row['p_year']['p_all_four']} P3 {row['p_year']['p_g_wr_s']} "
              f"| ex {ex} | peers {row['peer_l1_stock_years']}/18 | {''.join(k_ if v else '-' for k_, v in row['gate'].items())}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items()]
    for r in rows:
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
        out['settings'][json.dumps(r['cfg'], sort_keys=True)]['gate'] = r['gate']
    out['summary'] = dict(passes=sum(all(r['gate'][k] for k in 'ABCDEF') for r in rows), gate_A=sum(r['gate']['A'] for r in rows), gate_B=sum(r['gate']['B'] for r in rows),
                          best_G=max(r['G'] for r in rows), best_p4=max(r['p_year']['p_all_four'] for r in rows), reference_p4=ref_p, pbo=out['pbo']['pbo'],
                          trades_per_month=[min(r['per_month'] for r in rows), max(r['per_month'] for r in rows)])
    out['closest'] = sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[:4]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage26_eia_engine.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
