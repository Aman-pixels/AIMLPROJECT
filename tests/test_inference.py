from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
import pytest
from floodrisk.inference import FloodPredictor, prediction_csv


class FixedPredictor:
    def predict(self, frame):
        return np.full(len(frame), .3)


@pytest.fixture
def trained(tmp_path):
    b = dict(model=FixedPredictor(), name='test fitted estimator', regime='R1', task='onset',
             reference=pd.DataFrame({'gauge_id': ['03005'], 'threshold': [5.]}),
             threshold=.2, high_threshold=.4, probability_ok=True)
    path = tmp_path / 'model.joblib'
    stations = tmp_path / 'stations.csv'
    joblib.dump(b, path)
    pd.DataFrame({'gauge_id': ['03005'], 'basin_id': ['03'], 'area_km2': [1000]}).to_csv(stations, index=False)
    return FloodPredictor(path, stations)


@pytest.fixture
def history():
    return pd.DataFrame({'gauge_id': ['03005']*40, 'date': pd.date_range('2020-06-01', periods=40),
                         'prcp': np.arange(40) / 10, 'streamflow_observed': [2.]*40})


def test_history_prediction(trained, history):
    p = trained.predict_history(history).iloc[0]
    assert p.forecast_date == '2020-07-11'
    assert p.exceedance_probability == .3
    assert p.risk_band == 'Medium'
    assert p.onset_eligible
    assert 'sm_lvl1' in p.imputed_weather_columns


def test_uploaded_targets_and_thresholds_are_ignored(trained, history):
    original = trained.predict_history(history)
    history['next_flow'], history['target'], history['threshold'], history['area_km2'] = 1e8, 1, 1e8, 1e8
    pd.testing.assert_frame_equal(original, trained.predict_history(history))


@pytest.mark.parametrize('kind', ['gap', 'too_short', 'unknown', 'negative_rain', 'missing_flow', 'duplicate'])
def test_bad_input_is_rejected(trained, history, kind):
    if kind == 'gap':
        history = history.drop(index=30)
    elif kind == 'too_short':
        history = history.tail(29)
    elif kind == 'unknown':
        history['gauge_id'] = '99999'
    elif kind == 'negative_rain':
        history.loc[39, 'prcp'] = -1
    elif kind == 'missing_flow':
        history.loc[39, 'streamflow_observed'] = np.nan
    else:
        history = pd.concat([history, history.tail(1)])
    with pytest.raises(ValueError):
        trained.predict_history(history)


def test_validation_names_the_required_date_and_unsupported_gauge(trained, history):
    missing = history.drop(index=30)
    with pytest.raises(ValueError, match='03005: missing 1 required observation date.*2020-07-01'):
        trained.validate_history(missing)
    history.loc[0, 'gauge_id'] = '99999'
    history.loc[1, 'date'] = pd.NaT
    with pytest.raises(ValueError) as error:
        trained.validate_history(history)
    assert 'Unsupported gauge IDs: 99999' in str(error.value)
    assert 'CSV rows 3' in str(error.value)


def test_forecast_export_includes_input_and_output_units(trained, history):
    result = trained.predict_history(history, flow_unit='m3/s')
    lines = prediction_csv(result, 'm3/s').splitlines()
    assert lines[0].endswith('input_discharge_unit,output_discharge_unit')
    assert lines[1].endswith('m3/s,mm/day')
    assert '2020-07-11' in lines[1]


def test_already_high_flow_is_outside_onset_scope(trained, history):
    history.loc[39, 'streamflow_observed'] = 6.
    p = trained.predict_history(history).iloc[0]
    assert p.risk_band == 'Already above threshold'
    assert p.exceedance_probability is None


def test_uncalibrated_probability_is_withheld(trained, history):
    trained.bundle['probability_ok'] = False
    p = trained.predict_history(history).iloc[0]
    assert p.exceedance_probability is None


def test_discharge_unit_conversion(trained, history):
    original = trained.predict_history(history)
    history['streamflow_observed'] *= 1000 / 86.4
    converted = trained.predict_history(history, flow_unit='m3/s')
    assert np.isclose(converted.current_flow_mm_day.iloc[0], original.current_flow_mm_day.iloc[0])
    assert converted.risk_band.iloc[0] == original.risk_band.iloc[0]


@pytest.mark.skipif(not Path('artifacts/active_model.json').exists(), reason='Train and activate the full model first')
def test_real_saved_model_roundtrip():
    predictor = FloodPredictor.active()
    sample = pd.read_csv('models/example_observations.csv', dtype={'gauge_id': str})
    result = predictor.predict_history(sample)
    expected = pd.read_csv('models/example_prediction.csv', dtype={'gauge_id': str})
    assert len(result) == len(expected) == 1
    assert result.risk_band.iloc[0] == expected.risk_band.iloc[0]
    assert np.isclose(result.exceedance_probability.iloc[0], expected.exceedance_probability.iloc[0])
