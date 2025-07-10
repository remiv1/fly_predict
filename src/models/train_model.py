from joblib import dump # type: ignore[import]
from os.path import join as join_os, dirname
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from sklearn.model_selection import train_test_split
import pandas as pd
import numpy as np
import data

DATA_FILE = join_os(dirname(data.__file__), 'processed', 'flights.parquet')

# Chargement des données
df = pd.read_parquet(DATA_FILE)
columns_class = list(range(0, 7)) + list(range(10, 13)) + [14] + list(range(20, 22)) + list(range(27, 29)) + [-1]
columns_regress = list(range(0, 4)) + list(range(6, 13)) + list(range(14, 18)) + list(range(20, 22)) + list(range(23, 25)) + list(range(27, 29)) + list(range(30, 32))

df_class = df.iloc[:, columns_class].copy()
df_regress = df.iloc[:, columns_regress].copy()

# Initialisation du modèle
model = RandomForestRegressor(n_estimators=100, random_state=42)

