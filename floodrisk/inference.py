"""Strict history-to-prediction interface for a fitted FloodScope model."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from .data import features, validate_daily, METEO, STATIC


class FloodPredictor:
    def __init__(self, model_path, station_path):
        self.model_path = Path(model_path)
        self.bundle = joblib.load(self.model_path)
        self.stations = pd.read_csv(station_path, dtype={'gauge_id': str, 'basin_id': str}).set_index('gauge_id')
        self.thresholds = self.bundle['reference'].set_index('gauge_id').threshold

    @classmethod
    def active(cls, root='.'):
        root = Path(root)
        try:
            config = json.loads((root / 'artifacts/active_model.json').read_text())
        except FileNotFoundError:
            return cls(root / 'models/flood_risk_xgboost.joblib', root / 'models/stations.csv')
        return cls(root / config['model_path'], root / config['station_path'])

    def predict_history(self, observations, flow_unit='mm/day'):
        """Predict from each gauge's most recent date, requiring 30 calendar days.

        Future flow, labels, supplied static attributes, and supplied thresholds
        are ignored. Basin and terrain are supplied from verified training metadata.
        """
        required = {'gauge_id', 'date', 'prcp', 'streamflow_observed'}
        if not required.issubset(observations):
            raise ValueError(f'Missing columns: {sorted(required - set(observations))}')
        if observations.empty:
            raise ValueError('The observation file is empty.')
        d = observations[[c for c in ['gauge_id', 'date', 'streamflow_observed'] + METEO if c in observations]].copy()
        d['gauge_id'] = d.gauge_id.astype(str).str.zfill(5)
        unknown = set(d.gauge_id) - set(self.stations.index)
        if unknown:
            raise ValueError(f'Unknown gauges {sorted(unknown)}. A verified historical threshold and station metadata are required.')
        for col in ['basin_id'] + STATIC + ['latitude', 'longitude']:
            if col in self.stations:
                d[col] = d.gauge_id.map(self.stations[col])
        if flow_unit == 'm3/s':
            if 'area_km2' not in d or d.area_km2.isna().any() or (d.area_km2 <= 0).any():
                raise ValueError('Valid station areas are required to convert discharge from m3/s.')
            d['streamflow_observed'] = pd.to_numeric(d.streamflow_observed, errors='coerce') * 86.4 / d.area_km2
        elif flow_unit != 'mm/day':
            raise ValueError('flow_unit must be mm/day or m3/s.')
        d = validate_daily(d)
        output = []
        for gauge, group in d.groupby('gauge_id', sort=True):
            last = group.date.max()
            recent = group[group.date >= last - pd.Timedelta(days=29)]
            if len(recent) != 30:
                raise ValueError(f'{gauge}: provide observations for each of the last 30 calendar days.')
            if pd.isna(recent.streamflow_observed.iloc[-1]):
                raise ValueError(f'{gauge}: current discharge must be observed and nonnegative.')
            if recent.prcp.isna().any():
                raise ValueError(f'{gauge}: the last 30 days must include valid rainfall for accumulation features.')
            # Weather imputation is allowed by the fitted pipeline but disclosed.
            missing = [c for c in METEO if c not in observations or recent[c].isna().any()]
            record = features(group).tail(1)
            threshold = float(self.thresholds.get(gauge, np.nan))
            if not np.isfinite(threshold) or threshold <= 0:
                raise ValueError(f'{gauge}: no valid historical high-flow threshold.')
            record['threshold'] = threshold
            record['flow_ratio'] = record.flow_today.astype('float64') / threshold
            imputed_features = [c for c in self.bundle.get('columns', []) if c in record and pd.isna(record[c].iloc[0])]
            onset_eligible = self.bundle['task'] != 'onset' or record.flow_today.iloc[0] < threshold
            if onset_eligible:
                score = float(self.bundle['model'].predict(record)[0])
                band = 'Low' if score < self.bundle['threshold'] else 'Medium' if score < self.bundle['high_threshold'] else 'High'
                probability = score if self.bundle['probability_ok'] else None
            else:
                band, probability = 'Already above threshold', None
            output.append(dict(gauge_id=gauge, observation_date=last.date().isoformat(),
                forecast_date=(last + pd.Timedelta(days=1)).date().isoformat(), risk_band=band,
                exceedance_probability=probability, current_flow_mm_day=float(record.flow_today.iloc[0]),
                high_flow_threshold_mm_day=threshold, onset_eligible=bool(onset_eligible),
                imputed_weather_columns=','.join(missing), imputed_model_features=','.join(imputed_features),
                model=self.bundle['name'], regime=self.bundle['regime'],
                probability_status='shown' if probability is not None else 'outside onset scope' if not onset_eligible else 'withheld: validation calibration check failed'))
        return pd.DataFrame(output)
