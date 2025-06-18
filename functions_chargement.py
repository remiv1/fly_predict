import kagglehub  # type: ignore
import os
from pathlib import Path
import shutil

def download_data():
    """
    Télécharge les données de retards de vols depuis Kaggle et les extrait dans un dossier spécifique.
    """
    kagglehub.login()
    path = kagglehub.dataset_download("robikscube/flight-delay-dataset-20182022")

    zip_path = path + ".zip" if not path.endswith(".zip") else path

    extraction_dir = Path("./extraction")
    os.makedirs(extraction_dir, exist_ok=True)

    for root, _, files in os.walk(path):
        for file in files:
            if file.endswith('.parquet'):
                source_file = Path(path) / file
                dest_file = extraction_dir / file
                shutil.copy2(source_file, dest_file)

    if os.path.exists(path):
        if os.path.isdir(path):
            shutil.rmtree(path)
            print(f"Dossier supprimé : {path}")