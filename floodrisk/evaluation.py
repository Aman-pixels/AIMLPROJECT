import numpy as np
import pandas as pd
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             confusion_matrix, f1_score, precision_score, recall_score,
                             precision_recall_curve)


def operating_threshold(y, p, recall_target=.8):
    if np.unique(y).size < 2:
        raise ValueError('Operating-point validation requires both classes.')
    precision, recall, thresholds = precision_recall_curve(y, p)
    eligible = np.flatnonzero(recall[:-1] >= recall_target)
    # Maximise precision subject to recall; highest threshold breaks ties.
    best = max(eligible, key=lambda i: (precision[i], thresholds[i]))
    return float(thresholds[best])


def metrics(y, p, threshold):
    y, p = np.asarray(y), np.asarray(p)
    pred = p >= threshold
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=[0, 1]).ravel()
    return dict(n=len(y), positives=int(y.sum()), prevalence=float(y.mean()),
                accuracy=accuracy_score(y, pred), precision=precision_score(y, pred, zero_division=0),
                recall=recall_score(y, pred, zero_division=0),
                fnr=float(fn / (fn + tp)) if fn + tp else None,
                f1=f1_score(y, pred, zero_division=0), macro_f1=f1_score(y, pred, average='macro', zero_division=0),
                pr_auc=float(average_precision_score(y, p)) if y.sum() and y.sum() < len(y) else None,
                brier=float(brier_score_loss(y, p)), tn=int(tn), fp=int(fp), fn=int(fn), tp=int(tp))


def block_intervals(frame, repeats=200, seed=42):
    """Hierarchical bootstrap: basins, then years within sampled basins; never rows."""
    rng = np.random.default_rng(seed)
    blocks = {(b, yr): g for (b, yr), g in frame.groupby(['basin_id', frame.date.dt.year])}
    basins = frame.basin_id.unique()
    values = {'recall': [], 'pr_auc': []}
    for _ in range(repeats):
        sample = []
        for b in rng.choice(basins, len(basins), replace=True):
            years = sorted(yr for bb, yr in blocks if bb == b)
            sample.extend(blocks[(b, yr)] for yr in rng.choice(years, len(years), replace=True))
        s = pd.concat(sample)
        if s.target.nunique() < 2:
            continue
        values['recall'].append(recall_score(s.target, s.probability >= s.decision_threshold, zero_division=0))
        values['pr_auc'].append(average_precision_score(s.target, s.probability))
    return {k: [float(x) for x in np.quantile(v, [.025, .975])] if v else None for k, v in values.items()}
