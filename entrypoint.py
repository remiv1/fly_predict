import sys
import subprocess
from os.path import dirname, abspath
from logs import log

EP_LOG = 'entrypoint.log'

# --- Étape 1: Configurer le chemin ---
# Ajoute le répertoire de travail au chemin Python pour que les imports comme 'from src...' fonctionnent.
WORKDIR = dirname(abspath(__file__))
sys.path.append(WORKDIR)
log(f"Répertoire de travail ajouté au sys.path : {WORKDIR}", EP_LOG)

# --- Étape 2: Vérifier et charger la configuration en premier ---
def load_configuration():
    """Charge la configuration et vérifie les variables d'environnement."""
    log("Chargement de la configuration...", EP_LOG)
    try:
        # On importe db_config pour forcer le chargement du .env
        from src import db_config
        
        # On vérifie explicitement que les variables sont chargées
        if not db_config.verify_env():
             log("Échec de la vérification des variables d'environnement.", EP_LOG)
             exit(1)
        log("Configuration chargée avec succès.", EP_LOG)

    except Exception as e:
        log(f"Erreur critique lors du chargement de la configuration : {e}", EP_LOG)
        # Affiche la trace complète de l'erreur pour un débogage facile
        import traceback
        log(traceback.format_exc(), EP_LOG)
        exit(1)

# --- Étape 3: Initialiser les modules ---
def initialize_data():
    """Initialise le module de données."""
    log("Initialisation des données...", EP_LOG)
    try:
        from src.data import make_dataset    # type: ignore
        airports_file, flights_files = make_dataset.initialize_data()
        flights_files = make_dataset.inject_data(airports_file, flights_files)
        make_dataset.manage_data_files(flights_files)
        log("Module 'data' initialisé avec succès.", EP_LOG)
    except Exception as e:
        log(f"Erreur lors de l'initialisation des données : {e}", EP_LOG)
        import traceback
        log(traceback.format_exc(), EP_LOG)
        exit(1)

def initialize_models():
    """Initialise les modèles de base de données."""
    log("Initialisation des modèles...", EP_LOG)
    try:
        from src import models  # type: ignore
        log("Module 'models' initialisé avec succès.", EP_LOG)
    except Exception as e:
        log(f"Erreur lors de l'initialisation des modèles : {e}", EP_LOG)
        import traceback
        log(traceback.format_exc(), EP_LOG)
        exit(1)

# --- Étape 4: Démarrer les APIs ---
def start_apis():
    """Démarre les deux APIs FastAPI."""
    log("Démarrage des APIs...", EP_LOG)
    try:
        # Utilise des chemins relatifs au WORKDIR
        subprocess.Popen(["uvicorn", "src.api.big_api:app", "--host", "0.0.0.0", "--port", "8000"])
        log("API démarrée avec succès sur le port 8000.", EP_LOG)
    except Exception as e:
        log(f"Erreur lors du démarrage des APIs : {e}", EP_LOG)
        exit(1)

# --- Point d'entrée principal ---
if __name__ == "__main__":
    load_configuration()
    initialize_data()
    initialize_models()
    start_apis()

    log("Le conteneur est actif et les services tournent.", EP_LOG)
    # Boucle pour maintenir le conteneur en vie
    try:
        while True:
            pass    # type: ignore
    except KeyboardInterrupt:
        log("Arrêt du conteneur demandé.", EP_LOG)