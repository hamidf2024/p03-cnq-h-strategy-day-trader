"""
Stage 20, step 5: other approaches (training years only), one sub-command each.

  symbolic   Symbolic regression by genetic programming (gplearn): evolves a readable formula over the 108
             features that forecasts the H-session label; population 500, 15 generations, parsimony pressure.
  gp         Gaussian-process regression (RBF + noise kernel) on the 10 leading principal components of the 108
             features, fitted on the most recent 1,500 training rows; score = posterior mean / posterior sd
             (the forecast discounted by its own uncertainty).
  bandit     Online learning over existing signals: (a) Hedge (exponentiated weights) updated each day with each
             signal's realised rank skill once its 20-session outcome is known; (b) Thompson-sampling bandit that
             picks ONE signal a month by its past monthly trade results. Arms: model R's 20- and 5-session
             forecasts, the oil-lag and peer-lag residuals, 20-day reversal, 20-day momentum, and the Stage 20
             LSTM and TCN forecasts (all out of fold).
  changepoint Bayesian online change-point detection (Adams and MacKay 2007) on each stock's daily return and on
             its oil residual; score = model R's forecast, with trading allowed only once the current regime has
             lasted at least k sessions (k = 10 / 20), plus the run length itself as a stand-alone score.
  synthetic  Synthetic data to stretch the history: (a) resampled real windows with jittered inputs and (b) a compact TimeGAN-style recurrent GAN on 20-day windows of the 20 daily channels;
             the LSTM of step 2 is retrained on real + synthetic windows and compared with real only.
Each score goes through the Stage 15 bench and gate (goal 4 with the -10% floor).
"""
import sys, time
import numpy as np, pandas as pd
import s13_lib as L, stage13_peer_fusion as P, stage15_lib as S15, stage20_lib as T


def symbolic(bench, out):
    from gplearn.genetic import SymbolicRegressor
    p = bench.p14; feats = bench.feats
    for H in (20, 5):
        frames, formulas = [], {}
        for y, tr, te in T.folds(bench, H):
            yl = T.labels(p, tr, H); X = p.loc[tr, feats]; mu, sd = X.mean(), X.std().replace(0, 1)
            Z = ((X - mu) / sd).clip(-5, 5).fillna(0).values
            preds = []
            for seed in (0, 1, 2):
                m = SymbolicRegressor(population_size=500, generations=15, tournament_size=20, function_set=('add', 'sub', 'mul', 'div', 'neg', 'abs', 'max', 'min'),
                                      parsimony_coefficient=0.002, max_samples=0.8, random_state=seed, n_jobs=2, metric='spearman')
                m.fit(Z, yl[tr].values)
                Zt = ((p.loc[te, feats] - mu) / sd).clip(-5, 5).fillna(0).values; preds.append(pd.Series(m.predict(Zt)).rank(pct=True).values)
                f = str(m._program)
                for i, n in reversed(list(enumerate(feats))):
                    f = f.replace(f'X{i}', n)
                formulas.setdefault(y, []).append(f)
            frames.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=np.mean(preds, 0)))
            print(f'  symbolic H{H} fold {y}: {formulas[y][0][:160]}', flush=True)
        scores, q = T.to_scores(p, frames)
        out[f'symbolic H{H}'] = T.report(bench, f'SymReg_H{H}', scores, q, H, extra=dict(formulas=formulas))


