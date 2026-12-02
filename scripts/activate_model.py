"""Package a completed, evaluated model for dashboard and CSV inference."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import joblib
import pandas as pd
from floodrisk.data import load_csv, METEO, STATIC
from floodrisk.inference import FloodPredictor


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--run', default='artifacts/trained_full')
    p.add_argument('--regime', default='R1')
    p.add_argument('--model', default='XGBoost')
    args = p.parse_args()
    root = Path(__file__).resolve().parents[1]
    run = root / args.run
    manifest = json.loads((run / 'manifest.json').read_text())
    source = run / f'{args.regime}_{args.model.replace(" ", "_")}.joblib'
    b = joblib.load(source)
    raw = load_csv(root / manifest['data'])
    if len(raw) != manifest['n_raw_rows']:
        raise ValueError('Dataset size differs from completed training manifest.')
    destination = root / 'models'
    destination.mkdir(exist_ok=True)
    model_path = destination / 'flood_risk_xgboost.joblib'
    joblib.dump(b, model_path)
    cols = ['gauge_id', 'basin_id'] + [c for c in STATIC + ['latitude', 'longitude', 'gauge_name', 'basin_name'] if c in raw]
    raw[cols].drop_duplicates('gauge_id').to_csv(destination / 'stations.csv', index=False)
    inventory = pd.read_csv(run / 'split_inventory.csv')
    scores = pd.read_csv(run / 'metrics.csv')
    primary = scores[(scores.regime == args.regime) & (scores.model == args.model)].iloc[0].to_dict()
    transfer = scores[(scores.regime != args.regime) & (scores.model == args.model)].to_dict(orient='records')
    card = dict(name='FloodScope trained next-day high-flow onset model', algorithm=args.model,
        primary_regime=args.regime, trained_at=manifest['generated_at'], seed=manifest['seed'],
        raw_observations=len(raw), gauges=raw.gauge_id.nunique(), basins=raw.basin_id.nunique(),
        fitting_data=inventory[(inventory.regime == args.regime) & (inventory.partition == 'train')].to_dict(orient='records'),
        features=b['columns'], target=f"Next-day discharge >= gauge historical q{b['quantile']*100:.0f}",
        task=b['task'], units=dict(prcp='mm/day', streamflow_observed='mm/day', temperature='C', rel_hum='%', soil_moisture='kg/m2'),
        threshold_reference='1980-1989 per gauge; not model fitting or testing',
        test_metrics=primary, transfer_metrics=transfer, policy_metrics=b['policy_metrics'],
        search=manifest['search'], packages=manifest['packages'], input_sha256=manifest['input_sha256'],
        hyperparameters={k: None if isinstance(v, float) and not math.isfinite(v) else v
                         for k, v in b['model'].estimator[-1].get_params().items()},
        model_sha256=hashlib.sha256(model_path.read_bytes()).hexdigest(),
        limitations=['Historical daily catchment data, not live weather/stage inputs',
                     'Discharge exceedance is a proxy, not observed inundation',
                     'Unknown gauges require independent historical thresholds',
                     'Onset model abstains if current discharge already exceeds threshold',
                     'Validation recall target is not a test-time guarantee',
                     'Transfer test covers one held-out basin; no operational safety claim'])
    (destination / 'model_card.json').write_text(json.dumps(card, indent=2), encoding='utf-8')
    estimator = b['model'].estimator
    if hasattr(estimator[-1], 'feature_importances_'):
        feature_names = estimator[:-1].get_feature_names_out(b['columns'])
        pd.DataFrame({'feature': feature_names, 'gain_importance': estimator[-1].feature_importances_}).sort_values(
            'gain_importance', ascending=False).to_csv(destination / 'feature_importance.csv', index=False)
    config = dict(run_dir=str(run.relative_to(root)), regime=args.regime, model=args.model,
                  model_path=str(model_path.relative_to(root)), station_path='models/stations.csv')
    (root / 'artifacts/active_model.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    # Use a real 60-day historical segment for a reproducible inference example.
    thresholds = b['reference'].set_index('gauge_id').threshold
    example = None
    for gauge, group in raw.groupby('gauge_id'):
        threshold = thresholds.get(gauge, float('nan'))
        for last in group[group.streamflow_observed.lt(threshold)].date.sort_values(ascending=False).head(30):
            segment = group[group.date.between(last - pd.Timedelta(days=59), last)]
            if len(segment) == 60 and segment.prcp.notna().all():
                example = segment[['gauge_id', 'date', 'streamflow_observed'] + METEO]
                break
        if example is not None:
            break
    if example is None:
        raise ValueError('No complete real historical inference example found.')
    example.to_csv(destination / 'example_observations.csv', index=False)
    predictor = FloodPredictor.active(root)
    result = predictor.predict_history(example)
    result.to_csv(destination / 'example_prediction.csv', index=False)
    print(result.to_string(index=False))
    print(f'Activated {model_path}. Test PR-AUC: {primary["pr_auc"]:.4f}')


if __name__ == '__main__':
    main()
