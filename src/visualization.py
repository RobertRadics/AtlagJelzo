from __future__ import annotations
from pathlib import Path
from typing import Any, Dict
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay
from .labels import hu_feature, hu_model
sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 12
plt.rcParams['axes.labelsize'] = 10

def _save(fig: plt.Figure, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(path, dpi=160, bbox_inches='tight')
    plt.close(fig)

def _rename_corr(corr: pd.DataFrame) -> pd.DataFrame:
    mapping = {c: hu_feature(c) for c in corr.columns}
    out = corr.rename(index=mapping, columns=mapping)
    return out

def plot_correlation_heatmap(corr: pd.DataFrame, out: Path) -> None:
    labeled = _rename_corr(corr)
    fig, ax = plt.subplots(figsize=(11, 9))
    sns.heatmap(labeled, annot=True, fmt='.2f', cmap='RdBu_r', center=0, ax=ax, square=False)
    ax.set_title('Mely tényezők járnak együtt?\n(pozitív = együtt nőnek, negatív = ellentétesen mozognak)')
    _save(fig, out)

def plot_target_distributions(df: pd.DataFrame, out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    sns.histplot(df['atlag'], bins=20, kde=True, ax=axes[0], color='#0f766e')
    axes[0].set_title('Hogyan oszlik el a tanulmányi átlag?')
    axes[0].set_xlabel('Tanulmányi átlag')
    axes[0].set_ylabel('Hallgatók száma')
    order = ['gyenge', 'elégséges', 'közepes', 'jó', 'jeles']
    counts = df['teljesitmeny_kategoria'].value_counts().reindex(order)
    sns.barplot(x=counts.index, y=counts.values, ax=axes[1], color='#e85d4c')
    axes[1].set_title('Hányan vannak az egyes teljesítményszinteken?')
    axes[1].set_xlabel('Teljesítménykategória')
    axes[1].set_ylabel('Hallgatók száma')
    axes[1].tick_params(axis='x', rotation=15)
    _save(fig, out)
    
def plot_regression_comparison(reg_results: Dict[str, Any], out: Path) -> None:
    names = [k for k in reg_results if not k.startswith('_')]
    labels = [hu_model(n) for n in names]
    r2 = [reg_results[n]['metrics']['r2'] for n in names]
    mae = [reg_results[n]['metrics']['mae'] for n in names]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))
    sns.barplot(x=labels, y=r2, ax=axes[0], color='#0f766e')
    axes[0].set_title('Magyarázóerő (minél közelebb 1-hez, annál jobb)')
    axes[0].set_ylabel('Magyarázóerő')
    axes[0].tick_params(axis='x', rotation=18)
    axes[0].set_ylim(0, 1)
    sns.barplot(x=labels, y=mae, ax=axes[1], color='#e85d4c')
    axes[1].set_title('Átlagos hibája a tippnek (minél kisebb, annál jobb)')
    axes[1].set_ylabel('Átlagos hiba')
    axes[1].tick_params(axis='x', rotation=18)
    _save(fig, out)

def plot_predicted_vs_actual(y_true, y_pred, model_name: str, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.2, 6.2))
    ax.scatter(y_true, y_pred, alpha=0.45, edgecolor='none', color='#0f766e')
    lims = [min(y_true.min(), y_pred.min()), max(y_true.max(), y_pred.max())]
    ax.plot(lims, lims, '--', color='#e85d4c', linewidth=1.6, label='Tökéletes tipp vonala')
    ax.set_xlabel('Tényleges átlag')
    ax.set_ylabel('Modell által tippelt átlag')
    ax.set_title(f'Mennyire találja el a modell?\n({hu_model(model_name)})')
    ax.legend(loc='upper left')
    _save(fig, out)

def plot_feature_importance(importance: Dict[str, float], title: str, out: Path, top_n: int=10) -> None:
    items = sorted(importance.items(), key=lambda x: abs(x[1]), reverse=True)[:top_n]
    labels = [hu_feature(i[0]) for i in items][::-1]
    values = [i[1] for i in items][::-1]
    fig, ax = plt.subplots(figsize=(8.5, 5.2))
    ax.barh(labels, values, color='#0f766e')
    ax.set_title(title)
    ax.set_xlabel('Hatás erőssége')
    _save(fig, out)
    
def plot_classification_comparison(clf_results: Dict[str, Any], out: Path) -> None:
    names = [k for k in clf_results if not k.startswith('_')]
    labels = [hu_model(n) for n in names]
    f1 = [clf_results[n]['metrics']['f1'] for n in names]
    acc = [clf_results[n]['metrics']['accuracy'] for n in names]
    auc = [clf_results[n]['metrics']['roc_auc'] for n in names]
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 4.2))
    sns.barplot(x=labels, y=acc, ax=axes[0], color='#0f766e')
    axes[0].set_title('Pontosság')
    axes[0].tick_params(axis='x', rotation=18)
    axes[0].set_ylim(0, 1)
    sns.barplot(x=labels, y=f1, ax=axes[1], color='#f0b429')
    axes[1].set_title('F1-érték (egyensúly)')
    axes[1].tick_params(axis='x', rotation=18)
    axes[1].set_ylim(0, 1)
    sns.barplot(x=labels, y=auc, ax=axes[2], color='#e85d4c')
    axes[2].set_title('Elkülönítő képesség')
    axes[2].tick_params(axis='x', rotation=18)
    axes[2].set_ylim(0, 1)
    _save(fig, out)

