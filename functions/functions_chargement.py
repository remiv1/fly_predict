import kagglehub  # type: ignore
from os import getenv, makedirs, walk
from os.path import exists as exists_os, join as join_os, dirname, abspath, isdir
from pathlib import Path
import shutil
from dotenv import load_dotenv  # type: ignore
import json
from logs import log 

DATA_LOG = 'data.log'

def download_data(source: str, format: str) -> list[str]:
    '''
    Télécharge les données de retards de vols depuis Kaggle et les extrait dans un dossier spécifique.
    -----------------
    Parameters:
    - source (str): Le nom du dataset Kaggle à télécharger.
    - format (str): Le format des fichiers à extraire (par exemple, '.parquet').
    -----------------
    Returns:
    - list[str]: Une liste des fichiers .parquet extraits.
    '''
    # Création du chemin du dossier data
    import data
    data_path = dirname(data.__file__)

    # Création du fichier kaggle.json pour l'authentification à l'API Kaggle
    load_dotenv()
    json_file = {
        "username": getenv('KAGGLE_API_USERNAME'),
        "key": getenv('KAGGLE_API_SECRET')
    }
    #enregistrement du json dans un fichier ~/.kaggle/kaggle.json
    kaggle_dir = Path.home() / ".kaggle"
    kaggle_dir.mkdir(exist_ok=True)
    with open(kaggle_dir / "kaggle.json", "w") as f:
        try:
            json.dump(json_file, f)
        except Exception as e:
            log(f"Erreur lors de la création du fichier kaggle.json : {e}", DATA_LOG)

    # Téléchargement du dataset depuis Kaggle
    path = kagglehub.dataset_download(source)
    log(f"Dataset téléchargé dans le dossier : {path}", DATA_LOG)

    # Création du dossier d'extraction des fichiers --> variable extraction_dir
    if not exists_os(join_os(data_path, 'raw')):
        makedirs(join_os(data_path, 'raw'))
    extraction_dir = abspath(join_os(data_path, 'raw'))

    #Création de la variable de retour
    files_list: list[str] = []

    # Extraction des fichiers du dataset téléchargé
    # Vérifie que le chemin existe et est un dossier
    for _, _, files in walk(path):
        for file in files:
            # Vérification si le fichier a le format demandé
            if file.endswith(format):
                source_file = Path(path) / file
                dest_file = Path(extraction_dir) / file
                files_list.append(str(dest_file))
                # Copie du fichier dans le dossier d'extraction
                if not exists_os(dest_file.parent):
                    makedirs(dest_file.parent)
                shutil.copy2(src=source_file, dst=dest_file)


    # Suppression du dossier temporaire créé par kagglehub
    if exists_os(path) and isdir(path):
        shutil.rmtree(path)
        log(f"Dossier supprimé : {path}", DATA_LOG)

    # Retourne la liste des fichiers .parquet extraits
    return files_list