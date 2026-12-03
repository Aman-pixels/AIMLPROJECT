"""FloodScope: a historical next-day high-flow research dashboard."""
from pathlib import Path
from io import BytesIO
import json
import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from sklearn.calibration import calibration_curve
from sklearn.metrics import precision_recall_curve
from floodrisk.data import load_csv, features
from floodrisk.inference import FloodPredictor, UPLOAD_COLUMNS, prediction_csv
from floodrisk.models import xgboost_contributions

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title='FloodScope | Catchment Intelligence', page_icon='🌊', layout='wide')
st.markdown('''<style>
 .block-container {padding-top:4rem; max-width:1500px}
 h1,h2,h3 {letter-spacing:-.035em}
 [data-testid="stMetric"] {background:white;border:1px solid #E1E8EE;border-radius:14px;padding:18px}
 [data-testid="stSidebar"] {border-right:1px solid #E1E8EE}
 .eyebrow {font-size:.76rem;letter-spacing:.16em;font-weight:700;color:#067A70;margin-bottom:8px}
 .hero {padding:28px 30px;background:#142D44;color:white;border-radius:18px;margin-bottom:22px}
 .hero h1 {color:white;font-size:2.8rem;margin:0}
 .hero p {color:#BDD4E1;max-width:750px;margin-top:10px}
 .pill {display:inline-block;background:#E6F3EF;color:#067A70;padding:5px 12px;border-radius:20px;font-size:.8rem}
 [data-testid="stMetricLabel"] p {white-space:normal !important}
 [data-testid="stMetricValue"] {font-size:1.8rem}
 @media(max-width:850px) {
   [data-testid="stHorizontalBlock"]:has([data-testid="stMetric"]) {flex-wrap:wrap}
   [data-testid="stColumn"]:has([data-testid="stMetric"]) {flex:1 1 40%;min-width:200px}
   .hero h1 {font-size:2.2rem}
 }
 </style>''', unsafe_allow_html=True)


@st.cache_data
def dataset(path, modified):
    return load_csv(path)


@st.cache_data
def catchment_features(path, modified, gauge):
    raw = dataset(path, modified)
    return features(raw[raw.gauge_id == gauge])


@st.cache_data
def results(path, modified):
    return pd.read_csv(path)


@st.cache_resource
def bundle(path, modified):
    # Only load locally generated trusted artifacts. No uploaded pickle support.
    return joblib.load(path)


def chart(fig, height=350):
    fig.update_layout(template='plotly_white', height=height, margin=dict(l=10, r=15, t=25, b=15),
                      font=dict(family='Arial', color='#284359'), paper_bgcolor='rgba(0,0,0,0)',
                      plot_bgcolor='rgba(0,0,0,0)', legend=dict(orientation='h', y=1.12))
    st.plotly_chart(fig, width='stretch')


def show_header():
    st.markdown('<div class="eyebrow">RIVER FLOOD RISK · RESEARCH WORKSPACE</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero"><h1>Understand the river.<br>Look one day ahead.</h1><p>Explore catchment observations, next-day high-flow estimates, and the evidence behind each model.</p></div>', unsafe_allow_html=True)
    st.caption('Academic demonstration. Discharge exceedance is a high-flow proxy, not an inundation forecast. Do not use for emergency or safety decisions.')


