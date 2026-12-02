"""
Gate F and the Stage 22 validation statistics (added 2026-12-02, plan in docs/20).

Works on MONTHLY results, so it needs no prices: for each configuration (or model) a table with one row per month
and columns trades, wins, losses, avg_gross_pct_per_trade, sum_gross_pct (the layout of goals_monthly_2024_2026.csv;
the training-year benches produce the same layout).

  p_year_passes(m)        stationary block bootstrap of months (mean block 3): the chance that a 12-month year drawn
                          from this model's own months reaches level 1 on all four goals (and on G, WR, S only)
  deflated_sharpe(r, ...) Bailey and Lopez de Prado (2014): probability that the true monthly Sharpe ratio is above
                          the best one expected from N trials of pure noise
  pbo(matrix, S)          probability of backtest overfitting by combinatorially symmetric cross-validation (Bailey,
                          Borwein, Lopez de Prado, Zhu): how often the configuration that is best on one half of the
                          months ranks below the median on the other half
  reality_check(matrix)   White's reality check with a stationary bootstrap: p-value that the best configuration's
                          mean monthly result above zero is due to searching over all of them
  gate_f(...)             a candidate passes Gate F if its bootstrap P(year passes all four) beats the reference
                          (the best existing engine on the same years), its family's PBO <= 0.05 and its deflated
                          Sharpe probability >= 0.95.
"""
import itertools
import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis

EULER = 0.5772156649


def month_table(m):
    m = m.copy()
    for c in ('trades', 'wins', 'losses', 'sum_gross_pct'):
        m[c] = m[c].fillna(0)
    m['avg'] = np.where(m.trades > 0, m.sum_gross_pct / m.trades.clip(lower=1), np.nan)
    return m[['trades', 'wins', 'losses', 'sum_gross_pct', 'avg']].reset_index(drop=True)


def _stationary_index(n, length, mean_block, rng):
    idx = np.empty(length, dtype=int); i = rng.integers(n)
    for k in range(length):
        if k and rng.random() < 1.0 / mean_block:
            i = rng.integers(n)
        else:
            i = (i + 1) % n if k else i
        idx[k] = i
    return idx


def year_levels(t):
    """Level-1 tests for one 12-month block of a month table."""
    n = t.trades.sum(); dec = t.wins.sum() + t.losses.sum()
    G = t.sum_gross_pct.sum() / n if n else -np.inf
    WR = 100 * t.wins.sum() / dec if dec else 0
    S = int(((t.trades > 0) & (t.avg > 1)).sum())
    neg = t.sum_gross_pct.round(2) < 0
    GM = int((t.sum_gross_pct >= 5).sum()); gm_ok = GM >= 8 and int(neg.sum()) <= 2 and t.sum_gross_pct.min() >= -10
    return G >= 1, WR >= 50, S >= 8, gm_ok


def p_year_passes(m, draws=4000, mean_block=3, seed=0):
    t = month_table(m); rng = np.random.default_rng(seed); n = len(t)
    a = t.values; cols = list(t.columns)
    four = three = 0; parts = np.zeros(4)
    for _ in range(draws):
        y = pd.DataFrame(a[_stationary_index(n, 12, mean_block, rng)], columns=cols)
        lv = year_levels(y); parts += lv
        three += all(lv[:3]); four += all(lv)
    return dict(p_all_four=round(four / draws, 4), p_g_wr_s=round(three / draws, 4),
                p_each=dict(zip(['G', 'WR', 'S', 'GM'], (parts / draws).round(4).tolist())))


def expected_max_sharpe(n_trials, var_sr):
    if n_trials <= 1:
        return 0.0
    return float(np.sqrt(var_sr) * ((1 - EULER) * norm.ppf(1 - 1 / n_trials) + EULER * norm.ppf(1 - 1 / (n_trials * np.e))))


def deflated_sharpe(r, n_trials, var_sr):
    r = np.asarray(r, float); T = len(r); sd = r.std(ddof=1)
    if T < 3 or sd == 0:
        return dict(sr=None, dsr=None)
    sr = r.mean() / sd; g3 = skew(r); g4 = kurtosis(r, fisher=False)
    sr0 = expected_max_sharpe(n_trials, var_sr)
    den = np.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    psr0 = norm.cdf(sr * np.sqrt(T - 1) / den)
    dsr = norm.cdf((sr - sr0) * np.sqrt(T - 1) / den)
    return dict(sr_monthly=round(float(sr), 4), sr_annual=round(float(sr * np.sqrt(12)), 3), skew=round(float(g3), 3), kurtosis=round(float(g4), 3),
                psr_above_zero=round(float(psr0), 4), sr_benchmark_from_trials=round(sr0, 4), dsr=round(float(dsr), 4), months=T, trials=int(n_trials))


def pbo(matrix, S=8, metric='mean'):
    """matrix: DataFrame months x configurations (monthly totals). Returns PBO and the logit distribution summary."""
    X = matrix.values; T, K = X.shape
    blocks = np.array_split(np.arange(T), S); lam = []
    f = (lambda a: a.mean(axis=0)) if metric == 'mean' else (lambda a: a.mean(axis=0) / (a.std(axis=0, ddof=1) + 1e-12))
    for comb in itertools.combinations(range(S), S // 2):
        is_idx = np.concatenate([blocks[i] for i in comb]); oos_idx = np.concatenate([blocks[i] for i in range(S) if i not in comb])
        p_is, p_oos = f(X[is_idx]), f(X[oos_idx])
        best = int(np.argmax(p_is))
        rank = (p_oos < p_oos[best]).sum() + 0.5 * ((p_oos == p_oos[best]).sum() - 1) + 1     # 1 = worst
        w = rank / (K + 1); lam.append(np.log(w / (1 - w)))
    lam = np.array(lam)
    return dict(pbo=round(float((lam <= 0).mean()), 4), combinations=len(lam), configurations=K, months=T, logit_median=round(float(np.median(lam)), 3))


def reality_check(matrix, draws=4000, mean_block=3, seed=0):
    X = matrix.values; T, K = X.shape; rng = np.random.default_rng(seed)
    mu = X.mean(axis=0); stat = np.sqrt(T) * mu.max(); Xc = X - mu; hits = 0
    for _ in range(draws):
        idx = _stationary_index(T, T, mean_block, rng)
        hits += np.sqrt(T) * Xc[idx].mean(axis=0).max() >= stat
    return dict(best=str(matrix.columns[int(np.argmax(mu))]), best_mean_monthly=round(float(mu.max()), 3), p_value=round(hits / draws, 4), configurations=K)


def gate_f(candidate_months, family_matrix, n_trials, var_sr, reference_p_all_four):
    py = p_year_passes(candidate_months); ds = deflated_sharpe(month_table(candidate_months).sum_gross_pct, n_trials, var_sr)
    pb = pbo(family_matrix) if family_matrix.shape[1] >= 2 else dict(pbo=None)
    ok = bool(py['p_all_four'] > reference_p_all_four and pb['pbo'] is not None and pb['pbo'] <= 0.05 and ds['dsr'] is not None and ds['dsr'] >= 0.95)
    return dict(passes=ok, p_year=py, dsr=ds, pbo=pb, reference_p_all_four=reference_p_all_four)
