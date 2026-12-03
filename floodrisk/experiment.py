import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, brier_score_loss
from .data import load_csv, features, feature_columns
from .splits import label_and_split
from .models import candidates, calibrators, Baseline
from .evaluation import alarm_tradeoff, metrics, operating_threshold, block_intervals

MODELS = ['Logistic Regression', 'Decision Tree', 'Random Forest', 'XGBoost']


class StudyCoverageError(ValueError):
    """The requested evaluation fold has insufficient usable observations."""

    def __init__(self, message, partition):
        super().__init__(message)
        self.partition = partition


def policy_partitions(data, regime):
    """Split validation chronologically into tuning, calibration and policy blocks."""
    train = data[data.partition == 'train']
    validation = data[data.partition == 'validation']
    test = data[data.partition == 'test']
    dates = sorted(validation.date.unique())
    if len(dates) < 180:
        raise StudyCoverageError(f'{regime}: insufficient validation days (need >=180).', 'validation')
    cut1, cut2 = pd.Timestamp(dates[len(dates)//3]), pd.Timestamp(dates[2*len(dates)//3])
    tune = validation[validation.date < cut1]
    calibration = validation[(validation.date >= cut1 + pd.Timedelta(days=31)) & (validation.date < cut2)]
    policy = validation[validation.date >= cut2 + pd.Timedelta(days=31)]
    return dict(train=train, tune=tune, calibration=calibration, policy=policy, test=test)


def run(args):
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    raw = load_csv(args.data)
    frame = features(raw)
    raw.groupby('gauge_id').agg(basin=('basin_id', 'first'), start=('date', 'min'), end=('date', 'max'),
                               days=('date', 'size'), observed_flow=('streamflow_observed', 'count')).to_csv(output / 'coverage.csv')
    raw.isna().mean().rename('missing_fraction').to_csv(output / 'missingness.csv')
    results, predictions, breakdown, intervals, inventory, alarm_rows = [], [], [], [], [], []
    for regime in args.regimes:
        if args.features == 'F4' and regime in ['R2', 'R3']:
            raise ValueError('Coordinates F4 are excluded from main geographic evaluations. Use F1-F3.')
        print(f'Preparing {regime}', flush=True)
        data, reference = label_and_split(frame, regime, args.quantile, args.task, args.seed,
                                          val_basin=args.val_basin, test_basin=args.test_basin)
        cols = feature_columns(data, args.features)
        if args.features in ['F3', 'F4']:
            data = data[data.flow_today.notna()].copy()
        partitions = policy_partitions(data, regime)
        for name, part in partitions.items():
            inventory.append(dict(regime=regime, partition=name, n=len(part), positives=int(part.target.sum()),
                                  gauges=part.gauge_id.nunique(), basins=','.join(sorted(part.basin_id.unique()))))
            if part.target.nunique() < 2 or part.target.sum() < 5:
                raise StudyCoverageError(f'{regime}/{name}: fewer than 5 positive examples or only one class.', name)
        train, tune, calibration, policy, test = partitions.values()
        reference.to_csv(output / f'{regime}_threshold_reference.csv', index=False)
        data[['gauge_id', 'basin_id', 'date', 'partition', 'event_id', 'target']].to_parquet(output / f'{regime}_split.parquet', index=False)
        for name in ['Climatology', 'Persistence', 'Rainfall rule'] + args.models:
            print(f'{regime} / {name}', flush=True)
            selected_score = None
            if name in MODELS:
                fitting = train
                if args.imbalance == 'undersample':
                    pos, neg = train[train.target == 1], train[train.target == 0]
                    fitting = pd.concat([pos, neg.sample(n=min(len(neg), 4*len(pos)), random_state=args.seed)])
                ratio = (len(fitting) - fitting.target.sum()) / fitting.target.sum()
                scored = []
                for number, candidate in enumerate(candidates(name, args.seed, args.imbalance, ratio, args.search_budget, args.threads), 1):
                    print(f'  Fitting candidate {number}/{args.search_budget if name == "XGBoost" else 3} on {len(fitting):,} rows', flush=True)
                    candidate.fit(fitting[cols], fitting.target)
                    scored.append((average_precision_score(tune.target, candidate.predict_proba(tune[cols])[:, 1]), candidate))
                    print(f'  Validation PR-AUC: {scored[-1][0]:.5f}', flush=True)
                selected_score, estimator = max(scored, key=lambda pair: pair[0])
                choices = list(calibrators(estimator, cols, calibration))
                model = min(choices, key=lambda m: brier_score_loss(policy.target, m.predict(policy)))
            else:
                model = Baseline(name, train)
            policy_p = model.predict(policy)
            threshold = .5 if name in ['Persistence', 'Rainfall rule'] else operating_threshold(policy.target, policy_p, args.recall)
            high = operating_threshold(policy.target, policy_p, .5) if name not in ['Persistence', 'Rainfall rule'] else .75
            high = max(high, threshold)
            p = model.predict(test)
            alarm_rows.extend(dict(regime=regime, model=name, **row) for row in alarm_tradeoff(
                policy.target, policy_p, test.target, p, threshold, fixed_rule=name in ['Persistence', 'Rainfall rule']))
            row = dict(regime=regime, model=name, threshold=threshold, calibration=getattr(model, 'calibration', 'baseline'),
                       tuning_pr_auc=selected_score, **metrics(test.target, p, threshold))
            results.append(row)
            scored_test = test[['gauge_id', 'basin_id', 'date', 'target', 'threshold', 'streamflow_observed', 'next_flow']].copy()
            scored_test['probability'], scored_test['decision_threshold'] = p, threshold
            scored_test['model'], scored_test['regime'] = name, regime
            predictions.append(scored_test)
            for group_type, grouping in [('basin', test.basin_id), ('season', pd.Series(np.where(test.date.dt.month.isin([6, 7, 8, 9]), 'Monsoon JJAS', 'Other months'), index=test.index))]:
                for group, part in scored_test.groupby(grouping):
                    breakdown.append(dict(regime=regime, model=name, group_type=group_type, group=str(group),
                                           **metrics(part.target, part.probability, threshold)))
            intervals.append(dict(regime=regime, model=name, **block_intervals(scored_test, args.bootstrap, args.seed)))
            probability_ok = bool(brier_score_loss(policy.target, policy_p) <= brier_score_loss(policy.target, np.full(len(policy), train.target.mean())))
            bundle = dict(model=model, columns=cols, threshold=threshold, high_threshold=high, probability_ok=probability_ok,
                          regime=regime, name=name, task=args.task, quantile=args.quantile,
                          policy_metrics=metrics(policy.target, policy_p, threshold), feature_set=args.features,
                          reference=reference, seed=args.seed)
            joblib.dump(bundle, output / f'{regime}_{name.replace(" ", "_")}.joblib')
            if name in MODELS and not args.skip_importance:
                importance = permutation_importance(estimator, tune[cols], tune.target, scoring='average_precision',
                                                    n_repeats=3, max_samples=min(1500, len(tune)), random_state=args.seed, n_jobs=2)
                pd.DataFrame({'feature': cols, 'importance': importance.importances_mean,
                              'std': importance.importances_std}).sort_values('importance', ascending=False).to_csv(output / f'{regime}_{name.replace(" ", "_")}_importance.csv', index=False)
        pd.DataFrame(results).to_csv(output / 'metrics.csv', index=False)
        pd.DataFrame(inventory).to_csv(output / 'split_inventory.csv', index=False)
    pd.concat(predictions, ignore_index=True).to_parquet(output / 'predictions.parquet', index=False)
    pd.DataFrame(breakdown).to_csv(output / 'breakdown.csv', index=False)
    pd.DataFrame(alarm_rows).to_csv(output / 'alarm_policies.csv', index=False)
    (output / 'confidence_intervals.json').write_text(json.dumps(intervals, indent=2), encoding='utf-8')
    manifest = vars(args).copy()
    manifest.update(python=platform.python_version(), n_raw_rows=len(raw), n_gauges=raw.gauge_id.nunique(),
                    input_sha256=hashlib.sha256(Path(args.data).read_bytes()).hexdigest(),
                    packages={p: importlib.metadata.version(p) for p in ['pandas', 'numpy', 'scikit-learn', 'xgboost']},
                    generated_at=pd.Timestamp.now(tz='UTC').isoformat(),
                    threshold_protocol='1980-1989 gauge history reserved for labels only; historical gauged transfer, not ungauged prediction',
                    validation_protocol='Three chronological blocks for tuning, calibration, policy; 31-day gaps',
                    search=f'{args.search_budget} sampled XGBoost candidates (3 preserves legacy grid); single blocked tuning holdout',
                    bootstrap='Hierarchical basin/year bootstrap; geographic single-basin CI is conditional on that basin')
    (output / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'Finished. Results: {output.resolve()}', flush=True)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description='Run a reproducible next-day high-flow study.')
    p.add_argument('--data', default='data/processed/study.csv')
    p.add_argument('--output', default='artifacts/study')
    p.add_argument('--regimes', nargs='+', default=['R0', 'R1', 'R2', 'R3'])
    p.add_argument('--features', choices=['F1', 'F2', 'F3', 'F4'], default='F3')
    p.add_argument('--task', choices=['onset', 'all-days'], default='onset')
    p.add_argument('--quantile', type=float, choices=[.95, .99], default=.95)
    p.add_argument('--imbalance', choices=['none', 'weights', 'undersample'], default='weights')
    p.add_argument('--recall', type=float, default=.8)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--bootstrap', type=int, default=200)
    p.add_argument('--val-basin')
    p.add_argument('--test-basin')
    p.add_argument('--models', nargs='+', choices=MODELS, default=MODELS)
    p.add_argument('--search-budget', type=int, default=3)
    p.add_argument('--threads', type=int, default=2)
    p.add_argument('--skip-importance', action='store_true')
    args = p.parse_args(argv)
    if not 0 < args.recall <= 1:
        p.error('--recall must be in (0, 1].')
    return args


def main():
    run(parse_args())


if __name__ == '__main__':
    main()