def show_predictions(predictor, offer_example_download):
    st.subheader('Use the trained model on daily observations')
    st.write('Upload at least 30 consecutive daily records per gauge. The latest observation day in each history becomes the prediction cut-off.')
    st.caption('Required columns: gauge_id, date, prcp (mm/day), streamflow_observed (mm/day). Include tmin, tmax, tavg, rel_hum and sm_lvl1–4 for the full feature set. Use catchment means. Missing optional weather values are imputed and disclosed.')
    st.info('Use a supported gauge ID. The saved model supplies its historical threshold and physical catchment attributes. Unknown stations require verified historical data before they can be supported.')
    model_info = predictor.bundle
    st.write(f"Loaded model: **{model_info['name']} · {model_info['regime']}** · trained on {len(predictor.stations)} gauges")
    example_file = ROOT / 'models/example_observations.csv'
    st.download_button('Download CSV template', pd.DataFrame(columns=UPLOAD_COLUMNS).to_csv(index=False),
                       file_name='floodscope_observations_template.csv', mime='text/csv', on_click='ignore')
    if example_file.exists() and offer_example_download:
        st.download_button('Download real example observations', example_file.read_bytes(),
                           file_name='example_observations.csv', mime='text/csv', on_click='ignore')
    uploaded = st.file_uploader('Daily catchment observations', type=['csv'])
    flow_unit = st.selectbox('Discharge units in uploaded CSV', ['mm/day', 'm3/s'])
    use_example = st.button('Predict using the real example', disabled=not example_file.exists())
    incoming = None
    if uploaded is not None:
        try:
            data = pd.read_csv(BytesIO(uploaded.getvalue()), dtype={'gauge_id': str})
            checked = predictor.validate_history(data, flow_unit)
        except ValueError as error:
            for issue in str(error).splitlines():
                st.error(issue)
        else:
            st.caption(f'Validated {len(checked):,} daily observations across {checked.gauge_id.nunique()} gauges.')
            if st.button('Predict from validated CSV'):
                incoming = data
    if use_example:
        incoming = pd.read_csv(example_file, dtype={'gauge_id': str})
        flow_unit = 'mm/day'
    if incoming is not None:
        try:
            predicted = predictor.predict_history(incoming, flow_unit)
            st.success(f'Generated {len(predicted)} next-day prediction(s) using the fitted model.')
            st.dataframe(predicted, hide_index=True, width='stretch')
            st.download_button('Download predictions', prediction_csv(predicted, flow_unit),
                               file_name='flood_risk_predictions.csv', mime='text/csv', on_click='ignore')
            if predicted.imputed_weather_columns.str.len().gt(0).any() or predicted.imputed_model_features.str.len().gt(0).any():
                st.warning('Some weather inputs required training-median imputation. Inspect the reported columns before interpreting these predictions.')
        except ValueError as error:
            st.error(str(error))
    with st.expander('Supported gauges'):
        st.dataframe(predictor.stations.reset_index(), hide_index=True, width='stretch')


def forecast_sensitivity(model, columns, record, score):
    medians = pd.Series(model.estimator[0].statistics_, index=columns)
    groups = {'Rainfall': ('prcp', 'rain_', 'api', 'days_since'),
              'Soil moisture': ('sm_',), 'Discharge': ('flow_',)}
    rows = []
    for label, prefixes in groups.items():
        inputs = [name for name in columns if name.startswith(prefixes)]
        if inputs:
            altered = record.copy()
            altered[inputs] = medians[inputs].to_numpy()
            rows.append({'Input group': label, 'Score difference': score - float(model.predict(altered)[0])})
    return pd.DataFrame(rows)


def show_alarm_comparison(run_dir, regime, model, selected):
    path = run_dir / 'alarm_policies.csv'
    st.subheader('Detection and false alarms')
    st.caption('A false alarm is a predicted high-flow day when the recorded outcome was normal. Rates use 100 scored gauge-days.')
    if not path.exists():
        st.metric('False alarms per 100 test gauge-days', f'{100 * selected.fp / selected.n:.1f}')
        st.info('Generate the policy report to compare thresholds on this saved study.')
        return
    policies = results(str(path), path.stat().st_mtime)
    choices = policies[(policies.regime == regime) & (policies.model == model)]
    st.caption('Candidate thresholds are chosen against target recall on policy validation. The held-out test uses those thresholds unchanged.')
    chart(px.scatter(choices, x='false_alarms_per_100', y='recall', color='split', symbol='policy',
                     hover_data=['policy', 'threshold', 'detected_days', 'high_flow_days'],
                     labels={'false_alarms_per_100': 'False alarms per 100 gauge-days', 'recall': 'Recall',
                             'split': 'Data', 'policy': 'Alarm policy'}).update_yaxes(tickformat='.0%'), 350)
    st.dataframe(choices[['policy', 'split', 'threshold', 'detected_days', 'high_flow_days', 'false_alarms_per_100', 'recall']],
                 hide_index=True, width='stretch', column_config={
                     'recall': st.column_config.NumberColumn('Recall', format='percent'),
                     'false_alarms_per_100': st.column_config.NumberColumn('False alarms / 100 gauge-days', format='%.2f'),
                 })
    st.download_button('Download alarm comparison', choices.to_csv(index=False), file_name='floodscope_alarm_policies.csv',
                       mime='text/csv', on_click='ignore')


