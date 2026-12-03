"""
Model AT (Stage 49): the "middle design" (owner, 2026-12-03: "go for middle design"): at most two trades open, CNQ plus
one refiner, sharing one monthly loss budget. Training years only.

Model AQ (several trades at once) gave the +5% months but broke the -10% floor; model AS (one trade at a time) held the
floor but gave too few trades. AT allows a second trade only when the first one can no longer lose:

  - Slot 1: when no trade is open, buy $1,000 at the close of the best candidate: CNQ on its first strong day of the
    month (model R forecast rank >= 0.5, price regime >= 20 sessions: model Z's day) if there is one; otherwise the
    refiner (VLO, MPC, PSX; Stage 45 forecast rank >= 0.5) with the highest rank. Stop = min(15%, 10% + the month's
    closed profit).
  - Breakeven: at the close of a session where an open trade is up at least B% (close vs entry), its stop moves to its
    entry price, so it can no longer lose (gaps aside).
  - Slot 2: while the only open trade is at breakeven, a second trade may be bought at the close, on another stock,
    by the same candidate rule; its stop = min(15%, 10% + the month's closed profit). So the month's open risk never
    exceeds its remaining budget: at most about -10% a month (gaps aside).
  - Target T, time limit 60 sessions; no buy with a stop under 3%; with the lock on, no new buy once the month's closed
    trades reach +5%. Every buy counts in the month it is made.
Family (16): breakeven B 1.5% / 2.0%  x  refiner start rule first strong day of the month / any strong day  x  target
  3% / 3.5%  x  lock on / off.
Gates (as Stages 45 and 48): A combined list each year (S and GM >= need + 1, <= 2 losing months, none below -10%,
  G >= 1.25%, WR >= 55%); B the refiners' own trades G >= 1% every year; C dropping any one refiner leaves P(all four)
  above Z's; D the other buy pattern (decided at the close, bought at 10:00 the next session) level 1 on S and GM every
  year with G >= 1.0%; E P(all four) above Z's; F E against the better of Z and M, PBO <= 0.05, deflated Sharpe >= 0.95
  (trials: ledger + loop AH-AS (240) + AT (16)).
Modes: S13_STOCKS=ENB,TRP,VLO,MPC,PSX ... export (as Stage 48) | default run with S48_ADDED ... select
"""
import json, os, pickle, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL, gate_f as GF
import stage25_adaptive_exits as S25
from stage24_accounting import monthly
import stage48_single_slot_basket as AS

REFINERS = ['VLO', 'MPC', 'PSX']
FAMILY = [dict(B=bb, start=st, T=T, lock=lk) for bb in (1.5, 2.0) for st in ('first', 'any') for T in (3.0, 3.5) for lk in (True, False)]
LOOP_TRIALS = 240
HOLD = 60


class Trade:
    def __init__(self, stock, tape, sd, d, k, T, st):
        self.stock, self.tape, self.sd, self.ed = stock, tape, sd, d
        self.e = float(tape.bars[d][4][k]); self.tp = self.e * (1 + T / 100); self.sl = self.e * (1 - st / 100); self.st = st
        self.k0 = k; self.j0 = tape.pos[d]; self.last = min(self.j0 + HOLD, len(tape.days) - 1); self.be = False; self.done = None

    def day(self, d, B):
        """Walk session d (if this stock trades that day). Returns True when the trade has closed."""
        if d not in self.tape.pos or self.done:
            return bool(self.done)
        j = self.tape.pos[d]; mins, o, h, l, c = self.tape.bars[d]
        for b in range(self.k0 + 1 if j == self.j0 else 0, len(o)):
            if l[b] <= self.sl:
                self.done = (d, min(o[b], self.sl), 'breakeven' if self.be else 'stop'); return True
            if h[b] >= self.tp:
                self.done = (d, max(o[b], self.tp), 'target'); return True
        if j >= self.last:
            self.done = (d, float(c[-1]), 'time'); return True
        if not self.be and c[-1] >= self.e * (1 + B / 100):
            self.be = True; self.sl = max(self.sl, self.e)
        return False

    def row(self):
        d, px, why = self.done
        return dict(stock=self.stock, signal_day=self.sd, entry_date=self.ed, exit_date=d, ret=(px / self.e - 1) * 100, reason=why, stop=self.st)


