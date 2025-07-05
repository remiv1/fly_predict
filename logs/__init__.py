from os.path import dirname, join as join_os
from os import makedirs
from datetime import datetime
import logs

# Chemin du dossier de logs
LOG_DIR = dirname(logs.__file__)
makedirs(LOG_DIR, exist_ok=True)

# Fonction générique pour écrire dans un fichier de log spécifique


def log(message: str, file_name: str) -> None:
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    file_path = join_os(LOG_DIR, file_name)
    with open(file_path, 'a') as f:
        f.write(f"[{timestamp}] {message}\n")
