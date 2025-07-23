from joblib import dump # type: ignore[import]
from os.path import join as join_os, dirname
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, LabelEncoder
from sklearn.model_selection import train_test_split    # type: ignore[import]
from typing import Tuple, Any
from functions.functions_time_weather import periode_jour, time_to_float
from logs import log
import pandas as pd
import numpy as np
import data
from datetime import date

DATA_FILE = join_os(dirname(data.__file__), 'processed', 'flights.parquet')
COL_HEURES = ['depart', 'arrivee', 'depart_prevu', 'arrivee_prevue', 'heure_decollage', 'heure_aterrissage']
FEAT_LOG = 'features.log'

def create_two_datasets(data_file: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    '''
    Crée deux jeux de données à partir du fichier de données.
    L'un pour la classification des vols (annulé, détourné, autres) et l'autre pour la régression des retards.
    Args:
        data_file (str): Chemin vers le fichier de données au format parquet.
    Returns:
        pd.DataFrame: DataFrame contenant les données traitées pour la classification et la régression.
    '''
    try:
        # Chargement des données
        random_seed = np.random.Generator(np.random.PCG64(0)).integers(0, 100000)
        df: pd.DataFrame = pd.read_parquet(data_file, engine='pyarrow').sample(frac=0.20, random_state=random_seed)  # type: ignore

        # Gestion des données horaires
        for col in COL_HEURES:
            df[col] = df[col].replace('24:00:00', '00:00:00')   # type: ignore
            df[col] = pd.to_datetime(df[col], format='%H:%M:%S', errors='coerce')   # type: ignore

        # Gestion des dates
        df['annee_vol'] = pd.to_datetime(df['date_vol']).dt.year    # type: ignore
        df['mois_vol'] = pd.to_datetime(df['date_vol']).dt.month    # type: ignore
        df['jour_vol'] = pd.to_datetime(df['date_vol']).dt.day      # type: ignore

        # Création de la colonne 'statut_vol'
        conditions = [
            df['est_annule'] == True,
            df['est_detourne'] == True
        ]
        choices = ['annule', 'detourne']
        df['statut_vol'] = np.select(conditions, choices, default='autres')

        # Création d'une période de journée pour le départ
        df['depart_prevu_periode'] = df['depart_prevu'].apply(periode_jour) # type: ignore

        # Gestion des mois
        conditions = [
            df['mois_vol'].isin([12, 1, 2]),    # type: ignore
            df['mois_vol'].isin([3, 4, 5]),   # type: ignore
            df['mois_vol'].isin([6, 7, 8]),   # type: ignore
            df['mois_vol'].isin([9, 10, 11])  # type: ignore
        ]
        choices = ['hiver', 'printemps', 'ete', 'automne']
        df['saison_vol'] = np.select(conditions, choices, default='autres')

        # Gestion des jours de la semaine
        df['est_weekend'] = df['jour_vol'].apply(lambda x: 1 if x in [5, 6] else 0)  # type: ignore

        # Création des features pour la régression
        df['retard_depart'] = (df['depart'] - df['depart_prevu']).dt.total_seconds() / 60
        df['retard_depart'] = df['retard_depart'].apply(lambda x: x if x > 5 else 0)    # type: ignore
        df['retard_arrivee'] = (df['arrivee'] - df['arrivee_prevue']).dt.total_seconds() / 60
        df['retard_arrivee'] = df['retard_arrivee'].apply(lambda x: x if x > 5 else 0)  # type: ignore

        # Gestion des horaires qui devront être traités comme circulaires
        circular_time = ['depart_prevu', 'arrivee_prevue']
        for col in circular_time:
            dt_col = pd.to_datetime(df[col], format='%H:%M:%S', errors='coerce')    # type: ignore
            minutes_depuis_minuit = dt_col.dt.hour * 60 + dt_col.dt.minute
            df[f'{col}_sin'] = np.sin(2 * np.pi * minutes_depuis_minuit / 1440)
            df[f'{col}_cos'] = np.cos(2 * np.pi * minutes_depuis_minuit / 1440)

        # Gestion des durée qui devront représentées comme des entiers
        length_time = ['tps_avant_decollage', 'tps_apres_aterrissage']
        for col in length_time:
            df[col] = df[col].apply(time_to_float)  # type: ignore


        # Création de deux jeux de données : un pour la classification (annulé, détourné, autres) et un pour la régression
        df_vols_autres = df.loc[(df['est_annule'] == False) & (df['est_detourne'] == False)].copy()
        df_class = df.iloc[:, [37, 38, 39, 2, 3, 10, 23, 30, 32, 36]].copy()
        log(f'Jeu de données de classification créé avec {len(df_class)} entrées.', FEAT_LOG)
        df_regress = df_vols_autres.iloc[:, [38, 39, 2, 3, 42, 43, 44, 45, 14, 15, 40, 41, 10, 23, 30]].copy()
        log(f'Jeu de données de régression créé avec {len(df_regress)} entrées.', FEAT_LOG)

        # Retour des deux DataFrames
        return df_class, df_regress
    except Exception as e:
        log(f'Erreur lors de la création des jeux de données : {e}', FEAT_LOG)
        raise e

def create_classification_features(df: pd.DataFrame) -> Tuple[np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any], ColumnTransformer, LabelEncoder]:
    '''
    Crée les caractéristiques pour la classification des vols.
    Args:
        df (pd.DataFrame): DataFrame contenant les données pour la classification.
    Returns:
        pd.DataFrame: DataFrame avec les caractéristiques pour la classification.
    '''
    try:
        # Encodage des colonnes catégorielles
        cat_cols_onehot = ['origine', 'destination', 'pays_o', 'pays_d',
                           'depart_prevu_periode', 'saison_vol', 'est_weekend']
        cat_cols_ordinal = ['distance', 'est_jumeau']

        # Séparation des features et de la cible
        X = df.drop(columns=['statut_vol'])
        y = df['statut_vol']    # type: ignore

        # Séparation des données en ensembles d'entraînement et de test
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)  # type: ignore

        # Conservation des top 10 valeurs pour l'encodage
        for col in cat_cols_onehot:
            top_values_train = X_train[col].value_counts().nlargest(15).index.to_list() # type: ignore
            X_train[col] = X_train[col].where(X_train[col].isin(top_values_train), other='autres')  # type: ignore
            X_test[col] = X_test[col].where(X_test[col].isin(top_values_train), other='autres')  # type: ignore

        # Encodage OneHot
        ohe = OneHotEncoder(sparse_output=False, handle_unknown='ignore', drop='first')
        oe = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)
        ct = ColumnTransformer(
            transformers=[
                ('ohe', ohe, cat_cols_onehot),
                ('ordinal', oe, cat_cols_ordinal)  # type: ignore
            ],
            remainder='passthrough'
        )
        X_train_encoded: np.ndarray[Any, Any] = ct.fit_transform(X_train)    # type: ignore
        X_test_encoded: np.ndarray[Any, Any] = ct.transform(X_test)  # type: ignore

        # Label encoding pour les colonnes cibles
        le = LabelEncoder()
        y_train_encoded: np.ndarray[Any, Any] = le.fit_transform(y_train)  # type: ignore
        y_test_encoded: np.ndarray[Any, Any] = le.transform(y_test)  # type: ignore

        # Sauvegarde des transformateurs
        column_transformer_file =  f'{date.today().strftime("%Y-%m-%d")}_ct_classification.joblib'
        column_transformer_file = join_os(dirname(__file__), column_transformer_file)
        label_encoder_file =  f'{date.today().strftime("%Y-%m-%d")}_le_classification.joblib'
        label_encoder_file = join_os(dirname(__file__), label_encoder_file)
        dump(ct, column_transformer_file)  # type: ignore
        dump(le, label_encoder_file)  # type: ignore

        # Log du travail réalisé
        log(f'Transformateur de colonnes pour la classification sauvegardé dans {column_transformer_file}.', FEAT_LOG)
        log(f'Encodeur de labels pour la classification sauvegardé dans {label_encoder_file}.', FEAT_LOG)  

        # Retour des DataFrames encodés
        return X_train_encoded, X_test_encoded, y_train_encoded, y_test_encoded, ct, le   # type: ignore
    except Exception as e:
        log(f'Erreur lors de la création des features de classification : {e}', FEAT_LOG)
        raise e

