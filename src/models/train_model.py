from joblib import dump # type: ignore[import]
from os.path import join as join_os, dirname
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from typing import Any, List
from logs import log
import numpy as np
import data
from datetime import date

DATA_FILE = join_os(dirname(data.__file__), 'processed', 'flights.parquet')
COL_HEURES = ['depart', 'arrivee', 'depart_prevu', 'arrivee_prevue', 'heure_decollage', 'heure_aterrissage']
MODEL_LOG = 'models.log'

def create_classification_model(
                        X_train: np.ndarray[Any, Any],
                        y_train: np.ndarray[Any, Any]) -> RandomForestClassifier:
    '''
    Crée et entraîne le modèle de classification.
    Args:
        X_train (np.ndarray): Données d'entraînement.
        y_train (np.ndarray): Cibles d'entraînement.
        ct (ColumnTransformer): Transformateur de colonnes.
        le (LabelEncoder): Encodeur de labels.
    '''
    try:
        # Création du modèle de classification avec RandomForest
        # Utilisation de class_weight='balanced_subsample' pour gérer le déséquilibre des classes
        model = RandomForestClassifier(
            n_estimators=75,
            class_weight='balanced_subsample',  # type: ignore
            max_depth=15,
            min_samples_leaf= 100,
            random_state=42,
            max_features='sqrt'
        )

        # Entraînement du modèle
        model.fit(X_train, y_train) # type: ignore

        # Sauvegarde du modèle
        output_file = f'{date.today().strftime("%Y-%m-%d")}_model_class.joblib'
        output_file = join_os(dirname(__file__), output_file)
        dump(model, output_file)  # type: ignore

        # Log du travail réalisé
        log(f'Modèle de classification créé et entraîné avec succès. Enregistré dans {output_file}.', MODEL_LOG)

        return model
    except Exception as e:
        log(f'Erreur lors de la création du modèle de classification : {e}', MODEL_LOG)
        raise e

def create_regression_model(
                        X_train: np.ndarray[Any, Any],
                        y_train: np.ndarray[Any, Any]) -> MultiOutputRegressor:
    '''
    Crée et entraîne le modèle de régression.
    Args:
        X_train (np.ndarray): Données d'entraînement.
        y_train (np.ndarray): Cibles d'entraînement.
        ct (ColumnTransformer): Transformateur de colonnes.
    '''
    try:
        # Création du modèle de régression avec HistGradientBoosting
        # MultiOutputRegressor permet de gérer plusieurs cibles
        model = MultiOutputRegressor(
            HistGradientBoostingRegressor(
                max_iter=120,
                max_depth=15,
                random_state=42
            )
        )

        # Entraînement du modèle
        model.fit(X_train, y_train) # type: ignore

        # Sauvegarde du modèle
        output_file = f'{date.today().strftime("%Y-%m-%d")}_model_regress.joblib'
        output_file = join_os(dirname(__file__), output_file)
        dump(model, output_file)  # type: ignore

        # Log du travail réalisé
        log(f'Modèle de régression créé et entraîné avec succès. Enregistré dans {output_file}.', MODEL_LOG)

        return model
    except Exception as e:
        log(f'Erreur lors de la création du modèle de régression : {e}', MODEL_LOG)
        raise e

def log_model_params(models: List[Any]) -> None:
    for model in models:
        # Si MultiOutputRegressor, on log ses estimators internes
        if hasattr(model, "estimators_"):
            for i, sub_model in enumerate(model.estimators_):
                model_name = f"{type(sub_model).__name__} (output {i})"
                params = sub_model.get_params()
                message = f"{model_name} params: {params}"
                log(message, MODEL_LOG)
        else:
            model_name = type(model).__name__
            # Si le modèle est un wrapper, on essaye de trouver son base_estimator
            if hasattr(model, "estimator"):
                params = model.estimator.get_params()
            else:
                params = model.get_params()
            message = f"{model_name} params: {params}"
            log(message, MODEL_LOG)
