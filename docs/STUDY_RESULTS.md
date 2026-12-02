# Measured initial study results

Generated from `artifacts\study`. Run timestamp: 2026-11-14T13:41:59.380238+00:00. Seed 42; F3; onset; quantile 0.95.

The input contains 149,760 daily records from 10 coverage-selected gauges. These are real historical CAMELS-IND observations, not synthetic data.

## Test metrics

| regime | model | n | positives | pr_auc | recall | precision | macro_f1 | brier |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R0 | Climatology | 16172 | 223 | 0.0535 | 0.8027 | 0.0414 | 0.4639 | 0.0133 |
| R0 | Persistence | 16172 | 223 | 0.0138 | 0.0000 | 0.0000 | 0.4965 | 0.0138 |
| R0 | Rainfall rule | 16172 | 223 | 0.0846 | 0.5426 | 0.1442 | 0.6008 | 0.0507 |
| R0 | Logistic Regression | 16172 | 223 | 0.2569 | 0.8879 | 0.0953 | 0.5543 | 0.0117 |
| R0 | Decision Tree | 16172 | 223 | 0.1869 | 1.0000 | 0.0138 | 0.0136 | 0.0122 |
| R0 | Random Forest | 16172 | 223 | 0.3128 | 0.8520 | 0.1216 | 0.5835 | 0.0108 |
| R0 | XGBoost | 16172 | 223 | 0.3668 | 0.8475 | 0.1275 | 0.5892 | 0.0103 |
| R1 | Climatology | 13419 | 141 | 0.0405 | 0.6950 | 0.0360 | 0.4786 | 0.0103 |
| R1 | Persistence | 13419 | 141 | 0.0105 | 0.0000 | 0.0000 | 0.4974 | 0.0105 |
| R1 | Rainfall rule | 13419 | 141 | 0.0707 | 0.5603 | 0.1179 | 0.5849 | 0.0487 |
| R1 | Logistic Regression | 13419 | 141 | 0.1870 | 0.7234 | 0.0711 | 0.5376 | 0.0095 |
| R1 | Decision Tree | 13419 | 141 | 0.1243 | 1.0000 | 0.0105 | 0.0104 | 0.0095 |
| R1 | Random Forest | 13419 | 141 | 0.2226 | 0.7518 | 0.0933 | 0.5622 | 0.0089 |
| R1 | XGBoost | 13419 | 141 | 0.2516 | 0.9362 | 0.0722 | 0.5328 | 0.0087 |
| R2 | Climatology | 19317 | 333 | 0.0253 | 0.3453 | 0.0235 | 0.4474 | 0.0171 |
| R2 | Persistence | 19317 | 333 | 0.0172 | 0.0000 | 0.0000 | 0.4957 | 0.0172 |
| R2 | Rainfall rule | 19317 | 333 | 0.0292 | 0.1562 | 0.0935 | 0.5481 | 0.0406 |
| R2 | Logistic Regression | 19317 | 333 | 0.0826 | 0.2402 | 0.1305 | 0.5741 | 0.0167 |
| R2 | Decision Tree | 19317 | 333 | 0.0548 | 0.2523 | 0.1120 | 0.5654 | 0.0167 |
| R2 | Random Forest | 19317 | 333 | 0.0782 | 0.1502 | 0.1695 | 0.5727 | 0.0168 |
| R2 | XGBoost | 19317 | 333 | 0.0972 | 0.0871 | 0.2377 | 0.5585 | 0.0168 |
| R3 | Climatology | 2311 | 50 | 0.0285 | 0.3800 | 0.0331 | 0.4572 | 0.0214 |
| R3 | Persistence | 2311 | 50 | 0.0216 | 0.0000 | 0.0000 | 0.4945 | 0.0216 |
| R3 | Rainfall rule | 2311 | 50 | 0.0565 | 0.2200 | 0.1803 | 0.5892 | 0.0385 |
| R3 | Logistic Regression | 2311 | 50 | 0.1600 | 0.4200 | 0.1567 | 0.5981 | 0.0200 |
| R3 | Decision Tree | 2311 | 50 | 0.0659 | 1.0000 | 0.0216 | 0.0212 | 0.0210 |
| R3 | Random Forest | 2311 | 50 | 0.1094 | 0.1800 | 0.1286 | 0.5637 | 0.0214 |
| R3 | XGBoost | 2311 | 50 | 0.1310 | 0.2800 | 0.1296 | 0.5740 | 0.0214 |

## Split inventory

| regime | partition | n | positives | gauges | basins |
| --- | --- | --- | --- | --- | --- |
| R0 | train | 50873 | 769 | 10 | 03,04,05,08,17 |
| R0 | tune | 4309 | 65 | 8 | 03,04,05,08,17 |
| R0 | calibration | 4287 | 55 | 8 | 03,04,05,08,17 |
| R0 | policy | 5833 | 93 | 9 | 03,04,05,08,17 |
| R0 | test | 16172 | 223 | 10 | 03,04,05,08,17 |
| R1 | train | 68926 | 900 | 10 | 03,04,05,08,17 |
| R1 | tune | 5631 | 76 | 10 | 03,04,05,08,17 |
| R1 | calibration | 5528 | 36 | 10 | 03,04,05,08,17 |
| R1 | policy | 5158 | 98 | 10 | 03,04,05,08,17 |
| R1 | test | 13419 | 141 | 10 | 03,04,05,08,17 |
| R2 | train | 60342 | 668 | 6 | 03,04,05 |
| R2 | tune | 6744 | 105 | 2 | 08 |
| R2 | calibration | 6727 | 84 | 2 | 08 |
| R2 | policy | 6655 | 63 | 2 | 08 |
| R2 | test | 19317 | 333 | 2 | 17 |
| R3 | train | 41568 | 479 | 6 | 03,04,05 |
| R3 | tune | 1125 | 17 | 2 | 08 |
| R3 | calibration | 1089 | 9 | 2 | 08 |
| R3 | policy | 1017 | 15 | 2 | 08 |
| R3 | test | 2311 | 50 | 2 | 17 |

## Interpretation

The models have substantially lower geographic-transfer skill than random-block skill in this particular study. Validation thresholds targeting 80% recall do not guarantee 80% recall in held-out basins. Low precision and missed events must be examined alongside PR-AUC. Decision-tree calibration can collapse scores into few levels, producing an all-positive operating point at the chosen recall target. Persistence is structurally zero-recall on onset rows.

No model was selected as a universal winner. Test rankings are descriptive and must not be used to retune the same test data. Use untouched new folds to confirm conclusions.

## Protocol limitations

Early 1980–1989 gauge histories define thresholds independently of fitted/scored rows. This is historically gauged transfer, not truly ungauged prediction. The default geographic test is one basin; its bootstrap interval is conditional on years in that basin. Ten gauges and one seed do not establish generalisation across Peninsular India. Three fixed hyperparameter candidates replace the larger planned nested search. Product latency, inundation validity and novelty remain unverified.

## Reproduction

See README.md for preparation and run commands. Per-row test predictions, split memberships, calibration metadata, bootstrap intervals and model bundles are retained in the run directory.
