"""
Stage 20: re-score saved out-of-fold forecasts on the bench (adds the 'closest to goal 4' view to results files
written before it existed). Training years only. Usage: python3 src/stage20_rescore.py deep
"""
import json, sys
import pandas as pd
import stage15_lib as S15, stage20_lib as T


def main():
    bench = S15.Bench()
    if 'deep' in sys.argv[1:]:
        f = 'stage20_deep.json'; out = json.load(open(f'{T.RES}/{f}'))
        for key in list(out):
            name, h = key.split(' H'); H = int(h)
            q = pd.read_pickle(f'{T.RES}/stage20_oof_{name}_H{H}_LOCAL_ONLY.pkl')
            out[key] = T.report(bench, f'{name}_H{H}', T.to_scores(bench.p14, [q])[0], q, H)
        T.save(f, out)
    if 'ref' in sys.argv[1:]:                        # model R's own forecasts on the same bench, for comparison
        out = {}
        for H in (20, 5):
            q = bench.oof[(H, 'NEW')]
            out[f'R H{H}'] = T.report(bench, f'R_reference_H{H}', S15.by_stock(q), q, H)
        T.save('stage20_reference.json', out)


if __name__ == '__main__':
    main()
