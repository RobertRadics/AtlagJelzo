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

def _run_classification_step(df: pd.DataFrame, logs: list[str]):
    clf_data = preprocessing.prepare_classification(df)
    clf_results = classification.train_and_evaluate(clf_data)
    best_clf = clf_results['_best']['name']
    logs.append(
        f"4) Bukásveszély felismerése: legjobb a {hu_model(best_clf)} "
        f"(F1: {clf_results['_best']['f1']:.2f})"
    )
    visualization.plot_classification_comparison(clf_results, RESULTS_DIR / '07_osztalyozas_osszehasonlitas.png')
    visualization.plot_confusion_and_roc(
        clf_data.y_test,
        clf_results[best_clf]['predictions'],
        clf_results[best_clf]['probabilities'],
        best_clf,
        RESULTS_DIR / '08_confusion_matrix.png',
        RESULTS_DIR / '09_roc_gorbe.png',
    )
    if clf_results[best_clf]['feature_importance']:
        visualization.plot_feature_importance(
            clf_results[best_clf]['feature_importance'],
            f'Mi jelzi leginkább a bukásveszélyt?\n({hu_model(best_clf)})',
            RESULTS_DIR / '10_osztalyozas_feature_importance.png',
        )
    return clf_data, clf_results, best_clf


def _run_clustering_step(df: pd.DataFrame, logs: list[str]) -> Dict[str, Any]:
    cluster_results = clustering.run_clustering(df)
    logs.append(
        f"5) Hallgatói csoportok: {cluster_results['k']} csoport "
        f"(elkülönülés: {cluster_results['silhouette']:.2f})"
    )
    visualization.plot_elbow_silhouette(cluster_results['search'], RESULTS_DIR / '11_klaszter_k_valasztas.png')
    visualization.plot_clusters_pca(
        cluster_results['pca_coords'],
        cluster_results['labels'],
        RESULTS_DIR / '12_klaszterek_pca.png',
    )
    cluster_results['cluster_summary'].to_csv(RESULTS_DIR / 'klaszter_profilok.csv', encoding='utf-8')
    return cluster_results

def _run_work_summary_step(df: pd.DataFrame, logs: list[str]) -> Dict[str, Any]:
    work_summary = work_group_summary(df)
    name_map = {
        'nem_dolgozik': 'Nem dolgozik',
        'dualis': 'Duális',
        'dolgozik_nem_dualis': 'Dolgozik, nem duális',
    }
    logs.append('6) Munka / duális röviden:')
    for key, stats in work_summary.items():
        logs.append(
            f"   • {name_map.get(key, key)}: {stats['n']} fő, "
            f"átlag {stats['atlag_mean']:.2f}, "
            f"tanulás {stats['tanulasi_orak_mean']:.1f} óra/hét, "
            f"jelenlét {stats['jelenleti_arany_mean']:.0%}"
        )
    return work_summary


