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