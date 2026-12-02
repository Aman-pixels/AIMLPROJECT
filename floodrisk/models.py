import numpy as np
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from xgboost import XGBClassifier
import pandas as pd


def candidates(name, seed=42, imbalance='weights', ratio=1, budget=3, threads=2):
    weight = 'balanced' if imbalance == 'weights' else None
    if name == 'Logistic Regression':
        estimators = [LogisticRegression(C=c, class_weight=weight, max_iter=1500, random_state=seed) for c in [.1, 1, 10]]
    elif name == 'Decision Tree':
        estimators = [DecisionTreeClassifier(max_depth=d, min_samples_leaf=30, class_weight=weight, random_state=seed) for d in [4, 7, 10]]
    elif name == 'Random Forest':
        estimators = [RandomForestClassifier(n_estimators=120, max_depth=d, min_samples_leaf=10, class_weight=weight,
                                            n_jobs=2, random_state=seed) for d in [7, 12, None]]
    elif name == 'XGBoost':
        if budget == 3:
            configs = [dict(n_estimators=160, max_depth=d, learning_rate=.05, subsample=.8,
                            colsample_bytree=.8) for d in [2, 4, 6]]
        else:
            from sklearn.model_selection import ParameterSampler
            configs = list(ParameterSampler(dict(n_estimators=[250, 400, 600], max_depth=[2, 3, 4, 5, 6],
                learning_rate=[.025, .05, .08], subsample=[.7, .9, 1.], colsample_bytree=[.7, .9, 1.],
                min_child_weight=[5, 20, 50], reg_lambda=[1., 5., 20.], reg_alpha=[0., .1, 1.]),
                n_iter=budget, random_state=seed))
        estimators = [XGBClassifier(**config, scale_pos_weight=ratio if imbalance == 'weights' else 1,
                                    tree_method='hist', n_jobs=threads, random_state=seed, eval_metric='logloss') for config in configs]
    else:
        raise ValueError(name)
    for estimator in estimators:
        steps = [SimpleImputer(strategy='median', add_indicator=True, keep_empty_features=True)]
        if name == 'Logistic Regression':
            steps.append(StandardScaler())
        yield make_pipeline(*steps, estimator)


class ProbabilityModel:
    def __init__(self, estimator, columns, calibrator=None, calibration='uncalibrated'):
        self.estimator, self.columns = estimator, columns
        self.calibrator, self.calibration = calibrator, calibration

    def predict(self, frame):
        p = self.estimator.predict_proba(frame[self.columns])[:, 1]
        if self.calibration == 'sigmoid':
            return self.calibrator.predict_proba(np.clip(p, 1e-6, 1 - 1e-6).reshape(-1, 1))[:, 1]
        if self.calibration == 'isotonic':
            return self.calibrator.predict(p)
        return p


def calibrators(estimator, columns, calibration):
    p = estimator.predict_proba(calibration[columns])[:, 1]
    yield ProbabilityModel(estimator, columns)
    sigmoid = LogisticRegression(C=100, max_iter=500).fit(p.reshape(-1, 1), calibration.target)
    yield ProbabilityModel(estimator, columns, sigmoid, 'sigmoid')
    if calibration.target.sum() >= 30:
        iso = IsotonicRegression(out_of_bounds='clip').fit(p, calibration.target)
        yield ProbabilityModel(estimator, columns, iso, 'isotonic')


class Baseline:
    def __init__(self, kind, train):
        self.kind = kind
        self.global_rate = float(train.target.mean())
        self.month = train.groupby(train.date.dt.month).target.mean().to_dict()
        self.gauge_month = train.groupby(['gauge_id', train.date.dt.month]).target.mean().to_dict()
        self.rain_threshold = float(train.rain_sum_3.quantile(.95))

    def predict(self, frame):
        if self.kind == 'Persistence':
            return (frame.streamflow_observed >= frame.threshold).astype(float).to_numpy()
        if self.kind == 'Rainfall rule':
            return (frame.rain_sum_3 >= self.rain_threshold).astype(float).to_numpy()
        return np.array([self.gauge_month.get((g, m), self.month.get(m, self.global_rate))
                         for g, m in zip(frame.gauge_id, frame.date.dt.month)])


def xgboost_contributions(bundle, record):
    """Exact TreeSHAP contributions to the uncalibrated log-odds, not probability."""
    from xgboost import DMatrix
    pipe = bundle['model'].estimator
    if not isinstance(pipe[-1], XGBClassifier):
        raise ValueError('TreeSHAP helper supports XGBoost models.')
    transformed = pipe[:-1].transform(record[bundle['columns']])
    names = list(pipe[:-1].get_feature_names_out(bundle['columns']))
    matrix = DMatrix(transformed)
    values = pipe[-1].get_booster().predict(matrix, pred_contribs=True)[0]
    margin = float(pipe[-1].get_booster().predict(matrix, output_margin=True)[0])
    if not np.isclose(float(values.sum()), margin, atol=1e-4):
        raise ValueError('Contribution sum does not match model log-odds.')
    return pd.DataFrame({'feature': names, 'log_odds_contribution': values[:-1]}), float(values[-1]), margin
