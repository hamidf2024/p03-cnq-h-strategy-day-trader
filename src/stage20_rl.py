"""
Stage 20, step 3: reinforcement learning against a reward built from the goals (training years only).

An agent decides once a day, at the close, for one stock: stay flat / buy $1,000 (when flat), or hold / sell (when
in a trade); a trade is forced out after 60 sessions. It sees the 20 daily channels of the deep models (causal,
known at 15:50) and its own state: in a trade or not, sessions held, open profit, the month's closed profit so far,
trades taken this month, day of the month. Prices: daily closes (buy and sell at the close).

Reward built from the four goals:
  each closed trade:  r/5  +0.5 if r > 1%  (G and WR, and S's "average trade > 1%"), -0.5 otherwise
  each month end:     +1 if the month's closed trades add to >= +5% (GM); -1 if negative; -3 more if below -10%
Learner: PPO (actor-critic, small MLP), trained on episodes of 120 sessions drawn from the six stocks' training rows
(each fold uses only rows before it; an episode ends before the fold starts), three seeds, the action
probabilities averaged. Walk-forward folds 2021, 2022, 2023.

Scored two ways: (1) the agent's OWN trades on CNQ (its entries and exits) against the goals, year by year
(goal 4 with the -10% floor); (2) its probability of buying, used as a score on the Stage 15 bench and gate.
"""
import sys, time
import numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
import s13_lib as L, stage15_lib as S15, stage20_lib as T

torch.set_num_threads(2)
MAXH = 60
ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 150      # PPO updates per fold (150 and 600 were run)


class AC(nn.Module):
    def __init__(self, n):
        super().__init__(); self.b = nn.Sequential(nn.Linear(n, 64), nn.Tanh(), nn.Linear(64, 64), nn.Tanh())
        self.pi = nn.Linear(64, 2); self.v = nn.Linear(64, 1)

    def forward(self, x):
        h = self.b(x); return self.pi(h), self.v(h).squeeze(-1)


def stock_arrays(bench, Z):
    """Per stock: dates, scaled channels, close prices (aligned)."""
    p = bench.p14; out = {}
    for s in L.STOCKS:
        idx = np.where((p.stock.values == s))[0]; idx = idx[np.argsort(p.date.values[idx])]
        d = pd.DatetimeIndex(p.date.values[idx]); close = bench.D[s].close.reindex(d).values
        ok = ~np.isnan(close)
        out[s] = (d[ok], Z[idx][ok], close[ok])
    return out


def agent_state(x, inpos, held, entry, px, mtd, ntr, dom):
    return np.concatenate([x, [inpos, held / MAXH, ((px / entry - 1) * 10) if inpos else 0.0, mtd / 10, ntr / 5, dom / 31]]).astype(np.float32)


def episode(model, d, X, C, start, end, greedy=False, record=False):
    """Runs the policy from start to end (indices). Returns transitions (or trades if record)."""
    inpos, held, entry, mtd, ntr, cur_m = 0, 0, 0.0, 0.0, 0, (d[start].year, d[start].month)
    obs, acts, logps, vals, rews, trades, probs = [], [], [], [], [], [], []
    for i in range(start, end):
        m = (d[i].year, d[i].month); r = 0.0
        if m != cur_m:                                            # month end reward for the month just finished
            r += (1.0 if mtd >= 5 else 0.0) - (1.0 if mtd < 0 else 0.0) - (3.0 if mtd < -10 else 0.0)
            mtd, ntr, cur_m = 0.0, 0, m
            if rews:
                rews[-1] += r; r = 0.0
        st = agent_state(X[i], inpos, held, entry, C[i], mtd, ntr, d[i].day)
        with torch.no_grad():
            lg, v = model(torch.tensor(st))
        pr = torch.softmax(lg, -1)
        a = int(pr.argmax()) if greedy else int(torch.multinomial(pr, 1))
        if record:                                                 # buy probability seen from a flat position (bench score)
            with torch.no_grad():
                pf = torch.softmax(model(torch.tensor(agent_state(X[i], 0, 0, 0.0, C[i], mtd, ntr, d[i].day)))[0], -1)
            probs.append((d[i], float(pf[1])))
        rr = 0.0
        if inpos:
            held += 1
            if a == 0 or held >= MAXH or i == end - 1:            # sell at today's close
                ret = (C[i] / entry - 1) * 100; mtd += ret
                rr = ret / 5 + (0.5 if ret > 1 else -0.5); trades.append(dict(entry_date=ed, exit_date=d[i], ret=ret)); inpos = 0
        elif a == 1 and i < end - 1:
            inpos, held, entry, ed = 1, 0, C[i], d[i]; ntr += 1
        obs.append(st); acts.append(a); logps.append(float(torch.log(pr[a] + 1e-9))); vals.append(float(v)); rews.append(rr)
    if record:
        return pd.DataFrame(trades), pd.Series(dict(probs))
    return obs, acts, logps, vals, rews


