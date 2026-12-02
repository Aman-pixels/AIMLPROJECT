$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    python -m venv .venv
    & $projectPython -m pip install -r requirements.txt
}
if (-not (Test-Path -LiteralPath 'artifacts\trained_full\manifest.json')) {
    & $projectPython scripts\prepare_data.py --all-basins --per-basin 0 --output data/processed/full/study.csv
    if ($LASTEXITCODE -ne 0) { throw 'Dataset preparation failed.' }
    & $projectPython -m floodrisk.experiment --data data/processed/full/study.csv --output artifacts/trained_full --regimes R1 R3 --models XGBoost --search-budget 12 --threads 6 --bootstrap 200 --skip-importance --val-basin 08 --test-basin 17
    if ($LASTEXITCODE -ne 0) { throw 'Experiment failed.' }
}
if (-not (Test-Path -LiteralPath 'artifacts\active_model.json')) {
    & $projectPython scripts\activate_model.py
    if ($LASTEXITCODE -ne 0) { throw 'Model activation failed.' }
}
& $projectPython -m streamlit run app.py
