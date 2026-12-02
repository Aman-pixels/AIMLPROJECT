# Proposal implementation map

Source: `C:/Users/amank/Downloads/Flood_Risk_Prediction_Revised_Proposal.docx`.

The proposal is used as the product/research specification. Its team responsibilities, dates, illustrative values and statements of intended future work are not evidence that experiments have been completed.

| Proposal requirement | Implementation | Status |
|---|---|---|
| CAMELS-IND acquisition, schema, licence log | prepare_data.py; processed provenance and provider disclaimer | Verified v2.2 archive; explicit licence remains unconfirmed |
| Next-day high-flow label, q95/q99 | splits.py; independent historical threshold reference | Implemented with disclosed threshold-reference refinement |
| Onset and all-days tasks | experiment CLI | Both supported; onset initial run |
| Missing dates, weather gaps, no discharge fill | data.py | Implemented and regression tested |
| Past-only windows and API | data.py | Implemented; fixed API decay |
| Meteorology, static, discharge, coordinate ablations | feature_columns; CLI F1–F4 | Supported; physical terrain only in imported static set |
| Event-grouped, time, basin, combined holdouts | splits.py | Implemented; R0 groups gauge-years and removes crossing events |
| Whole-basin cross-validation | suite runner basin rotation | Supported as repeated held-out basin runs; initial single basin fold |
| Purge at least 31 days | splits.py and validation blocks | Implemented |
| Logistic Regression, Tree, Forest, XGBoost | models.py | Implemented |
| Climatology, persistence, rainfall rule | models.py | Implemented |
| Weights, no correction, undersampling | experiment CLI | Implemented; weighted initial run |
| Bounded random search with nested blocked folds | three-candidate deterministic blocked selection | Partial: small blocked search; nested multi-fold search remains |
| Calibration and validation-frozen risk bands | models.py; experiment.py | Implemented; separate calibration/policy blocks |
| Class metrics, PR-AUC, Brier, curves | evaluation.py and dashboard | Implemented |
| Basin/season breakdown and missed events | breakdown.csv; dashboard | Implemented |
| Block-bootstrap intervals | basin then year bootstrap | Implemented; single-basin inference caveat |
| Repeated seeds and full ablations | scripts/run_suite.py | Runner implemented; full suite not executed |
| Optimism gaps | dashboard | Descriptive PR-AUC gaps; paired gap intervals remain |
| Feature importance and explanations | validation permutation importance; feature-group sensitivity | Implemented; not SHAP and not causal |
| Logistic coefficients / decision-tree rules / SHAP | build_report.py exports standardized coefficients and rules; XGBoost native TreeSHAP | Implemented; SHAP contributions are to raw log-odds, before calibration |
| Recorded gauge/date UI and what-if | app.py | Implemented; recomputes features after day-t edits |
| Recent rain, moisture, flow and threshold | dashboard | Implemented |
| Location and basin map | station-point map | Implemented; catchment polygon overlay remains |
| Static leakage study | suspicious fields excluded | Exclusion implemented; deliberate leaky comparison remains |
| Literature verification, optional inundation validation | cited sources and documented limitations | Research work remains |
| Operational product latency | explicit retrospective assumption | Unverified; no real-time claim |

Only measured saved metrics may be reported as results. The illustrative example in the proposal is not training data. The current code does not ingest disaster impacts, fabricated events, or synthetic environmental records.

## Expanded trained model

The subsequent full-data training run uses 2,156,544 daily records from all 144 gauges meeting the coverage rules, across 14 basins. It performs a 12-candidate sampled XGBoost search for each of R1 and R3, rather than the initial three-candidate grid on ten gauges. A selected fitted model, calibration and preprocessing are packaged for inference on new daily CSV histories. This expands actual training and serving functionality; it does not claim the complete repeated-seed/ablation research suite has been executed. See TRAINING_GUIDE.md and the measured FULL_TRAINING_RESULTS.md.
