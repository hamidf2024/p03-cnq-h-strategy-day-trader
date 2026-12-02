"""
Stage 24: change the month's accounting before changing its trades (plan in docs/20). Training years only.

The research (docs/20) found that, under the current per-trade scoring, the lever that most raises the chance of a
year meeting goal 4 is how a month is managed when there are several trades in it: stop opening new trades once the
month's CLOSED trades add up to +5% ("profit lock"), and take part of each trade early ("scale-out"). Both need more
than one or two trades a month, so they are tested on a daily-entry engine (many trades a month, as family F2 of
Stage 15): buy $1,000 at the close of every allowed day whose trailing forecast rank is >= 0.6, at most 5 open,
time limit 10 sessions, CNQ price regime >= 20 sessions old (model Z's filter); a month also stops opening trades once
its closed trades have lost 6% (so it cannot drift far below the -10% floor with the open ones).

Pre-registered family (24 settings, fixed before any result):
  score      model R's 20-session forecast / model AA's three-forecast consensus
  exit       +2% / 2% stop, +3% / 3% stop, +3% / 5% stop
  lock       off / on (no new trade in a month once its closed trades add up to +5%)
  scale-out  off / on (half sold at the target; the other half's stop moves to entry and its target doubles)
Scored as all stages: goals 1-4 with the -10% floor, gate A-E (B: beats the same rules on every allowed day without
the forecast; E: beats model M's design, +1.71% per trade on these years) and the new Gate F (gate_f.py): bootstrap
P(year passes all four) above the reference engines', PBO <= 0.05 across the 24, deflated Sharpe >= 0.95.
"""
import json, os, sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15, stage20_lib as TL, gate_f as GF

RES = TL.RES
FAMILY = [dict(score=sc, T=T, s=s, lock=lk, scale=so) for sc in ('R', 'CONS') for (T, s) in ((2.0, 2.0), (3.0, 3.0), (3.0, 5.0))
          for lk in (False, True) for so in (False, True)]
Q, K, HOLD, LOSS_STOP, LOCK_AT = 0.6, 5, 10, -6.0, 5.0


def leg(tape, day, k, entry, T, stop_px, hold, be_trigger=None):
    """Walk bars after bar k. If be_trigger is set, the stop moves to entry once price reaches it. Returns (exit_day, exit_px, reason)."""
    i = tape.pos[day]; tp = entry * (1 + T / 100); last = min(i + hold, len(tape.days) - 1); sl = stop_px
    for j in range(i, last + 1):
        d = tape.days[j]; mins, o, h, l, c = tape.bars[d]
        for b in range(k + 1 if j == i else 0, len(o)):
            if l[b] <= sl:
                return d, min(o[b], sl), 'stop' if sl < entry else 'breakeven'
            if h[b] >= tp:
                return d, max(o[b], tp), 'target'
            if be_trigger is not None and h[b] >= be_trigger:
                sl = max(sl, entry)
    d = tape.days[last]; return d, float(tape.bars[d][4][-1]), 'time'


def trade(tape, d, cfg):
    k = len(tape.bars[d][0]) - 1; e = float(tape.bars[d][4][k]); sl = e * (1 - cfg['s'] / 100)
    if not cfg['scale']:
        xd, px, why = leg(tape, d, k, e, cfg['T'], sl, HOLD); return dict(exit_date=xd, ret=(px / e - 1) * 100, reason=why)
    x1, p1, w1 = leg(tape, d, k, e, cfg['T'], sl, HOLD)                                   # half at the target
    x2, p2, w2 = leg(tape, d, k, e, 2 * cfg['T'], sl, HOLD, be_trigger=e * (1 + cfg['T'] / 100))   # half rides on
    r = 0.5 * ((p1 / e - 1) + (p2 / e - 1)) * 100
    return dict(exit_date=max(x1, x2), ret=r, reason=w1 + '+' + w2)


def run(bench, s, score, age, cfg, every_day=False, regime=True):
    tape = bench.tapes[s]; valid = bench.valid[s]; end = bench.end[s]
    rk = bench.rank((s, cfg['score']), score) if not every_day else score
    rows, open_x = [], []
    for d, v in rk.items():
        if d > end or not valid.get(d, False) or d not in tape.pos or np.isnan(v):
            continue
        if regime and not age.get(d, 0) >= 20:
            continue
        if not every_day and v < Q:
            continue
        open_x = [x for x in open_x if x > d]
        if len(open_x) >= K:
            continue
        m = (d.year, d.month)
        closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m and r['exit_date'] < d)
        if closed <= LOSS_STOP or (cfg['lock'] and closed >= LOCK_AT):
            continue
        r = trade(tape, d, cfg); r['entry_date'] = d; rows.append(r); open_x.append(r['exit_date'])
    first = rk.dropna().index[0] if rk.notna().any() else bench.cal[0]
    return pd.DataFrame(rows, columns=['entry_date', 'exit_date', 'ret', 'reason']), first


def monthly(t, first, end):
    months = pd.period_range(pd.Timestamp(first).to_period('M'), pd.Timestamp(end).to_period('M'), freq='M').astype(str)
    g = t.groupby(t.entry_date.dt.strftime('%Y-%m')).ret
    m = pd.DataFrame(dict(trades=g.size(), wins=g.apply(lambda r: int((r > 0).sum())), losses=g.apply(lambda r: int((r < 0).sum())),
                          sum_gross_pct=g.sum())).reindex(months).fillna(0)
    return m.rename_axis('month').reset_index()


