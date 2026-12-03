from pathlib import Path
import json
import shutil
import pytest
from streamlit.testing.v1 import AppTest


def test_fresh_checkout_predicts_with_bundled_model(tmp_path):
    root = Path(__file__).resolve().parents[1]
    app_file = tmp_path / 'app.py'
    shutil.copyfile(root / 'app.py', app_file)
    shutil.copytree(root / 'models', tmp_path / 'models')
    app = AppTest.from_file(app_file, default_timeout=30).run()
    assert not app.exception
    assert any('trained on 144 gauges' in item.value for item in app.markdown)
    next(button for button in app.button if button.label == 'Predict using the real example').click().run()
    assert not app.exception
    assert any('Generated 1 next-day prediction' in item.value for item in app.success)


@pytest.mark.skipif(not Path('artifacts/study/manifest.json').exists(), reason='Run the study first')
def test_dashboard_pages_and_scenario():
    app = AppTest.from_file(Path(__file__).resolve().parents[1] / 'app.py', default_timeout=120).run()
    assert not app.exception
    next(s for s in app.sidebar.selectbox if s.label == 'Experiment').set_value(Path(__file__).resolve().parents[1] / 'artifacts/study').run()
    assert not app.exception
    app.sidebar.radio[0].set_value('Model evaluation').run()
    assert not app.exception
    app.sidebar.radio[0].set_value('Data & methodology').run()
    assert not app.exception
    app.sidebar.radio[0].set_value('Catchment explorer').run()
    assert not app.exception
    # The main content selectboxes follow station and date.
    mode = next(s for s in app.selectbox if s.label == 'Input mode')
    mode.set_value('What-if scenario').run()
    assert not app.exception
    app.button[0].click().run()
    assert not app.exception
    # Every baseline and model must support the same recorded-day prediction UI.
    mode = next(s for s in app.selectbox if s.label == 'Input mode')
    mode.set_value('Recorded observations').run()
    for regime in ['R0', 'R1', 'R2', 'R3']:
        next(s for s in app.sidebar.selectbox if s.label == 'Evaluation regime').set_value(regime).run()
        assert not app.exception
    for model in ['Climatology', 'Persistence', 'Rainfall rule', 'Logistic Regression', 'Decision Tree', 'Random Forest', 'XGBoost']:
        next(s for s in app.sidebar.selectbox if s.label == 'Model').set_value(model).run()
        assert not app.exception


@pytest.mark.skipif(not Path('artifacts/active_model.json').exists(), reason='Activate the full model first')
def test_activated_model_predicts_new_observations():
    root = Path(__file__).resolve().parents[1]
    active = json.loads((root / 'artifacts/active_model.json').read_text())
    app = AppTest.from_file(root / 'app.py', default_timeout=120).run()
    assert not app.exception
    assert next(s for s in app.sidebar.selectbox if s.label == 'Model').value == active['model']
    assert next(s for s in app.sidebar.selectbox if s.label == 'Evaluation regime').value == active['regime']
    app.sidebar.radio[0].set_value('Predict new observations').run()
    assert not app.exception
    next(b for b in app.button if b.label == 'Predict using the real example').click().run()
    assert not app.exception
    assert any('Generated 1 next-day prediction' in s.value for s in app.success)
