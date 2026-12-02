"""
Stage 22: the validation layer (plan in docs/20). No prices needed: it works on the published monthly results of the
34 scored models (goals_monthly_2024_2026.csv) and on the project's record of how many configurations were tried.

1. Trial ledger: every configuration evaluated in the project's searches, by stage (documented counts).
2. For each ranked model on 2024-2026: monthly Sharpe ratio, probability it is above zero (PSR), deflated Sharpe ratio
   with N = all trials and with N = 34 (the models run on the test years), and the bootstrap chance that a year meets
   level 1 on all four goals (and on G, WR and S).
3. Family checks over the ranked models: probability of backtest overfitting (CSCV, 8 blocks of months) and White's
   reality check for the best model's monthly mean above zero.
4. Purging of the out-of-fold forecasts: confirmed from the code (stage13_peer_fusion.train_rows drops every
   training row whose label ends within H sessions of the fold start; folds run forward only, so no embargo is needed).
Writes results/experiments/stage22_validation.json.
"""
import json
import numpy as np
import pandas as pd
import gate_f as GF

RES = 'results/experiments'

# documented searches (counts from the results files and docs/06, docs/12, docs/13, docs/14-19); a lower bound
LEDGER = [
    ('Stages 1-7', 'zone-bounce rules V1-V7.1', 10), ('Stage 8', 'GBM on zone touches, rule AND/OR model', 6),
    ('Stages 9-10', 'walk-forward of V7, V7.1, Rule OR Model', 3), ('Stage 11', 'Donchian and percent-scaled variants', 20),
    ('Stage 12', 'models A-D with neighbourhood search', 60), ('Stage 13 rounds 1-10', 'models E-N (about 20 settings a round)', 200),
    ('Stage 13 level search', 'one-a-month settings', 135), ('Stage 13 round 11', 'gate search', 128),
    ('Stage 13 round 12', 'stop range search', 1800), ('Stage 13 round 13', 'two-buy patterns (model O)', 6),
    ('Stage 13 round 14', 'dip campaign (model P)', 1008), ('Stage 13 round 15', 'trend direction (model Q)', 26),
    ('Stage 14', 'model R', 8), ('Stage 14', 'goal-4 feasibility', 8627), ('Stage 14', 'hedged feasibility', 3882),
    ('Stage 15', 'research-list methods', 1640), ('Stage 16', 'model V (two families)', 72), ('Stage 17', 'model W', 48),
    ('Stage 18', 'one shot a month (model X)', 405), ('Stage 19', 'basket of six stocks', 384),
    ('Stage 20', '36 forecasts x 40 bench settings, RL', 1442), ('Stage 21', 'model AA and AA2', 120),
    ('Stage 24', 'month accounting', 24), ('Stage 25', 'adaptive exits', 24), ('Stage 25b', 'checks, capped engine, sizing', 35),
    ('Stage 26', 'EIA event engine', 24), ('Stage 27', 'second engine', 24), ('Stage 28', 'triple barrier + model-R twins', 36),
    ('Stage 30', 'oil and risk filters', 24), ('Stage 32', 'tail filters', 16), ('Stage 33', 'option spreads (model-priced)', 24)]


def main():
    sc = json.load(open(f'{RES}/goals_scorecard.json'))
    meta = {c['id']: c for c in sc['methods']}
    ranked = sorted([c for c in sc['methods'] if c.get('rank')], key=lambda c: c['rank'])
    mon = pd.read_csv(f'{RES}/goals_monthly_2024_2026.csv')
    months = sorted(mon.month.unique())
    tabs = {m: g.set_index('month').reindex(months) for m, g in mon.groupby('method')}
    n_trials = sum(n for _, _, n in LEDGER)
    mat = pd.DataFrame({c['name']: tabs[c['id']].sum_gross_pct.fillna(0).values for c in ranked}, index=months)
    srs = (mat.mean() / mat.std(ddof=1)).replace([np.inf, -np.inf], np.nan).dropna()
    var_sr = float(srs.var(ddof=1))
    out = dict(trial_ledger=[dict(stage=a, what=b, configurations=n) for a, b, n in LEDGER], trials_total=n_trials,
               models_run_on_test_years=len(sc['methods']), variance_of_monthly_sharpe_across_models=round(var_sr, 4),
               purging='Out-of-fold forecasts are purged: stage13_peer_fusion.train_rows keeps only rows whose label ends at least H+1 sessions before the fold start; folds are forward-only, so no embargo is required.',
               models=[])
    for c in ranked:
        m = tabs[c['id']]; r = m.sum_gross_pct.fillna(0).values
        row = dict(rank=c['rank'], id=c['id'], name=c['name'], trades=c['trades'], G=c['gross_pct_per_trade'], WR=c['win_rate'],
                   deflated_all_trials=GF.deflated_sharpe(r, n_trials, var_sr), deflated_34_models=GF.deflated_sharpe(r, len(sc['methods']), var_sr),
                   bootstrap_year=GF.p_year_passes(m.reset_index()))
        out['models'].append(row)
        print(f"{c['rank']:2d} {c['name'][:34]:34s} SRm {row['deflated_all_trials']['sr_monthly']} PSR>0 {row['deflated_all_trials']['psr_above_zero']} "
              f"DSR(N={n_trials}) {row['deflated_all_trials']['dsr']} DSR(N=34) {row['deflated_34_models']['dsr']} | P(year all four) {row['bootstrap_year']['p_all_four']} "
              f"P(G,WR,S) {row['bootstrap_year']['p_g_wr_s']} each {row['bootstrap_year']['p_each']}", flush=True)
    out['family'] = dict(pbo_mean=GF.pbo(mat, 8, 'mean'), pbo_sharpe=GF.pbo(mat, 8, 'sharpe'), reality_check=GF.reality_check(mat))
    best_p = max(out['models'], key=lambda r: (r['bootstrap_year']['p_all_four'], r['bootstrap_year']['p_g_wr_s']))
    out['gate_f_reference'] = dict(model=best_p['name'], p_all_four=best_p['bootstrap_year']['p_all_four'], p_g_wr_s=best_p['bootstrap_year']['p_g_wr_s'])
    out['rerank_by_bootstrap'] = [dict(name=r['name'], rank=r['rank'], p_all_four=r['bootstrap_year']['p_all_four'], p_g_wr_s=r['bootstrap_year']['p_g_wr_s'],
                                       dsr_34=r['deflated_34_models']['dsr']) for r in sorted(out['models'], key=lambda r: (-r['bootstrap_year']['p_all_four'], -r['bootstrap_year']['p_g_wr_s']))[:10]]
    print('family', out['family']); print('Gate F reference', out['gate_f_reference'])
    json.dump(out, open(f'{RES}/stage22_validation.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
