from __future__ import annotations
from dataclasses import dataclass
from typing import List
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
FEATURE_COLS = ['szak', 'evfolyam', 'tanulasi_orak_hetente', 'jelenleti_arany', 'elozo_atlag', 'alvas_orak', 'stressz_szint', 'extra_tevekenyseg', 'hazi_keszites_arany', 'dolgozik', 'dualis', 'eloadas_kotelezo', 'munkaorak_hetente', 'munka_vesz_ido_tanulastol']
NUMERIC_COLS = ['evfolyam', 'tanulasi_orak_hetente', 'jelenleti_arany', 'elozo_atlag', 'alvas_orak', 'stressz_szint', 'extra_tevekenyseg', 'hazi_keszites_arany', 'dolgozik', 'dualis', 'eloadas_kotelezo', 'munkaorak_hetente', 'munka_vesz_ido_tanulastol']
CATEGORICAL_COLS = ['szak']
SZAKOK = ['Informatika', 'Gazdaságinformatika', 'Mérnökinformatika', 'Matematika']

@dataclass
class PreparedData:
    X_train: pd.DataFrame
    X_test: pd.DataFrame
    y_train: pd.Series
    y_test: pd.Series
    feature_names: List[str]
    preprocessor: ColumnTransformer

def load_students(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    expected = set(FEATURE_COLS + ['atlag', 'bukas_veszely', 'teljesitmeny_kategoria'])
    missing = expected - set(df.columns)
    if missing:
        raise ValueError(f'Hiányzó oszlopok: {sorted(missing)}')
    return df

def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(transformers=[('num', StandardScaler(), NUMERIC_COLS), ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), CATEGORICAL_COLS)])