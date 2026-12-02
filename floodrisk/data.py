from pathlib import Path
import numpy as np
import pandas as pd

METEO = ['prcp', 'tmin', 'tmax', 'tavg', 'rel_hum', 'sm_lvl1', 'sm_lvl2', 'sm_lvl3', 'sm_lvl4']
STATIC = ['area_km2', 'elevation_m', 'slope', 'forest_fraction', 'reservoir_index']


def validate_daily(df):
    """Validate canonical units: discharge mm/day, rain mm/day, moisture kg/m2."""
    required = {'gauge_id', 'basin_id', 'date', 'prcp', 'streamflow_observed'}
    if not required.issubset(df):
        raise ValueError(f'Missing required columns: {sorted(required - set(df))}')
    df = df.copy()
    df['date'] = pd.to_datetime(df.date, errors='raise').dt.normalize()
    df['gauge_id'] = df.gauge_id.astype(str).str.zfill(5)
    df['basin_id'] = df.basin_id.astype(str).str.zfill(2)
    if df.duplicated(['gauge_id', 'date']).any():
        raise ValueError('Duplicate gauge/date observations; resolve upstream.')
    if df.groupby('gauge_id').basin_id.nunique().gt(1).any():
        raise ValueError('A gauge cannot belong to multiple basins.')
    for col in METEO + ['streamflow_observed']:
        if col not in df:
            df[col] = np.nan
        df[col] = pd.to_numeric(df[col], errors='coerce')
        if col in ['prcp', 'streamflow_observed'] or col.startswith('sm_'):
            df.loc[df[col] < 0, col] = np.nan
        if col in ['tmin', 'tmax', 'tavg']:
            df.loc[~df[col].between(-60, 65), col] = np.nan
        if col == 'rel_hum':
            df.loc[~df[col].between(0, 100), col] = np.nan
    return df.sort_values(['gauge_id', 'date']).reset_index(drop=True)


def features(raw):
    """Past-only daily features. Reindex first so missing dates never compress lags."""
    frames = []
    for gauge, group in validate_daily(raw).groupby('gauge_id', sort=False):
        g = group.set_index('date').reindex(pd.date_range(group.date.min(), group.date.max(), freq='D'))
        g.index.name = 'date'
        g['gauge_id'] = gauge
        g['basin_id'] = group.basin_id.iloc[0]
        for col in STATIC + ['latitude', 'longitude']:
            if col in group:
                values = group[col].dropna().unique()
                if len(values) > 1:
                    raise ValueError(f'{col} must be static per gauge.')
                g[col] = values[0] if len(values) else np.nan
        # Weather only: discharge is never imputed or forward filled.
        g[METEO] = g[METEO].ffill(limit=2)
        for w in [1, 3, 7, 14, 30]:
            g[f'rain_sum_{w}'] = g.prcp.rolling(w, min_periods=w).sum()
        for w in [3, 7]:
            g[f'rain_max_{w}'] = g.prcp.rolling(w, min_periods=w).max()
        g['api'] = sum(g.prcp.shift(i) * .85**i for i in range(30))
        wet = g.prcp.gt(1)
        last_wet = pd.Series(np.where(wet, np.arange(len(g)), np.nan), index=g.index).ffill()
        g['days_since_rain'] = np.arange(len(g)) - last_wet
        for col in ['sm_lvl1', 'sm_lvl2', 'sm_lvl3', 'sm_lvl4', 'rel_hum', 'tavg']:
            for lag in [1, 3]:
                g[f'{col}_change_{lag}'] = g[col] - g[col].shift(lag)
        g['temperature_range'] = g.tmax - g.tmin
        g['flow_today'] = g.streamflow_observed
        for lag in [1, 2]:
            g[f'flow_change_{lag}'] = g.streamflow_observed - g.streamflow_observed.shift(lag)
        g['season_sin'] = np.sin(2 * np.pi * g.index.dayofyear / 365.25)
        g['season_cos'] = np.cos(2 * np.pi * g.index.dayofyear / 365.25)
        g['next_flow'] = g.streamflow_observed.shift(-1)
        # Keep the complete multi-million-row dataset practical on a laptop.
        numeric = g.select_dtypes(include=['float64']).columns
        g[numeric] = g[numeric].astype('float32')
        frames.append(g.reset_index())
    return pd.concat(frames, ignore_index=True)


def feature_columns(df, feature_set='F3'):
    columns = METEO + [c for c in df if c.startswith(('rain_sum_', 'rain_max_', 'sm_lvl')) and c not in METEO]
    columns += ['api', 'days_since_rain', 'rel_hum_change_1', 'rel_hum_change_3',
                'tavg_change_1', 'tavg_change_3', 'temperature_range', 'season_sin', 'season_cos']
    if feature_set in ['F2', 'F3', 'F4']:
        columns += [c for c in STATIC if c in df]
    if feature_set in ['F3', 'F4']:
        columns += ['flow_today', 'flow_change_1', 'flow_change_2']
        if 'flow_ratio' in df:
            columns.append('flow_ratio')
    if feature_set == 'F4':
        columns += [c for c in ['latitude', 'longitude'] if c in df]
    return list(dict.fromkeys(columns))


def load_csv(path):
    return validate_daily(pd.read_csv(Path(path), dtype={'gauge_id': str, 'basin_id': str}))