def gp(bench, out):
    from sklearn.decomposition import PCA
    from sklearn.gaussian_process import GaussianProcessRegressor
    from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
    p = bench.p14; feats = bench.feats
    for H in (20, 5):
        fm, fz = [], []
        for y, tr, te in T.folds(bench, H):
            yl = T.labels(p, tr, H); X = p.loc[tr, feats]; mu, sd = X.mean(), X.std().replace(0, 1)
            Z = ((X - mu) / sd).clip(-5, 5).fillna(0).values; pca = PCA(10, random_state=0).fit(Z)
            idx = np.argsort(p.loc[tr, 'date'].values)[-1500:]
            k = ConstantKernel(0.1) * RBF(length_scale=3.0) + WhiteKernel(1.0)
            m = GaussianProcessRegressor(k, normalize_y=True, random_state=0).fit(pca.transform(Z[idx]), yl[tr].values[idx])
            Zt = pca.transform(((p.loc[te, feats] - mu) / sd).clip(-5, 5).fillna(0).values); mean, std = m.predict(Zt, return_std=True)
            fm.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=mean)); fz.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=mean / std))
            print(f'  gp H{H} fold {y}: kernel {m.kernel_}', flush=True)
        for nm, fr in (('mean', fm), ('mean_over_sd', fz)):
            scores, q = T.to_scores(p, fr)
            out[f'gp {nm} H{H}'] = T.report(bench, f'GP_{nm}_H{H}', scores, q, H)


def arms(bench):
    p = bench.p14; oof = bench.oof; A = {}
    for H in (20, 5):
        q = oof[(H, 'NEW')]; A[f'R{H}'] = q[['date', 'stock', 'pred']]
    for nm, col, sign in (('oil_lag', 'oil_res20', -1), ('peer_lag', 'peer_res20', -1), ('reversal20', 'r20', -1), ('momentum20', 'r20', 1)):
        z = p[p.date >= '2021-01-01'][['date', 'stock', col]].rename(columns={col: 'pred'}); z['pred'] *= sign; A[nm] = z
    for nm in ('LSTM_H20', 'TCN_H20', 'LSTM_H5', 'TCN_H5'):
        try:
            A[nm] = pd.read_pickle(f'{T.RES}/stage20_oof_{nm}_LOCAL_ONLY.pkl')[['date', 'stock', 'pred']]
        except Exception:
            pass
    return A


def bandit(bench, out):
    p = bench.p14; A = arms(bench); names = list(A)
    fwd = p.set_index(['date', 'stock']).fwd20
    wide = {n: a.set_index(['date', 'stock']).pred for n, a in A.items()}
    df = pd.DataFrame(wide).join(fwd, how='left')
    df = df[df.index.get_level_values(0) >= pd.Timestamp('2021-01-01')].sort_index()
    # daily cross-section-free rank of each arm within its own trailing window, per stock
    R = {}
    for s in L.STOCKS:
        z = df.xs(s, level=1)
        R[s] = pd.DataFrame({n: P.trailing_rank(z[n].dropna()).reindex(z.index) for n in names}).assign(fwd20=z.fwd20)
    # (a) Hedge: weights from each arm's realised skill (rank x sign of the 20-session outcome), known 21 sessions later
    eta = 2.0; dates = bench.cal[bench.cal >= '2021-01-01']; w = pd.Series(1.0, index=names); hist = []; W = {}
    skill = {d: {} for d in dates}
    for s in L.STOCKS:
        z = R[s]; sgn = np.sign(z.fwd20 - z.fwd20.expanding(60).median().shift(21))
        for n in names:
            for d, v in ((z[n] - 0.5) * sgn).items():
                if d in skill and np.isfinite(v):
                    skill[d].setdefault(n, []).append(v)
    for i, d in enumerate(dates):
        W[d] = (w / w.sum()).copy()
        if i >= 21:                                                    # outcome of day i-21 is now known
            dd = dates[i - 21]; g = pd.Series({n: float(np.mean(v)) for n, v in skill[dd].items()}, dtype=float).reindex(names).fillna(0.0).astype(float)
            w = w * np.exp(eta * g); w = w / w.sum()
    Wd = pd.DataFrame(W).T
    hedge = {}
    for s in L.STOCKS:
        z = R[s][names].fillna(0.5); hedge[s] = (z * Wd.reindex(z.index).values).sum(1)
    q = pd.concat([pd.DataFrame(dict(date=v.index, stock=s, pred=v.values)) for s, v in hedge.items()]).merge(p[['date', 'stock', 'fwd20']], on=['date', 'stock'])
    out['bandit hedge'] = T.report(bench, 'Hedge_weights', hedge, q, 20, extra=dict(final_weights=Wd.iloc[-1].round(3).to_dict(),
                                                                                       weights_by_year={str(y): Wd[Wd.index.year == y].mean().round(3).to_dict() for y in S15.YEARS}))
    # (b) Thompson sampling: one arm a month; reward = did that arm's monthly F2-style signal days have positive 20-session outcome on average
    rng = np.random.default_rng(0); a_, b_ = pd.Series(1.0, index=names), pd.Series(1.0, index=names); pick = {}
    months = sorted({(d.year, d.month) for d in dates}); pending = []
    for (yy, mm) in months:
        mstart = pd.Timestamp(yy, mm, 1)
        for (pm, n, res_day, win) in [x for x in pending if x[2] < mstart]:     # outcomes known before this month starts
            a_[n] += win; b_[n] += 1 - win
        pending = [x for x in pending if x[2] >= mstart]
        n = names[int(np.argmax(rng.beta(a_.values, b_.values)))]; pick[(yy, mm)] = n
        for nn in names:                                                       # every arm's month is scored (full information)
            z = R['CNQ']; z = z[(z.index.year == yy) & (z.index.month == mm)]; sel = z[z[nn] >= 0.7]
            if len(sel):
                last = sel.index[-1]; res_day = bench.cal[min(len(bench.cal) - 1, bench.cal.get_loc(last) + 21)]
                pending.append(((yy, mm), nn, res_day, float(sel.fwd20.mean() > 0)))
    ts = {}
    for s in L.STOCKS:
        z = R[s]; ts[s] = pd.Series([z.loc[d, pick[(d.year, d.month)]] if (d.year, d.month) in pick else np.nan for d in z.index], index=z.index)
    q = pd.concat([pd.DataFrame(dict(date=v.index, stock=s, pred=v.values)) for s, v in ts.items()]).merge(p[['date', 'stock', 'fwd20']], on=['date', 'stock'])
    out['bandit thompson'] = T.report(bench, 'Thompson_arm', ts, q, 20, extra=dict(picks={f'{k[0]}-{k[1]:02d}': v for k, v in pick.items()}))