def show_basin_rotation(run_dir):
    st.subheader('Performance across held-out basins')
    path = run_dir / 'basin_rotation.csv'
    if not path.exists():
        st.info('Generate the basin rotation report to compare future years across multiple unseen model basins.')
        return
    rotation = pd.read_csv(path, dtype={'test_basin': str, 'validation_basin': str})
    completed = rotation[rotation.status == 'Complete']
    skipped = rotation[rotation.status == 'Skipped']
    st.caption('Each test basin is held out from model fitting and threshold selection. Its historical gauge thresholds still define high flow.')
    if not completed.empty:
        model = st.selectbox('Rotation model', sorted(completed.model.unique(), key=lambda name: (name != 'XGBoost', name)))
        performance = completed[completed.model == model]
        first, second, third = st.columns(3)
        first.metric('Test basins completed', f'{len(performance)} / {rotation.test_basin.nunique()}')
        second.metric('PR-AUC range', f'{performance.pr_auc.min():.3f}–{performance.pr_auc.max():.3f}')
        third.metric('Recall range', f'{performance.recall.min():.0%}–{performance.recall.max():.0%}')
        chart(px.bar(performance, x='test_basin', y=['pr_auc', 'recall', 'precision'], barmode='group',
                     labels={'test_basin': 'Test basin', 'value': 'Score', 'variable': 'Metric'}), 330)
        st.dataframe(performance[['test_basin', 'validation_basin', 'n', 'positives', 'pr_auc',
                                  'recall', 'precision', 'false_alarms_per_100']], hide_index=True, width='stretch')
    if not skipped.empty:
        st.warning('Some test basins lacked the coverage required by the study protocol.')
        st.dataframe(skipped[['test_basin', 'reason']], hide_index=True, width='stretch')
    st.download_button('Download basin rotation', rotation.to_csv(index=False), file_name='floodscope_basin_rotation.csv',
                       mime='text/csv', on_click='ignore')


st.sidebar.markdown('## 🌊 FloodScope')
st.sidebar.caption('CATCHMENT INTELLIGENCE')
artifacts = ROOT / 'artifacts'
run_folders = sorted(p.parent for p in artifacts.rglob('manifest.json')
                     if '.basin_folds' not in p.relative_to(artifacts).parts)
if not run_folders:
    st.sidebar.info('Prediction is available now. Set up a study to open the catchment explorer and evaluation pages.')
    show_header()
    show_predictions(FloodPredictor.active(ROOT), offer_example_download=True)
    st.stop()

with st.sidebar:
    page = st.radio('Workspace', ['Catchment explorer', 'Predict new observations', 'Model evaluation', 'Data & methodology'], label_visibility='collapsed')
    st.divider()
    st.markdown('**Study configuration**')
    active_path = ROOT / 'artifacts/active_model.json'
    active = json.loads(active_path.read_text()) if active_path.exists() else {}
    preferred = ROOT / active.get('run_dir', '')
    run_dir = st.selectbox('Experiment', run_folders, index=run_folders.index(preferred) if preferred in run_folders else 0,
                           format_func=lambda p: str(p.relative_to(ROOT / 'artifacts')))
    manifest = json.loads((run_dir / 'manifest.json').read_text())
    scores = results(str(run_dir / 'metrics.csv'), (run_dir / 'metrics.csv').stat().st_mtime)
    regimes = sorted(scores.regime.unique())
    preferred_regime = active.get('regime', 'R1') if run_dir == preferred else 'R1'
    regime = st.selectbox('Evaluation regime', regimes, index=regimes.index(preferred_regime) if preferred_regime in regimes else 0)
    regime_names = {'R0': 'Event-grouped random', 'R1': 'Future years', 'R2': 'Held-out basin', 'R3': 'New basin + future years'}
    st.caption(regime_names[regime])
    models = scores[scores.regime == regime].model.tolist()
    preferred_model = active.get('model', 'Random Forest') if run_dir == preferred else 'Random Forest'
    selected_model = st.selectbox('Model', models, index=models.index(preferred_model) if preferred_model in models else 0)
    st.divider()
    st.markdown('**24 hours** · Prediction horizon')
    st.caption(f"{manifest['features']} features · {manifest['task']} task · q{manifest['quantile']*100:.0f} threshold")
    st.caption('Historical research prototype\nCAMELS-IND · Peninsular India')

show_header()

data_path = Path(manifest['data'])
if not data_path.is_absolute():
    data_path = ROOT / data_path
