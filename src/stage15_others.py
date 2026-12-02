"""
Stage 15, methods: Hawkes jump model, wavelet analysis, transfer entropy, Kalman oil beta, model-predictive
exits.  Usage: python3 src/stage15_others.py hawkes|wavelet|te|kalman|mpc

Training years only (S13_CUTOFF=2023-12-29). Each design below was fixed before it was computed; all use the
Stage 15 bench (families F1, F2 and gate A-E in stage15_lib).

HAWKES  Jumps cluster: one big drop makes the next more likely. Events = days the stock's return is below
        -2 times its 20-day volatility (down-jumps) or above +2 times (up-jumps). A Hawkes process with an
        exponential kernel, lambda(t) = mu + sum alpha*exp(-beta*(t - t_i)), is fitted by maximum
        likelihood for each walk-forward year on the events before that year. lambda is updated day by day
        from past events only.
          HK1.5 / HK2.0  take reference signals only when down-jump intensity < 1.5x (2.0x) its base rate mu
          HKX            down- and up-jump intensities (relative to mu) added as forecast features
WAVELET Causal multi-scale view of price: A_j(t) = mean of the last 2^j decision-time log prices (Haar
        smoothing, past only), detail D_j = A_(j-1) - A_j for j = 1..6 (2 to 64 sessions), for the stock,
        USO and XLE, divided by the stock's 20-day volatility; plus the share of detail energy at short
        scales (j <= 2) over the last 60 sessions.
          WVX   wavelet features added to the forecast
          WVT   take reference signals only when the 64-session trend is rising (A_5 > A_6)
TE      Transfer entropy measures how much one series' past improves the prediction of another beyond the
        other's own past. Daily returns cut into terciles, lag 1, over the last 120 sessions (past only), from
        each of USO, XLE and the peer basket to the stock and back.
          TEX   TE in both directions and the lead-lag signal sum_x (TE_x->s - TE_s->x) * r_x(t) as features
KALMAN  Time-varying oil beta: r_s(t) = beta_t * r_USO(t) + e_t with beta a random walk, filtered (past only);
        noise variances from the fitting rows. The residual spread (cumulative e over 20 sessions / its
        spread) measures how far the stock lags oil.
          KFS   score = minus the residual spread (buy when the stock lags oil)
          KFX   Kalman beta, residual spread 5 and 20 added as forecast features
MPC     Model-predictive control of exits, built for goal 4. Reference entries; each close the controller
        looks 5 sessions ahead: expected gain mu5 (the Stage 14 5-session forecast, scaled by a slope fitted
        on earlier scored years; zero before one exists) against risk lam * sigma5^2, sigma5 from the 20-day
        volatility; a trade is closed at the close when mu5 - lam*sigma5^2 < 0. Constraint: the month's
        result (closed trades plus open trades at the close) must stay above -2%; when it is not, every open
        trade of the month is closed and the month takes no new trade. Target and 15% (F1) or family stop
        (F2) stay in place intraday. lam = 0, 0.5, 1.
"""
import json
import os
import sys
import time
import numpy as np
import pandas as pd
from scipy.optimize import minimize
import s13_lib as L
import stage13_peer_fusion as P
import stage15_lib as B

RES = os.environ.get('S13_OUT', 'results/experiments')


def lp(b, x):
    return np.log(b.D[x].p_dec.reindex(b.cal))


def finish(name, b, res, diag, t0):
    passers = [(k, ck) for k, r in res.items() for ck, v in r.items() if v.get('passes')]
    rows = sorted([(v['G'], k, ck, v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], v.get('reference_G'), v['level1_three_goals'])
                   for k, r in res.items() for ck, v in r.items() if 'G' in v], reverse=True)
    for r in rows[:5]:
        print(r, flush=True)
    by_neg = sorted([(max(v['losing_months']), -min(v['worst_month']), k, ck, v['G'], v['GM5']) for k, r in res.items() for ck, v in r.items() if 'G' in v])[:3]
    print('fewest losing months:', by_neg, flush=True)
    three = sorted([(v['G'], k, ck, v['S'], v['GM5'], v['losing_months'], v['worst_month']) for k, r in res.items() for ck, v in r.items() if v.get('level1_three_goals')], reverse=True)[:3]
    print('best with level 1 on G, WR and S:', three, flush=True)
    print('PASSERS:', passers or 'none', '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(method=name, cutoff=os.environ.get('S13_CUTOFF'), diagnostics=diag, summary={k: B.summarise(r) for k, r in res.items()}, passers=passers,
                   top_by_G=[list(r[:3]) for r in rows[:5]], fewest_losing_months=by_neg, best_three_goals=[list(x[:3]) for x in three], settings=res),
              open(f'{RES}/stage15_{name}.json', 'w'), indent=1, default=str)


