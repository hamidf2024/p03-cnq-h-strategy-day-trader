"""Runs 44-45, step 1 (again, after the cache fix): freeze DC and DF on data cut at 2023-12-29 (training trades fingerprinted; manifest with hashes)."""
import os, subprocess, sys, torch
tl = os.path.join(os.path.dirname(torch.__file__), 'lib')
env = dict(os.environ, DYLD_FALLBACK_LIBRARY_PATH=tl, KMP_DUPLICATE_LIB_OK='TRUE', S13_CUTOFF='2023-12-29', S13_OUT='data/raw/_work78', S78_THREADS='4')
r = subprocess.run([sys.executable, 'src/stage79_math_blind.py', 'freeze'], env=env); print('exit', r.returncode)