def create_regression_features(df: pd.DataFrame) -> Tuple[np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any], np.ndarray[Any, Any], ColumnTransformer]:
    '''
    Crée les caractéristiques pour la régression des retards.
    Args:
        df (pd.DataFrame): DataFrame contenant les données pour la régression.
    Returns:
        pd.DataFrame: DataFrame avec les caractéristiques pour la régression.
    '''
    try:
        # Encodage des colonnes catégorielles
        cat_cols_onehot = ['origine', 'destination', 'pays_o', 'pays_d', 'saison_vol', 'est_weekend']
        cat_cols_ordinal = ['distance', 'depart_prevu_sin', 'depart_prevu_cos', 'arrivee_prevue_sin', 'arrivee_prevue_cos', 'tps_avant_decollage', 'tps_apres_aterrissage']

        # Séparation des features et de la cible
        X = df.drop(columns=['retard_depart', 'retard_arrivee'])
        y = df[['retard_depart', 'retard_arrivee']]    # type: ignore

        # Séparation des données en ensembles d'entraînement et de test
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42)  # type: ignore

        # Conservation des top 10 valeurs pour l'encodage
        for col in cat_cols_onehot:
            top_values_train = X_train[col].value_counts().nlargest(15).index.to_list() # type: ignore
            X_train[col] = X_train[col].where(X_train[col].isin(top_values_train), other='autres')  # type: ignore
            X_test[col] = X_test[col].where(X_test[col].isin(top_values_train), other='autres')  # type: ignore

        # Encodage OneHot
        ohe = OneHotEncoder(sparse_output=False, handle_unknown='ignore', drop='first')
        oe = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)
        ct = ColumnTransformer(
            transformers=[
                ('ohe', ohe, cat_cols_onehot),
                ('ordinal', oe, cat_cols_ordinal)  # type: ignore
            ],
            remainder='passthrough'
        )
        X_train_encoded: np.ndarray[Any, Any] = ct.fit_transform(X_train)    # type: ignore
        X_test_encoded: np.ndarray[Any, Any] = ct.transform(X_test)  # type: ignore

        # Sauvegarde des transformateurs
        column_transformer_file =  f'{date.today().strftime("%Y-%m-%d")}_ct_regression.joblib'
        column_transformer_file = join_os(dirname(__file__), column_transformer_file)
        dump(ct, column_transformer_file)  # type: ignore

        # Log du travail réalisé
        log(f'Transformateur de colonnes pour la régression sauvegardé dans {column_transformer_file}.', FEAT_LOG)

        # Retour des DataFrames encodés
        return X_train_encoded, X_test_encoded, y_train, y_test, ct   # type: ignore
    except Exception as e:
        log(f'Erreur lors de la création des features de régression : {e}', FEAT_LOG)
        raise e