def as_extra(b, frames):
    """frames: dict stock -> DataFrame indexed by date. Returns columns aligned to b.p14 rows."""
    ext = pd.concat([f.assign(stock=s).rename_axis('date').reset_index() for s, f in frames.items()])
    e = b.p14[['date', 'stock']].merge(ext, on=['date', 'stock'], how='left').drop(columns=['date', 'stock'])
    e.index = b.p14.index
    return e


def forecast_test(b, tag, frames, res, diag):
    e = as_extra(b, frames); q = B.oof_gbm(b, b.feats + list(e.columns), extra=e); ic = B.ic_report(q)
    r = b.evaluate(tag, B.by_stock(q), verbose=False); res[tag] = r; diag[f'{tag} rank IC'] = ic
    print(tag, 'rank IC', ic, '| reference CNQ 0.166, six 0.109 |', B.summarise(r), flush=True)


# ------------------------------------------------------------------ Hawkes
def hawkes_nll(prm, t, T):
    mu, a, be = np.exp(prm)
    if a >= be:                       # stationarity: branching ratio a/beta < 1
        return 1e10
    A = np.zeros(len(t))
    for i in range(1, len(t)):
        A[i] = np.exp(-be * (t[i] - t[i - 1])) * (1 + A[i - 1])
    ll = np.sum(np.log(mu + a * A)) - mu * T - (a / be) * np.sum(1 - np.exp(-be * (T - t)))
    return -ll


def fit_hawkes(t, T):
    if len(t) < 5:
        return dict(mu=max(len(t), 1) / T, alpha=0.0, beta=1.0)
    best = None
    for a0, b0 in ((0.2, 0.5), (0.05, 0.1), (0.5, 2.0)):
        r = minimize(hawkes_nll, np.log([len(t) / T * 0.7, a0, b0]), args=(t, T), method='Nelder-Mead', options=dict(maxiter=2000))
        if best is None or r.fun < best.fun:
            best = r
    mu, a, be = np.exp(best.x)
    return dict(mu=float(mu), alpha=float(a), beta=float(be))


def intensity(events_idx, n, p):
    lam = np.full(n, p['mu']); ex = 0.0; last = None; ev = set(events_idx)
    for i in range(n):
        if last is not None:
            ex *= np.exp(-p['beta'] * (i - last))
        last = i
        lam[i] = p['mu'] + p['alpha'] * ex            # intensity for day i from events up to day i-1
        if i in ev:
            ex += 1.0
    return lam