if not data_path.exists():
    st.warning(f'Study data is missing: {data_path}. You can still make predictions with the saved model.')
    show_predictions(FloodPredictor.active(ROOT), offer_example_download=True)
    st.stop()
raw = dataset(str(data_path), data_path.stat().st_mtime)
model_path = run_dir / f'{regime}_{selected_model.replace(" ", "_")}.joblib'
b = bundle(str(model_path), model_path.stat().st_mtime)

if page == 'Catchment explorer':
    split = pd.read_parquet(run_dir / f'{regime}_split.parquet')
    test_days = split[split.partition == 'test']
    choices = sorted(test_days.gauge_id.unique())
    c1, c2, c3 = st.columns([2, 2, 2])
    names = raw.groupby('gauge_id').gauge_name.first().to_dict() if 'gauge_name' in raw else {}
    gauge = c1.selectbox('Catchment station', choices, format_func=lambda g: f'{names.get(g, g)} · {g}')
    frame = catchment_features(str(data_path), data_path.stat().st_mtime, gauge)
    available = test_days[test_days.gauge_id == gauge].date.sort_values()
    selected_date = c2.selectbox('Observation date (end of day)', available.tolist(), index=len(available)-1, format_func=lambda d: pd.Timestamp(d).strftime('%d %b %Y'))
    mode = c3.selectbox('Input mode', ['Recorded observations', 'What-if scenario'])
    recorded = frame[frame.date == selected_date].copy()
    record = recorded
    threshold = float(b['reference'].set_index('gauge_id').loc[gauge, 'threshold'])
    gauge_history = raw[(raw.gauge_id == gauge) & (raw.date <= selected_date)]
    history = gauge_history[gauge_history.date >= selected_date - pd.Timedelta(days=29)]
    forecast = st.container()
    left, right = st.columns([3, 2])
    if mode == 'What-if scenario':
        with right:
            st.subheader('What-if scenario')
            st.caption('Edit catchment-mean readings for the observation day. The model recomputes its features using the recorded past.')
            with st.form('scenario'):
                rain = st.number_input('Day-t rainfall (mm/day)', min_value=0.,
                                       value=float(record.prcp.iloc[0]) if pd.notna(record.prcp.iloc[0]) else None)
                flow = st.number_input('Day-t discharge (mm/day)', min_value=0.,
                                       value=float(record.streamflow_observed.iloc[0]) if pd.notna(record.streamflow_observed.iloc[0]) else None,
                                       format='%.3f')
                moisture = st.number_input('Layer 1 soil moisture (kg/m²)', min_value=0.,
                                           value=float(record.sm_lvl1.iloc[0]) if pd.notna(record.sm_lvl1.iloc[0]) else None)
                submitted = st.form_submit_button('Evaluate scenario', type='primary')
            if submitted and all(value is not None for value in (rain, flow, moisture)):
                scenario = gauge_history.copy()
                scenario.loc[scenario.date == selected_date, ['prcp', 'streamflow_observed', 'sm_lvl1']] = [rain, flow, moisture]
                record = features(scenario).tail(1)
            elif submitted:
                st.error('Enter rainfall, discharge and soil moisture to evaluate the scenario.')
    eligible = manifest['task'] != 'onset' or record.streamflow_observed.iloc[0] < threshold
    record['threshold'] = threshold
    record['flow_ratio'] = record.flow_today.astype('float64') / threshold
    p = float(b['model'].predict(record)[0])
    risk = 'Low' if p < b['threshold'] else 'Medium' if p < b['high_threshold'] else 'High'
    with forecast:
        forecast_date = (selected_date + pd.Timedelta(days=1)).strftime('%d %b %Y')
        forecast_source = 'Recorded observations' if record is recorded else 'What-if scenario'
        st.subheader(f'Forecast for {forecast_date}')
        st.caption(f'{forecast_source} · {selected_model}')
        m1, m2, m3, m4 = st.columns(4)
        m1.metric('Next-day risk band', risk if eligible else 'Outside onset scope')
        m2.metric('Exceedance probability', f'{p:.1%}' if b['probability_ok'] and eligible else 'Withheld')
        m3.metric('Historical threshold', f'{threshold:.2f} mm/day')
        m4.metric('Day-t discharge', f'{record.streamflow_observed.iloc[0]:.2f} mm/day')
        if not eligible:
            st.warning('The onset model abstains when current discharge already meets the high-flow threshold.')
        elif not b['probability_ok']:
            st.info('Probability is withheld because validation Brier score did not beat constant training prevalence.')
        if record is not recorded and eligible and b['probability_ok']:
            recorded['threshold'] = threshold
            recorded['flow_ratio'] = recorded.flow_today.astype('float64') / threshold
            if manifest['task'] != 'onset' or recorded.flow_today.iloc[0] < threshold:
                original_score = float(b['model'].predict(recorded)[0])
                st.caption(f'Recorded-input probability: {original_score:.1%}. Scenario change: {(p - original_score) * 100:+.1f} percentage points.')
    with left:
        st.subheader('Recorded conditions · last 30 days')
        f = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.10, row_heights=[.4, .6])
        f.add_trace(go.Bar(x=history.date, y=history.prcp, name='Rainfall · mm/day', marker_color='#98C8CE'), row=1, col=1)
        f.add_trace(go.Scatter(x=history.date, y=history.streamflow_observed, name='Discharge · mm/day', line=dict(color='#067A70', width=2.5)), row=2, col=1)
        f.add_hline(y=threshold, line_dash='dash', line_color='#C17630', row=2, col=1)
        chart(f, 420)
        st.caption('Recorded history remains unchanged in scenario mode. Dashed line: historical reference high-flow threshold.')
        chart(px.line(history, x='date', y=['sm_lvl1', 'sm_lvl2'], labels={'value': 'Soil moisture · kg/m²', 'variable': 'Layer'}), 220)
    with right:
        if selected_model == 'XGBoost' and eligible:
            st.subheader('Top forecast factors')
            contributions, _, _ = xgboost_contributions(b, record)
            top = contributions.loc[contributions.log_odds_contribution.abs().nlargest(6).index].sort_values('log_odds_contribution')
            top['input'] = top.feature.str.replace('_', ' ', regex=False)
            chart(px.bar(top, x='log_odds_contribution', y='input', orientation='h',
                         color=top.log_odds_contribution.gt(0).map({True: 'Raises score', False: 'Lowers score'}),
                         color_discrete_map={'Raises score': '#C17630', 'Lowers score': '#067A70'},
                         labels={'log_odds_contribution': 'TreeSHAP contribution to raw log-odds', 'input': '', 'color': ''}), 300)
            st.caption('These contributions explain the uncalibrated model score. The displayed probability is computed after calibration.')
        elif eligible and hasattr(b['model'], 'estimator'):
            st.subheader('Forecast sensitivity')
            st.caption('Score change when an input group is replaced with its training medians.')
            st.dataframe(forecast_sensitivity(b['model'], b['columns'], record, p), hide_index=True, width='stretch')
        st.subheader('Station overview')
        station = raw[raw.gauge_id == gauge].iloc[0]
        st.write(f"**{station.get('gauge_name', gauge)}**")
        st.write(f"{station.get('basin_name', station.basin_id)} basin")
        if 'latitude' in raw and pd.notna(station.latitude):
            st.map(pd.DataFrame({'latitude': [station.latitude], 'longitude': [station.longitude]}), zoom=5, height=220)
        st.caption(f"Catchment area: {station.get('area_km2', float('nan')):,.0f} km²")
        st.caption('Soil moisture and humidity are reanalysis estimates. Daily product availability at the prediction cut-off is an unverified operational assumption.')
    st.subheader('What the model uses')
    importance_path = run_dir / f'{regime}_{selected_model.replace(" ", "_")}_importance.csv'
    if importance_path.exists():
        importance = pd.read_csv(importance_path).head(10).sort_values('importance')
        chart(px.bar(importance, x='importance', y='feature', orientation='h', color_discrete_sequence=['#067A70'],
                     labels={'importance': 'Validation PR-AUC decrease'}), 340)
    else:
        if hasattr(b['model'], 'estimator'):
            estimator = b['model'].estimator
            if hasattr(estimator[-1], 'feature_importances_'):
                importance = pd.DataFrame({'feature': estimator[:-1].get_feature_names_out(b['columns']),
                    'importance': estimator[-1].feature_importances_}).nlargest(12, 'importance').sort_values('importance')
                chart(px.bar(importance, x='importance', y='feature', orientation='h', color_discrete_sequence=['#067A70'],
                             labels={'importance': 'Training tree feature importance'}), 350)
                st.caption('Training tree importance shows association in the fitted model. It is not a causal explanation or a validation permutation score.')
        else:
            st.info('This baseline follows its documented rule. See Data & methodology for its definition.')
    with st.expander('Inspect input values and model policy'):
        st.dataframe(record[[c for c in b['columns'] if c in record]].T.rename(columns={record.index[0]: 'value'}), width='stretch')
        st.json({'alarm_threshold': b['threshold'], 'high_band_start': b['high_threshold'], 'calibration': getattr(b['model'], 'calibration', 'baseline'), 'policy_metrics': b['policy_metrics']})

    model_card_path = ROOT / 'models/model_card.json'
    if model_card_path.exists() and run_dir == preferred:
        with st.expander('Training record and saved model'):
            st.json(json.loads(model_card_path.read_text()))

