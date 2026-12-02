"""Write a measured study summary and interpretable linear/tree model reports."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import joblib
import pandas as pd
from sklearn.tree import export_text


def table(frame):
    headers = [str(c) for c in frame.columns]
    rows = ['| ' + ' | '.join(headers) + ' |', '| ' + ' | '.join(['---'] * len(headers)) + ' |']
    for row in frame.itertuples(index=False, name=None):
        rows.append('| ' + ' | '.join(f'{v:.4f}' if isinstance(v, float) else str(v) for v in row) + ' |')
    return '\n'.join(rows)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--run', default='artifacts/study')
    p.add_argument('--output', default='docs/STUDY_RESULTS.md')
    args = p.parse_args()
    folder = Path(args.run)
    manifest = json.loads((folder / 'manifest.json').read_text())
    scores = pd.read_csv(folder / 'metrics.csv')
    inventory = pd.read_csv(folder / 'split_inventory.csv')
    report = ['# Measured initial study results',
              f"Generated from `{folder}`. Run timestamp: {manifest['generated_at']}. Seed {manifest['seed']}; {manifest['features']}; {manifest['task']}; quantile {manifest['quantile']}.",
              f"The input contains {manifest['n_raw_rows']:,} daily records from {manifest['n_gauges']} coverage-selected gauges. These are real historical CAMELS-IND observations, not synthetic data.",
              '## Test metrics',
              table(scores[['regime', 'model', 'n', 'positives', 'pr_auc', 'recall', 'precision', 'macro_f1', 'brier']]),
              '## Split inventory', table(inventory),
              '## Interpretation',
              'Compare the measured regimes above to assess temporal and geographic transfer. Validation thresholds targeting 80% recall do not guarantee 80% recall in held-out basins. Low precision and missed events must be examined alongside PR-AUC. Discrete or collapsed calibrated scores can produce an all-positive operating point at the chosen recall target. Persistence is structurally zero-recall on onset rows.',
              'No model was selected as a universal winner. Test rankings are descriptive and must not be used to retune the same test data. Use untouched new folds to confirm conclusions.',
              '## Protocol limitations',
              f"Early 1980–1989 gauge histories define thresholds independently of fitted/scored rows. This is historically gauged transfer, not truly ungauged prediction. The geographic test is one basin; its bootstrap interval is conditional on years in that basin. This run covers {manifest['n_gauges']} gauges with one seed. Search: {manifest['search']}. Product latency, inundation validity and novelty remain unverified.",
              '## Reproduction',
              'See README.md for preparation and run commands. Per-row test predictions, split memberships, calibration metadata, bootstrap intervals and model bundles are retained in the run directory.']
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text('\n\n'.join(report) + '\n', encoding='utf-8')
    for path in folder.glob('*.joblib'):
        b = joblib.load(path)
        if b['name'] not in ['Logistic Regression', 'Decision Tree']:
            continue
        pipe = b['model'].estimator
        feature_names = pipe[:-1].get_feature_names_out(b['columns'])
        estimator = pipe[-1]
        if b['name'] == 'Logistic Regression':
            pd.DataFrame({'feature': feature_names, 'standardised_coefficient': estimator.coef_[0]}).sort_values(
                'standardised_coefficient', key=abs, ascending=False).to_csv(path.with_name(path.stem + '_coefficients.csv'), index=False)
        else:
            text = 'Rules for the uncalibrated classifier. Final displayed scores additionally apply the saved calibration model.\n\n'
            text += export_text(estimator, feature_names=list(feature_names), max_depth=12)
            path.with_name(path.stem + '_rules.txt').write_text(text, encoding='utf-8')
    print(f'Wrote {target}')


if __name__ == '__main__':
    main()
