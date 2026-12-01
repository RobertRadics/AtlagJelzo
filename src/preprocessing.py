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