def make_engine(bench, added):
    b = bench.b

    def strong(s):
        if s == 'CNQ':
            rk = b.rank(('CNQ', 'REF'), b.ref['CNQ']); valid = b.valid['CNQ']; ages = bench.ages['CNQ']; tape = b.tapes['CNQ']; end = b.end['CNQ']
            ok = lambda d: valid.get(d, False) and ages.get(d, 0) >= 20
        else:
            a = added[s]; rk = a['rank']; valid = a['valid']; tape = a['tape']; end = a['end']; ok = lambda d: valid.get(d, False)
        days = {d: float(v) for d, v in rk.items() if not np.isnan(v) and v >= 0.5 and d <= end and d in tape.pos and ok(d)}
        first = {}
        for d in sorted(days):
            first.setdefault((d.year, d.month), d)
        return days, set(first.values()), tape

    cache = {s: strong(s) for s in ['CNQ'] + REFINERS}

    def make(cfg, buys='close', drop=None):
        names = ['CNQ'] + [s for s in REFINERS if s != drop]
        cal = b.tapes['CNQ'].days; end = b.end['CNQ']; rows, open_, pending = [], [], []
        for n, d in enumerate(cal):
            # 1. pending orders (shifted buy pattern): bought at 10:00 of this session
            for (s, sd, st) in pending:
                tape = cache[s][2]
                if d in tape.pos:
                    open_.append(Trade(s, tape, sd, d, tape.bar_index(d, '10:00'), cfg['T'], st))
            pending = []
            # 2. walk open trades through this session
            still = []
            for t in open_:
                if t.day(d, cfg['B']):
                    rows.append(t.row())
                else:
                    still.append(t)
            open_ = still
            if d > end or len(open_) >= 2 or (open_ and not all(t.be for t in open_)):
                continue
            # 3. new buy at this close (or ordered for 10:00 next session)
            m = (d.year, d.month); closed = sum(r['ret'] for r in rows if (r['entry_date'].year, r['entry_date'].month) == m)
            if cfg['lock'] and closed >= 5.0:
                continue
            st = min(15.0, 10.0 + closed)
            if st < 3.0:
                continue
            held = {t.stock for t in open_}
            days_c, first_c, tape_c = cache['CNQ']
            if 'CNQ' not in held and d in first_c:
                s = 'CNQ'
            else:
                cands = [(-cache[r][0][d], r) for r in names[1:] if r not in held and d in cache[r][0] and (cfg['start'] == 'any' or d in cache[r][1])]
                if not cands:
                    continue
                s = sorted(cands)[0][1]
            tape = cache[s][2]
            if buys == 'close':
                open_.append(Trade(s, tape, d, d, len(tape.bars[d][0]) - 1, cfg['T'], st))
            else:
                pending.append((s, d, st))
        return pd.DataFrame(rows, columns=['stock', 'signal_day', 'entry_date', 'exit_date', 'ret', 'reason', 'stop'])
    return make


