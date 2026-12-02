import numpy as np
import pandas as pd
import pytest
from floodrisk.data import features, feature_columns, validate_daily
from floodrisk.splits import label_and_split
from floodrisk.evaluation import metrics, operating_threshold, block_intervals
from floodrisk.models import Baseline


@pytest.fixture
def daily():
    rng = np.random.default_rng(7)
    dates = pd.date_range('1980-01-01', '2020-12-31')
    return pd.concat([pd.DataFrame({'gauge_id': f'{i:02}001', 'basin_id': f'{i:02}', 'date': dates,
                                    'prcp': rng.gamma(1, 4, len(dates)),
                                    'streamflow_observed': rng.gamma(2, 2, len(dates)),
                                    'tmin': 15., 'tmax': 30., 'tavg': 22., 'sm_lvl1': 10., 'rel_hum': 60.})
                      for i in range(1, 4)], ignore_index=True)


def test_future_observations_do_not_change_past_features(daily):
    small = daily[daily.gauge_id == '01001'].iloc[:100].copy()
    original = features(small)
    changed = small.copy()
    changed.loc[changed.date > '1980-02-15', ['prcp', 'streamflow_observed', 'sm_lvl1']] = 9000.
    modified = features(changed)
    cols = feature_columns(original)
    pd.testing.assert_frame_equal(original.loc[original.date <= '1980-02-15', cols],
                                  modified.loc[modified.date <= '1980-02-15', cols])


def test_missing_day_is_not_next_day(daily):
    d = daily[daily.gauge_id == '01001'].iloc[:50].drop(index=20)
    f = features(d)
    assert pd.isna(f.iloc[19].next_flow)
    assert pd.isna(f.iloc[20].streamflow_observed)
    assert pd.isna(f.iloc[21].flow_change_1)


def test_duplicate_observations_rejected(daily):
    with pytest.raises(ValueError, match='Duplicate'):
        validate_daily(pd.concat([daily.iloc[:10], daily.iloc[:1]]))


@pytest.mark.parametrize('regime', ['R0', 'R1', 'R2', 'R3'])
def test_partition_integrity(daily, regime):
    f = features(daily)
    d, _ = label_and_split(f, regime=regime, task='all-days')
    assert set(d.partition) == {'train', 'validation', 'test'}
    events = d[d.event_id != '']
    assert events.groupby('event_id').partition.nunique().le(1).all()
    if regime in ['R2', 'R3']:
        basins = {p: set(g.basin_id) for p, g in d.groupby('partition')}
        assert not basins['train'] & basins['test']
        assert not basins['validation'] & basins['test']
    if regime in ['R1', 'R3']:
        train, val, test = (d[d.partition == p] for p in ['train', 'validation', 'test'])
        assert (val.date.min() - train.date.max()).days >= 31
        assert (test.date.min() - val.date.max()).days >= 31


def test_threshold_is_unchanged_by_test_flow(daily):
    f = features(daily[daily.gauge_id == '01001'])
    _, original = label_and_split(f, task='all-days')
    f.loc[f.date >= '2015-01-01', 'streamflow_observed'] = 1e8
    _, changed = label_and_split(f, task='all-days')
    pd.testing.assert_frame_equal(original, changed)


def test_onset_excludes_already_high_flow(daily):
    d, _ = label_and_split(features(daily[daily.gauge_id == '01001']), task='onset')
    assert (d.streamflow_observed < d.threshold).all()
    assert d.next_flow.notna().all()


def test_feature_allowlist_excludes_labels_and_identifiers(daily):
    f = features(daily.iloc[:50])
    f['q_95'] = 1
    f['LSTM_pred_streamflow'] = 1
    cols = feature_columns(f)
    assert not set(cols) & {'next_flow', 'gauge_id', 'basin_id', 'date', 'target', 'threshold', 'q_95', 'LSTM_pred_streamflow', 'latitude'}


def test_metrics_and_recall_policy():
    y, p = np.array([0, 0, 1, 1]), np.array([.1, .6, .4, .9])
    m = metrics(y, p, .5)
    assert (m['tn'], m['fp'], m['fn'], m['tp']) == (1, 1, 1, 1)
    assert m['recall'] == m['fnr'] == .5
    threshold = operating_threshold(y, p, 1.)
    assert (p[y == 1] >= threshold).all()


def test_unseen_gauge_climatology_uses_month_fallback():
    train = pd.DataFrame({'gauge_id': ['a', 'a', 'a'], 'date': pd.to_datetime(['2000-01-01', '2000-01-02', '2000-02-01']),
                          'target': [1, 0, 0], 'rain_sum_3': [2., 5., 0.]})
    baseline = Baseline('Climatology', train)
    test = pd.DataFrame({'gauge_id': ['unseen'], 'date': pd.to_datetime(['2010-01-01'])})
    assert baseline.predict(test)[0] == .5


def test_single_class_metrics_do_not_invent_auc():
    m = metrics([0, 0], [.1, .3], .5)
    assert m['pr_auc'] is None and m['fnr'] is None