def bocpd(x, hazard=1 / 60, mu0=0.0, k0=1.0, a0=1.0, b0=1.0):
    """Adams-MacKay online change-point detection with a Normal-Gamma model; returns the MAP run length each day (causal)."""
    n = len(x); R = np.array([1.0]); mu, kap, al, be = np.array([mu0]), np.array([k0]), np.array([a0]), np.array([b0]); rl = np.zeros(n)
    from scipy.stats import t as st
    for i, v in enumerate(x):
        if not np.isfinite(v):
            rl[i] = rl[i - 1] + 1 if i else 0; continue
        pred = st.pdf(v, 2 * al, mu, np.sqrt(be * (kap + 1) / (al * kap)))
        grow = R * pred * (1 - hazard); cp = (R * pred * hazard).sum()
        R = np.r_[cp, grow]; R /= R.sum()
        mu, kap, al, be = (np.r_[mu0, (kap * mu + v) / (kap + 1)], np.r_[k0, kap + 1], np.r_[a0, al + 0.5],
                           np.r_[b0, be + kap * (v - mu) ** 2 / (2 * (kap + 1))])
        if len(R) > 300:
            R, mu, kap, al, be = R[:300] / R[:300].sum(), mu[:300], kap[:300], al[:300], be[:300]
        rl[i] = int(np.argmax(R))
    return rl


