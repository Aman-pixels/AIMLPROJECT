#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."

python3 -m venv .venv
.venv/bin/python -m pip --disable-pip-version-check install -r requirements-lock.txt
if [[ ! -s data/processed/study.csv ]]; then
    .venv/bin/python scripts/prepare_data.py
fi
if [[ ! -s artifacts/study/manifest.json ]]; then
    OPENBLAS_NUM_THREADS=1 .venv/bin/python -m floodrisk.experiment
fi
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m floodrisk.reports --rotate-basins
