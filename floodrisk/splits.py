import numpy as np
import pandas as pd


def label_and_split(frame, regime='R1', quantile=.95, task='onset', seed=42,
                    reference_end='1989-12-31', train_end='2009-12-31', val_end='2014-12-31',
                    val_basin=None, test_basin=None):
    """Reserve historical gauge reference observations solely for label definitions.

    No reference-period row enters model fitting or scoring. Geographic tests are
    held-out MODEL basins with historical gauge thresholds, not ungauged forecasting.
    """
    d = frame.reset_index(drop=True).copy()
    ref_end, tr_end, va_end = map(pd.Timestamp, [reference_end, train_end, val_end])
    reference = d[d.date <= ref_end]
    stats = reference.groupby('gauge_id').streamflow_observed.agg(['count', lambda s: s.quantile(quantile)])
    stats.columns = ['reference_count', 'threshold']
    stats.loc[stats.reference_count < 365, 'threshold'] = np.nan
    d['threshold'] = d.gauge_id.map(stats.threshold)
    d['flow_ratio'] = d.flow_today / d.threshold.where(d.threshold > 0)
    # Explicitly keep missing future observations unlabelled.
    d['target'] = (d.next_flow >= d.threshold).astype(int)
    d['partition'] = 'excluded'
    start = ref_end + pd.Timedelta(days=32)
    basins = sorted(d.basin_id.unique())
    if regime in ['R2', 'R3'] and len(basins) < 3:
        raise ValueError('Geographic evaluation requires at least three distinct basins.')
    test_basin = str(test_basin) if test_basin is not None else basins[-1]
    val_basin = str(val_basin) if val_basin is not None else basins[-2] if len(basins) > 1 else basins[0]
    if regime in ['R2', 'R3'] and (test_basin == val_basin or not {test_basin, val_basin}.issubset(basins)):
        raise ValueError('Validation and test basins must be distinct existing basin IDs.')
    early = d.date.between(start, tr_end)
    middle = d.date.between(tr_end + pd.Timedelta(days=32), va_end)
    late = d.date >= va_end + pd.Timedelta(days=32)
    if regime == 'R1':
        for mask, part in [(early, 'train'), (middle, 'validation'), (late, 'test')]:
            d.loc[mask, 'partition'] = part
    elif regime in ['R2', 'R3']:
        for basin_mask, part in [(~d.basin_id.isin([val_basin, test_basin]), 'train'),
                                  (d.basin_id == val_basin, 'validation'), (d.basin_id == test_basin, 'test')]:
            time = d.date >= start if regime == 'R2' else {'train': early, 'validation': middle, 'test': late}[part]
            d.loc[basin_mask & time, 'partition'] = part
    elif regime == 'R0':
        rng = np.random.default_rng(seed)
        # Whole gauge-years are random non-event blocks; event conflicts removed below.
        for _, ids in d[d.date >= start].groupby(['gauge_id', d.date.dt.year]).groups.items():
            part = rng.choice(['train', 'validation', 'test'], p=[.6, .2, .2])
            dates = d.loc[ids, 'date']
            keep = (dates >= dates.min() + pd.Timedelta(days=31)) & (dates <= dates.max() - pd.Timedelta(days=31))
            d.loc[dates.index[keep], 'partition'] = part
    else:
        raise ValueError(f'Unknown regime {regime}')
    # Events consist of high-flow target days separated by <=3 intervening days.
    # Drop an entire event if a split boundary intersects it, including onset day.
    # Mutating a pandas Arrow string column per event copies the entire column.
    # Build local NumPy arrays and assign once, keeping full-dataset work linear.
    event_ids = np.full(len(d), '', dtype=object)
    partitions = d.partition.to_numpy(dtype=object).copy()
    for gauge, g in d.groupby('gauge_id'):
        positives = g[g.target.eq(1) & g.threshold.notna() & g.next_flow.notna()]
        if positives.empty:
            continue
        event = positives.date.diff().dt.days.gt(4).cumsum()
        for number, p in positives.groupby(event):
            ids = g.index[g.date.between(p.date.min(), p.date.max())]
            event_ids[ids] = f'{gauge}:{number}'
            if len(np.unique(partitions[ids])) > 1:
                partitions[ids] = 'excluded'
    d['event_id'] = event_ids
    d['partition'] = partitions
    # A one-day label must remain inside its partition (train_end excluded).
    following_part = d.groupby('gauge_id').partition.shift(-1)
    d.loc[d.partition.ne(following_part), 'partition'] = 'excluded'
    valid = d.next_flow.notna() & d.threshold.gt(0) & d.partition.ne('excluded')
    # F1 can omit current discharge, but onset eligibility still requires it.
    if task == 'onset':
        valid &= d.streamflow_observed.notna() & (d.streamflow_observed < d.threshold)
    elif task != 'all-days':
        raise ValueError('Task must be onset or all-days.')
    return d.loc[valid].reset_index(drop=True), stats.reset_index()
