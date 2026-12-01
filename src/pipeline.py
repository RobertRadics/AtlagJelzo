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

def _run_correlation_step(df: pd.DataFrame, logs: list[str]) -> Dict[str, Any]:
    corr_summary = correlation.summarize_correlations(df)
    visualization.plot_correlation_heatmap(corr_summary['pearson'], RESULTS_DIR / '01_korrelacio_heatmap.png')
    visualization.plot_target_distributions(df, RESULTS_DIR / '02_celvaltozok_eloszlas.png')
    visualization.plot_study_hours_vs_avg(df, RESULTS_DIR / '03_tanulasi_orak_vs_atlag.png')
    visualization.plot_work_dual_analysis(df, RESULTS_DIR / '13_munka_dualis_atlag.png')
    visualization.plot_attendance_by_dual(df, RESULTS_DIR / '14_jelenlet_dualis.png')
    logs.append('2) Mi függ össze legjobban az átlaggal?')
    for name, value in corr_summary['top_pearson_atlag'][:5]:
        irany = 'pozitív' if value >= 0 else 'negatív'
        logs.append(f'   • {hu_feature(name)}: {value:+.2f} ({irany} kapcsolat)')
    return corr_summary


def _run_regression_step(df: pd.DataFrame, logs: list[str]):
    reg_data = preprocessing.prepare_regression(df)
    reg_results = regression.train_and_evaluate(reg_data)
    best_reg = reg_results['_best']['name']
    logs.append(
        f"3) Átlag előrejelzése: legjobb modell a {hu_model(best_reg)} "
        f"(magyarázóerő: {reg_results['_best']['r2']:.2f})"
    )
    visualization.plot_regression_comparison(reg_results, RESULTS_DIR / '04_regresszio_osszehasonlitas.png')
    visualization.plot_predicted_vs_actual(
        reg_data.y_test,
        reg_results[best_reg]['predictions'],
        best_reg,
        RESULTS_DIR / '05_regresszio_pred_vs_actual.png',
    )
    if reg_results[best_reg]['feature_importance']:
        visualization.plot_feature_importance(
            reg_results[best_reg]['feature_importance'],
            f'Mi befolyásolja leginkább az átlagot?\n({hu_model(best_reg)})',
            RESULTS_DIR / '06_regresszio_feature_importance.png',
        )
    return reg_data, reg_results, best_reg