"""Streamlit Cloud entry point. Run the repository dashboard after provisioning."""
from pathlib import Path
import os
import runpy
import subprocess
import sys
import streamlit as st

ROOT = Path(__file__).resolve().parent

@st.cache_resource(show_spinner=False)
def provision():
    full = os.getenv("FLOODSCOPE_FULL") == "1"
    study = "trained_full" if full else "study"
    run = ROOT / "artifacts" / study
    data = "data/processed/full/study.csv" if full else "data/processed/study.csv"
    def execute(*args):
        subprocess.run([sys.executable, *args], cwd=ROOT, check=True,
                       env=dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1"))
    if not (ROOT / data).exists() or not (run / "manifest.json").exists():
        with st.spinner("Preparing verified CAMELS-IND observations. First launch can take several minutes."):
            options = ["--all-basins", "--per-basin", "0"] if full else []
            execute("scripts/prepare_data.py", "--output", data, *options)
        with st.spinner("Training and evaluating the models. Keep this page open."):
            options = ["--regimes", "R1", "R3", "--models", "XGBoost", "--search-budget", "12",
                       "--skip-importance", "--val-basin", "08", "--test-basin", "17"] if full else []
            execute("-m", "floodrisk.experiment", "--data", data, "--output", "artifacts/" + study,
                    "--threads", "2", *options)
    with st.spinner("Activating the fitted model…"):
        execute("scripts/activate_model.py", "--run", "artifacts/" + study)
    return study

provision()
runpy.run_path(str(ROOT / "app.py"), run_name="__main__")
