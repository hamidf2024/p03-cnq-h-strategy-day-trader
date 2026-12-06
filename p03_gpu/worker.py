"""
Project 3 GPU worker (runs in macOS, started automatically at login by launchd).
Every 10 seconds it looks for job scripts in p03_gpu/jobs/*.py (this folder, inside the project clone), runs each one once with this folder's
Python environment (PyTorch with Apple's Metal GPU, device "mps"), from the project folder, and writes
results/<job>.log (output) and results/<job>.done (exit code). The job file is then moved to jobs/done/.
Only .py files in jobs/ are run; nothing else on the computer is touched. status.json shows that the worker is alive
and whether the GPU is available.
"""
import json, os, shutil, subprocess, sys, time
BASE = os.path.dirname(os.path.abspath(__file__))   # <project>/p03_gpu (moved into the project clone, 2026-12-06)
JOBS, DONE, RES = (os.path.join(BASE, x) for x in ('jobs', os.path.join('jobs', 'done'), 'results'))
PROJECT = os.path.dirname(BASE)
PY = sys.executable


def status():
    try:
        import torch
        info = dict(torch=torch.__version__, mps=bool(torch.backends.mps.is_available()))
    except Exception as ex:
        info = dict(error=str(ex))
    info.update(time=time.strftime('%Y-%m-%d %H:%M:%S'), python=PY)
    json.dump(info, open(os.path.join(BASE, 'status.json'), 'w'), indent=1)


while True:
    status()
    os.makedirs(DONE, exist_ok=True)
    for name in sorted(os.listdir(JOBS)):
        path = os.path.join(JOBS, name)
        if not name.endswith('.py') or not os.path.isfile(path):
            continue
        stem = name[:-3]; log = os.path.join(RES, stem + '.log')
        with open(log, 'w') as out:
            out.write(f'started {time.strftime("%Y-%m-%d %H:%M:%S")}\n'); out.flush()
            env = dict(os.environ, PYTORCH_ENABLE_MPS_FALLBACK='1', PYTHONPATH=os.path.join(PROJECT, 'src'))
            code = subprocess.call([PY, path], cwd=PROJECT, stdout=out, stderr=subprocess.STDOUT, env=env)
            out.write(f'\nfinished {time.strftime("%Y-%m-%d %H:%M:%S")} exit {code}\n')
        open(os.path.join(RES, stem + '.done'), 'w').write(str(code))
        shutil.move(path, os.path.join(DONE, name))
    time.sleep(10)
