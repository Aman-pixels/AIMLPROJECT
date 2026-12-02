# Train and use the full FloodScope model

The full run uses **144 eligible gauges across 14 basins**, with **2,156,544 daily records** in the source table. Eligibility requires observed flow in the reference, fitting, validation and test periods. The other gauges in the provider archive are excluded for inadequate coverage under this protocol; they have not been silently treated as observed or imputed.

The fitted XGBoost models estimate next-day high-flow onset using meteorology, terrain, antecedent conditions and current discharge relative to the gauge's historical threshold. The 1980–1989 reference period defines thresholds; training uses 1990–2009, validation uses 2010–2014, and the temporal test uses 2015–2020. Each boundary has at least 31 days of separation. A second experiment holds basin 17 out of model training and uses basin 08 for validation, also respecting the time boundaries.

## Reproduce training

Run from the project folder with Python 3.11 and the project environment:

```powershell
.\.venv\Scripts\python.exe scripts/prepare_data.py --all-basins --per-basin 0 --output data/processed/full/study.csv
.\.venv\Scripts\python.exe -m floodrisk.experiment --data data/processed/full/study.csv --output artifacts/trained_full --regimes R1 R3 --models XGBoost --search-budget 12 --threads 6 --bootstrap 200 --skip-importance --val-basin 08 --test-basin 17
.\.venv\Scripts\python.exe scripts/activate_model.py
.\.venv\Scripts\python.exe scripts/build_report.py --run artifacts/trained_full --output docs/FULL_TRAINING_RESULTS.md
```

Twelve deterministic random configurations explore 250–600 trees, depth 2–6, learning rate, sampling, child weight and regularisation. Selection uses validation average precision. Separate validation blocks fit calibration and determine alarm thresholds before test evaluation. Search uses a blocked holdout rather than full nested cross-validation. The temporal model is activated for forecasting at supported gauges. The combined model is retained as a transfer diagnostic, not selected using test performance.

The saved artifact contains the fitted imputer, estimator, calibration model, feature names, gauge thresholds and risk policy. It is not a rules-only placeholder. Its exact hyperparameters, hash, software versions and measured metrics are recorded in `models/model_card.json` after activation. Repeated execution with the saved artifact performs inference without retraining.

## Run a prediction

```powershell
.\.venv\Scripts\python.exe scripts/predict.py --input models/example_observations.csv --output predictions/example.csv
```

To predict using new readings, replace the input path with your CSV. For each gauge, provide at least 30 consecutive daily observations, ending on the desired observation day. One forecast is produced for the next calendar day. The supplied example is a real historical observation segment, not a fabricated current measurement.

Required columns:

| Column | Meaning | Unit |
|---|---|---|
| gauge_id | One of the IDs in models/stations.csv | Five-digit station ID |
| date | End of the observation day | YYYY-MM-DD |
| prcp | Daily catchment-mean rainfall | mm/day |
| streamflow_observed | Daily discharge normalised by catchment area | mm/day |

Provide `tmin`, `tmax`, `tavg` in °C, `rel_hum` in %, and `sm_lvl1`, `sm_lvl2`, `sm_lvl3`, `sm_lvl4` in kg/m² for the full meteorological input. Missing optional weather inputs are handled by the fitted imputer and identified in the output. Rainfall over the most recent 30 days and current discharge must be valid. Duplicate dates, missing recent calendar days and unknown gauge IDs are rejected.

If your discharge is in **m³/s**, use:

```powershell
.\.venv\Scripts\python.exe scripts/predict.py --input your_observations.csv --flow-unit m3/s --output predictions/new.csv
```

The saved verified station area supplies the conversion. Do not enter water-level readings in metres as discharge. Use catchment-mean weather inputs matching the training schema; a single rainfall sensor is not equivalent.

The dashboard's **Predict new observations** page uses the same inference code. Upload the CSV, select its discharge units, and download the resulting predictions. **Predict using the real example** demonstrates saved-model inference immediately.

An onset model predicts the start of high flow. When the current flow is already above threshold, the system reports that condition and withholds an onset probability. This is explicit task eligibility, not a model-loading failure. Risk bands and thresholds are fixed by validation; displayed probabilities can be withheld if calibration validation fails.

## Inspect the outputs

- `models/flood_risk_xgboost.joblib`: activated fitted temporal model.
- `models/model_card.json`: training record, parameters, lineage and test metrics.
- `models/stations.csv`: supported stations and physical metadata.
- `models/example_observations.csv`: real 60-day input example.
- `models/example_prediction.csv`: saved-model example output.
- `models/feature_importance.csv`: training tree importance, not causal attribution.
- `artifacts/trained_full/`: temporal and combined models, predictions, splits, baseline comparisons and confidence intervals.
- `docs/FULL_TRAINING_RESULTS.md`: measured result tables generated from the completed run.

This predicts a historical high-flow proxy. It does not establish real-time data availability, inundation forecasts, or suitability for safety decisions. Report measured recall and precision alongside PR-AUC; training a larger model does not guarantee transfer to new basins.