def select():
    import stage30_lib as SL
    bench = SL.Bench30(); b = bench.b; end = b.end['CNQ']; first = bench.sig['CNQ'][1]
    added = pickle.load(open(os.environ['S48_ADDED'], 'rb')); make = make_engine(bench, added)
    led = json.load(open('results/experiments/stage22_validation.json')); n_trials = led['trials_total'] + LOOP_TRIALS + len(FAMILY)
    out = dict(family=FAMILY, references=bench.refs, Z_G=bench.ZG, n_trials=n_trials, settings={}); mats = {}
    cut = lambda x: x[x.entry_date >= first]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t = cut(make(cfg))
        row, per = S25.score(b, t, first); mm = monthly(t, first, end); mats[key] = mm.set_index('month').sum_gross_pct
        row['p_year'] = GF.p_year_passes(mm); row['dsr'] = GF.deflated_sharpe(mm.sum_gross_pct.values, n_trials, bench.var_sr)
        ta = t[t.stock != 'CNQ']; byy = ta.groupby(ta.entry_date.dt.year).ret.mean()
        row['per_month'] = round(len(t) / 32, 2); row['exits'] = t.reason.value_counts().to_dict()
        row['by_stock'] = {s: dict(n=int(len(g)), G=round(float(g.ret.mean()), 3), WR=round(float((g.ret > 0).mean() * 100), 1)) for s, g in t.groupby('stock')}
        row['refiners_G_by_year'] = {int(y): round(float(v), 2) for y, v in byy.items()}
        row['months_with_two_trades'] = int((t.groupby(t.entry_date.dt.to_period('M')).size() >= 2).sum())
        loo = {s: GF.p_year_passes(monthly(cut(make(cfg, drop=s)), first, end))['p_all_four'] for s in REFINERS}; row['leave_one_out_p4'] = loo
        tsh = cut(make(cfg, 'next1000')); rsh, psh = S25.score(b, tsh, first); row['shift'] = dict(G=rsh['G'], l1_years=S25.l1_years(psh))
        A = bool(all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -10 for p in per.values()) and row['G'] >= 1.25 and row['WR'] >= 55)
        row['gate'] = dict(A=A, B=bool(len(byy) == 3 and all(v >= 1.0 for v in byy.values)), C=bool(min(loo.values()) > bench.refs['Z']),
                           D=bool(S25.l1_years(psh) == 3 and (rsh['G'] or 0) >= 1.0), E=bool(row['p_year']['p_all_four'] > bench.refs['Z']))
        out['settings'][key] = row
        print(f"AT {key[:56]:56s} | n {row['n']} ({row['per_month']}/mo) G {row['G']:5.2f} WR {row['WR']:5.1f} S {row['S']} GM {row['GM5']} neg {row['losing_months']} worst {row['worst_month']} "
              f"| P4 {row['p_year']['p_all_four']} | exits {row['exits']} | {row['by_stock']} | {''.join(k for k, v in row['gate'].items() if v) or '-'}", flush=True)
    mat = pd.DataFrame(mats).fillna(0); out['pbo'] = GF.pbo(mat, 8, 'mean'); out['reality_check'] = GF.reality_check(mat)
    for k, r in out['settings'].items():
        r['gate']['F'] = bool(r['p_year']['p_all_four'] > bench.ref_p and out['pbo']['pbo'] <= 0.05 and (r['dsr']['dsr'] or 0) >= 0.95)
    rows = list(out['settings'].items())
    out['summary'] = dict(passes=sum(all(r['gate'].values()) for _, r in rows), gate_A=sum(r['gate']['A'] for _, r in rows), gate_E=sum(r['gate']['E'] for _, r in rows),
                          floor_all_years=sum(min(r['worst_month']) >= -10 for _, r in rows), best_p4=max(r['p_year']['p_all_four'] for _, r in rows),
                          Z_p4=bench.refs['Z'], pbo=out['pbo']['pbo'])
    out['closest'] = [dict(setting=k, **{x: r[x] for x in ('n', 'G', 'WR', 'S', 'GM5', 'losing_months', 'worst_month', 'years_all_four', 'p_year', 'gate', 'by_stock', 'shift', 'dsr', 'exits')})
                      for k, r in sorted(rows, key=lambda kr: (kr[1]['years_all_four'], kr[1]['p_year']['p_all_four'], kr[1]['G']), reverse=True)[:4]]
    print('PBO', out['pbo'], '| RC', out['reality_check']); print('SUMMARY', out['summary'], flush=True)
    TL.save('stage49_two_slot.json', out)


if __name__ == '__main__':
    {'export': AS.export, 'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
