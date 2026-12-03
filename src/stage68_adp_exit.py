"""
Model BL (Stage 68): exits learned by approximate dynamic programming (an RL optimal-stopping policy). Training years
only.

Field: reinforcement learning for optimal stopping. Longstaff & Schwartz (2001) learn when to stop by estimating the
continuation value from simulated paths; Becker, Cheridito & Jentzen (2019), "Deep optimal stopping", learn the stop
rule directly; Tsitsiklis & Van Roy (1999) give Q-learning for optimal stopping. Here the paths are real past trades:
every day a trade is open is a state, and the policy decides at each close whether to hold or exit. A risk-sensitive
utility (losses weighted 1 + kappa) follows the risk-sensitive RL idea (Mihatsch & Neuneier 2002).

Design (fixed before any result):
  Trades: model Z's stakes on each of the six oil stocks (+3% / 15% / 60 checked intraday, unchanged).
  State at each close before the natural exit: open result bucket (< -8, -8..-4, -4..0, 0..2, >= 2 %) x days-held
    bucket (0-5, 6-20, 21+), plus optionally the sector's 5-session return bucket (XLE: < -5, -5..0, >= 0 %).
  Actions at each close: hold, or exit at that close.
  Utility u(r) = r for gains and (1 + kappa) r for losses.
  Policy iteration on training trajectories: start from "always hold"; for every state estimate the continuation value
    as the mean utility of the final result of trajectories passing through it under the current policy; exit when
    u(current result) exceeds it and the state has at least 10 observations; repeat 4 times.
  Strictly online: the policy used for trades entered in month m is trained only on trades (all six stocks) that had
    exited before month m began.
Family (4): kappa 0 / 2  x  state basic / basic + sector.
Gates as Stage 30 (kind "change"). Trials: ledger + loop AH-BK (408) + BL (4).
Run (default six-stock process only): stage14_information_test.py, then stage68_adp_exit.py select
"""
import json, sys
import numpy as np, pandas as pd
import s13_lib as L, stage20_lib as TL
import stage25b as B

FAMILY = [dict(kappa=k, state=st) for k in (0.0, 2.0) for st in ('basic', 'sector')]
LOOP_TRIALS = 408
ZC = dict(target='fix3', stop='fix15', be=False, decay=False)
RB = [-8.0, -4.0, 0.0, 2.0]; DB = [5, 20]; SB = [-5.0, 0.0]


def bucket(x, edges):
    return int(np.searchsorted(edges, x, side='right'))


def trajectories(bench, s, buys, xle5):
    tape = bench.b.tapes[s]; days, first = bench.sig[s]
    z = B.campaign(tape, days, ZC, bench.atr[s], buys); out = []
    for r in z.itertuples():
        d0 = pd.Timestamp(r.entry_date); dx = pd.Timestamp(r.exit_date); i0 = tape.pos[d0]; ix = tape.pos[dx]
        steps = []
        for j in range(i0 if r.entry_time != '16:00' else i0 + 1, ix):     # decisions at closes strictly before the exit day
            d = tape.days[j]; cl = float(tape.bars[d][4][-1]); cur = (cl / r.entry_price - 1) * 100
            steps.append(dict(day=d, cur=cur, rb=bucket(cur, RB), db=bucket(j - i0, DB), sb=bucket(xle5.get(d, 0.0), SB)))
        out.append(dict(stock=s, signal_day=r.signal_day, entry_date=d0, entry_time=r.entry_time, exit_date=dx, ret=float(r.ret), reason=r.reason, steps=steps))
    return out, first


def skey(st, mode):
    return (st['rb'], st['db']) if mode == 'basic' else (st['rb'], st['db'], st['sb'])


def outcome(tr, policy, mode, start=0):
    for k in range(start, len(tr['steps'])):
        st = tr['steps'][k]
        if policy.get(skey(st, mode), False):
            return st['cur'], st['day']
    return tr['ret'], tr['exit_date']


def learn(train, kappa, mode):
    u = lambda r: r if r >= 0 else (1 + kappa) * r
    policy = {}
    for _ in range(4):
        cont, cur, cnt = {}, {}, {}
        for tr in train:
            for k, st in enumerate(tr['steps']):
                key = skey(st, mode); fin, _ = outcome(tr, policy, mode, k + 1)
                cont[key] = cont.get(key, 0.0) + u(fin); cur[key] = cur.get(key, 0.0) + u(st['cur']); cnt[key] = cnt.get(key, 0) + 1
        policy = {key: bool(cnt[key] >= 10 and cur[key] / cnt[key] > cont[key] / cnt[key]) for key in cnt}
    return policy


def make_fn(bench, xle5):
    trs = {}; pol_cache = {}

    def get(s, buys):
        if (s, buys) not in trs:
            trs[(s, buys)] = trajectories(bench, s, buys, xle5)
        return trs[(s, buys)]

    def make(cfg, s, buys):
        allt = [t for st in L.STOCKS for t in get(st, buys)[0]]
        rows = []
        for tr in get(s, buys)[0]:
            m0 = tr['entry_date'].to_period('M').start_time
            pk = (cfg['kappa'], cfg['state'], buys, m0)
            if pk not in pol_cache:
                pol_cache[pk] = learn([t for t in allt if t['exit_date'] < m0], cfg['kappa'], cfg['state'])
            fin, xd = outcome(tr, pol_cache[pk], cfg['state'])
            rows.append(dict(signal_day=tr['signal_day'], entry_date=tr['entry_date'], entry_time=tr['entry_time'], exit_date=xd, ret=fin,
                             reason=tr['reason'] if xd == tr['exit_date'] and fin == tr['ret'] else 'policy'))
        t = pd.DataFrame(rows); t['entry_date'] = pd.to_datetime(t.entry_date); t['exit_date'] = pd.to_datetime(t.exit_date)
        return t, get(s, buys)[1]
    return make


def select():
    import stage30_lib as SL
    from stage24_accounting import monthly
    bench = SL.Bench30(); bench.trials0 += LOOP_TRIALS
    X = L.daily(L.load_5min('XLE')); xle5 = ((X.p_dec / X.close.shift(5) - 1) * 100).to_dict()
    make = make_fn(bench, xle5)
    out = bench.evaluate('BL', FAMILY, make, len(FAMILY), kind='change')
    end = bench.b.end['CNQ']; first = bench.sig['CNQ'][1]
    for cfg in FAMILY:
        key = json.dumps(cfg, sort_keys=True); t, _ = make(cfg, 'CNQ', 'close+next1000')
        pe = t[t.reason == 'policy']; mm = monthly(t, first, end).set_index('month').sum_gross_pct
        out['settings'][key].update(policy_exits=dict(n=int(len(pe)), G=round(float(pe.ret.mean()), 3) if len(pe) else None,
                                                      months=sorted({str(d)[:7] for d in pe.entry_date})), july_2021=round(float(mm.get('2021-07', np.nan)), 2))
        print('policy', key, out['settings'][key]['policy_exits'], 'jul21', out['settings'][key]['july_2021'], flush=True)
    TL.save('stage68_adp_exit.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