elif page == 'Predict new observations':
    station_cols = ['gauge_id', 'basin_id'] + [c for c in ['area_km2', 'elevation_m', 'slope', 'latitude', 'longitude', 'gauge_name', 'basin_name'] if c in raw]
    station_file = run_dir / 'inference_stations.csv'
    if not station_file.exists():
        raw[station_cols].drop_duplicates('gauge_id').to_csv(station_file, index=False)
    show_predictions(FloodPredictor(model_path, station_file), offer_example_download=run_dir == preferred)

elif page == 'Model evaluation':
    st.subheader('Performance under honest holdouts')
    st.caption('All numbers below are measured on historical held-out data. PR-AUC is average precision. Model selection uses validation data only.')
    selected = scores[(scores.regime == regime) & (scores.model == selected_model)].iloc[0]
    cols = st.columns(4)
    for col, key, label in zip(cols, ['pr_auc', 'recall', 'precision', 'brier'], ['PR-AUC', 'Recall', 'Precision', 'Brier score ↓']):
        col.metric(label, f'{selected[key]:.3f}')
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        'Model comparison', 'Calibration & errors', 'Alarm trade-off', 'Generalisation gaps', 'Basin rotation',
    ])
    with tab1:
        subset = scores[scores.regime == regime]
        chart(px.bar(subset, x='model', y=['pr_auc', 'recall', 'precision'], barmode='group', color_discrete_sequence=['#067A70', '#76B7BD', '#C99A59'], labels={'value': 'Score', 'model': '', 'variable': 'Metric'}), 370)
        st.dataframe(subset.drop(columns=['regime', 'tuning_pr_auc']), hide_index=True, width='stretch')
        st.download_button('Download all metrics', scores.to_csv(index=False), file_name='floodscope_metrics.csv', mime='text/csv')
        inventory = pd.read_csv(run_dir / 'split_inventory.csv')
        with st.expander('Split sizes and positive counts'):
            st.dataframe(inventory[inventory.regime == regime], hide_index=True, width='stretch')
    with tab2:
        predictions = pd.read_parquet(run_dir / 'predictions.parquet')
        pred = predictions[(predictions.regime == regime) & (predictions.model == selected_model)]
        a, c = st.columns(2)
        with a:
            fraction, mean = calibration_curve(pred.target, pred.probability, n_bins=10, strategy='quantile')
            f = go.Figure(go.Scatter(x=mean, y=fraction, mode='markers+lines', name='Observed'))
            f.add_trace(go.Scatter(x=[0, 1], y=[0, 1], line=dict(dash='dash', color='#98A8B8'), name='Ideal'))
            f.update_xaxes(title='Mean predicted probability'); f.update_yaxes(title='Observed fraction')
            chart(f)
        with c:
            cm = [[int(selected.tn), int(selected.fp)], [int(selected.fn), int(selected.tp)]]
            chart(px.imshow(cm, x=['Predicted normal', 'Predicted high flow'], y=['Actual normal', 'Actual high flow'], text_auto=True, color_continuous_scale=['#F0F5F6', '#067A70']))
        precision, recall, _ = precision_recall_curve(pred.target, pred.probability)
        chart(px.line(x=recall, y=precision, labels={'x': 'Recall', 'y': 'Precision'}), 280)
        intervals = json.loads((run_dir / 'confidence_intervals.json').read_text())
        interval = next(x for x in intervals if x['model'] == selected_model and x['regime'] == regime)
        st.write('95% basin/year bootstrap intervals', interval)
        st.caption('A single held-out basin cannot estimate uncertainty across new basins. Its interval reflects sampled years within that basin.')
        breakdown = pd.read_csv(run_dir / 'breakdown.csv')
        st.dataframe(breakdown[(breakdown.regime == regime) & (breakdown.model == selected_model)], hide_index=True, width='stretch')
        misses = pred[(pred.target == 1) & (pred.probability < pred.decision_threshold)]
        with st.expander(f'Missed high-flow examples · {len(misses):,}'):
            st.dataframe(misses, hide_index=True, width='stretch')
    with tab3:
        show_alarm_comparison(run_dir, regime, selected_model, selected)
    with tab4:
        paired = scores[(scores.model == selected_model) & scores.regime.isin(['R1', 'R3'])]
        if len(paired) == 2:
            st.subheader(f'Later years versus later years in a new basin · {selected_model}')
            st.dataframe(paired[['regime', 'n', 'positives', 'pr_auc', 'recall', 'precision']],
                         hide_index=True, width='stretch')
        pivot = scores.pivot(index='model', columns='regime', values='pr_auc')
        st.dataframe(pivot, width='stretch')
        if 'R0' in pivot:
            gaps = pd.DataFrame({r: pivot.R0 - pivot[r] for r in pivot if r != 'R0'})
            chart(px.bar(gaps, barmode='group', labels={'value': 'PR-AUC optimism gap · R0 − holdout', 'model': '', 'variable': 'Holdout'}))
        st.caption('Regimes score different populations. Gaps describe this study design and are not paired causal estimates of leakage.')
    with tab5:
        show_basin_rotation(run_dir)

