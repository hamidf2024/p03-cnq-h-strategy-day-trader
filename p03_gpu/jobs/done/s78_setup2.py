"""Stage 78 setup, step 2: LightGBM needs libomp; reuse the copy shipped inside PyTorch (no system install) via
DYLD_FALLBACK_LIBRARY_PATH for child processes. Check that lightgbm imports and trains, then rebuild the Stage 14
out-of-fold forecasts on data cut at 2023-12-29 into data/raw/_work78 (git-ignored, local only)."""
import os, subprocess, sys, time, glob
import torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib'); print('torch lib', tl, sorted(os.path.basename(x) for x in glob.glob(tl + '/*omp*')), flush=True)
env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE')
chk = "import lightgbm as lgb, numpy as np; X=np.random.rand(500,5); y=X[:,0]+np.random.rand(500)*.1; m=lgb.LGBMRegressor(n_estimators=20,verbose=-1).fit(X,y); print('lightgbm', lgb.__version__, 'ok', round(float(np.corrcoef(m.predict(X),y)[0,1]),3))"
r = subprocess.run([sys.executable, '-c', chk], env=env, capture_output=True, text=True); print(r.returncode, r.stdout, r.stderr[-800:], flush=True)
if r.returncode == 0:
    env.update(S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78')
    t = time.time(); r = subprocess.run([sys.executable, 'src/stage14_information_test.py'], env=env)
    print('stage14 exit', r.returncode, 'seconds', round(time.time() - t), flush=True)
