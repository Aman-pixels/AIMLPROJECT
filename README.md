# FloodScope

A working Python project for the revised flood-risk prediction proposal: next-day high-flow onset prediction with temporal and geographic evaluation, seven models/baselines, and a Streamlit research dashboard.

The bundled **trained XGBoost model** uses 2,156,544 daily records from **144 eligible gauges across 14 basins**. Use **Predict new observations** for CSV inference, or run `python scripts/predict.py --input models/example_observations.csv --output predictions/example.csv` with the project environment. See [the full training and inference guide](docs/TRAINING_GUIDE.md) and the generated [full training results](docs/FULL_TRAINING_RESULTS.md).

## Start the application

In GitHub Codespaces, create a codespace from this repository. The initial setup installs dependencies, builds the 10-gauge study and prepares its alarm and basin-rotation reports. Startup checks that the catchment explorer loads and that the bundled example produces a live forecast before opening **FloodScope** on port **8501**. GitHub forwards the app privately to your account. Later starts reuse the prepared study.

With Python 3.12 installed, run from PowerShell in this folder:

```powershell
.\run.ps1
```

The launcher installs the locked dependencies and opens the local app at http://127.0.0.1:8501. On a fresh checkout, select **Predict using the real example** or upload a CSV to run the bundled model. If the repository already has a completed study, FloodScope opens the full dashboard.

To prepare the initial 10-gauge study and enable the catchment explorer, what-if scenarios, model evaluation and methodology pages, run `.\run.ps1 -Study`. This downloads the official dataset and runs all four evaluation regimes. Later launches reuse the study. Use `.\run.ps1 -FullStudy` to reproduce and activate the longer expanded training run.

Manual setup on Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On Linux/macOS, replace `.venv\Scripts\python.exe` with `.venv/bin/python`. To generate the initial research study manually, run `scripts/prepare_data.py` and then `-m floodrisk.experiment` with the same virtual environment before starting Streamlit.

## Included functionality

- Official CAMELS-IND v2.2 download with published MD5 verification, schema conversion, units, coverage inventory and provenance.
- Daily calendar alignment; missing-day-safe next-day labels; past-only rainfall windows, API, soil-moisture and discharge changes; training-only imputation and scaling.
- R0 event-grouped random gauge-year blocks, R1 temporal holdout, R2 basin holdout and R3 combined holdout; 31-day gaps and removal of events crossing split boundaries.
- Logistic Regression, Decision Tree, Random Forest and XGBoost. Climatology, persistence and rainfall-rule baselines use the same test rows.
- Three candidate configurations per model, separate validation blocks for tuning, calibration and operating thresholds. None/weighted/undersampled imbalance modes.
- Sigmoid/isotonic calibration options, Brier check before displaying a probability, validation-derived risk bands, confusion matrices, PR curves, basin/season results, basin/year bootstrap intervals and optimism gaps.
- Recorded catchment/date exploration, a recomputed day-t what-if scenario, rainfall/flow/moisture history, station map, validation permutation importance, local feature-group sensitivity and exact XGBoost TreeSHAP explanations.
- Saved-model inference from new 30-day CSV histories, with gauge validation, optional m³/s conversion, explicit onset eligibility and downloadable predictions.
- A CSV template and upload checks for unsupported gauges, missing observation dates, invalid rainfall and missing latest discharge. Forecast exports include the forecast date and both input and output discharge units.
- Validation-selected alarm comparisons showing recall and false alarms per 100 scored gauge-days on validation and the untouched test scores.
- A basin-rotation report that holds out each basin in turn, chooses the first validation basin with adequate coverage in a fixed order, and reports the range across basins and any skipped folds.
- Repeated-seed, feature-set, onset/all-days, q95/q99, imbalance and rotating-basin experiments through `scripts/run_suite.py`.
- Pipeline regression tests and a dashboard interaction smoke test.

## Data and provenance

The retained initial study uses **10 gauges from five basins**, with 149,760 gauge-day records before filtering. The expanded `trained_full` run uses **all 144 gauges meeting the documented eligibility rules across all 14 eligible basins**, with 2,156,544 records. Gauges are selected by coverage, not model performance. The other provider gauges do not meet this protocol's coverage requirements.

