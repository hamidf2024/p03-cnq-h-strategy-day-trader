"""Stage 78 smoke run (training years only, data cut at 2023-12-29): two settings per design, pseudo-entries every
4th day, 5,000 LSM paths; three processes in parallel on the 5 performance cores."""
import os, subprocess, sys, time, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE', S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78/smoke', S78_SMOKE='1', S78_THREADS='2')
os.makedirs('data/raw/_work78/smoke', exist_ok=True)
import shutil
shutil.copy('data/raw/_work78/stage14_oof_predictions_LOCAL_ONLY.pkl', 'data/raw/_work78/smoke/')
groups = ['DA,DE,DG', 'DB,DF', 'DC,DD']; t = time.time(); ps = []
for g in groups:
    f = open(f'data/raw/_work78/smoke/log_{g.replace(",", "")}.txt', 'w')
    ps.append(subprocess.Popen([sys.executable, 'src/stage78_math_designs.py', 'select'], env=dict(env, S78_ONLY=g), stdout=f, stderr=subprocess.STDOUT))
codes = [p.wait() for p in ps]; print('exit codes', codes, 'seconds', round(time.time() - t), flush=True)
for g in groups:
    print('=====', g); print(open(f'data/raw/_work78/smoke/log_{g.replace(",", "")}.txt').read()[-6000:], flush=True)