def ppo_train(data, fold_start, seed, iters=150, ep_len=120, n_ep=12, gamma=0.99, lam=0.95):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    n_in = next(iter(data.values()))[1].shape[1] + 6; model = AC(n_in); opt = torch.optim.Adam(model.parameters(), lr=3e-4)
    spans = {s: (0, int(np.searchsorted(d, np.datetime64(fold_start)))) for s, (d, X, C) in data.items()}
    for it in range(iters):
        O, A, LP, ADV, RET = [], [], [], [], []
        for _ in range(n_ep):
            s = L.STOCKS[rng.integers(len(L.STOCKS))]; d, X, C = data[s]; lo, hi = spans[s]
            if hi - lo < 30:
                continue
            st = int(rng.integers(lo, max(lo + 1, hi - ep_len))); en = min(hi, st + ep_len)
            o, a, lp, v, r = episode(model, d, X, C, st, en)
            v = np.array(v + [0.0]); r = np.array(r); adv = np.zeros(len(r)); g = 0.0
            for t in reversed(range(len(r))):
                delta = r[t] + gamma * v[t + 1] - v[t]; g = delta + gamma * lam * g; adv[t] = g
            O += o; A += a; LP += lp; ADV += list(adv); RET += list(adv + v[:-1])
        if not O:
            continue
        O, A, LP, ADV, RET = map(lambda z: torch.tensor(np.array(z), dtype=torch.float32), (O, A, LP, ADV, RET)); A = A.long()
        ADV = (ADV - ADV.mean()) / (ADV.std() + 1e-8)
        for _ in range(4):
            lg, v = model(O); lpn = torch.log_softmax(lg, -1).gather(1, A[:, None]).squeeze(1); ratio = torch.exp(lpn - LP)
            loss = -torch.min(ratio * ADV, torch.clamp(ratio, 0.8, 1.2) * ADV).mean() + 0.5 * F.mse_loss(v, RET) - 0.01 * (-(torch.softmax(lg, -1) * torch.log_softmax(lg, -1)).sum(1)).mean()
            opt.zero_grad(); loss.backward(); nn.utils.clip_grad_norm_(model.parameters(), 0.5); opt.step()
    return model


def own_trade_goals(t, months_avail):
    per = S15.Bench.year_stats(t, months_avail) if len(t) else {}
    G = float(t.ret.mean()) if len(t) else None; WR = float((t.ret > 0).mean() * 100) if len(t) else None
    return dict(n=int(len(t)), G=round(G, 3) if G is not None else None, WR=round(WR, 1) if WR is not None else None,
                S=[per[y]['S'] for y in S15.YEARS] if per else None, GM5=[per[y]['GM5'] for y in S15.YEARS] if per else None,
                losing_months=[per[y]['neg'] for y in S15.YEARS] if per else None, worst_month=[per[y]['worst'] for y in S15.YEARS] if per else None,
                need=[per[y]['need'] for y in S15.YEARS] if per else None,
                level1_all_four_every_year=bool(per and G >= 1 and WR >= 50 and all(per[y]['s_ok'] and per[y]['gm_ok'] for y in S15.YEARS)))


def main():
    bench = S15.Bench(); p = bench.p14
    raw = T.sequences(bench, L_=1)[:, -1:, :]; seeds = (0, 1, 2); trades = {s: [] for s in L.STOCKS}; probs = {s: [] for s in L.STOCKS}
    t0 = time.time()
    for y in S15.YEARS:
        fs = f'{y}-01-01'
        data = stock_arrays(bench, T.scale(raw, (p.date < fs).values)[:, 0, :])     # scaled with rows before the fold only
        models = [ppo_train(data, fs, sd, iters=ITERS) for sd in seeds]
        print(f'  fold {y} trained ({time.time() - t0:.0f}s)', flush=True)
        for s in L.STOCKS:
            d, X, C = data[s]; lo = int(np.searchsorted(d, np.datetime64(fs))); hi = int(np.searchsorted(d, np.datetime64(f'{y + 1}-01-01')))
            for k, m in enumerate(models):
                tr, pr = episode(m, d, X, C, lo, hi, greedy=True, record=True)
                trades[s].append(tr.assign(seed=k, fold=y)); probs[s].append(pr.rename(k))
    out = dict(method='PPO agent, goals reward', own_trades={}, by_seed={})
    first = pd.Timestamp('2021-01-04'); avail = bench.months_avail(first, pd.Timestamp('2023-12-29'))
    for s in L.STOCKS:
        allt = pd.concat(trades[s]) if trades[s] else pd.DataFrame()
        if s == 'CNQ':
            for k in seeds:
                tk = allt[allt.seed == k]; out['by_seed'][k] = own_trade_goals(tk, avail)
                print('CNQ own trades seed', k, out['by_seed'][k], flush=True)
        out['own_trades'][s] = own_trade_goals(allt[allt.seed == 0], avail) if len(allt) else None
    # the averaged buy probability as a bench score
    scores = {}
    for s in L.STOCKS:
        allp = pd.concat(probs[s], axis=1) if probs[s] else pd.DataFrame()
        scores[s] = allp.groupby(level=0).mean().mean(axis=1).sort_index() if len(allp) else pd.Series(dtype=float)
    q = pd.concat([pd.DataFrame(dict(date=v.index, stock=s, pred=v.values)) for s, v in scores.items()])
    q = q.merge(p[['date', 'stock', 'fwd20']], on=['date', 'stock'], how='left')
    out['bench'] = T.report(bench, 'PPO_buy_prob', scores, q, 20)
    out['ppo_updates'] = ITERS
    T.save(f'stage20_rl{"" if ITERS == 150 else "_" + str(ITERS)}.json', out)


if __name__ == '__main__':
    main()
