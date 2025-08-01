from os.path import join as join_os, dirname
from os import listdir
from pathlib import Path
import data
from src import features
from src.features import build_features as b_f
from src.models import train_model as t_m
from datetime import datetime, date
from typing import Dict
from logs import log

FEATURES_LOG = 'features.log'
MODELS_LOG = 'models.log'
ENTRYPOINT_LOG = 'entrypoint.log'
file_name = join_os(dirname(data.__file__), 'processed', 'flights.parquet')

def is_recent(max_days: int = 7) -> Dict[str, bool]:
    # Liste des suffixes à surveiller
    files_features_suffixes = [
        "_ct_regression.joblib",
        "_ct_classification.joblib",
        "_le_classification.joblib"
    ]
    files_models_suffixes = [
        "_model_class.joblib",
        "_model_regress.joblib"
    ]

    # Création d'une liste de retour
    found_files: Dict[str, bool] = dict.fromkeys(files_features_suffixes + files_models_suffixes, False)

    # Parcours des fichiers
    for filename in listdir(Path(features.__file__).parent):
        for suffix in files_features_suffixes:
            if filename.endswith(suffix):
                try:
                    # Extrait la date du début du nom
                    date_str = filename.replace(suffix, '')
                    file_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    age = (date.today() - file_date).days

                    if age <= max_days:
                        log(f"Fichier récent trouvé : {filename}, âge : {age} jours", FEATURES_LOG)
                        found_files[suffix] = True
                        break  # Un fichier récent trouvé, on continue à vérifier les autres
                    else:
                        log(f"Fichier ancien trouvé : {filename}, âge : {age} jours", FEATURES_LOG)
                except ValueError:
                    log(f"Nom de fichier mal formé ou date non extractible : {filename}\nSuffixe recherché : {suffix}", FEATURES_LOG)

    # Vérification des modèles
    for filename in listdir(Path(__file__).parent):
        for suffix in files_models_suffixes:
            if filename.endswith(suffix):
                try:
                    # Extrait la date du début du nom
                    date_str = filename.replace(suffix, '')
                    file_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    age = (date.today() - file_date).days

                    if age <= max_days:
                        log(f"Fichier récent trouvé : {filename}, âge : {age} jours", MODELS_LOG)
                        found_files[suffix] = True
                        break  # Un fichier récent trouvé
                    else:
                        log(f"Fichier ancien trouvé : {filename}, âge : {age} jours", MODELS_LOG)
                except ValueError:
                    log(f"Nom de fichier mal formé ou date non extractible : {filename}\nSuffixe recherché : {suffix}", MODELS_LOG)

    return found_files

# Vérification de la présence de features récentes ainsi que des modèles
most_recent_files = is_recent()
is_features: bool = most_recent_files.get('_ct_classification.joblib', False) and most_recent_files.get('_ct_regression.joblib', False) and most_recent_files.get('_le_classification.joblib', False)
is_models: bool = most_recent_files.get('_model_class.joblib', False) and most_recent_files.get('_model_regress.joblib', False)
if not is_features or not is_models:
    log("Aucune feature récente trouvée, création de nouvelles features...", FEATURES_LOG)
    # récupération d'une portion du jeu de données pour les deux modèles
    df_class, df_regress = b_f.create_two_datasets(file_name)

    # Création des features et des targets à partir de ces jeux
    log("Création des features pour la classification et la régression...", FEATURES_LOG)
    X_train_class, X_test_class, y_train_class, y_test_class, ct_class, le = b_f.create_classification_features(df_class)
    X_train_reg, X_test_reg, y_train_reg, y_test_reg, ct_reg = b_f.create_regression_features(df_regress)

    # Entraînement des modèles et enregistrement dans le dossier
    log("Entraînement des modèles de classification et de régression...", MODELS_LOG)
    model_class = t_m.create_classification_model(X_train_class, y_train_class)
    model_reg = t_m.create_regression_model(X_train_reg, y_train_reg)

    # Enregistrement dans le log des paramètres des modèles
    log(f"Enregistrement des modèles dans {features.__file__}", MODELS_LOG) 
    t_m.log_model_params([model_class, model_reg])