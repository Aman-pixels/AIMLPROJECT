"""Check the full demo and make a prediction before opening the forwarded port."""
from pathlib import Path

from streamlit.testing.v1 import AppTest


def main():
    root = Path(__file__).resolve().parents[1]
    app = AppTest.from_file(root / 'app.py', default_timeout=60).run()
    if app.exception or not any(metric.label == 'Next-day risk band' for metric in app.metric):
        raise RuntimeError(f'Catchment explorer did not load: {[error.message for error in app.exception]}')
    app.sidebar.radio[0].set_value('Predict new observations').run()
    button = next((item for item in app.button if item.label == 'Predict using the real example'), None)
    if app.exception or button is None:
        raise RuntimeError('The dashboard did not load the real example prediction control.')
    button.click().run()
    if app.exception or not any('Generated 1 next-day prediction' in item.value for item in app.success):
        raise RuntimeError(f'The example prediction failed: {[error.value for error in app.error]}')
    print('FloodScope readiness verified: catchment explorer and a live next-day prediction.', flush=True)


if __name__ == '__main__':
    main()