def hawkes(b):
    t0 = time.time(); cal = b.cal; frames = {}; diag = {}
    for s in L.STOCKS:
        r = lp(b, s).diff(); sd = r.rolling(20).std().shift(1)
        dn = (r < -2 * sd); up = (r > 2 * sd); parts = []
        for y in P.VAL_YEARS:
            start = cal[cal.year == y][0]; idx = np.arange(len(cal)); fitmask = (cal < start) & sd.notna().values
            f0 = np.where(fitmask)[0][0]; T = float(np.where(fitmask)[0][-1] - f0 + 1)
            pd_ = fit_hawkes(np.where(dn.values & fitmask)[0].astype(float) - f0, T); pu = fit_hawkes(np.where(up.values & fitmask)[0].astype(float) - f0, T)
            ld = intensity(list(np.where(dn.values)[0]), len(cal), pd_); lu = intensity(list(np.where(up.values)[0]), len(cal), pu)
            m = cal.year == y
            parts.append(pd.DataFrame({'hk_dn_rel': ld[m] / pd_['mu'], 'hk_up_rel': lu[m] / pu['mu']}, index=cal[m]))
            if s == 'CNQ':
                diag[f'CNQ {y} down-jump fit'] = {k: round(v, 4) for k, v in pd_.items()} | dict(events=int((dn.values & fitmask).sum()), branching=round(pd_['alpha'] / pd_['beta'], 3))
        frames[s] = pd.concat(parts)
    c = frames['CNQ']; fwd = b.p14[b.p14.stock == 'CNQ'].set_index('date').fwd20.reindex(c.index)
    diag['CNQ next-20-session return by down-jump intensity'] = {'below 1.5x base': round(float(fwd[c.hk_dn_rel < 1.5].mean()), 2), '1.5x or more': round(float(fwd[c.hk_dn_rel >= 1.5].mean()), 2),
                                                                 'share of days 1.5x or more': round(float((c.hk_dn_rel >= 1.5).mean()), 3)}
    print(json.dumps(diag), flush=True)
    res = {}
    for th in (1.5, 2.0):
        allow = {s: (f.hk_dn_rel < th).to_dict() for s, f in frames.items()}
        res[f'HK{th}'] = r = b.evaluate(f'HK{th}', b.ref, allow=allow, verbose=False); print(f'HK{th}', B.summarise(r), flush=True)
    forecast_test(b, 'HKX', frames, res, diag)
    finish('hawkes', b, res, diag, t0)


# ------------------------------------------------------------------ wavelets
def wavelet(b):
    t0 = time.time(); frames = {}; diag = {}
    for s in L.STOCKS:
        vol = lp(b, s).diff().rolling(20).std(); f = pd.DataFrame(index=b.cal)
        for x, tag in ((s, 's'), ('USO', 'uso'), ('XLE', 'xle')):
            p = lp(b, x); A = [p] + [p.rolling(2 ** j).mean() for j in range(1, 7)]
            for j in range(1, 7):
                f[f'wv_{tag}_d{j}'] = (A[j - 1] - A[j]) / vol
            if tag == 's':
                e = pd.concat([f[f'wv_s_d{j}'] ** 2 for j in range(1, 7)], axis=1).rolling(60).mean()
                f['wv_s_short_energy'] = e.iloc[:, :2].sum(axis=1) / e.sum(axis=1)
                f['wv_trend_up'] = (A[5] > A[6]).astype(float)
        frames[s] = f
    res = {}
    allow = {s: (f.wv_trend_up > 0).to_dict() for s, f in frames.items()}
    res['WVT'] = r = b.evaluate('WVT', b.ref, allow=allow, verbose=False); print('WVT', B.summarise(r), flush=True)
    forecast_test(b, 'WVX', {s: f.drop(columns=['wv_trend_up']) for s, f in frames.items()}, res, diag)
    finish('wavelet', b, res, diag, t0)


# ------------------------------------------------------------------ transfer entropy
def te_pair(x, y):
    """TE x -> y, lag 1, terciles; x, y integer arrays 0..2 of equal length."""
    yt, y1, x1 = y[1:], y[:-1], x[:-1]
    n = len(yt); c3 = np.zeros((3, 3, 3)); np.add.at(c3, (yt, y1, x1), 1)
    p3 = c3 / n; p_y1x1 = p3.sum(0); p_yty1 = p3.sum(2); p_y1 = p3.sum((0, 2))
    m = p3 > 0
    num = p3 * p_y1[None, :, None]; den = p_yty1[:, :, None] * p_y1x1[None, :, :]
    return float(np.sum(p3[m] * np.log(num[m] / den[m])))