def select():
    cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
    t0 = time.time(); bench = S15.Bench()
    import stage21_pyramid as AA
    cons, _ = AA.consensus(bench); ages = AA.regime(bench)
    scores = {'R': bench.ref, 'CONS': cons}
    print(f'scores ready ({time.time() - t0:.0f}s)', flush=True)
    ledger = json.load(open('results/experiments/stage22_validation.json')) if os.path.exists('results/experiments/stage22_validation.json') else None
    n_trials = (ledger['trials_total'] if ledger else 20030) + len(FAMILY); var_sr = ledger['variance_of_monthly_sharpe_across_models'] if ledger else 0.036
    # reference engines on the same training months: model Z's setting and model M's design
    cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000'); cfgZ = dict(fam='F1', q=0.5, T=3.0, stop=15.0, hold=60, buys='close+next1000')
    refs = {}
    for nm, cfg, allow in (('M design', cfgM, None), ('Z setting', cfgZ, {s: (ages[s] >= 20).to_dict() for s in L.STOCKS})):
        tr, fr = bench.run('CNQ', 'REF' if allow is None else 'REFZ', bench.ref['CNQ'], cfg, (allow or {}).get('CNQ'))
        refs[nm] = dict(G=round(float(tr.ret.mean()), 3), p_year=GF.p_year_passes(monthly(tr, fr, bench.end['CNQ'])))
    ref_p = max(v['p_year']['p_all_four'] for v in refs.values()); REF_G = refs['M design']['G']
    print('references', refs, flush=True)
    out = dict(cutoff=cut, family=FAMILY, references=refs, settings={}, n_trials=n_trials)
    months_mat = {}
    for cfg in FAMILY:
        t, first = run(bench, 'CNQ', scores[cfg['score']]['CNQ'], ages['CNQ'], cfg)
        avail = bench.months_avail(first, bench.end['CNQ']); per = bench.year_stats(t, avail)
        G, WR = float(t.ret.mean()), float((t.ret > 0).mean() * 100)
        row = dict(n=int(len(t)), per_month=round(len(t) / sum(avail.values()), 2), G=round(G, 3), WR=round(WR, 1),
                   S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()], losing_months=[p['neg'] for p in per.values()],
                   worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()], G_by_year=[p['G'] for p in per.values()])
        row['years_all_four'] = TL.years_all_four(row)
        mm = monthly(t, first, bench.end['CNQ']); months_mat[json.dumps(cfg, sort_keys=True)] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm)
        row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, var_sr)
        te, _ = run(bench, 'CNQ', scores[cfg['score']]['CNQ'], ages['CNQ'], cfg, every_day=True)
        by = te.groupby(te.entry_date.dt.year).ret.mean()
        ex = {y: round(float(t[t.entry_date.dt.year == y].ret.mean() - by.get(y, np.nan)), 2) if (t.entry_date.dt.year == y).any() else None for y in S15.YEARS}
        a_ok = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and G >= 1.25 and WR >= 55)
        row['gate'] = dict(A=a_ok, B=all(v is not None and v > 0 for v in ex.values()), E=bool(G > REF_G))
        row['excess_vs_every_day'] = ex
        out['settings'][json.dumps(cfg, sort_keys=True)] = row
        print(f"{cfg['score']:4s} T{cfg['T']} s{cfg['s']} lock{int(cfg['lock'])} scale{int(cfg['scale'])} | n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} "
              f"S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} need {row['need']} | yrs4 {row['years_all_four']} "
              f"P(yr4) {row['p_year']['p_all_four']} P(G,WR,S) {row['p_year']['p_g_wr_s']} DSR {row['dsr']['dsr']} | {''.join(k if v else '-' for k, v in row['gate'].items())}", flush=True)
    mat = pd.DataFrame(months_mat).fillna(0)
    out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    rows = [dict(cfg=json.loads(k), **v) for k, v in out['settings'].items()]
    for r in rows:
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    # effect of each accounting rule, paired on the other settings
    eff = {}
    for knob in ('lock', 'scale'):
        on = [r for r in rows if r['cfg'][knob]]; d = []
        for r in on:
            twin = [x for x in rows if x['cfg'] == {**r['cfg'], knob: False}][0]
            d.append(dict(dG=r['G'] - twin['G'], dP=r['p_year']['p_all_four'] - twin['p_year']['p_all_four'], dGM=sum(r['GM5']) - sum(twin['GM5']),
                          dneg=sum(r['losing_months']) - sum(twin['losing_months']), dPthree=r['p_year']['p_g_wr_s'] - twin['p_year']['p_g_wr_s']))
        eff[knob] = {k: round(float(np.mean([x[k] for x in d])), 4) for k in d[0]}
    out['paired_effects'] = eff
    out['summary'] = dict(passes=sum(all(r['gate'].get(k, False) for k in 'ABEF') for r in rows), gate_A=sum(r['gate']['A'] for r in rows),
                          most_years_all_four=max(r['years_all_four'] for r in rows), best_p_all_four=max(r['p_year']['p_all_four'] for r in rows),
                          reference_p_all_four=ref_p, pbo=out['pbo']['pbo'])
    out['closest'] = sorted(rows, key=lambda r: (r['years_all_four'], r['p_year']['p_all_four'], r['G']), reverse=True)[:4]
    print('PBO', out['pbo'], '| reality check', out['reality_check']); print('paired effects', eff); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage24_accounting.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
