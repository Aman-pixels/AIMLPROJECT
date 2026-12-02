# Measured initial study results

Generated from `artifacts\trained_full`. Run timestamp: 2026-11-14T14:20:18.446411+00:00. Seed 42; F3; onset; quantile 0.95.

The input contains 2,156,544 daily records from 144 coverage-selected gauges. These are real historical CAMELS-IND observations, not synthetic data.

## Test metrics

| regime | model | n | positives | pr_auc | recall | precision | macro_f1 | brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R1 | Climatology | 168313 | 2002 | 0.0621 | 0.8516 | 0.0409 | 0.4702 | 0.0115 |
| R1 | Persistence | 168313 | 2002 | 0.0119 | 0.0000 | 0.0000 | 0.4970 | 0.0119 |
| R1 | Rainfall rule | 168313 | 2002 | 0.0514 | 0.4525 | 0.0992 | 0.5670 | 0.0554 |
| R1 | XGBoost | 168313 | 2002 | 0.3131 | 0.7153 | 0.1773 | 0.6310 | 0.0094 |
| R3 | Climatology | 5512 | 105 | 0.0238 | 0.2857 | 0.0235 | 0.4534 | 0.0190 |
| R3 | Persistence | 5512 | 105 | 0.0190 | 0.0000 | 0.0000 | 0.4952 | 0.0190 |
| R3 | Rainfall rule | 5512 | 105 | 0.0349 | 0.1714 | 0.1118 | 0.5570 | 0.0417 |
| R3 | XGBoost | 5512 | 105 | 0.1917 | 0.4000 | 0.2819 | 0.6575 | 0.0169 |

## Split inventory

| regime | partition | n | positives | gauges | basins |
| --- | --- | --- | --- | --- | --- |
| R1 | train | 958908 | 15173 | 144 | 03,04,05,06,07,08,09,10,12,13,14,15,16,17 |
| R1 | tune | 77040 | 1491 | 144 | 03,04,05,06,07,08,09,10,12,13,14,15,16,17 |
| R1 | calibration | 73984 | 667 | 144 | 03,04,05,06,07,08,09,10,12,13,14,15,16,17 |
| R1 | policy | 67363 | 1496 | 143 | 03,04,05,06,07,08,09,10,12,13,14,15,16,17 |
| R1 | test | 168313 | 2002 | 144 | 03,04,05,06,07,08,09,10,12,13,14,15,16,17 |
| R3 | train | 809923 | 12729 | 121 | 03,04,05,06,07,09,10,12,13,14,15,16 |
| R3 | tune | 8872 | 168 | 17 | 08 |
| R3 | calibration | 8272 | 101 | 17 | 08 |
| R3 | policy | 8151 | 216 | 17 | 08 |
| R3 | test | 5512 | 105 | 6 | 17 |

## Interpretation

Compare the measured regimes above to assess temporal and geographic transfer. Validation thresholds targeting 80% recall do not guarantee 80% recall in held-out basins. Low precision and missed events must be examined alongside PR-AUC. Discrete or collapsed calibrated scores can produce an all-positive operating point at the chosen recall target. Persistence is structurally zero-recall on onset rows.

No model was selected as a universal winner. Test rankings are descriptive and must not be used to retune the same test data. Use untouched new folds to confirm conclusions.

## Protocol limitations

Early 1980–1989 gauge histories define thresholds independently of fitted/scored rows. This is historically gauged transfer, not truly ungauged prediction. The geographic test is one basin; its bootstrap interval is conditional on years in that basin. This run covers 144 gauges with one seed. Search: 12 sampled XGBoost candidates (3 preserves legacy grid); single blocked tuning holdout. Product latency, inundation validity and novelty remain unverified.

## Reproduction

See README.md for preparation and run commands. Per-row test predictions, split memberships, calibration metadata, bootstrap intervals and model bundles are retained in the run directory.
