from __future__ import annotations
from typing import Any, Dict, List
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
CLUSTER_FEATURES = ['tanulasi_orak_hetente', 'jelenleti_arany', 'elozo_atlag', 'alvas_orak', 'stressz_szint', 'extra_tevekenyseg', 'hazi_keszites_arany', 'dolgozik', 'dualis', 'munkaorak_hetente', 'munka_vesz_ido_tanulastol']

def choose_k(X_scaled: np.ndarray, k_min: int=2, k_max: int=8) -> Dict[str, Any]:
    inertias: List[float] = []
    silhouettes: List[float] = []
    ks = list(range(k_min, k_max + 1))
    for k in ks:
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = km.fit_predict(X_scaled)
        inertias.append(float(km.inertia_))
        silhouettes.append(float(silhouette_score(X_scaled, labels)))
    best_k = ks[int(np.argmax(silhouettes))]
    return {'ks': ks, 'inertias': inertias, 'silhouettes': silhouettes, 'best_k': best_k}

def run_clustering(df: pd.DataFrame, k: int | None=None) -> Dict[str, Any]:
    X = df[CLUSTER_FEATURES].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    search = choose_k(X_scaled)
    final_k = k if k is not None else search['best_k']
    model = KMeans(n_clusters=final_k, random_state=42, n_init=10)
    labels = model.fit_predict(X_scaled)
    sil = float(silhouette_score(X_scaled, labels))
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_scaled)
    profile = df.copy()
    profile['klaszter'] = labels
    cluster_summary = profile.groupby('klaszter')[CLUSTER_FEATURES + ['atlag', 'kreditindex']].mean().round(3)
    cluster_counts = profile['klaszter'].value_counts().sort_index()
    return {'k': final_k, 'labels': labels, 'silhouette': sil, 'search': search, 'pca_coords': coords, 'pca_variance_ratio': pca.explained_variance_ratio_.tolist(), 'cluster_summary': cluster_summary, 'cluster_counts': cluster_counts, 'model': model, 'scaler': scaler}
