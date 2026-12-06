"""Runs 44-45 diagnosis (nothing logged): which DC training trades differ between the cut-data freeze and the full data?"""
import os, sys, json, pickle, subprocess, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
if len(sys.argv) < 2:
    env = {k: v for k, v in os.environ.items() if k not in ('S13_CUTOFF', 'S13_OUT')}; env.update(DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE')
    r = subprocess.run([sys.executable, __file__, 'go'], env=env); sys.exit(r.returncode)
sys.path.insert(0, 'src')
import pandas as pd, numpy as np
import stage79_math_blind as B, stage74_rl_blind as S74, stage75_dl_lib as DL, stage76_dl_blind as S76, s13_lib as L
art = pickle.load(open('results/experiments/stage79_frozen_MATH.pkl', 'rb'))
bench, checks = S74.full_bench(pickle.load(open('results/experiments/stage74_frozen_RL.pkl', 'rb')), pickle.load(open('results/experiments/stage20_frozen_Z20.pkl', 'rb')))
DL.REFITS.extend(S76.EXTRA_REFITS); W = B.World79(bench, last=pd.Timestamp(L.BLIND_END)); mk = B.models(W); te = art['train_end']['CNQ']
n = 'DC78_signature_typicality'; cfg = B.MODELS[n]['setting']
t, _ = mk[n][0](cfg, 'CNQ', 'close+next1000'); fp = B.fingerprint(t, te, te); a = set(art['fingerprints'][n]); b = set(fp)
print('only in frozen', sorted(a - b)); print('only in full', sorted(b - a))
dg = mk[n][1]
for k, v in dg.items():
    if k[1] <= str(te.date()):
        print(k[1], v)