def plot_confusion_and_roc(y_true, y_pred, y_proba, model_name: str, out_cm: Path, out_roc: Path) -> None:
    fig, ax = plt.subplots(figsize=(5.4, 4.6))
    ConfusionMatrixDisplay.from_predictions(y_true, y_pred, display_labels=['Nincs veszély', 'Bukásveszély'], ax=ax, colorbar=False)
    ax.set_title(f'Hol találja el / téveszti el a modellt?\n({hu_model(model_name)})')
    ax.set_xlabel('Modell tippje')
    ax.set_ylabel('Valóság')
    _save(fig, out_cm)
    if y_proba is not None:
        fig, ax = plt.subplots(figsize=(5.4, 4.6))
        RocCurveDisplay.from_predictions(y_true, y_proba, ax=ax, name='Modell')
        ax.set_title(f'Mennyire választja szét a veszélyes eseteket?\n({hu_model(model_name)})')
        ax.set_xlabel('Téves riasztás aránya')
        ax.set_ylabel('Helyesen felismert veszély aránya')
        _save(fig, out_roc)
        
def plot_elbow_silhouette(search: Dict[str, Any], out: Path) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    axes[0].plot(search['ks'], search['inertias'], marker='o', color='#0f766e')
    axes[0].set_title('Könyökmódszer – hol törik meg a görbe?')
    axes[0].set_xlabel('Csoportok száma')
    axes[0].set_ylabel('Belső szóródás')
    axes[1].plot(search['ks'], search['silhouettes'], marker='o', color='#e85d4c')
    axes[1].set_title('Mennyire válnak szét a csoportok?')
    axes[1].set_xlabel('Csoportok száma')
    axes[1].set_ylabel('Elkülönülés mértéke')
    axes[1].axvline(search['best_k'], color='#4d6170', linestyle='--', label=f"Választott: {search['best_k']} csoport")
    axes[1].legend()
    _save(fig, out)

def plot_clusters_pca(coords: np.ndarray, labels: np.ndarray, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    scatter = ax.scatter(coords[:, 0], coords[:, 1], c=labels, cmap='tab10', alpha=0.7, edgecolor='none')
    legend = ax.legend(*scatter.legend_elements(), title='Csoport')
    ax.add_artist(legend)
    ax.set_xlabel('1. tömörített dimenzió')
    ax.set_ylabel('2. tömörített dimenzió')
    ax.set_title('Hallgatói csoportok – kik hasonlítanak egymásra?')
    _save(fig, out)

def plot_study_hours_vs_avg(df: pd.DataFrame, out: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    sns.scatterplot(data=df, x='tanulasi_orak_hetente', y='atlag', hue='jelenleti_arany', palette='viridis', alpha=0.72, ax=ax)
    ax.set_title('Több tanulás + jobb jelenlét → általában jobb átlag')
    ax.set_xlabel('Tanulási órák hetente')
    ax.set_ylabel('Tanulmányi átlag')
    ax.legend(title='Jelenléti arány')
    _save(fig, out)
    
def _munka_csoport(df: pd.DataFrame) -> pd.Series:
    return np.where(df['dolgozik'] == 0, 'Nem dolgozik', np.where(df['dualis'] == 1, 'Duális', 'Dolgozik, nem duális'))

def plot_work_dual_analysis(df: pd.DataFrame, out: Path) -> None:
    plot_df = df.copy()
    plot_df['munka_csoport'] = _munka_csoport(plot_df)
    order = ['Nem dolgozik', 'Duális', 'Dolgozik, nem duális']
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6))
    sns.boxplot(data=plot_df, x='munka_csoport', y='atlag', order=order, ax=axes[0], color='#0f766e')
    axes[0].set_title('Melyik csoportnak jobb az átlaga?')
    axes[0].set_xlabel('')
    axes[0].set_ylabel('Tanulmányi átlag')
    axes[0].tick_params(axis='x', rotation=12)
    sns.boxplot(data=plot_df, x='munka_csoport', y='tanulasi_orak_hetente', order=order, ax=axes[1], color='#f0b429')
    axes[1].set_title('Elveszi-e a munka a tanulási időt?')
    axes[1].set_xlabel('')
    axes[1].set_ylabel('Tanulási órák / hét')
    axes[1].tick_params(axis='x', rotation=12)
    _save(fig, out)

def plot_attendance_by_dual(df: pd.DataFrame, out: Path) -> None:
    plot_df = df.copy()
    plot_df['munka_csoport'] = _munka_csoport(plot_df)
    order = ['Nem dolgozik', 'Duális', 'Dolgozik, nem duális']
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6))
    sns.boxplot(data=plot_df, x='munka_csoport', y='jelenleti_arany', order=order, ax=axes[0], color='#3d8bfd')
    axes[0].set_title('Jelenlét – duálisnál kötelező az előadás')
    axes[0].set_xlabel('')
    axes[0].set_ylabel('Jelenléti arány')
    axes[0].tick_params(axis='x', rotation=12)
    rates = plot_df.groupby('munka_csoport')['bukas_veszely'].mean().reindex(order).fillna(0)
    sns.barplot(x=rates.index, y=rates.values, ax=axes[1], color='#e85d4c')
    axes[1].set_title('Bukásveszély aránya csoportonként')
    axes[1].set_ylabel('Arány (0–1)')
    axes[1].set_xlabel('')
    axes[1].tick_params(axis='x', rotation=12)
    axes[1].set_ylim(0, 1)
    _save(fig, out)