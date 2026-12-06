"""Runs 44-45 diagnosis 2 (nothing logged): dump DC's good dips, signatures and thresholds per refit on the cut data
and on the full data, then compare."""
import os, sys, json, pickle, subprocess, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
OUT = 'data/raw/_work79'
if len(sys.argv) < 2:
    base = {k: v for k, v in os.environ.items() if k not in ('S13_CUTOFF', 'S13_OUT')}; base.update(DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE')
    subprocess.run([sys.executable, __file__, 'cut'], env=dict(base, S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78'))
    subprocess.run([sys.executable, __file__, 'full'], env=base)
    a = pickle.load(open(f'{OUT}/diag_cut.pkl', 'rb')); b = pickle.load(open(f'{OUT}/diag_full.pkl', 'rb'))
    import numpy as np
    for r in a['gd']:
        ga, gb = a['gd'][r], b['gd'][r]
        print(r, 'good dips cut', len(ga), 'full', len(gb), 'same set', ga == gb, 'only cut', sorted(set(ga) - set(gb))[:6], 'only full', sorted(set(gb) - set(ga))[:6], 'tau', a['tau'][r], b['tau'][r])
    common = set(a['sig']) & set(b['sig'])
    d = max(float(np.abs(a['sig'][k] - b['sig'][k]).max()) for k in common); print('max abs signature diff over', len(common), 'paths:', d)
    dp = max(float(np.abs(a['path'][k] - b['path'][k]).max()) for k in common); print('max abs path diff:', dp)
    ks = [k for k in common if np.abs(a['path'][k] - b['path'][k]).max() > 1e-9][:5]
    for k in ks:
        print('path differs', k, np.argwhere(np.abs(a['path'][k] - b['path'][k]) > 1e-9)[:5].tolist())
    sys.exit(0)
sys.path.insert(0, 'src')
import numpy as np, pandas as pd
import stage79_math_blind as B, stage75_dl_lib as DL, s13_lib as L, stage78_math_designs as S78
if sys.argv[1] == 'cut':
    import stage30_lib as SL; bench = SL.Bench30(); W = B.World79(bench)
else:
    import stage74_rl_blind as S74
    bench, _ = S74.full_bench(pickle.load(open('results/experiments/stage74_frozen_RL.pkl', 'rb')), pickle.load(open('results/experiments/stage20_frozen_Z20.pkl', 'rb'))); W = B.World79(bench, last=pd.Timestamp(L.BLIND_END))
sig = S78.SigTypicality(W); cfg = B.MODELS['DC78_signature_typicality']['setting']
out = dict(gd={}, tau={}, sig={}, path={})
for r in DL.REFITS[:6]:
    g = W.good_dips(r); out['gd'][str(r.date())] = [(e.s, str(e.sd.date()), e.i) for e in g]
    pts = [(e, e.checkpoints('c2c3')[1]) for e in g]; S = sig.sigs(pts, 2)
    for (e, t), v in zip(pts, S):
        out['sig'][(e.s, str(e.sd.date()))] = v; out['path'][(e.s, str(e.sd.date()))] = sig.path(e, t)
    sc = sig.score(cfg, r, [(e, t) for e in g for t in e.checkpoints('c2c3')]); sc = np.array(sc).reshape(len(g), -1).max(1)
    out['tau'][str(r.date())] = round(float(np.quantile(sc, 0.96)), 4)
pickle.dump(out, open(f'{OUT}/diag_{sys.argv[1]}.pkl', 'wb'))