def te(b, W=120):
    t0 = time.time(); frames = {}; diag = {}
    R = {x: lp(b, x).diff() for x in L.STOCKS + ['USO', 'XLE']}
    for s in L.STOCKS:
        basket = pd.concat([R[o] for o in L.STOCKS if o != s], axis=1).mean(axis=1)
        src = {'uso': R['USO'], 'xle': R['XLE'], 'peers': basket}
        f = pd.DataFrame(index=b.cal, dtype=float); rs = R[s]
        for tag, rx in src.items():
            to, fr = np.full(len(b.cal), np.nan), np.full(len(b.cal), np.nan)
            for i in range(W + 1, len(b.cal)):
                a, c = rx.values[i - W:i + 1], rs.values[i - W:i + 1]
                if np.isnan(a).any() or np.isnan(c).any():
                    continue
                qa = np.searchsorted(np.quantile(a, [1 / 3, 2 / 3]), a); qc = np.searchsorted(np.quantile(c, [1 / 3, 2 / 3]), c)
                to[i] = te_pair(qa, qc); fr[i] = te_pair(qc, qa)
            f[f'te_{tag}_to'] = to; f[f'te_{tag}_from'] = fr
        f['te_leadlag'] = sum((f[f'te_{t}_to'] - f[f'te_{t}_from']) * src[t] for t in src)
        frames[s] = f
        print('TE done', s, round(time.time() - t0), 's', flush=True)
    c = frames['CNQ'][frames['CNQ'].index.year >= 2021]
    diag['CNQ mean TE 2021-2023 (to CNQ / from CNQ)'] = {t: [round(float(c[f'te_{t}_to'].mean()), 4), round(float(c[f'te_{t}_from'].mean()), 4)] for t in ('uso', 'xle', 'peers')}
    res = {}
    forecast_test(b, 'TEX', frames, res, diag)
    finish('transfer_entropy', b, res, diag, t0)


# ------------------------------------------------------------------ Kalman oil beta
def kalman_beta(y, x, q, r):
    n = len(y); beta = np.full(n, np.nan); resid = np.full(n, np.nan); bt, P_ = 1.0, 1.0
    for i in range(n):
        if np.isnan(y[i]) or np.isnan(x[i]):
            continue
        P_ = P_ + q; resid[i] = y[i] - bt * x[i]                       # one-step prediction error (past beta)
        S = x[i] ** 2 * P_ + r; K = P_ * x[i] / S; bt = bt + K * resid[i]; P_ = (1 - K * x[i]) * P_
        beta[i] = bt
    return pd.Series(beta), pd.Series(resid)


def kalman(b):
    t0 = time.time(); frames = {}; scores = {}; diag = {}; cal = b.cal
    for s in L.STOCKS:
        y = lp(b, s).diff(); x = lp(b, 'USO').diff(); parts = []
        for yr in P.VAL_YEARS:
            start = cal[cal.year == yr][0]; m = (cal < start) & y.notna().values & x.notna().values
            ols = np.polyfit(x.values[m], y.values[m], 1)[0]; r = float(np.var(y.values[m] - ols * x.values[m]))
            q = r * 1e-3                                                 # beta may drift about 3% of its noise a day
            be, e = kalman_beta(y.values, x.values, q, r)
            be.index = e.index = cal
            f = pd.DataFrame({'kf_beta': be, 'kf_res5': e.rolling(5).sum() / (e.rolling(60).std() * np.sqrt(5)), 'kf_res20': e.rolling(20).sum() / (e.rolling(60).std() * np.sqrt(20))}, index=cal)
            parts.append(f[f.index.year == yr])
            if s == 'CNQ':
                diag[f'CNQ beta at start of {yr} (Kalman / fitting-rows OLS)'] = [round(float(be[cal < start].iloc[-1]), 3), round(float(ols), 3)]
        frames[s] = pd.concat(parts); scores[s] = -frames[s].kf_res20
    c = frames['CNQ']; fwd = b.p14[b.p14.stock == 'CNQ'].set_index('date').fwd20.reindex(c.index)
    diag['CNQ rank IC of minus residual spread vs next 20 sessions'] = round(float((-c.kf_res20).corr(fwd, method='spearman')), 3)
    print(json.dumps(diag), flush=True)
    res = {}
    res['KFS'] = r = b.evaluate('KFS', scores, verbose=False); print('KFS', B.summarise(r), flush=True)
    forecast_test(b, 'KFX', frames, res, diag)
    finish('kalman_oil_beta', b, res, diag, t0)