def changepoint(bench, out):
    p = bench.p14; runs = {}
    for s in L.STOCKS:
        z = p[p.stock == s].sort_values('date').set_index('date')
        for nm, col in (('ret', 'r1'), ('oilres', 'oil_res5')):
            x = (z[col] / z[col].rolling(60, min_periods=20).std().shift(1)).values      # standardised with past volatility only
            runs[(s, nm)] = pd.Series(bocpd(x), index=z.index)
    for nm in ('ret', 'oilres'):
        for k in (10, 20):
            allow = {s: (runs[(s, nm)] >= k).to_dict() for s in L.STOCKS}
            res = bench.evaluate(f'CP_{nm}_k{k}', bench.ref, allow=allow, verbose=False)
            summ = S15.summarise(res); rows = sorted([dict(cfg=__import__('json').loads(kk), **v) for kk, v in res.items() if 'G' in v], key=lambda r: (r['level1_three_goals'], r['G']), reverse=True)
            for r in rows:
                r['years_all_four'] = T.years_all_four(r)
            summ['most_training_years_with_all_four_goals'] = max(r['years_all_four'] for r in rows)
            closest = sorted(rows, key=lambda r: (r['years_all_four'], r['G'] >= 1 and r['WR'] >= 50, r['G']), reverse=True)[:3]
            out[f'changepoint {nm} k{k}'] = dict(method=f'model R forecast, trade only when the {nm} regime has lasted >= {k} sessions', summary=summ, best=rows[:3],
                                                closest_to_goal4=closest, passes=[r for r in rows if r['passes']],
                                                share_of_days_allowed=round(float(np.mean([v for s in L.STOCKS for v in allow[s].values()])), 3))
            b = rows[0]; print(f"CP {nm} k{k}: passes {summ['passes']} 3g {summ['level1_three_goals']} 4g {summ['level1_four_goals']} bestG {summ['best_G']} | best {b['cfg']} G {b['G']} WR {b['WR']} S {b['S']} GM {b['GM5']} neg {b['losing_months']} worst {b['worst_month']}", flush=True)
        sc = {s: -runs[(s, nm)][runs[(s, nm)].index >= '2021-01-01'] for s in L.STOCKS}               # young regime = buy (fresh move)
        q = pd.concat([pd.DataFrame(dict(date=v.index, stock=s, pred=v.values)) for s, v in sc.items()]).merge(p[['date', 'stock', 'fwd20']], on=['date', 'stock'])
        out[f'changepoint {nm} run-length score'] = T.report(bench, f'CP_{nm}_young', sc, q, 20)
        out[f'changepoint {nm} breaks per year'] = {s: {str(y): int(((runs[(s, nm)].diff() < 0) & (runs[(s, nm)].index.year == y)).sum()) for y in S15.YEARS} for s in ('CNQ',)}


