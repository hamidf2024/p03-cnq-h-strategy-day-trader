#!/bin/bash
# One-time setup of the Project 3 GPU worker. Run once in macOS Terminal:
#   bash ~/Documents/GitHub/p03-cnq-h-strategy-day-trader/p03_gpu/setup_gpu_worker.sh
# It creates (or reuses) a Python environment in p03_gpu/venv with PyTorch (Apple GPU), numpy, pandas, scikit-learn,
# then registers a login item (launchd agent) that keeps worker.py running. To remove it later:
#   launchctl unload ~/Library/LaunchAgents/com.p03.gpuworker.plist && rm ~/Library/LaunchAgents/com.p03.gpuworker.plist
set -e
BASE="$(cd "$(dirname "$0")" && pwd)"   # the p03_gpu folder inside the project clone
cd "$BASE"
if ! ./venv/bin/python -c "import torch" 2>/dev/null; then
  /usr/bin/env python3 -m venv venv
  ./venv/bin/python -m pip install --upgrade pip
  ./venv/bin/python -m pip install torch numpy pandas scikit-learn
fi
./venv/bin/python -c "import torch; print('PyTorch', torch.__version__, '| Apple GPU (mps) available:', torch.backends.mps.is_available())"
PL="$HOME/Library/LaunchAgents/com.p03.gpuworker.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PL" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>com.p03.gpuworker</string>
  <key>ProgramArguments</key><array><string>$BASE/venv/bin/python</string><string>$BASE/worker.py</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$BASE/worker_stdout.log</string>
  <key>StandardErrorPath</key><string>$BASE/worker_stderr.log</string>
</dict></plist>
PLIST
launchctl unload "$PL" 2>/dev/null || true
launchctl load "$PL"
echo "GPU worker installed and running. If macOS asks whether Python may access the Documents folder, click Allow."
