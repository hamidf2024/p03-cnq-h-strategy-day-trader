"""
Goal scorecard: every model/method in the project, scored against the goal
ladders the owner added to the charter on 2026-11-23, on the blind years
2024-2026 and with $1,000 invested per trade.

    G   average gross % per trade          G1 >= 1%    G2 >= 2%    G3 > 3%
    WR  win rate                           WR1 >= 50%  WR2 >= 65%  WR3 > 75%
    S   steadiness: months in each year    S1 8 of 12  S2 10 of 12 S3 12 of 12
        in which the average gross % per
        trade is above 1%
    GM  monthly profit: months in each     GM1 8 of 12 GM2 10 of 12 GM3 12 of 12
        year whose trades add up to 5%
        or more (added 2026-11-23)

Nothing is tuned here. Each method is re-run with the configuration that was
already frozen in its own stage, only to obtain a per-trade list from which
the win rate and the month-by-month figures can be computed.

Two steps
---------
1. build   (needs the local price file; slow)
   Run in a working folder that holds cnq.csv (the local
   data/raw/CNQ_5min_20200727_to_20261118.csv) and copies of
   bt7_unified_backtester_v1_to_v71.py, ml_v8_gbm_experiment.py,
   stage10_walk_forward_training.py and stage11_pct_scaled.py:
       python3 goals_scorecard.py build rules    # V1-V6, V7, V7.1, percent-scaled V7.1
       python3 goals_scorecard.py build ml       # Rule OR Model
   Writes goals_trades_rules.csv / goals_trades_ml.csv (per-trade lists; these
   contain prices and stay local).
2. score   (no price data needed)
       python3 goals_scorecard.py score <trade csv> [<trade csv> ...] \
           --stage11 results/experiments/stage11_swing_results.json \
           --stage12 results/experiments/stage12_blind_trades.csv \
           --out results/experiments
   Writes goals_scorecard.json and goals_monthly_2024_2026.csv (no prices).

Definitions
-----------
* Gross % of a trade = profit per share / entry price x 100, before costs.
  With $1,000 invested in each trade the profit in dollars is 10 x that.
* Win rate = wins / (wins + losses); a trade within half a cent per share of
  zero is a scratch and is left out (the project's convention since V1). The
  same-day methods have many scratches, so the share of ALL trades that made
  money is reported beside it (wins_share_of_all_trades), and the top five is
  also worked out with that stricter number (top5_if_scratch_is_not_a_win).
* Profit factor = total of winning trades' gross % / total of losing trades'
  gross %, i.e. on equal dollars per trade.
* A month counts toward S when the average gross % per trade of the trades
  opened in that month is above 1% (the owner's definition, confirmed
  2026-11-23; the first version of this script counted months whose SUMMED
  gross % was above 1%, which was a misreading). A month with no trade has no
  average and does not count. The month's summed gross % and its dollars on
  $1,000 per trade are still written out for reference.
* A month counts toward GM when the gross % of the trades opened in it ADD UP
  to 5% or more (the month's total, confirmed by the owner with a worked
  example: +4%, +4% and -2% make +6% and count). That is $50 or more on
  $1,000 per trade. GM is counted per year like S.
  Owner's rule of 2026-11-24 (third form, same day): a year counts toward a
  GM level only if it has at most TWO negative months and each of them is no
  worse than -3% (a month with no trades is not negative). A year that breaks
  the rule counts as zero months, for the level and for progress. Earlier forms the same day allowed
  no negative month, then one of no more than -2%.
* Steadiness is counted per calendar year. 2026 runs to 18 November, so it has
  11 months; its count is compared with the same fractions (8/12, 10/12, 12/12).
  A level counts as reached only if it is reached in every blind year.
* Risk rule (owner, 2026-11-23): two levels for the worst trade, 5% (strict)
  and 15% (wide). A method keeps a level if it carries a stop at that level or
  tighter (a gap through the stop can still make one loss larger; the worst
  trade is reported), or if its worst test trade was within it. A method
  outside the 15% level is scored but not ranked and its levels do not count;
  each method is also marked as inside or outside the 5% level.
* Same-time rule (owner, 2026-11-23): trades opened at exactly the same time
  count as one trade; trades opened at different times count separately, even
  on the same day (merge_same_time).
* Cost check: 1 cent per share for the round trip (spread and slippage; both
  brokers the owner uses charge no commission).
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

BLIND = ('2024', '2025', '2026')
STAKE = 1000.0
G_LEVELS = (1.0, 2.0, 3.0)
WR_LEVELS = (50.0, 65.0, 75.0)
S_LEVELS = (8 / 12, 10 / 12, 12 / 12)
GM_LEVELS = (8 / 12, 10 / 12, 12 / 12)
GM_MONTH_TOTAL_PCT = 5.0
# owner's rule of 2026-11-24 (third form): a year counts toward GM only if it has at most TWO negative months
# and each of them is no worse than -3%
GM_MAX_NEGATIVE_MONTHS = 2
GM_WORST_NEGATIVE_MONTH_PCT = -10.0     # owner 2026-12-02 (fourth form): losing months allowed down to -10% (was -3%)
MONTHS_IN_YEAR = {2024: 12, 2025: 12, 2026: 11}      # data ends 2026-11-18
MIN_TRADES_FOR_RANK = 15
# owner's risk rule (2026-11-23): two levels for the worst trade, 5% (strict) and 15% (wide)
MAX_LOSS_PCT = 15.0           # a method is ranked, and its levels count, inside the wide level
STRICT_LOSS_PCT = 5.0
# methods that carry a stop at the level or tighter by design (a gap through the stop can still exceed it)
TOP10_RULE = ('Top 10 (owner, 2026-12-02): places 1-6 are the six highest-ranked models by overall progress; places 7, 8, 9 '
              'and 10 are the best model on G (profit per trade), WR (win rate), S (steady months) and GM (monthly profit) '
              'respectively, judged by that goal\'s own progress fraction, among ranked models not already listed (ties: higher overall rank).')
TOP10_GOALS = [('G', 'Best on profit per trade'), ('WR', 'Best on win rate'), ('S', 'Best on steady months'), ('GM', 'Best on monthly profit')]


def top10(ranked):
    """Places 1-6 by overall rank; places 7-10 the best on G, WR, S, GM among the ranked models not already listed."""
    out = [dict(id=c['id'], place=i + 1, reason=f"Overall rank {c['rank']}") for i, c in enumerate(ranked[:6])]
    taken = {c['id'] for c in ranked[:6]}
    for k, (g, label) in enumerate(TOP10_GOALS):
        rest = [c for c in ranked if c['id'] not in taken]
        if not rest:
            break
        c = max(rest, key=lambda c: (c['progress'][g], -c['rank']))
        taken.add(c['id']); out.append(dict(id=c['id'], place=7 + k, reason=f"{label} (not above); overall rank {c['rank']}", goal=g))
    return out


STOP_AT_STRICT = {'R4_goal_shaped_exits', 'R7_one_a_month_stop5', 'R8_peer_fusion_stop5', 'V16_sector_anchor', 'AC25_capped_daily'}
STOP_AT_LIMIT = STOP_AT_STRICT | {'R9_one_a_month_stop15', 'R10_monthly_campaign_four_goals', 'R13_two_buys_stop15', 'R14_dip_campaign',
                                  'T15_wavelet_campaign', 'U15_meta_label_campaign', 'Y20_lstm_campaign', 'Z20_regime_age_campaign', 'AA21_guarded_pyramid',
                                  'AB25_vol_target_campaign', 'AE28_triple_barrier_campaign', 'AF30_oilvol_filter_campaign', 'AG32_semivar_filter_campaign',
                                  'AQ45_cnq_refiners_basket', 'AW52_absorption_switch',
                                  'BM69_constrained_rl', 'BW73_esper_clone', 'BT73_scorecard_es',
                                  'CG75_slide_prior_pfn', 'CB75_contagion_mae', 'CC75_soft_scorecard_real', 'CB75_contagion_mae_dsad',
                                  'DC78_signature_typicality', 'DF78_coexceedance_hawkes'}   # AD25 sizes trades up to 2x: its stake-basis losses can pass 15%, so it is judged by its worst trade

META = {   # id: (display name, family, holding, stage, how the settings were chosen)
    'V1': ('V1', 'Intraday zone rule', 'same day', 1, 'original hand-set rules'),
    'V2': ('V2', 'Intraday zone rule', 'same day', 2, 'original hand-set rules'),
    'V3': ('V3', 'Intraday zone rule', 'same day', 3, 'original hand-set rules'),
    'V4': ('V4', 'Intraday zone rule', 'same day', 4, 'original hand-set rules'),
    'V5': ('V5', 'Intraday zone rule', 'same day', 5, 'original hand-set rules'),
    'V6': ('V6', 'Intraday zone rule', 'same day', 6, 'original hand-set rules'),
    'V7_wf': ('V7', 'Intraday zone rule', 'same day', 10, 'walk-forward on 2020-2023'),
    'V7.1_wf': ('V7.1', 'Intraday zone rule', 'same day', 10, 'walk-forward on 2020-2023'),
    'RuleOrModel': ('Rule OR Model', 'Intraday rule + ML', 'same day', 10, 'walk-forward on 2020-2023'),
    'V7.1_pct': ('V7.1 percent-scaled', 'Intraday zone rule', 'same day', 11, 'walk-forward on 2020-2023'),
    'Donchian_long': ('Donchian swing, long-only', 'Swing trend rule', 'weeks', 11, 'walk-forward on 2020-2023'),
    'Donchian_ls': ('Donchian swing, long+short', 'Swing trend rule', 'weeks', 11, 'walk-forward on 2020-2023'),
    'A_spring_release': ('A. Spring-release', 'Swing physics rule', '5 days', 12, 'walk-forward on 2020-2023'),
    'B_field_fusion_gbm': ('B. Field-Fusion GBM', 'Swing ML model', '5 days', 12, 'walk-forward on 2020-2023'),
    'C_transformer_probe': ('C. Transformer probe', 'Swing ML model', '5 days', 12, 'walk-forward on 2020-2023'),
    'D_fusion_gate': ('D. Fusion gate', 'Swing rule + ML', '5 days', 12, 'walk-forward on 2020-2023'),
    # Stage 13 (consolidated-feed prices; peer and oil data). Trade lists: stage13_blind_trades_LOCAL_ONLY.csv
    'R1_peer_fusion_gbm': ('E. Peer-Fusion GBM', 'Swing ML model', '5 days', 13, 'walk-forward on 2020-2023'),
    'R2_peer_oil_spring': ('F. Peer-and-oil spring', 'Swing physics rule', '5 days', 13, 'walk-forward on 2020-2023'),
    'R3_fusion_ensemble': ('G. Fusion ensemble', 'Swing ML model', '5 days', 13, 'walk-forward on 2020-2023'),
    'R4_goal_shaped_exits': ('H. Peer-Fusion, target and stop', 'Swing ML model', 'up to 10 days', 13, 'walk-forward on 2020-2023'),
    'R5_first_passage': ('I. First-passage campaign', 'Swing ML model', 'up to 20 days', 13, 'walk-forward on 2020-2023'),
    'R6_one_a_month': ('J. One-a-month campaign', 'Swing ML model', 'up to 60 days', 13, 'walk-forward on 2020-2023'),
    'R7_one_a_month_stop5': ('K. One-a-month, 5% stop', 'Swing ML model', 'up to 60 days', 13, 'walk-forward on 2020-2023'),
    'R8_peer_fusion_stop5': ('L. Peer-Fusion GBM, 5% stop', 'Swing ML model', '5 days', 13, 'walk-forward on 2020-2023'),
    'R9_one_a_month_stop15': ('M. One-a-month, 15% stop', 'Swing ML model', 'up to 60 days', 13, 'walk-forward on 2020-2023'),
    'R10_monthly_campaign_four_goals': ('N. Two-a-month campaign', 'Swing ML model', 'up to 60 days', 13, 'walk-forward on 2020-2023'),
    'R13_two_buys_stop15': ('O. One-a-month, two buys', 'Swing ML model', 'up to 60 days', 13, 'selected on 2020-2023; run without passing the training gate'),
    'R14_dip_campaign': ('P. Dip-timed campaign', 'Swing price rule', 'up to 60 days', 13, 'selected on 2020-2023'),
    # Stage 15 (research-list methods). Trade list: stage15_blind_trades_LOCAL_ONLY.csv. Both run at the owner's request without passing the gate.
    'T15_wavelet_campaign': ('T. Wavelet-feature campaign', 'Swing ML model', 'up to 60 days', 15, 'walk-forward on 2020-2023; run without passing the training gate'),
    'U15_meta_label_campaign': ('U. Meta-labelled campaign', 'Swing ML model', 'up to 60 days', 15, 'walk-forward on 2020-2023; run without passing the training gate'),
    # Stage 16. Trade list: stage16_blind_trades_LOCAL_ONLY.csv (hedged: % of the $1,000 CNQ leg). Run without passing the gate.
    'V16_sector_anchor': ('V. CNQ against its sector (hedged)', 'Swing pair, hedged', 'up to 10 days', 16, 'walk-forward on 2020-2023; run without passing the training gate'),
    'Y20_lstm_campaign': ('Y. LSTM campaign', 'Swing deep-learning model', 'up to 60 days', 20, 'walk-forward on 2020-2023; run without passing the training gate'),
    'Z20_regime_age_campaign': ('Z. Regime-age campaign', 'Swing ML model + change points', 'up to 60 days', 20, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AA21_guarded_pyramid': ('AA. Guarded pyramid', 'Swing ML ensemble', 'up to 60 days', 21, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AB25_vol_target_campaign': ('AB. Volatility-sized target', 'Swing ML model + change points', 'up to 60 days', 25, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AC25_capped_daily': ('AC. Capped many-trade engine', 'Swing ML ensemble', 'up to 10 days', 25, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AD25_vol_sized': ('AD. Volatility-sized stakes', 'Swing ML model + change points', 'up to 60 days', 25, 'walk-forward on 2020-2023; run without passing the training gate; profit per $1,000 of stake'),
    'AE28_triple_barrier_campaign': ('AE. Triple-barrier campaign', 'Swing ML model + change points', 'up to 60 days', 28, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AF30_oilvol_filter_campaign': ('AF. Oil-volatility filter', 'Swing ML model + change points', 'up to 60 days', 30, 'walk-forward on 2020-2023; run without passing the training gate'),
    'AG32_semivar_filter_campaign': ('AG. Downside-swing filter', 'Swing ML model + change points', 'up to 60 days', 32, 'walk-forward on 2020-2023; run without passing the training gate'),
    # Stage 45/46 (owner widened the scope, 2026-12-03). Trade list: stage46_blind_trades_LOCAL_ONLY.csv (column stock). Run without passing the gate.
    'AQ45_cnq_refiners_basket': ('AQ. CNQ + refiners basket', 'Swing ML basket (CNQ + 3 refiners)', 'up to 60 days', 45, 'walk-forward on 2020-2023; run without passing the training gate; CNQ plus VLO, MPC and PSX'),
    # Stage 52/53. Trade list: stage53_blind_trades_LOCAL_ONLY.csv (columns stock, mode). Run without passing the gate.
    'AW52_absorption_switch': ('AW. Fragility switch (AQ / AT)', 'Swing ML basket + market-fragility switch', 'up to 60 days', 52, 'walk-forward on 2020-2023; run without passing the training gate; absorption ratio of 26 symbols picks AQ (calm) or AT (fragile)'),
    # Stage 74 (owner, 2026-12-03: top 3 RL models on the unseen years). Trade list: stage74_blind_trades_LOCAL_ONLY.csv (CNQ only). Runs without passing the gate.
    'BM69_constrained_rl': ('BM. Constrained RL stake choice', 'Swing ML model + reinforcement learning', 'up to 60 days', 69, 'walk-forward on 2020-2023; online learner keeps learning from finished trades; run without passing the training gate'),
    'BW73_esper_clone': ('BW. Outcome-conditioned RL (ESPER)', 'Swing ML model + reinforcement learning', 'up to 60 days', 73, 'walk-forward on 2020-2023; policy refitted monthly on past pooled signals; run without passing the training gate; stops 10%'),
    'BT73_scorecard_es': ('BT2. Scorecard evolution strategy', 'Swing ML model + evolution strategy', 'up to 60 days', 73, 'walk-forward on 2020-2023; rule refitted each January on earlier data; run without passing the training gate; stops 10% or less'),
    # Stages 76-77 (owner, 2026-12-03: deep-learning designs on the unseen years). Trade lists: stage76/77_blind_trades_LOCAL_ONLY.csv (CNQ only). Runs without passing the gate.
    'CG75_slide_prior_pfn': ('CG. Slide-prior PFN (deep learning)', 'Swing ML model + deep learning', 'up to 60 days', 75, 'walk-forward on 2020-2023; network meta-trained on simulated markets, refitted every half year; run without passing the training gate; stops 10%'),
    'CB75_contagion_mae': ('CB. Contagion autoencoder (Mahalanobis)', 'Swing ML model + deep learning', 'up to 60 days', 75, 'walk-forward on 2020-2023; refitted every half year; run without passing the training gate; stops 10%'),
    'CC75_soft_scorecard_real': ('CC. Soft-scorecard policy (deep learning)', 'Swing ML model + deep learning', 'up to 60 days', 75, 'walk-forward on 2020-2023; policy refitted each January; run without passing the training gate; stops 10%'),
    'CB75_contagion_mae_dsad': ('CB. Contagion autoencoder (Deep SAD)', 'Swing ML model + deep learning', 'up to 60 days', 75, 'walk-forward on 2020-2023; refitted every half year; run without passing the training gate; stops 10%'),
    # Stage 79 (owner, 2026-12-04: M3 and M6 of the Stage 78 mathematical designs on the unseen years). Trade list: stage79_blind_trades_LOCAL_ONLY.csv (CNQ only). Runs without passing the gate.
    'DC78_signature_typicality': ('DC. Signature typicality (mathematics)', 'Swing ML model + path signatures', 'up to 60 days', 78, 'walk-forward on 2020-2023; library and threshold refitted every half year; run without passing the training gate; stops 10%'),
    'DF78_coexceedance_hawkes': ('DF. Co-exceedance Hawkes (mathematics)', 'Swing ML model + Hawkes process', 'up to 60 days', 78, 'walk-forward on 2020-2023; Hawkes process and threshold refitted every half year; run without passing the training gate; stops 10%'),
}


# ------------------------------------------------------------------- build
def build_rules():
    import bt7_unified_backtester_v1_to_v71 as bt7
    from stage10_walk_forward_training import METHOD_BASE
    import stage11_pct_scaled as s11
    days = [d for d in bt7.days if str(d)[:4] in BLIND]
    out = []

    def add(mid, trades):
        for t in trades:
            out.append(dict(method=mid, entry_date=str(t['date']), entry_price=float(t['entry_price']), pnl=float(t['pnl'])))
        s = bt7.stats(trades)
        g = np.mean([100 * t['pnl'] / t['entry_price'] for t in trades])
        print(f'{mid:12s} n={s["n"]:5d} win_rate={s["win_rate_excl"]:.1f}% pf={s["pf"]:.2f} net={s["net"]:+.3f} gross%={g:.4f}', flush=True)
        pd.DataFrame(out).to_csv('goals_trades_rules.csv', index=False)

    # regression check first: hand-set V7.1 by year must match Stage 9
    chk = bt7.run_version(bt7.VERSIONS['V7.1'], days)
    by = {}
    for t in chk:
        by.setdefault(str(t['date'])[:4], []).append(t)
    got = {y: (len(v), round(bt7.stats(v)['win_rate_excl'], 1)) for y, v in by.items()}
    want = {'2024': (571, 60.8), '2025': (618, 60.0), '2026': (491, 57.3)}
    print('regression check (hand-set V7.1 by year vs Stage 9):', got, 'PASS' if got == want else 'FAIL', flush=True)
    assert got == want, 'price file does not reproduce Stage 9'

    for v in ('V1', 'V2', 'V3', 'V4', 'V5', 'V6'):
        add(v, bt7.run_version(bt7.VERSIONS[v], days))
    for m in ('V7', 'V7.1'):                       # Stage 10 frozen configuration
        cfg = dict(METHOD_BASE[m]); cfg['band'] = 0.02; cfg['entry_cutoff'] = '12:55'
        add(m + '_wf', bt7.run_version(cfg, days))
    tr = []                                        # Stage 11 frozen configuration (1x stop, 1x target)
    for y in BLIND:
        tr += s11.run_version_pct(s11.V71_BASE, s11.year_days[y], tp_mult=1.0, stop_mult=1.0, ref_price=s11.ref_price_for_year[y])
    add('V7.1_pct', tr)
    print('rules done', flush=True)


def build_ml():
    import stage10_walk_forward_training as s10
    from ml_v8_gbm_experiment import prep, run_sequential
    cand = s10.build_candidate_cache()
    train = pd.concat([cand[y] for y in s10.TRAIN_YEARS], ignore_index=True)
    clf, cols, thr = s10.pick_threshold_and_fit(train)
    print('frozen threshold', thr, '(Stage 10: 0.350)', flush=True)
    out = []
    for y in BLIND:
        df = cand[y].copy()
        X, _ = prep(df)
        df['proba'] = clf.predict_proba(s10.align_cols(cols, X))[:, 1]
        trades = run_sequential(df, s10.combined_select_factory(thr))
        for t in trades:
            d = pd.Timestamp(t['date']).date()
            out.append(dict(method='RuleOrModel', entry_date=str(d),
                            entry_price=float(s10.day_rows[d].iloc[t['bar_idx']].Close), pnl=float(t['pnl'])))
        print(y, 'n', len(trades), flush=True)
    pd.DataFrame(out).to_csv('goals_trades_ml.csv', index=False)
    g = np.mean([100 * t['pnl'] / t['entry_price'] for t in out])
    print(f'RuleOrModel n={len(out)} gross%={g:.4f} (Stage 10: 3,890 / 0.0178)', flush=True)


# ------------------------------------------------------------------- score
def level(value, levels, top_strict=True):
    lv = 0
    if value >= levels[0]: lv = 1
    if value >= levels[1]: lv = 2
    if (value > levels[2]) if top_strict else (value >= levels[2] - 1e-12): lv = 3
    return lv


SAME_TIME_MERGED = {}


def merge_same_time(tr):
    """Owner's rule (2026-11-23): trades opened at exactly the same time count as ONE trade; trades opened at
    different times count separately, even on the same day. A list with an entry_time column is merged on
    (method, date, time). The older multi-day lists have no time column because every entry is at the close,
    so two rows of one method on one date are the same moment. The same-day methods hold one position at a
    time by construction, so they cannot open two trades at the same moment and are left as they are."""
    if 'entry_time' not in tr.columns:
        tr['entry_time'] = np.nan
    same_day = tr.method.map(lambda m: META.get(m, ('', '', ''))[2] == 'same day')
    key = tr.entry_time.where(tr.entry_time.notna(), 'close').astype(str)
    stock = tr['stock'].fillna('CNQ') if 'stock' in tr.columns else pd.Series('CNQ', index=tr.index)     # basket lists (Stage 46): same stock, same moment
    dup = tr.assign(_k=key, _s=stock).duplicated(subset=['method', '_s', 'entry_date', '_k'], keep='first') & ~same_day
    SAME_TIME_MERGED.clear(); SAME_TIME_MERGED.update(tr[dup].groupby('method').size().to_dict())
    return tr[~dup].copy()


def load_trades(paths, stage11, stage12):
    frames = [pd.read_csv(p) for p in paths]
    if stage11:
        r = json.load(open(stage11))
        for key, mid in (('long_only', 'Donchian_long'), ('long_short', 'Donchian_ls')):
            rows = [dict(method=mid, entry_date=t['entry_date'][:10], entry_price=t['entry_price'], pnl=t['pnl'])
                    for t in r[key]['_final_trades_combined_detail']]
            frames.append(pd.DataFrame(rows))
    if stage12:
        t = pd.read_csv(stage12)
        frames.append(pd.DataFrame(dict(method=t.model, entry_date=t.entry_date.str[:10], entry_price=t.entry,
                                        pnl=t.ret / 100 * t.entry)))
    tr = pd.concat(frames, ignore_index=True)
    tr['entry_date'] = pd.to_datetime(tr.entry_date)
    tr = merge_same_time(tr)
    tr = tr[tr.entry_date.dt.year.astype(str).isin(BLIND)].copy()
    tr['ret'] = tr.pnl / tr.entry_price * 100
    tr['year'] = tr.entry_date.dt.year
    tr['month'] = tr.entry_date.dt.strftime('%Y-%m')
    return tr


def score(paths, stage11, stage12, outdir):
    tr = load_trades(paths, stage11, stage12)
    all_months = [f'{y}-{m:02d}' for y in (2024, 2025, 2026) for m in range(1, MONTHS_IN_YEAR[y] + 1)]
    monthly_rows, cards = [], []
    for mid in META:
        t = tr[tr.method == mid]
        if len(t) == 0:
            continue
        name, family, holding, stage, chosen = META[mid]
        wins = int((t.pnl > 0.005).sum()); losses = int((t.pnl < -0.005).sum())
        wr = 100 * wins / max(1, wins + losses)
        g = float(t.ret.mean())
        net1c = float(((t.pnl - 0.01) / t.entry_price * 100).mean())
        gw = t.ret[t.ret > 0].sum(); gl = -t.ret[t.ret < 0].sum()      # on equal dollars per trade
        wr_all = 100 * wins / len(t)
        cost_per_trade = float((0.01 / t.entry_price * STAKE).mean())    # 1 cent/share on a $1,000 position
        _rng = np.random.default_rng(0); _r = t.ret.values
        _bs = [_rng.choice(_r, len(_r)).mean() for _ in range(2000)]      # bootstrap range of the average
        msum = t.groupby('month').ret.sum().reindex(all_months, fill_value=0.0)
        mcnt = t.groupby('month').size().reindex(all_months, fill_value=0)
        mavg = t.groupby('month').ret.mean().reindex(all_months)          # NaN where there was no trade
        mhit = (mavg > 1.0)                                               # the S test: average per trade above 1%
        mgm = (msum >= GM_MONTH_TOTAL_PCT)                                # the GM test: the month's total is 5% or more
        mneg = (msum.round(2) < 0)                                        # a negative month: the month's total ends below 0%
        for m in all_months:
            mt = t[t.month == m]
            monthly_rows.append(dict(method=mid, month=m, trades=int(mcnt[m]), wins=int((mt.pnl > 0.005).sum()),
                                     losses=int((mt.pnl < -0.005).sum()),
                                     avg_gross_pct_per_trade=round(float(mavg[m]), 4) if mcnt[m] else None,
                                     above_1pct_per_trade=bool(mhit[m]), total_at_least_5pct=bool(mgm[m]), negative_month=bool(mneg[m]),
                                     sum_gross_pct=round(float(msum[m]), 4),
                                     sum_dollars_per_1000=round(float(msum[m]) * STAKE / 100, 2)))
        by_year = {}
        for y in (2024, 2025, 2026):
            ty = t[t.year == y]
            ms = msum[[m for m in all_months if m.startswith(str(y))]]
            mh = mhit[ms.index]; ma = mavg[ms.index]
            wy = int((ty.pnl > 0.005).sum()); ly = int((ty.pnl < -0.005).sum())
            by_year[y] = dict(trades=int(len(ty)), gross_pct_per_trade=round(float(ty.ret.mean()), 4) if len(ty) else None,
                              win_rate=round(100 * wy / max(1, wy + ly), 1) if (wy + ly) else None,
                              months=int(len(ms)), months_above_1pct=int(mh.sum()), months_total_5pct=int((ms >= GM_MONTH_TOTAL_PCT).sum()),
                              months_positive=int((ma > 0).sum()), months_no_trades=int((mcnt[ms.index] == 0).sum()),
                              months_negative=int(mneg[ms.index].sum()), worst_month_total_pct=round(float(ms.min()), 2),
                              gm_year_counts=bool(mneg[ms.index].sum() <= GM_MAX_NEGATIVE_MONTHS and round(float(ms.min()), 2) >= GM_WORST_NEGATIVE_MONTH_PCT),
                              best_month_avg_pct_per_trade=round(float(ma.max()), 4) if ma.notna().any() else None,
                              gross_pct_year=round(float(ms.sum()), 2), dollars_year=round(float(ms.sum()) * STAKE / 100, 2))
        # GM (owner's rule of 2026-11-24, third form): a year counts only if it has at most two negative months and
        # each is no worse than -3%; then the share of months totalling 5% or more decides the level. A year
        # that breaks the rule counts as zero.
        gfrac_raw = {y: by_year[y]['months_total_5pct'] / by_year[y]['months'] for y in by_year}
        gfrac = {y: (gfrac_raw[y] if by_year[y]['gm_year_counts'] else 0.0) for y in by_year}
        gm_raw_min = min(gfrac_raw.values())
        gm_min = min(gfrac.values()); gm_avg = float(np.mean(list(gfrac.values()))); gm_lv = level(gm_min, GM_LEVELS, top_strict=False)
        frac = {y: by_year[y]['months_above_1pct'] / by_year[y]['months'] for y in by_year}
        s_frac_min = min(frac.values()); s_frac_avg = float(np.mean(list(frac.values())))
        g_lv = level(g, G_LEVELS); wr_lv = level(wr, WR_LEVELS); s_lv = level(s_frac_min, S_LEVELS, top_strict=False)
        prog_g = float(np.clip(g / G_LEVELS[2], 0, 1)); prog_wr = float(np.clip(wr / WR_LEVELS[2], 0, 1)); prog_s = float(s_frac_avg)
        cards.append(dict(
            id=mid, name=name, family=family, holding=holding, stage=stage, settings=chosen,
            trades=int(len(t)), trades_per_year=round(len(t) / 2.88, 1),
            gross_pct_per_trade=round(g, 4), dollars_per_trade=round(g * STAKE / 100, 2),
            gross_pct_per_trade_ci95=[round(float(np.percentile(_bs, 2.5)), 2), round(float(np.percentile(_bs, 97.5)), 2)],
            worst_trade_pct=round(float(t.ret.min()), 2), best_trade_pct=round(float(t.ret.max()), 2),
            median_pct_per_trade=round(float(t.ret.median()), 4),
            win_rate=round(wr, 1), wins=wins, losses=losses, scratches=int(len(t) - wins - losses),
            wins_share_of_all_trades=round(wr_all, 1),
            cost_1c_dollars_per_trade=round(cost_per_trade, 3), cost_1c_dollars_total=round(cost_per_trade * len(t), 2),
            shares_per_1000_avg=round(float((STAKE / t.entry_price).mean()), 1),
            profit_factor=round(float(gw / gl), 2) if gl > 0 else None,
            gross_pct_total=round(float(t.ret.sum()), 2), dollars_total=round(float(t.ret.sum()) * STAKE / 100, 2),
            net_pct_per_trade_after_1c=round(net1c, 4), dollars_per_trade_after_1c=round(net1c * STAKE / 100, 2),
            dollars_total_after_1c=round(net1c * len(t) * STAKE / 100, 2), profitable_after_1c=bool(net1c > 0),
            months_above_1pct_total=int(mhit.sum()), months_total=len(all_months),
            months_with_trades=int((mcnt > 0).sum()),
            best_month_avg_pct_per_trade=round(float(mavg.max()), 4),
            months_above_1pct_avg_per_12=round(12 * s_frac_avg, 1), months_above_1pct_worst_year_per_12=round(12 * s_frac_min, 1),
            avg_month_sum_gross_pct=round(float(msum.mean()), 3),
            months_total_5pct_all=int(mgm.sum()), months_total_5pct_worst_year_per_12=round(12 * gm_raw_min, 1),
            gm_months_counted_worst_year_per_12=round(12 * gm_min, 1), months_negative_all=int(mneg.sum()),
            months_negative_worst_year=max(by_year[y]['months_negative'] for y in by_year),
            years_without_negative_month=int(sum(by_year[y]['months_negative'] == 0 for y in by_year)),
            years_that_count_for_gm=int(sum(by_year[y]['gm_year_counts'] for y in by_year)),
            best_month_total_pct=round(float(msum.max()), 2),
            by_year=by_year, G_level=g_lv, WR_level=wr_lv, S_level=s_lv, GM_level=gm_lv, levels_total=g_lv + wr_lv + s_lv + gm_lv,
            progress=dict(G=round(prog_g, 3), WR=round(prog_wr, 3), S=round(prog_s, 3), GM=round(gm_avg, 3),
                          overall=round((prog_g + prog_wr + prog_s + gm_avg) / 4, 3), overall_exact=(prog_g + prog_wr + prog_s + gm_avg) / 4,
                          overall_if_scratch_is_not_a_win=round((prog_g + float(np.clip(wr_all / WR_LEVELS[2], 0, 1)) + prog_s + gm_avg) / 4, 5)),
            keeps_loss_limit=bool(mid in STOP_AT_LIMIT or t.ret.min() >= -MAX_LOSS_PCT),
            keeps_strict_loss_limit=bool(mid in STOP_AT_STRICT or t.ret.min() >= -STRICT_LOSS_PCT),
            trades_beyond_loss_limit=int((t.ret < -MAX_LOSS_PCT).sum()),
            enough_trades_to_rank=bool(len(t) >= MIN_TRADES_FOR_RANK and (mid in STOP_AT_LIMIT or t.ret.min() >= -MAX_LOSS_PCT))))
    ranked = sorted([c for c in cards if c['enough_trades_to_rank']], key=lambda c: -c['progress']['overall_exact'])
    for i, c in enumerate(ranked):
        c['rank'] = i + 1
    for c in cards:
        del c['progress']['overall_exact']
    strict = sorted([c for c in cards if c['enough_trades_to_rank']], key=lambda c: -c['progress']['overall_if_scratch_is_not_a_win'])
    out = dict(
        goals=dict(G=dict(name='Average gross % per trade', levels=['>= 1%', '>= 2%', '> 3%']),
                   WR=dict(name='Win rate', levels=['>= 50%', '>= 65%', '> 75%']),
                   S=dict(name='Months per year in which the average gross % per trade is above 1%', levels=['8 of 12', '10 of 12', '12 of 12']),
                   GM=dict(name="Months per year whose trades add up to 5% or more (the month's total gross %), in a year with at most two negative months, each no worse than -10%",
                           levels=['8 of 12', '10 of 12', '12 of 12'], negative_month_rule='a year counts only if at most two of its months end below 0% and each of them is no worse than -10%; a month with no trades is not negative',
                           max_negative_months=GM_MAX_NEGATIVE_MONTHS, worst_negative_month_pct=GM_WORST_NEGATIVE_MONTH_PCT)),
        basis=dict(period='blind 2024-01-02 to 2026-11-18', stake_per_trade=STAKE, months_counted=MONTHS_IN_YEAR,
                   ranking='overall progress = average of four fractions: gross % per trade / 3%, win rate / 75%, '
                           'share of months whose average trade is above 1%, share of months whose total is 5% or more '
                           '(each capped at 1); methods with fewer than '
                           f'{MIN_TRADES_FOR_RANK} blind trades are not ranked'),
        top5=[c['id'] for c in ranked[:5]],
        top10=top10(ranked),
        top10_rule=TOP10_RULE,
        top5_if_scratch_is_not_a_win=[c['id'] for c in strict[:5]],
        level1_on_all_four=[c['id'] for c in cards if min(c['G_level'], c['WR_level'], c['S_level'], c['GM_level']) >= 1 and c['keeps_loss_limit']],
        level1_on_all_three=[c['id'] for c in cards if min(c['G_level'], c['WR_level'], c['S_level']) >= 1 and c['keeps_loss_limit']],
        level1_on_all_three_within_5pct=[c['id'] for c in cards if min(c['G_level'], c['WR_level'], c['S_level']) >= 1 and c['keeps_strict_loss_limit']],
        level1_but_breaks_loss_limit=[c['id'] for c in cards if min(c['G_level'], c['WR_level'], c['S_level']) >= 1 and not c['keeps_loss_limit']],
        same_time_rule=dict(rule='trades opened at exactly the same time count as one trade; different times count separately',
                            merged_trades_by_method={k: int(v) for k, v in SAME_TIME_MERGED.items()}),
        risk_rule=dict(max_loss_pct_per_trade=MAX_LOSS_PCT, strict_max_loss_pct_per_trade=STRICT_LOSS_PCT, methods_with_stop_at_limit=sorted(STOP_AT_LIMIT),
                       note='levels count, and a method is ranked, only if its worst trade is within the limit'),
        leaders=dict(G=max(cards, key=lambda c: c['gross_pct_per_trade'])['id'],
                     GM=max(cards, key=lambda c: (c['GM_level'], c['progress']['GM'], c['years_that_count_for_gm'], c['months_total_5pct_worst_year_per_12']))['id'],
                     S_worst_year=max(cards, key=lambda c: (c['months_above_1pct_worst_year_per_12'], c['progress']['S']))['id'],
                     WR=max([c for c in cards if c['enough_trades_to_rank']], key=lambda c: c['win_rate'])['id'],
                     S=max(cards, key=lambda c: c['progress']['S'])['id']),
        methods=cards)
    os.makedirs(outdir, exist_ok=True)
    json.dump(out, open(os.path.join(outdir, 'goals_scorecard.json'), 'w'), indent=1)
    pd.DataFrame(monthly_rows).to_csv(os.path.join(outdir, 'goals_monthly_2024_2026.csv'), index=False)
    pd.set_option('display.width', 250)
    show = pd.DataFrame([{**{k: c[k] for k in ('name', 'trades', 'gross_pct_per_trade', 'win_rate', 'months_above_1pct_total',
                                                'months_above_1pct_worst_year_per_12', 'G_level', 'WR_level', 'S_level',
                                                'net_pct_per_trade_after_1c', 'dollars_total')},
                          'overall': c['progress']['overall'], 'rank': c.get('rank')} for c in cards])
    print(show.to_string(index=False))
    print('top 10:', [(t['place'], t['id']) for t in out['top10']], '| top 5:', out['top5'], '| strict:', out['top5_if_scratch_is_not_a_win'], '| leaders:', out['leaders'])


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'build':
        sys.path.insert(0, '.')
        build_rules() if sys.argv[2] == 'rules' else build_ml()
    elif len(sys.argv) >= 2 and sys.argv[1] == 'score':
        ap = argparse.ArgumentParser()
        ap.add_argument('cmd'); ap.add_argument('trades', nargs='*')
        ap.add_argument('--stage11'); ap.add_argument('--stage12'); ap.add_argument('--out', default='results/experiments')
        a = ap.parse_args()
        score(a.trades, a.stage11, a.stage12, a.out)
    else:
        print(__doc__)