def synthetic(bench, out):
    import torch, torch.nn as nn, torch.nn.functional as F
    import stage20_deep as DP
    p = bench.p14; Xraw = T.sequences(bench, L_=DP.L_); S = T.stock_onehot(p); H = 20

    def block_bootstrap(Xtr, Str, ytr, dtr, mult, rng):
        """Synthetic windows: real training windows resampled with replacement, with Gaussian noise (sd 0.1 of a
        scaled unit) added to every input value (jittering), targets kept."""
        n = len(ytr); k = int(n * mult); idx = rng.integers(0, n, k)
        Xs = Xtr[idx] + rng.normal(0, 0.1, Xtr[idx].shape).astype(np.float32)
        return Xs, Str[idx], ytr[idx], dtr[idx]

    class Gen(nn.Module):
        def __init__(self, c, z=16):
            super().__init__(); self.z = z; self.r = nn.GRU(z + 6, 48, batch_first=True); self.o = nn.Linear(48, c + 1)

        def forward(self, n, s, Lw):
            zz = torch.randn(n, Lw, self.z); h, _ = self.r(torch.cat([zz, s[:, None].expand(n, Lw, 6)], -1)); return self.o(h)

    class Dis(nn.Module):
        def __init__(self, c):
            super().__init__(); self.r = nn.GRU(c + 1 + 6, 48, batch_first=True); self.o = nn.Linear(48, 1)

        def forward(self, x, s):
            h, _ = self.r(torch.cat([x, s[:, None].expand(len(x), x.shape[1], 6)], -1)); return self.o(h[:, -1]).squeeze(1)

    def timegan(Xtr, Str, ytr, mult, seed, Lw=20, iters=1500):
        """Recurrent GAN with a supervised next-step loss (the TimeGAN idea, without the embedding networks): learns 20-day
        windows of the 20 channels plus the target in the last step; samples synthetic (window, target) pairs."""
        torch.manual_seed(seed); c = Xtr.shape[-1]
        real = np.concatenate([Xtr[:, -Lw:], np.repeat(ytr[:, None, None], Lw, 1).astype(np.float32)], -1)
        R, Sx = torch.tensor(real), torch.tensor(Str); G, Dn = Gen(c), Dis(c)
        og, od = torch.optim.Adam(G.parameters(), 1e-3), torch.optim.Adam(Dn.parameters(), 1e-3)
        for it in range(iters):
            b = torch.randint(0, len(R), (128,)); xr, sr = R[b], Sx[b]; xf = G(128, sr, Lw)
            dl = F.binary_cross_entropy_with_logits(Dn(xr, sr), torch.ones(128)) + F.binary_cross_entropy_with_logits(Dn(xf.detach(), sr), torch.zeros(128))
            od.zero_grad(); dl.backward(); od.step()
            sup = F.mse_loss(xf[:, 1:, :c].mean(0), xr[:, 1:, :c].mean(0)) + F.mse_loss(xf[:, :, :c].std(0), xr[:, :, :c].std(0))    # moment matching
            gl = F.binary_cross_entropy_with_logits(Dn(xf, sr), torch.ones(128)) + sup
            og.zero_grad(); gl.backward(); og.step()
        n = int(len(R) * mult); sidx = torch.randint(0, len(R), (n,))
        with torch.no_grad():
            xs = G(n, Sx[sidx], Lw).numpy()
        Xs = np.zeros((n, Xtr.shape[1], c), np.float32); Xs[:, -Lw:] = xs[:, :, :c]
        return Xs, Str[sidx.numpy()], xs[:, -1, c].clip(-4, 4), None

    for variant in ('real only', 'block bootstrap x1', 'TimeGAN x1'):
        frames = []
        for y, tr, te in T.folds(bench, H):
            trm, tem = tr.values, te.values; X = T.scale(Xraw, trm); yl = T.labels(p, tr, H).values; d = p.date.values
            preds = []
            for sd in (0, 1, 2):
                rng = np.random.default_rng(sd); Xa, Sa, ya, da = X[trm], S[trm], yl[trm], d[trm]
                if variant != 'real only':
                    if variant.startswith('block'):
                        Xs, Ss, ys, ds = block_bootstrap(Xa, Sa, ya, da, 1.0, rng)
                    else:
                        Xs, Ss, ys, _ = timegan(Xa, Sa, ya, 1.0, sd); ds = da[rng.integers(0, len(da), len(ys))]
                    # synthetic rows only join the training part (dates before the early-stopping cut keep validation real)
                    ud = np.sort(np.unique(da)); cut = ud[int(len(ud) * 0.85)]; keep = ds < cut
                    Xa, Sa, ya, da = np.r_[Xa, Xs[keep]], np.r_[Sa, Ss[keep]], np.r_[ya, ys[keep]], np.r_[da, ds[keep]]
                m = DP.train_one(DP.MODELS['LSTM'], Xa.astype(np.float32), Sa.astype(np.float32), ya, da, H, sd)
                with torch.no_grad():
                    preds.append(m(torch.tensor(X[tem]), torch.tensor(S[tem])).numpy())
            frames.append(p.loc[te, ['date', 'stock', f'fwd{H}']].assign(pred=np.mean(preds, 0)))
        scores, q = T.to_scores(p, frames)
        out[f'synthetic {variant}'] = T.report(bench, f'LSTM_{variant.replace(" ", "_")}', scores, q, H)


def main():
    cmds = sys.argv[1:] or ['symbolic', 'gp', 'bandit', 'changepoint', 'synthetic']
    bench = S15.Bench(); out = {}
    try:
        import json; out = json.load(open(f'{T.RES}/stage20_others.json'))
    except Exception:
        pass
    for c in cmds:
        t0 = time.time(); globals()[c](bench, out); T.save('stage20_others.json', out); print(f'== {c} done ({time.time() - t0:.0f}s)', flush=True)


if __name__ == '__main__':
    main()
