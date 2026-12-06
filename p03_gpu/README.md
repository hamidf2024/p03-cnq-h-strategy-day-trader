# Mac GPU worker (Project 3 compute, 2026-12-03)

The worker lives in this folder of the project clone, `~/Documents/GitHub/p03-cnq-h-strategy-day-trader/p03_gpu`
(moved here from `~/Documents/p03_gpu` on 2026-12-06; see the charter, "Compute environment", and docs/01, "Compute plan").
Tracked on GitHub: `worker.py`, `setup_gpu_worker.sh`, this README, `jobs_README.txt`, the job scripts in `jobs/done/`
and their logs in `results/` (no prices). Not tracked: `venv/`, `status.json`, `worker_*.log`.

- `setup_gpu_worker.sh`: one-time setup, run once in macOS Terminal (again after moving the folder). It creates or reuses `p03_gpu/venv` with
  PyTorch (Apple GPU, device "mps"), numpy, pandas and scikit-learn, and registers the launch agent
  `com.p03.gpuworker`, which keeps `worker.py` running and starts it at every login.
- `worker.py`: every 10 seconds it runs each new `.py` file in `p03_gpu/jobs` once, from the project
  folder (`PYTHONPATH=src`), writes `results/<job>.log` and `results/<job>.done`, and moves the job to `jobs/done/`.
  It writes `status.json` (alive, GPU available).
- Jobs read the price data where it lives on the Mac, so price data is not copied to the cloud.
- **Security:** the worker runs any `.py` file put in its jobs folder.
- **Remove:** `launchctl unload ~/Library/LaunchAgents/com.p03.gpuworker.plist`, then delete that file and
  `p03_gpu/venv`.
- First check (2026-12-03): PyTorch 2.15, MPS available, 11 CPU cores. 20 products of 2048 x 2048 matrices took
  0.083 s on the GPU and 0.238 s on the CPU.
