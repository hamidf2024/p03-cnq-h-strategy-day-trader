"""Runs 44-45, step 2 (full data): one run of DC and DF on 2024-2026, verify, re-score the goal scorecard with the new
priced list (local only), and rebuild the scoreboard page into data/raw/_work79 (no prices)."""
import glob, json, os, shutil, subprocess, sys, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
env = {k: v for k, v in os.environ.items() if k not in ('S13_CUTOFF', 'S13_OUT')}
env.update(DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE', S78_THREADS='4')
r = subprocess.run([sys.executable, 'src/stage79_math_blind.py', 'blind'], env=env); print('blind exit', r.returncode, flush=True)
if r.returncode:
    sys.exit(1)
r = subprocess.run([sys.executable, 'src/stage79_math_blind.py', 'verify'], env=env); print('verify exit', r.returncode, flush=True)
shutil.copy('results/experiments/goals_scorecard.json', 'data/raw/_work79/goals_scorecard_before.json')
lists = ['data/raw/goals_trades_blind_2024_2026.csv'] + sorted(glob.glob('data/raw/stage*_blind_trades_LOCAL_ONLY.csv'))
print('lists', lists, flush=True)
r = subprocess.run([sys.executable, 'src/goals_scorecard.py', 'score'] + lists + ['--stage11', 'results/experiments/stage11_swing_results.json',
                    '--stage12', 'results/experiments/stage12_blind_trades.csv', '--out', 'results/experiments'], env=env, capture_output=True, text=True)
print('score exit', r.returncode, r.stdout[-2500:], r.stderr[-1500:], flush=True)
r = subprocess.run([sys.executable, 'src/site_goals_page/build_goals_page.py', 'results/experiments', 'data/raw/_work79/project-03.html',
                    '../hamidf2024.github.io/ai-trading/project-03.html', '45'], env=env, capture_output=True, text=True)
print('page exit', r.returncode, r.stdout[-800:], r.stderr[-1500:], flush=True)
a = json.load(open('data/raw/_work79/goals_scorecard_before.json')); b = json.load(open('results/experiments/goals_scorecard.json'))
print('top-level keys', list(b)[:12], flush=True)
