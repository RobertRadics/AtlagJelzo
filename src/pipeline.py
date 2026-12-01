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

def load_dataset(dataset_id: str | None=None) -> tuple[pd.DataFrame, dict]:
    meta = get_dataset(dataset_id)
    path = dataset_path(meta['id'])
    if not path.exists():
        raise FileNotFoundError(f'Hiányzik az adathalmaz: {path.name}. Futtasd: python -m data.generate_data')
    df = preprocessing.load_students(str(path))
    return (df, meta)

def work_group_summary(df: pd.DataFrame) -> Dict[str, Any]:

    def label(row) -> str:
        if row['dolgozik'] == 0:
            return 'nem_dolgozik'
        if row['dualis'] == 1:
            return 'dualis'
        return 'dolgozik_nem_dualis'
    tmp = df.copy()
    tmp['csoport'] = tmp.apply(label, axis=1)
    out: Dict[str, Any] = {}
    for name, part in tmp.groupby('csoport'):
        out[name] = {'n': int(len(part)), 'atlag_mean': float(part['atlag'].mean()), 'tanulasi_orak_mean': float(part['tanulasi_orak_hetente'].mean()), 'jelenleti_arany_mean': float(part['jelenleti_arany'].mean()), 'bukas_veszely_rate': float(part['bukas_veszely'].mean()), 'munkaorak_mean': float(part['munkaorak_hetente'].mean())}
    return out