else:
    st.subheader('A reproducible evaluation study')
    a, c, e = st.columns(3)
    a.metric('Gauges in this run', raw.gauge_id.nunique())
    c.metric('Daily observations', f'{len(raw):,}')
    e.metric('Basins represented', raw.basin_id.nunique())
    st.markdown('''**Prediction task.** At the end of observation day t, estimate whether discharge on t+1 meets the historical gauge-specific 95th (or 99th) percentile. The primary onset task includes only days below that threshold at t.

**Threshold reference.** Records from 1980–1989 are reserved solely to define gauge thresholds. Model fitting and scoring start in 1990. Held-out basins therefore have historical gauge information for defining the outcome; this is not a truly ungauged test.

**Evaluation.** R0 randomly assigns whole gauge-year blocks and removes events crossing partitions. R1 tests later years. R2 holds out a complete test basin and a separate validation basin. R3 combines unseen basins with later years. Boundaries have at least 31 days of separation. Basins are selected explicitly, never using model performance.

**Models.** Logistic Regression, Decision Tree, Random Forest and XGBoost compete with gauge-month climatology (month fallback for unseen gauges), discharge persistence and a 3-day rainfall threshold. Persistence is expected to fail on the onset task by construction.

**Selection and calibration.** Candidate configurations are ranked by PR-AUC on a blocked validation subset; the run manifest records the search budget. A separate subset fits sigmoid and, when enough positives exist, isotonic calibration. The final validation block selects calibration using Brier score and fixes thresholds for 80% and 50% target recall. Realised test recall may differ. Imputation, scaling and resampling use training data only.

**Feature audit.** Only current and past observations, rolling accumulations, changes, seasonality and whitelisted physical attributes enter models. No future flow, identifiers, climate signatures, hydrological signatures or model-predicted flow enters the feature matrix. Coordinates are limited to F4 and rejected for geographic runs. Land-cover composites and reservoir histories are excluded until their historical validity is established.

**Scope.** This is a runnable initial study using a coverage-selected subset. Broader multi-basin folds, repeated seeds, exhaustive ablations, SHAP, literature verification and operational data latency checks remain research extensions. No novelty or operational forecast skill is claimed.''')
    st.link_button('CAMELS-IND v2.2 · official dataset', 'https://zenodo.org/records/14999580')
    st.link_button('Read the dataset paper', 'https://doi.org/10.5194/essd-17-461-2025')
    with st.expander('Provenance and reproducibility'):
        st.json(manifest)
        provenance = data_path.parent / 'provenance.json'
        if provenance.exists():
            st.json(json.loads(provenance.read_text()))
    st.subheader('Coverage and missingness')
    st.dataframe(pd.read_csv(run_dir / 'coverage.csv'), hide_index=True, width='stretch')
    st.dataframe(pd.read_csv(run_dir / 'missingness.csv'), hide_index=True, width='stretch')

st.divider()
st.caption('FloodScope · AIML mini project · CAMELS-IND / IMD / IMDAA / India-WRIS · High-flow research, 24 hours ahead')
