"""Predict from recorded gauge histories using a trained FloodScope model."""
import argparse
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from floodrisk.inference import FloodPredictor, prediction_csv


def main():
    p = argparse.ArgumentParser(description='Predict next-day high-flow risk from >=30 daily records per gauge.')
    p.add_argument('--input', required=True, help='CSV with gauge_id, date, prcp, streamflow_observed and optional meteorological columns')
    p.add_argument('--output', default='predictions.csv')
    p.add_argument('--model', help='Trusted local .joblib model; defaults to the activated or bundled model')
    p.add_argument('--stations', help='Station metadata CSV; required with --model')
    p.add_argument('--flow-unit', choices=['mm/day', 'm3/s'], default='mm/day')
    args = p.parse_args()
    if args.model and not args.stations:
        p.error('--stations is required with --model')
    predictor = FloodPredictor(args.model, args.stations) if args.model else FloodPredictor.active(Path(__file__).resolve().parents[1])
    data = pd.read_csv(args.input, dtype={'gauge_id': str})
    try:
        predictions = predictor.predict_history(data, args.flow_unit)
    except ValueError as error:
        p.error(str(error))
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(prediction_csv(predictions, args.flow_unit), encoding='utf-8')
    print(predictions.to_string(index=False))
    print(f'Saved {Path(args.output).resolve()}')


if __name__ == '__main__':
    main()
