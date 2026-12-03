#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."

if [[ ! -x .venv/bin/python || ! -s data/processed/study.csv ||
      ! -s artifacts/study/manifest.json || ! -s artifacts/study/alarm_policies.csv ||
      ! -s artifacts/study/basin_rotation.csv ]]; then
    bash .devcontainer/prepare.sh
fi
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m scripts.smoke_dashboard

health_url=http://127.0.0.1:8501/_stcore/health
if curl -fsS --max-time 2 "$health_url" >/dev/null 2>&1; then
    exit 0
fi

log_file=.venv/floodscope.log
nohup .venv/bin/python -m streamlit run app.py --server.address 0.0.0.0 --server.port 8501 \
    >"$log_file" 2>&1 </dev/null &
server_pid=$!
for attempt in {1..30}; do
    if ! kill -0 "$server_pid" 2>/dev/null; then
        break
    fi
    if curl -fsS --max-time 2 "$health_url" >/dev/null 2>&1; then
        exit 0
    fi
    sleep 1
done

cat "$log_file" >&2
exit 1