# ------------------------------------------------------------------ model-predictive exits
def mpc(b):
    t0 = time.time(); diag = {}; cal = b.cal
    # 5-session expected return: slope of realised fwd5 on the out-of-fold 5-session forecast, fitted on earlier scored years only
    q5 = b.oof[(5, 'NEW')]; slope = {2021: 0.0}
    for y in (2022, 2023):
        z = q5[(q5.date.dt.year < y)].dropna(); slope[y] = float(np.polyfit(z.pred, z.fwd5, 1)[0])
    diag['slope of next-5-session return on the forecast, fitted on earlier years'] = {k: round(v, 3) for k, v in slope.items()}

    def sim(s, cfg, lam, signal_days):
        tp = b.tapes[s]; days = tp.days; pos = tp.pos
        vol = b.p14[b.p14.stock == s].set_index('date').vol20; pr5 = b.ref5[s]
        mean5 = float(q5[q5.date.dt.year < 2021].fwd5.mean()) if (q5.date.dt.year < 2021).any() else 0.0
        entries = []
        for sd in signal_days:
            i = pos[sd]
            plan = B.F1_BUYS[cfg['buys']] if cfg['fam'] == 'F1' else [(0, 'close')]
            for off, when in plan:
                if i + off < len(days) - 1:
                    d = days[i + off]; entries.append((d, tp.bar_index(d, when), sd))
        entries = sorted(set(entries))
        open_t = []; done = []; blocked = set(); ei = 0
        first = entries[0][0] if entries else None
        for di in range(pos[first] if first else len(days), len(days)):
            d = days[di]; mkey = (d.year, d.month)
            # intraday: target and stop for open trades
            for t in list(open_t):
                mins, o, h, l, c = tp.bars[d]
                start = t['k'] + 1 if t['d'] == d else 0
                for k in range(start, len(o)):
                    if l[k] <= t['sl']:
                        t.update(x=d, px=min(o[k], t['sl']), why='stop'); break
                    if h[k] >= t['tp']:
                        t.update(x=d, px=max(o[k], t['tp']), why='target'); break
                if 'x' in t:
                    open_t.remove(t); done.append(t)
            # new entries of the day (F2: at most K open)
            while ei < len(entries) and entries[ei][0] == d:
                _, k, sd = entries[ei]; ei += 1
                if mkey in blocked or (cfg['fam'] == 'F2' and len(open_t) >= cfg['K']):
                    continue
                e = float(tp.bars[d][4][k]); t = dict(d=d, k=k, e=e, tp=e * (1 + cfg['T'] / 100), sl=e * (1 - cfg['stop'] / 100), m=mkey, sd=sd)
                # an entry earlier than the close can still hit its levels later today
                mins, o, h, l, c = tp.bars[d]
                for kk in range(k + 1, len(o)):
                    if l[kk] <= t['sl']:
                        t.update(x=d, px=min(o[kk], t['sl']), why='stop'); break
                    if h[kk] >= t['tp']:
                        t.update(x=d, px=max(o[kk], t['tp']), why='target'); break
                (done if 'x' in t else open_t).append(t)
            # at the close: controller
            close = float(tp.bars[d][4][-1])
            for mk in {t['m'] for t in open_t}:
                tot = sum((t['px'] / t['e'] - 1) * 100 for t in done if t['m'] == mk) + sum((close / t['e'] - 1) * 100 for t in open_t if t['m'] == mk)
                if tot < -2.0:
                    for t in [t for t in open_t if t['m'] == mk]:
                        t.update(x=d, px=close, why='month_floor'); open_t.remove(t); done.append(t)
                    blocked.add(mk)
            mu5 = mean5 + slope[d.year] * (pr5.get(d, np.nan) if not np.isnan(pr5.get(d, np.nan)) else 0.0) if d.year in slope else 0.0
            sig5 = float(vol.get(d, np.nan)) * np.sqrt(5) * 100
            for t in list(open_t):
                held = pos[d] - pos[t['d']]
                if held >= cfg['hold'] or (held >= 1 and not np.isnan(sig5) and mu5 - lam * sig5 ** 2 / 100 < 0 and lam > 0):
                    t.update(x=d, px=close, why='time' if held >= cfg['hold'] else 'controller'); open_t.remove(t); done.append(t)
            if ei >= len(entries) and not open_t:
                break
        rows = [dict(signal_day=t['sd'], entry_date=t['d'], exit_date=t['x'], ret=(t['px'] / t['e'] - 1) * 100, reason=t['why'], entry_price=t['e'], pnl=t['px'] - t['e']) for t in done]
        return pd.DataFrame(rows)

    res = {}
    for lam in (0.0, 0.5, 1.0):
        out = {}
        for cfg in B.FAMILY:
            days, first = b.signal_days('CNQ', 'REF', b.ref['CNQ'], cfg)
            t = sim('CNQ', cfg, lam, days)
            if len(t) < 10:
                continue
            avail = b.months_avail(first, b.end['CNQ']); per = b.year_stats(t, avail)
            G = float(t.ret.mean()); WR = float((t.ret > 0).mean() * 100)
            a_ok = all(p['S'] >= p['need'] + 1 and p['GM5'] >= p['need'] + 1 and p['neg'] <= 2 and p['worst'] >= -3 for p in per.values()) and G >= 1.25 and WR >= 55
            three = G >= 1 and WR >= 50 and all(p['s_ok'] for p in per.values()); four = three and all(p['gm_ok'] for p in per.values())
            row = dict(n=int(len(t)), G=round(G, 3), WR=round(WR, 1), S=[p['S'] for p in per.values()], GM5=[p['GM5'] for p in per.values()],
                       losing_months=[p['neg'] for p in per.values()], worst_month=[p['worst'] for p in per.values()], need=[p['need'] for p in per.values()],
                       exits=t.reason.value_counts().to_dict(), level1_three_goals=bool(three), level1_four_goals=bool(four), gate=dict(A=bool(a_ok)))
            if a_ok:                     # B to E would follow; recorded if ever reached
                row['note'] = 'gate A passed: B-E to be checked'
            row['passes'] = False
            out[json.dumps(cfg, sort_keys=True)] = row
        res[f'MPC lam{lam}'] = out
        sm = dict(settings=len(out), gate_A=sum(v['gate']['A'] for v in out.values()), level1_three=sum(v['level1_three_goals'] for v in out.values()),
                  level1_four=sum(v['level1_four_goals'] for v in out.values()), best_G=max(v['G'] for v in out.values()),
                  fewest_losing_months_worst_year=min(max(v['losing_months']) for v in out.values()),
                  shallowest_worst_month=max(min(v['worst_month']) for v in out.values()))
        print(f'MPC lam {lam}', sm, flush=True)
    diag['note'] = 'gate A is checked first; B-E are only needed for a setting that clears A'
    # summaries for MPC use their own counters
    passers = []; rows = sorted([(v['G'], k, ck, v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month'], v['exits']) for k, r in res.items() for ck, v in r.items()], reverse=True)
    for r in rows[:5]:
        print(r, flush=True)
    gm = sorted([(sum(v['GM5']), k, ck, v['G'], v['WR'], v['S'], v['GM5'], v['losing_months'], v['worst_month']) for k, r in res.items() for ck, v in r.items() if min(v['worst_month']) >= -3.5], reverse=True)[:5]
    print('settings whose worst month stays near -3% (most months of +5%):', gm, flush=True)
    print('PASSERS: none' if not any(v['gate']['A'] for r in res.values() for v in r.values()) else 'GATE A PASSED somewhere: check B-E', '| time', round(time.time() - t0), 's', flush=True)
    json.dump(dict(method='model-predictive exits', cutoff=os.environ.get('S13_CUTOFF'), diagnostics=diag, top_by_G=[list(r[:3]) for r in rows[:5]],
                   shallow_months=[list(x[1:3]) + list(x[3:]) for x in gm], settings=res), open(f'{RES}/stage15_mpc.json', 'w'), indent=1, default=str)


if __name__ == '__main__':
    b = B.Bench()
    {'hawkes': hawkes, 'wavelet': wavelet, 'te': te, 'kalman': kalman, 'mpc': mpc}[sys.argv[1]](b)
