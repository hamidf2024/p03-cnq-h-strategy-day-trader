"""Stage 78 full run (training years only, data cut at 2023-12-29): eight settings per design, every pseudo-entry,
60,000 LSM paths. Four processes in parallel (CPU: 11 cores; GPU: MPS shared by DB and DE). Results (no prices) are
written to data/raw/_work78 and then copied to results/experiments."""
import os, subprocess, sys, time, torch, shutil, json
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE', S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78', S78_THREADS='2', OMP_NUM_THREADS='3')
groups = ['DA,DG', 'DB', 'DC,DD', 'DE,DF']; t = time.time(); ps = []
for g in groups:
    f = open(f'data/raw/_work78/log_{g.replace(",", "")}.txt', 'w')
    ps.append(subprocess.Popen([sys.executable, 'src/stage78_math_designs.py', 'select'], env=dict(env, S78_ONLY=g), stdout=f, stderr=subprocess.STDOUT))
codes = [p.wait() for p in ps]; print('exit codes', codes, 'seconds', round(time.time() - t), flush=True)
r = subprocess.run([sys.executable, 'src/stage78_math_designs.py', 'combine'], env=env, capture_output=True, text=True); print(r.stdout[-3000:], r.stderr[-2000:])
for n in ['DA', 'DB', 'DC', 'DD', 'DE', 'DF', 'DG', '']:
    f = f'data/raw/_work78/stage78_math_designs{"_" + n if n else ""}.json'
    if os.path.exists(f):
        shutil.copy(f, 'results/experiments/')
for g in groups:
    print('=====', g); print(open(f'data/raw/_work78/log_{g.replace(",", "")}.txt').read()[-5000:], flush=True)
