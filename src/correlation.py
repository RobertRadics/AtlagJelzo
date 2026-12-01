from __future__ import annotations
from typing import Dict, List, Tuple
import pandas as pd
from .preprocessing import numeric_feature_frame

def pearson_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return numeric_feature_frame(df).corr(method='pearson')

def spearman_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return numeric_feature_frame(df).corr(method='spearman')

def top_correlations_with_target(corr: pd.DataFrame, target: str='atlag', top_n: int=8) -> List[Tuple[str, float]]:
    if target not in corr.columns:
        raise KeyError(f'Nincs ilyen célváltozó: {target}')
    series = corr[target].drop(labels=[target]).abs().sort_values(ascending=False)
    result: List[Tuple[str, float]] = []
    for name in series.head(top_n).index:
        result.append((name, float(corr.loc[name, target])))
    return result

def summarize_correlations(df: pd.DataFrame) -> Dict[str, object]:
    pearson = pearson_matrix(df)
    spearman = spearman_matrix(df)
    return {'pearson': pearson, 'spearman': spearman, 'top_pearson_atlag': top_correlations_with_target(pearson, 'atlag'), 'top_spearman_atlag': top_correlations_with_target(spearman, 'atlag')}