The proposal cites v2.1. The verified source is [CAMELS-IND v2.2, Zenodo record 14999580](https://zenodo.org/records/14999580), published March 13, 2025, which corrects mappings and updates observed flow. Its archive contains 242 gauges meeting the provider's coverage criterion. Archive MD5: `3993c25ba7d7b86df0541de91e094f39`.

The bundled provider description specifies observed discharge in m³/s. The adapter converts it to mm/day using `Q * 86.4 / area_km2`, with GHI area. Rainfall is mm/day, temperature °C, humidity %, soil moisture kg/m². Moisture layers are shown in their original units rather than labelled as percent wetness.

Source data are available for academic/research use according to the provider disclaimer. An explicit reusable dataset licence was not verified; do not assume the paper's CC BY licence applies to raw data. Downloaded data and model artifacts are excluded from Git.

Citation: Mangukiya et al. (2025). CAMELS-IND: hydrometeorological time series and catchment attributes for 228 catchments in Peninsular India. *Earth System Science Data*, 17, 461–491. https://doi.org/10.5194/essd-17-461-2025. Acknowledge IMD, IMDAA and India-WRIS as original providers.

## Evaluation decisions

The proposal leaves the held-out gauge threshold problem unresolved: a gauge excluded from model training has no training discharge from which to compute its percentile. This implementation reserves **1980–1989 for gauge threshold estimation only**, with at least 365 valid observations per gauge. No reference-period row is fitted or scored. This is a disclosed protocol refinement: all regimes use the same historical threshold definition. It avoids threshold estimation from held-out future flow, but evaluates **historically gauged basin transfer**, not truly ungauged prediction.

Model fitting starts after a 31-day reference gap in 1990. R1 trains through 2009, validates in 2010–2014, tests in 2015–2020, and purges at least 31 days at boundaries. R2 reserves a whole validation basin and another whole test basin across model-period years. R3 combines these geographic assignments with R1 years. By default, the lexicographically last two basin IDs are validation/test; set `--val-basin` and `--test-basin` explicitly to change them. R0 randomises whole gauge-years, with 31-day trimming on both ends and event-crossing removal. It is a conservative event-grouped diagnostic, not a row-random split.

Consecutive positive target days separated by up to three intervening days are merged. A group intersecting multiple partitions is excluded. Missing next-day discharge is never labelled negative. F3 drops missing current discharge. The onset task only retains current flow below the gauge threshold, so persistence has zero positive predictions by definition.

Validation is split into three chronological blocks, with 31-day gaps: candidate selection by average precision, calibration fitting, then Brier-based calibration selection and frozen recall operating points. Search uses a small deterministic three-candidate grid, not the proposal's planned multi-fold random search. Test data do not select models, calibration or thresholds. Numeric probabilities are withheld in the dashboard if validation Brier does not beat constant training prevalence; passing this check alone does not establish operational calibration.

F1: meteorology and seasonality. F2: F1 plus area, elevation and slope. F3: F2 plus flow state. F4 adds coordinates as a temporal/random ablation only. Hydrological/climate signatures, identifiers, future flow, LSTM outputs, modern land-cover composites and reservoir histories are excluded. API uses a fixed 0.85 decay over 30 days, not an optimised parameter. Static terrain is treated as invariant; operational availability of historical gridded/reanalysis data at day-t cut-off remains unverified.

The suite runner supports broader experiments, but the initial run does not establish significance across seeds or test basins. Confidence intervals resample basins then years; a one-basin geographic test only supports conditional uncertainty over years. Optimism gaps compare different test populations and are descriptive. PR-AUC means average precision throughout this project.

## Run other experiments

For an existing study, generate the alarm policy and basin rotation reports with `python -m floodrisk.reports --run artifacts/study --rotate-basins`. This checks the study data against its manifest, reuses saved test predictions for the alarm comparison, and fits one XGBoost experiment per eligible test basin. Completed folds and the final reports are cached under the study directory.

```powershell
# Meteorology only
.\.venv\Scripts\python.exe -m floodrisk.experiment --features F1 --output artifacts/f1

# All-days sensitivity study
.\.venv\Scripts\python.exe -m floodrisk.experiment --task all-days --output artifacts/all-days

# q99 sensitivity (fails clearly if event counts are insufficient)
.\.venv\Scripts\python.exe -m floodrisk.experiment --quantile 0.99 --output artifacts/q99

# Plan a full repeated-seed/ablation suite before launching a long CPU job
.\.venv\Scripts\python.exe scripts/run_suite.py --rotate-basins --dry-run

# Run a bounded repeated-seed basin rotation
.\.venv\Scripts\python.exe scripts/run_suite.py --rotate-basins --feature-sets F3 --tasks onset --quantiles 0.95 --imbalance weights

# Prepare all eligible gauges in chosen basins, or name all desired basin codes
.\.venv\Scripts\python.exe scripts/prepare_data.py --per-basin 0 --output data/processed/larger_study.csv

# Tests
.\.venv\Scripts\python.exe -m pytest -q
```

## Files

`app.py` is the dashboard. `floodrisk/data.py` builds features. `splits.py` defines reference labels and partitions. `models.py` implements predictors. `evaluation.py` calculates metrics and uncertainty. `experiment.py` orchestrates training and saves artifacts. `scripts/prepare_data.py` adapts the official archive. `scripts/run_suite.py` runs extended comparisons. `docs/REQUIREMENTS.md` maps the proposal to the implementation. `notebooks/study_walkthrough.ipynb` is an interactive walkthrough.

Each successful run saves a manifest, model bundles, thresholds, split memberships, predictions, metrics, subgroup reports, confidence intervals, coverage, missingness and permutation importance in its output directory. The dashboard lists completed runs automatically. Only load trusted locally generated joblib files; pickle models execute Python during loading.

## Research limitations

This project predicts discharge exceedance, not flood extent, damage or an official warning. It covers selected Peninsular Indian catchments, uses retrospective daily observations, and assumes products are available at the day-t cut-off. Reservoir operations, reanalysis errors and uneven gauge coverage affect results. The larger repeated-seed/basin suite, multi-fold nested tuning, SHAP explanations, static-leakage ablation, inundation validation and systematic literature review have not been completed in the initial run. Findings must be reviewed before a final research report or novelty claim.

**Academic prototype. Never use it for evacuation, warning or safety decisions.**
