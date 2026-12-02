"""
Shared bench for Stages 30-33 (plan in docs/20): every candidate changes model Z's campaign in one way (a filter on
its signal days, a different stop, or options instead of shares) and is scored the same way, on the training years
only (data copies cut at 2023-12-29).

Gates (as Stages 25-28, goal 4 with the -10% floor):
  A  CNQ, each training year: S and GM at least need + 1, at most two losing months, none below -10%; G >= 1.25%, WR >= 55%
  B  the change must add something: (filters) the trades it removes made less than the ones it keeps, in every year;
     (other changes) profit per trade above model Z's in every year
  C  the same setting on the six stocks (each with its own forecast, regime and variables): level 1 on S and GM with the
     losing-month rule in at least 14 of 18 stock-years
  D  the other buy pattern (10:00 and 13:00 next session): level 1 on S and GM every year with G >= 1.0%
  E  chance of a passing year (bootstrap) above model Z's on the same months
  F  Gate F: E against the better of model Z's setting and model M's design, PBO <= 0.05 across the family,
     deflated Sharpe >= 0.95 with all trials counted
"""
import json, os, time
import numpy as np, pandas as pd
import s13_lib as L, stage15_lib as S15, stage20_lib as TL, gate_f as GF
from stage24_accounting import monthly
import stage25_adaptive_exits as S25, stage25b as B

ZC = dict(target='fix3', stop='fix15', be=False, decay=False)


class Bench30:
    def __init__(self):
        cut = os.environ.get('S13_CUTOFF', ''); assert cut and cut <= '2023-12-31'
        t0 = time.time(); self.b = b = S15.Bench()
        import stage21_pyramid as AA
        self.ages = AA.regime(b); self.atr = {s: S25.atr20(b.tapes[s]) for s in L.STOCKS}
        self.allow = {s: (self.ages[s] >= 20).to_dict() for s in L.STOCKS}
        self.sig = {s: b.signal_days(s, 'REF', b.ref[s], dict(fam='F1', q=0.5), self.allow[s]) for s in L.STOCKS}
        self.close = {s: b.D[s].close for s in list(b.D)}
        led = json.load(open('results/experiments/stage22_validation.json')); self.var_sr = led['variance_of_monthly_sharpe_across_models']
        self.trials0 = led['trials_total']          # the ledger in stage22_validation.json includes every stage so far
        end = b.end['CNQ']; first = self.sig['CNQ'][1]
        cfgM = dict(fam='F1', q=0.5, T=4.0, stop=15.0, hold=60, buys='close+next1000')
        tm, fm = b.run('CNQ', 'REF', b.ref['CNQ'], cfgM)
        self.tz = {s: B.campaign(b.tapes[s], self.sig[s][0], ZC, self.atr[s]) for s in L.STOCKS}
        self.refs = dict(M=GF.p_year_passes(monthly(tm, fm, end))['p_all_four'], Z=GF.p_year_passes(monthly(self.tz['CNQ'], first, end))['p_all_four'])
        self.ref_p = max(self.refs.values()); self.ZG = round(float(self.tz['CNQ'].ret.mean()), 3)
        zby = self.tz['CNQ'].groupby(self.tz['CNQ'].entry_date.dt.year).ret.mean(); self.zby = {int(k): float(v) for k, v in zby.items()}
        print(f'bench ready ({time.time() - t0:.0f}s); references {self.refs}, Z G {self.ZG}', flush=True)

    def pct_rank(self, x, win=250):
        """Trailing percentile of today's value among the previous `win` values (causal)."""
        return x.rolling(win, min_periods=120).apply(lambda a: (a[:-1] < a[-1]).mean(), raw=True)

    def evaluate(self, name, family, make, n_family, kind='filter', label=lambda c: json.dumps(c, sort_keys=True)):
        """make(cfg, s, buys) -> (trades DataFrame with column ret (% of $1,000), first day). kind: 'filter' or 'change'."""
        b = self.b; end = b.end['CNQ']; first = self.sig['CNQ'][1]
        n_trials = self.trials0 + n_family; out = dict(family=family, references=self.refs, Z_G=self.ZG, n_trials=n_trials, settings={}); mats = {}
        for cfg in family:
            key = label(cfg); t, f0 = make(cfg, 'CNQ', 'close+next1000'); row, per = S25.score(b, t, f0)
            mm = monthly(t, f0, end); mats[key] = mm.set_index('month').sum_gross_pct
            row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, self.var_sr)
            if kind == 'filter':
                tz = self.tz['CNQ']; kept = set(t.signal_day); rem = tz[[d not in kept for d in tz.signal_day]]
                bk = {int(y): (round(float(g.mean()), 2), round(float(rem[rem.entry_date.dt.year == y].ret.mean()), 2) if (rem.entry_date.dt.year == y).any() else None)
                      for y, g in t.groupby(t.entry_date.dt.year).ret if y in S15.YEARS}
                row['kept_vs_removed'] = bk; row['removed'] = int(len(rem)); row['removed_G'] = round(float(rem.ret.mean()), 3) if len(rem) else None
                Bok = bool(len(bk) == 3 and all(r is None or k > r for k, r in bk.values()) and len(rem) > 0)
            else:
                by = t.groupby(t.entry_date.dt.year).ret.mean(); row['G_minus_Z_by_year'] = {int(y): round(float(by.get(y, np.nan) - self.zby.get(y, np.nan)), 2) for y in S15.YEARS}
                Bok = bool(all(v > 0 for v in row['G_minus_Z_by_year'].values()))
            peers = {}
            for s in L.STOCKS:
                ts, fs_ = make(cfg, s, 'close+next1000'); rs, ps = S25.score(b, ts, fs_, s); peers[s] = dict(G=rs['G'], l1_years=S25.l1_years(ps))
            tsh, fsh = make(cfg, 'CNQ', 'next1000+next1300'); rsh, psh = S25.score(b, tsh, fsh)
            A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
            row.update(peers=peers, peer_l1_stock_years=sum(v['l1_years'] for v in peers.values()), shift=dict(G=rsh['G'], l1_years=S25.l1_years(psh)),
                       gate=dict(A=A, B=Bok, C=bool(sum(v['l1_years'] for v in peers.values()) >= 14), D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0),
                                 E=bool(row['p_year']['p_all_four'] > self.refs['Z'])))
            out['settings'][key] = row
            print(f"{name} {key[:70]:70s} | n {row['n']} G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
                  f"| yrs4 {row['years_all_four']} P4 {row['p_year']['p_all_four']} | peers {row['peer_l1_stock_years']}/18 | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
        mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
        for k, r in out['settings'].items():
            r['gate']['F'] = bool(r['p_year']['p_all_four'] > self.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
        rows = list(out['settings'].items())
        out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                              floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                              Z_p4=self.refs['Z'], pbo=out['pbo']['pbo'])
        out['closest'] = [dict(setting=k, **{x: r[x] for x in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'p_year', 'gate', 'peer_l1_stock_years', 'shift')})
                          for k, r in sorted(rows, key=lambda kr: (kr[1]['years_all_four'], kr[1]['p_year']['p_all_four'], kr[1]['G']), reverse=True)[:4]]
        print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
        return out
