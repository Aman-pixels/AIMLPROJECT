"""Convert the official CAMELS-IND v2.2 archive to the documented study schema."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import urllib.request
import zipfile
import numpy as np
import pandas as pd

URL = 'https://zenodo.org/records/14999580/files/CAMELS_IND_Catchments_Streamflow_Sufficient.zip?download=1'
EXPECTED_MD5 = '3993c25ba7d7b86df0541de91e094f39'


def verify_archive(path):
    digest = hashlib.md5(path.read_bytes()).hexdigest()
    if digest != EXPECTED_MD5:
        raise ValueError(f'Archive checksum mismatch: {digest}')
    return digest


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--archive', default='data/raw/camels_ind_v2.2.zip')
    p.add_argument('--output', default='data/processed/study.csv')
    p.add_argument('--per-basin', type=int, default=2, help='0 selects all eligible gauges')
    p.add_argument('--basins', nargs='+', default=['03', '04', '05', '08', '17'])
    p.add_argument('--all-basins', action='store_true', help='Use every basin with eligible gauges')
    args = p.parse_args()
    archive = Path(args.archive)
    archive.parent.mkdir(parents=True, exist_ok=True)
    if archive.exists():
        digest = verify_archive(archive)
    else:
        print('Downloading official CAMELS-IND v2.2 archive...', flush=True)
        with TemporaryDirectory(dir=archive.parent) as temporary_directory:
            downloaded = Path(temporary_directory) / archive.name
            urllib.request.urlretrieve(URL, downloaded)
            digest = verify_archive(downloaded)
            downloaded.replace(archive)
    with zipfile.ZipFile(archive) as z:
        topo = pd.read_csv(z.open('attributes_csv/camels_ind_topo.csv'))
        names = pd.read_csv(z.open('attributes_csv/camels_ind_name.csv'))
        metadata = topo.merge(names, on='gauge_id')
        flow = pd.read_csv(z.open('streamflow_timeseries/streamflow_observed.csv'))
        dates = pd.to_datetime(flow[['year', 'month', 'day']])
        eligibility = []
        for gauge in metadata.gauge_id:
            series = flow[str(gauge)].where(flow[str(gauge)] >= 0)
            counts = [int(series[dates.between(a, b)].count()) for a, b in
                      [('1980-01-01', '1989-12-31'), ('1990-01-01', '2009-12-31'),
                       ('2010-01-01', '2014-12-31'), ('2015-01-01', '2020-12-31')]]
            eligibility.append(dict(gauge_id=gauge, basin_id=str(gauge).zfill(5)[:2],
                                    reference=counts[0], train=counts[1], validation=counts[2], test=counts[3],
                                    total=int(series.count())))
        eligible = pd.DataFrame(eligibility)
        eligible['eligible'] = (eligible.reference >= 365) & (eligible.train >= 1000) & (eligible.validation >= 700) & (eligible.test >= 700)
        chosen = eligible[eligible.eligible & (True if args.all_basins else eligible.basin_id.isin(args.basins))].sort_values(['basin_id', 'total', 'gauge_id'], ascending=[True, False, True])
        if args.per_basin:
            chosen = chosen.groupby('basin_id').head(args.per_basin)
        if chosen.basin_id.nunique() < 3:
            raise ValueError('Insufficient eligible basins for geographic experiments.')
        frames = []
        for row in chosen.itertuples():
            gauge = str(row.gauge_id).zfill(5)
            print(f'Preparing gauge {gauge}', flush=True)
            weather = pd.read_csv(z.open(f'catchment_mean_forcings/{gauge}.csv'))
            weather.columns = [c.split('(')[0].strip() for c in weather.columns]
            weather['date'] = pd.to_datetime(weather[['year', 'month', 'day']])
            weather['gauge_id'], weather['basin_id'] = gauge, row.basin_id
            meta = metadata[metadata.gauge_id == row.gauge_id].iloc[0]
            area = float(meta.ghi_area)
            if not np.isfinite(area) or area <= 0:
                raise ValueError(f'Invalid GHI catchment area for {gauge}')
            discharge = pd.DataFrame({'date': dates, 'streamflow_observed': flow[str(row.gauge_id)] * 86.4 / area})
            weather = weather.merge(discharge, on='date', validate='one_to_one')
            for col, value in dict(area_km2=area, elevation_m=meta.elev_mean, slope=meta.slope_mean,
                                   latitude=meta.ghi_lat, longitude=meta.ghi_lon, gauge_name=meta.cwc_site_name,
                                   basin_name=meta.river_basin).items():
                weather[col] = value
            # Land-cover composites and reservoir histories deliberately not imported:
            # their reference periods overlap test years or change over time.
            columns = ['gauge_id', 'basin_id', 'date', 'prcp', 'tmin', 'tmax', 'tavg', 'rel_hum',
                       'sm_lvl1', 'sm_lvl2', 'sm_lvl3', 'sm_lvl4', 'streamflow_observed',
                       'area_km2', 'elevation_m', 'slope', 'latitude', 'longitude', 'gauge_name', 'basin_name']
            frames.append(weather[columns])
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        result = pd.concat(frames, ignore_index=True)
        result.to_csv(out, index=False)
        eligible.to_csv(out.parent / 'gauge_eligibility.csv', index=False)
        manifest = dict(source=URL, record='https://zenodo.org/records/14999580', version='2.2',
                        retrieved_at=pd.Timestamp.now(tz='UTC').isoformat(), md5=digest,
                        gauges=[str(g).zfill(5) for g in chosen.gauge_id], rows=len(result),
                        selection='Coverage only, no outcome-based selection; highest coverage per requested basin',
                        flow_units='Converted m3/s to mm/day using Q * 86.4 / GHI area_km2',
                        terms='Academic/research use; cite CAMELS-IND paper and original providers. No explicit machine-readable license verified.',
                        excluded='Hydrological/climate signatures, modelled streamflow, land-cover composites, reservoir histories',
                        citation='Mangukiya et al. (2025), ESSD 17, 461-491. doi:10.5194/essd-17-461-2025')
        (out.parent / 'provenance.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        (out.parent / 'provider_disclaimer.txt').write_bytes(z.read('Disclaimer.txt'))
        print(f'Saved {len(result):,} rows / {len(chosen)} gauges to {out}')


if __name__ == '__main__':
    main()
