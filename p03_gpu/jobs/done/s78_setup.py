"""Stage 78 setup (mathematical designs, training years only): install scipy + lightgbm into the worker venv, then
rebuild the Stage 14 out-of-fold forecasts on data cut at 2023-12-29 into data/raw/_work78 (git-ignored, local only)."""
import os, subprocess, sys, time
r = subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'scipy', 'lightgbm'], capture_output=True, text=True)
print('pip', r.returncode, r.stdout[-500:], r.stderr[-1500:], flush=True)
import scipy, lightgbm; print('scipy', scipy.__version__, 'lightgbm', lightgbm.__version__, flush=True)
env = dict(os.environ, S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78')
t = time.time(); r = subprocess.run([sys.executable, 'src/stage14_information_test.py'], env=env)
print('stage14 exit', r.returncode, 'seconds', round(time.time() - t), flush=True)
