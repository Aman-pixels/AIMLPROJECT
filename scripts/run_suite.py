"""Launch repeated seeds, basin rotations and proposal ablations as separate runs.

This command can take many hours on the complete dataset. Each run writes its
own manifest, model artifacts, split assignments and metrics.
"""
import argparse
import itertools
from pathlib import Path
import subprocess
import sys
import pandas as pd


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--data', default='data/processed/study.csv')
    p.add_argument('--output', default='artifacts/suite')
    p.add_argument('--seeds', nargs='+', type=int, default=[42, 73, 101])
    p.add_argument('--feature-sets', nargs='+', choices=['F1', 'F2', 'F3'], default=['F1', 'F2', 'F3'])
    p.add_argument('--tasks', nargs='+', default=['onset', 'all-days'])
    p.add_argument('--quantiles', nargs='+', default=['0.95', '0.99'])
    p.add_argument('--imbalance', nargs='+', default=['none', 'weights', 'undersample'])
    p.add_argument('--rotate-basins', action='store_true')
    p.add_argument('--dry-run', action='store_true')
    args = p.parse_args()
    basins = sorted(pd.read_csv(args.data, dtype={'basin_id': str}, usecols=['basin_id']).basin_id.unique())
    folds = [(None, None)] if not args.rotate_basins else [(b, basins[(i+1) % len(basins)]) for i, b in enumerate(basins)]
    runs = []
    for seed, features, task, quantile, imbalance, (test, val) in itertools.product(
            args.seeds, args.feature_sets, args.tasks, args.quantiles, args.imbalance, folds):
        name = f's{seed}_{features}_{task}_q{quantile}_{imbalance}_{test or "default"}'
        out = Path(args.output) / name
        cmd = [sys.executable, '-m', 'floodrisk.experiment', '--data', args.data, '--output', str(out),
               '--seed', str(seed), '--features', features, '--task', task, '--quantile', quantile, '--imbalance', imbalance]
        if test:
            cmd += ['--test-basin', test, '--val-basin', val]
        print(' '.join(cmd), flush=True)
        if args.dry_run:
            continue
        if not (out / 'manifest.json').exists():
            subprocess.run(cmd, check=True)
        metrics = pd.read_csv(out / 'metrics.csv')
        metrics['run'] = name
        runs.append(metrics)
    if runs:
        combined = pd.concat(runs)
        combined.to_csv(Path(args.output) / 'all_metrics.csv', index=False)
        combined.groupby(['regime', 'model']).agg(pr_auc_mean=('pr_auc', 'mean'), pr_auc_std=('pr_auc', 'std'),
                                                 recall_mean=('recall', 'mean'), recall_std=('recall', 'std')).to_csv(Path(args.output) / 'summary.csv')


if __name__ == '__main__':
    main()