def _save_analysis_outputs(
    meta: dict,
    df: pd.DataFrame,
    corr_summary: Dict[str, Any],
    reg_data,
    reg_results,
    best_reg: str,
    clf_data,
    clf_results,
    best_clf: str,
    cluster_results: Dict[str, Any],
    work_summary: Dict[str, Any],
) -> tuple[list, dict]:
    available = {p.name for p in RESULTS_DIR.glob('*.png')}
    charts = [c for c in CHART_CATALOG if c['file'] in available]
    with (RESULTS_DIR / 'abra_katalogus.json').open('w', encoding='utf-8') as f:
        json.dump(charts, f, ensure_ascii=False, indent=2)

    joblib.dump(
        {
            'preprocessor': reg_data.preprocessor,
            'model': reg_results[best_reg]['model'],
            'name': best_reg,
            'feature_names': reg_data.feature_names,
        },
        MODELS_DIR / 'regression.joblib',
    )
    joblib.dump(
        {
            'preprocessor': clf_data.preprocessor,
            'model': clf_results[best_clf]['model'],
            'name': best_clf,
            'feature_names': clf_data.feature_names,
        },
        MODELS_DIR / 'classification.joblib',
    )

    summary = {
        'dataset': meta,
        'n_students': int(len(df)),
        'work_dual_summary': work_summary,
        'correlation_top_pearson': [
            {'feature': n, 'feature_hu': hu_feature(n), 'r': v}
            for n, v in corr_summary['top_pearson_atlag']
        ],
        'regression': {
            name: reg_results[name]['metrics']
            for name in reg_results
            if not name.startswith('_')
        },
        'best_regression': {**reg_results['_best'], 'name_hu': hu_model(best_reg)},
        'classification': {
            name: clf_results[name]['metrics']
            for name in clf_results
            if not name.startswith('_')
        },
        'best_classification': {**clf_results['_best'], 'name_hu': hu_model(best_clf)},
        'clustering': {
            'k': cluster_results['k'],
            'silhouette': cluster_results['silhouette'],
            'counts': {str(k): int(v) for k, v in cluster_results['cluster_counts'].items()},
        },
        'charts': charts,
    }
    with (RESULTS_DIR / 'osszefoglalo.json').open('w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return charts, summary

def run_full_analysis(dataset_id: str | None = None) -> Dict[str, Any]:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    MODELS_DIR.mkdir(parents=True, exist_ok=True)

    df, meta = load_dataset(dataset_id or DEFAULT_DATASET_ID)
    logs: list[str] = []
    logs.append(f"1) Adathalmaz: {meta['title']} ({meta['file']})")
    logs.append(f'   Betöltve: {len(df)} hallgató')
    logs.append(
        f"   Ebből dolgozik {df['dolgozik'].mean():.0%}, "
        f"duális {df['dualis'].mean():.0%}, "
        f"és {df['munka_vesz_ido_tanulastol'].mean():.0%} esetben a munka elveszi a tanulást."
    )

    corr_summary = _run_correlation_step(df, logs)
    reg_data, reg_results, best_reg = _run_regression_step(df, logs)
    clf_data, clf_results, best_clf = _run_classification_step(df, logs)
    cluster_results = _run_clustering_step(df, logs)
    work_summary = _run_work_summary_step(df, logs)
    charts, summary = _save_analysis_outputs(
        meta,
        df,
        corr_summary,
        reg_data,
        reg_results,
        best_reg,
        clf_data,
        clf_results,
        best_clf,
        cluster_results,
        work_summary,
    )
    return {'summary': summary, 'logs': logs, 'df': df, 'charts': charts}

def load_predictors() -> Optional[Dict[str, Any]]:
    reg_path = MODELS_DIR / 'regression.joblib'
    clf_path = MODELS_DIR / 'classification.joblib'
    if not reg_path.exists() or not clf_path.exists():
        return None
    return {'regression': joblib.load(reg_path), 'classification': joblib.load(clf_path)}

def predict_student(values: dict) -> Dict[str, Any]:
    models = load_predictors()
    if models is None:
        raise FileNotFoundError('Nincsenek betanított modellek. Először futtasd az elemzést.')
    dolgozik = int(values.get('dolgozik', 0))
    dualis = int(values.get('dualis', 0)) if dolgozik else 0
    if not dolgozik:
        values['munkaorak_hetente'] = 0
        values['munka_vesz_ido_tanulastol'] = 0
        dualis = 0
    else:
        if 'munka_vesz_ido_tanulastol' not in values or values['munka_vesz_ido_tanulastol'] is None:
            values['munka_vesz_ido_tanulastol'] = 0 if dualis else 1
        if dualis:
            values['munka_vesz_ido_tanulastol'] = 0
    values['dolgozik'] = dolgozik
    values['dualis'] = dualis
    values['eloadas_kotelezo'] = dualis
    values['stressz_szint'] = estimate_stress(alvas_orak=float(values['alvas_orak']), munkaorak_hetente=float(values['munkaorak_hetente']), tanulasi_orak_hetente=float(values['tanulasi_orak_hetente']), munka_vesz_ido_tanulastol=int(values['munka_vesz_ido_tanulastol']), dualis=dualis, extra_tevekenyseg=float(values['extra_tevekenyseg']), hazi_keszites_arany=float(values['hazi_keszites_arany']), jelenleti_arany=float(values['jelenleti_arany']), elozo_atlag=float(values['elozo_atlag']), evfolyam=int(values['evfolyam']))
    X = preprocessing.student_row_from_dict(values)
    reg = models['regression']
    clf = models['classification']
    Xr = reg['preprocessor'].transform(X)
    Xc = clf['preprocessor'].transform(X)
    pred_atlag = float(reg['model'].predict(Xr)[0])
    pred_bukas = int(clf['model'].predict(Xc)[0])
    proba = None
    if hasattr(clf['model'], 'predict_proba'):
        proba = float(clf['model'].predict_proba(Xc)[0][1])
    notes = [stress_explanation(values, float(values['stressz_szint']))]
    if dualis:
        notes.append('Duális hallgató: az előadásra bejárás kötelező – a jelenlét itt sokat számít.')
    else:
        notes.append('Nem duális: az előadás nem kötelező. Gyenge jelenléttel is lehet jó átlag, ha erős a tanulás és a házi készítés.')
    if dolgozik and (not dualis):
        notes.append('Dolgozik, nem duális: a munka elveheti a tanulási időt.')
    elif not dolgozik:
        notes.append('Nem dolgozik: nincs munkaórából adódó időveszteség.')
    return {'predicted_atlag': round(pred_atlag, 2), 'bukas_veszely': pred_bukas, 'bukas_valoszinuseg': None if proba is None else round(proba, 3), 'regression_model': reg['name'], 'classification_model': clf['name'], 'stressz_szint': float(values['stressz_szint']), 'notes': notes, 'used_values': {'dolgozik': dolgozik, 'dualis': dualis, 'eloadas_kotelezo': dualis, 'munka_vesz_ido_tanulastol': int(values['munka_vesz_ido_tanulastol']), 'munkaorak_hetente': float(values['munkaorak_hetente']), 'stressz_szint': float(values['stressz_szint'])}}
