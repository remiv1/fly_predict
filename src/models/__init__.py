from os.path import join as join_os, dirname
from os import listdir
from pathlib import Path
import data
from src import features
from src import models
from src.features import build_features as b_f
from src.models import train_model as t_m
from datetime import datetime
from typing import List
from logs import log

FEATURES_LOG = 'features.log'
MODELS_LOG = 'models.log'
file_name = join_os(dirname(data.__file__), 'processed', 'flights.parquet')

def is_recent(max_days: int = 7) -> List[bool]:
    # Liste des suffixes à surveiller
    files_features_suffixes = [
        "_ct_regression.joblib",
        "_ct_classification.joblib",
        "_le_classification.joblib",
    ]
    files_models_suffixes = [
        "_model_class.joblib",
        "_model_regress.joblib"
    ]

    # Date actuelle
    today = datetime.today()

    # Création d'une liste de retour
    is_recent: List[bool] = []
    log(f"Vérification des fichiers dans {features.__file__} pour les suffixes {files_features_suffixes}", FEATURES_LOG)

    # Parcours des fichiers
    for filename in listdir(Path(features.__file__).parent):
        for suffix in files_features_suffixes:
            if filename.endswith(suffix):
                try:
                    # Extrait la date du début du nom
                    date_str = filename.split(suffix)[0]
                    file_date = datetime.strptime(date_str, "%Y-%m-%d")
                    age = (today - file_date).days

                    if age <= max_days:
                        is_recent.append(True)  # Un fichier récent trouvé
                except ValueError:
                    is_recent.append(False)
                    continue  # Nom mal formé ou date non extractible

    log(f"Vérification des fichiers dans {models.__file__} pour les suffixes {files_models_suffixes}", MODELS_LOG)
    # Vérification des modèles
    for filename in listdir(Path(models.__file__).parent):
        for suffix in files_models_suffixes:
            if filename.endswith(suffix):
                try:
                    # Extrait la date du début du nom
                    date_str = filename.split('_')[0]
                    file_date = datetime.strptime(date_str, "%Y-%m-%d")
                    age = (today - file_date).days

                    if age <= max_days:
                        is_recent.append(True)  # Un fichier récent trouvé
                except ValueError:
                    is_recent.append(False)
                    continue

    return is_recent

# Vérification de la présence de features récentes
if False in is_recent():
    # récupération d'une portion du jeu de données pour les deux modèles
    df_class, df_regress = b_f.create_two_datasets(file_name)

    # Création des features et des targets à partir de ces jeux
    X_train_class, X_test_class, y_train_class, y_test_class, ct_class, le = b_f.create_classification_features(df_class)
    X_train_reg, X_test_reg, y_train_reg, y_test_reg, ct_reg = b_f.create_regression_features(df_regress)

    # Entraînement des modèles et enregistrement dans le dossier
    model_class = t_m.create_classification_model(X_train_class, y_train_class)
    model_reg = t_m.create_regression_model(X_train_reg, y_train_reg)

    # Enregistrement dans le log des paramètres des modèles
    t_m.log_model_params([model_class, model_reg])