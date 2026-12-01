from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Dict, Optional
import joblib
import pandas as pd
from src import classification, clustering, correlation, preprocessing, regression, visualization
from src.datasets import DEFAULT_DATASET_ID, dataset_path, get_dataset
from src.labels import CHART_CATALOG, hu_feature, hu_model
from src.stress import estimate_stress, stress_explanation
ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / 'results'
MODELS_DIR = RESULTS_DIR / 'models'