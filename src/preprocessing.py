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

def _fit_prepared(X: pd.DataFrame, y: pd.Series, stratify: pd.Series | None, test_size: float, seed: int) -> PreparedData:
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=seed, stratify=stratify)
    preprocessor = build_preprocessor()
    preprocessor.fit(X_train)
    ohe = preprocessor.named_transformers_['cat']
    cat_names = list(ohe.get_feature_names_out(CATEGORICAL_COLS))
    feature_names = NUMERIC_COLS + cat_names
    return PreparedData(X_train=X_train, X_test=X_test, y_train=y_train, y_test=y_test, feature_names=feature_names, preprocessor=preprocessor)

def prepare_regression(df: pd.DataFrame, test_size: float=0.2, seed: int=42) -> PreparedData:
    return _fit_prepared(df[FEATURE_COLS].copy(), df['atlag'].copy(), None, test_size, seed)

def prepare_classification(df: pd.DataFrame, test_size: float=0.2, seed: int=42) -> PreparedData:
    y = df['bukas_veszely'].copy()
    return _fit_prepared(df[FEATURE_COLS].copy(), y, y, test_size, seed)

def numeric_feature_frame(df: pd.DataFrame) -> pd.DataFrame:
    return df[['tanulasi_orak_hetente', 'jelenleti_arany', 'elozo_atlag', 'alvas_orak', 'stressz_szint', 'extra_tevekenyseg', 'hazi_keszites_arany', 'dolgozik', 'dualis', 'eloadas_kotelezo', 'munkaorak_hetente', 'munka_vesz_ido_tanulastol', 'atlag']].copy()

def student_row_from_dict(values: dict) -> pd.DataFrame:
    row = {col: values[col] for col in FEATURE_COLS}
    return pd.DataFrame([row])
