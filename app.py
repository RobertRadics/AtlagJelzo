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