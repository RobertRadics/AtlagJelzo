from __future__ import annotations
import sys
import threading
import time
import traceback
import webbrowser
from pathlib import Path
from flask import Flask, jsonify, render_template, request, send_from_directory
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from src.datasets import list_datasets
from src.labels import CHART_CATALOG
from src.pipeline import load_predictors, predict_student, run_full_analysis
from src.preprocessing import SZAKOK
RESULTS_DIR = ROOT / 'results'
HOST = '127.0.0.1'
PORT = 5000
URL = f'http://{HOST}:{PORT}'

def _available_charts():
    if not RESULTS_DIR.exists():
        return []
    available = {p.name for p in RESULTS_DIR.glob('*.png')}
    return [c for c in CHART_CATALOG if c['file'] in available]
app = Flask(__name__, template_folder=str(ROOT / 'templates'), static_folder=str(ROOT / 'static'))

@app.get('/')
def index():
    return render_template('index.html', szakok=SZAKOK, datasets=list_datasets())

@app.get('/api/status')
def api_status():
    models_ok = load_predictors() is not None
    charts = _available_charts()
    summary = None
    summary_path = RESULTS_DIR / 'osszefoglalo.json'
    if summary_path.exists():
        import json
        summary = json.loads(summary_path.read_text(encoding='utf-8'))
    return jsonify({'models_ready': models_ok, 'charts': charts, 'summary': summary, 'datasets': list_datasets()})
@app.post('/api/analyze')
def api_analyze():
    payload = request.get_json(silent=True) or {}
    dataset_id = payload.get('dataset_id')
    try:
        result = run_full_analysis(dataset_id=dataset_id)
        return jsonify({'ok': True, 'logs': result['logs'], 'summary': result['summary'], 'charts': result.get('charts') or _available_charts()})
    except Exception as exc:
        return (jsonify({'ok': False, 'error': str(exc), 'trace': traceback.format_exc()}), 500)

@app.post('/api/predict')
def api_predict():
    payload = request.get_json(silent=True) or {}
    if load_predictors() is None:
        return (jsonify({'ok': False, 'error': 'Nincsenek betanított modellek. Először futtasd az elemzést.'}), 400)
    try:
        pred = predict_student(payload)
        return jsonify({'ok': True, 'prediction': pred})
    except Exception as exc:
        return (jsonify({'ok': False, 'error': str(exc)}), 400)

@app.get('/results/<path:filename>')
def results_file(filename: str):
    return send_from_directory(RESULTS_DIR, filename)

def _open_browser() -> None:
    time.sleep(1.2)
    webbrowser.open(URL)

def main() -> None:
    print('=' * 50)
    print('Tanulmányi eredmények – grafikus app')
    print(f'Böngésző: {URL}')
    print('kilépés: Ctrl+C')
    print('=' * 50)
    threading.Thread(target=_open_browser, daemon=True).start()
    app.run(host=HOST, port=PORT, debug=False, use_reloader=False)
if __name__ == '__main__':
    main()
