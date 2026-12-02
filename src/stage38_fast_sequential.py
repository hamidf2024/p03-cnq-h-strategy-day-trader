"""
Model AJ (Stage 38): the sequential monthly-budget campaign of model AI made faster, to fit more trades in a month.
Training years only. Model AI kept every month within its loss budget (20 of 24 settings held -10% in every year) and
won 89-96% of trades, but made only about 1.4 trades a month, too few for eight months of +5%. AJ shortens each trade
(time limit 10 or 20 sessions) and widens the entry (forecast rank >= 0.3 or 0.5, regime filter on or off), keeping
the budget rule (stop = min(15%, 10% + profit closed in the month); no trade under a 3% stop) and the +5% lock.
Pre-registered family (16): q 0.3 / 0.5 x target 2% / 2.5% x time limit 10 / 20 x regime on / off.
"""
import json, sys
import stage20_lib as TL
import stage30_lib as SL, stage37_sequential as AI

FAMILY = [dict(T=T, budget=10.0, lock=True, q=q, hold=h, regime=rg) for q in (0.3, 0.5) for T in (2.0, 2.5) for h in (10, 20) for rg in (True, False)]


def select():
    bench = SL.Bench30()
    out = bench.evaluate('AJ', FAMILY, AI.make_factory(bench), len(FAMILY), kind='change')
    m = AI.make_factory(bench)
    for k, r in out['settings'].items():
        t, _ = m(json.loads(k), 'CNQ', 'close+next1000'); r['per_month'] = round(len(t) / 32, 2); r['exits'] = t.reason.value_counts().to_dict()
    TL.save('stage38_fast_sequential.json', out)


if __name__ == '__main__':
    {'select': select}.get(sys.argv[1] if len(sys.argv) > 1 else '', lambda: print(__doc__))()
