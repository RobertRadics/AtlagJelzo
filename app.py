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