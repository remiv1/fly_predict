import kagglehub  # type: ignore
import os
from pathlib import Path
import shutil
from dotenv import load_dotenv  # type: ignore
import json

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
    # Création du fichier kaggle.json pour l'authentification à l'API Kaggle
    load_dotenv()
    json_file = {
        "username": os.getenv('KAGGLE_API_USERNAME'),
        "key": os.getenv('KAGGLE_API_SECRET')
    }
    #enregistrement du json dans un fichier ~/.kaggle/kaggle.json
    kaggle_dir = Path.home() / ".kaggle"
    kaggle_dir.mkdir(exist_ok=True)
    with open(kaggle_dir / "kaggle.json", "w") as f:
        json.dump(json_file, f)

    # Téléchargement du dataset depuis Kaggle
    path = kagglehub.dataset_download(source)
    print(f"Dataset téléchargé dans le dossier : {path}")

    # Création du dossier d'extraction des fichiers --> variable extraction_dir
    if not os.path.exists(os.path.join(os.path.dirname(__file__), 'data', 'raw')):
        os.makedirs(os.path.join(os.path.dirname(__file__), 'data', 'raw'))
    extraction_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), 'data', 'raw'))

    #Création de la variable de retour
    files_list: list[str] = []

    # Extraction des fichiers du dataset téléchargé
    # Vérifie que le chemin existe et est un dossier
    for _, _, files in os.walk(path):
        for file in files:
            # Vérification si le fichier a le format demandé
            if file.endswith(format):
                source_file = Path(path) / file
                dest_file = Path(extraction_dir) / file
                files_list.append(str(dest_file))
                # Copie du fichier dans le dossier d'extraction
                if not os.path.exists(dest_file.parent):
                    os.makedirs(dest_file.parent)
                shutil.copy2(src=source_file, dst=dest_file)


    # Suppression du dossier temporaire créé par kagglehub
    if os.path.exists(path) and os.path.isdir(path):
        shutil.rmtree(path)
        print(f"Dossier supprimé : {path}")

    # Retourne la liste des fichiers .parquet extraits
    return files_list