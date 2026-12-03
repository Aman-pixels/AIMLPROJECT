"""Build validation-only alarm comparisons and repeat the geographic holdout."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import joblib
import pandas as pd

from .data import features, load_csv
from .evaluation import alarm_tradeoff
from .experiment import StudyCoverageError, parse_args, policy_partitions, run
from .splits import label_and_split


def write_report(rows, path):
    with TemporaryDirectory(dir=path.parent) as folder:
        temporary = Path(folder) / path.name
        pd.DataFrame(rows).to_csv(temporary, index=False)
        temporary.replace(path)


def backfill_alarms(run_dir, manifest, raw):
    """Recover policy-validation estimates from a completed study without fitting."""
    frame = features(raw)
    scores = pd.read_csv(run_dir / 'metrics.csv')
    predictions = pd.read_parquet(run_dir / 'predictions.parquet', columns=['regime', 'model', 'target', 'probability'])
    rows = []
    for regime, models in scores.groupby('regime'):
        data, _ = label_and_split(frame, regime, manifest['quantile'], manifest['task'], manifest['seed'],
                                  val_basin=manifest.get('val_basin'), test_basin=manifest.get('test_basin'))
        if manifest['features'] in ['F3', 'F4']:
            data = data[data.flow_today.notna()]
        policy = policy_partitions(data, regime)['policy']
        for name in models.model:
            model = joblib.load(run_dir / f'{regime}_{name.replace(" ", "_")}.joblib')
            test = predictions[(predictions.regime == regime) & (predictions.model == name)]
            rows.extend(dict(regime=regime, model=name, **row) for row in alarm_tradeoff(
                policy.target, model['model'].predict(policy), test.target, test.probability,
                model['threshold'], fixed_rule=name in ['Persistence', 'Rainfall rule']))
    write_report(rows, run_dir / 'alarm_policies.csv')


def rotation_fold(run_dir, data_path, manifest, test_basin, val_basin):
    fold = run_dir / '.basin_folds' / f'test-{test_basin}-validation-{val_basin}'
    settings = ['features', 'task', 'quantile', 'imbalance', 'seed', 'recall', 'search_budget']
    flags = [part for key in settings for part in ('--' + key.replace('_', '-'), str(manifest[key]))]
    completed = fold / 'manifest.json'
    previous = json.loads(completed.read_text()) if completed.exists() else {}
    if previous.get('input_sha256') != manifest['input_sha256'] or any(
            previous.get(key) != manifest[key] for key in settings):
        print(f'Basin rotation: test {test_basin}, validation {val_basin}', flush=True)
        run(parse_args([
            '--data', str(data_path), '--output', str(fold), '--regimes', 'R3', '--models', 'XGBoost',
            '--bootstrap', '0', '--skip-importance', '--test-basin', test_basin, '--val-basin', val_basin, *flags,
        ]))
    metrics = pd.read_csv(fold / 'metrics.csv')
    metrics['false_alarms_per_100'] = 100 * metrics.fp / metrics.n
    return metrics


def rotate_basins(run_dir, data_path, manifest, basins):
    """Pick validation basins in a fixed order using only training/validation coverage."""
    if len(basins) < 3:
        raise ValueError('Basin rotation needs at least three distinct basins.')
    if manifest['features'] == 'F4':
        raise ValueError('Use F1, F2 or F3 for basin rotation.')
    rows = []
    for index, test_basin in enumerate(basins):
        reasons = []
        for val_basin in basins[index + 1:] + basins[:index]:
            try:
                metrics = rotation_fold(run_dir, data_path, manifest, test_basin, val_basin)
            except StudyCoverageError as error:
                reasons.append(f'Validation basin {val_basin}: {error}')
                if error.partition == 'test':
                    rows.append(dict(test_basin=test_basin, validation_basin=val_basin,
                                     status='Skipped', reason=' '.join(reasons)))
                    break
                continue
            rows.extend(dict(test_basin=test_basin, validation_basin=val_basin, status='Complete', **row)
                        for row in metrics.to_dict('records'))
            break
        else:
            rows.append(dict(test_basin=test_basin, status='Skipped', reason=' '.join(reasons)))
    write_report(rows, run_dir / 'basin_rotation.csv')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, default=Path('artifacts/study'))
    parser.add_argument('--rotate-basins', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((args.run / 'manifest.json').read_text())
    data_path = Path(manifest['data'])
    digest = hashlib.sha256(data_path.read_bytes()).hexdigest()
    if digest != manifest['input_sha256']:
        raise ValueError('Study data differs from the data recorded in the manifest.')
    raw = load_csv(data_path)
    if not (args.run / 'alarm_policies.csv').exists():
        backfill_alarms(args.run, manifest, raw)
    if args.rotate_basins and not (args.run / 'basin_rotation.csv').exists():
        rotate_basins(args.run, data_path, manifest, sorted(raw.basin_id.unique()))


if __name__ == '__main__':
    main()
