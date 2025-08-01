from os.path import dirname, join as join_os, exists
from functions import functions_treatement as f_t
from functions import functions_database as f_db
from typing import List, Tuple
from logs import log
import data
import gc
from src import STEPS_LOG, TEXT_FILE_STEPS

def steper() -> int:
    """
    Vérifie les étapes déjà réalisées et initialise le traitement des données.
    Crée un fichier texte pour suivre les étapes.
    """
    # Vérification des étapes déjà réalisées
    log("Vérification des étapes déjà réalisées", STEPS_LOG)

    # Création d'un fichier texte avec un nombre (0 lors de la première exécution)
    if not exists(TEXT_FILE_STEPS):
        with open(TEXT_FILE_STEPS, 'w') as f:
            f.write('0')
            steps_completed = 0
            log("Fichier steps_completed.txt créé avec la valeur initiale 0", STEPS_LOG)
    else:
        with open(TEXT_FILE_STEPS, 'r') as f:
            steps_completed = int(f.read().strip())
            log(f"Étapes déjà réalisées : {steps_completed}", STEPS_LOG)
    return steps_completed


def initialize_data() -> Tuple[str, List[str]]:  # type: ignore
    """
    Initialise les données en créant les fichiers nécessaires.
    """
    # Vérification des étapes déjà réalisées
    steps_completed = steper()

    # Si aucune étape n'est réalisée, on initialise le traitement des données :
    #  -- Création du fichier parquet des aéroports
    #  -- Création des fichiers parquet de vols
    if steps_completed == 0:
        log("Aucune étape réalisée, initialisation du traitement des données", STEPS_LOG)
        airports_file, flights_files = f_t.init_processed_data()
        log("Fichiers de données traités créés avec succès", STEPS_LOG)
        with open(TEXT_FILE_STEPS, 'w') as f:
            f.write(str(1))
        steps_completed = 1
        log("Étape 1 réalisée : Création des fichiers de données traités", STEPS_LOG)
    else:
        log(f"Étape {steps_completed} déjà réalisée, passage à l'étape suivante", STEPS_LOG)
        airports_file = join_os(dirname(data.__file__), 'processed', 'airports.parquet')
        flights_files: list[str] = []
        for i in [2018, 2019, 2020, 2021, 2022]:
            flights_files.append(join_os(dirname(data.__file__), 'processed', f'flights_completed_{i}_processed.parquet'))
    return airports_file, flights_files

def inject_data(airports_file: str, flights_files: List[str]) -> List[str]:
    """
    Injecte les données dans la base de données.
    """
    # Vérification des étapes déjà réalisées
    steps_completed = steper()

    # Passage à l'injection des données dans la base de données
    if steps_completed == 1:
        log("Injection des données des aéroports dans la base de données", STEPS_LOG)
        database_airports: bool = f_db.airports_inject(airports_file)
        if database_airports:
            with open(TEXT_FILE_STEPS, 'w') as f:
                f.write(str(2))
        steps_completed = 2
        log("Étape 2 réalisée : Injection des données des aéroports dans la base de données", STEPS_LOG)
        gc.collect()  # Collecte des objets non utilisés pour libérer de la mémoire

    # Injection des données des vols dans la base de données
    if steps_completed == 2:
        log("Injection des données des vols dans la base de données", STEPS_LOG)
        return_values: list[bool] = []
        for flights_file in flights_files:
            db_inject: List[bool] = f_db.flights_inject(flights_file)
            return_values.extend(db_inject)
        if False not in return_values:
            with open(TEXT_FILE_STEPS, 'w') as f:
                f.write(str(3))
        log("Étape 3 réalisée : Injection des données des vols dans la base de données", STEPS_LOG)
        gc.collect()  # Collecte des objets non utilisés pour libérer de la mémoire
    return flights_files


def manage_data_files(flights_files: List[str]) -> None:
    """ Gère les fichiers de données après l'injection dans la base de données.
    Crée un seul fichier de données avec tous les vols et supprime les fichiers bruts.
    """
    # Vérification des étapes déjà réalisées
    steps_completed = steper()

    # Création d'un seul fichier de données avec tous les vols
    if steps_completed == 3:
        log("Création d'un seul fichier de données avec tous les vols", STEPS_LOG)
        unique_file = f_t.create_flights_dataset(flights_files)
        if unique_file:
            with open(TEXT_FILE_STEPS, 'w') as f:
                f.write(str(4))
            steps_completed = 4
            log("Étape 4 réalisée : Création d'un seul fichier de données avec tous les vols", STEPS_LOG)
        gc.collect()  # Collecte des objets non utilisés pour libérer de la mémoire

    # Suppression des fichiers de données brutes
    if steps_completed == 4:
        log("Suppression des fichiers de données brutes", STEPS_LOG)
        delete_raw = f_t.remove_raw_data_files()
        if False not in delete_raw:
            with open(TEXT_FILE_STEPS, 'w') as f:
                f.write(str(5))
        log("Étape 5 réalisée : Suppression des fichiers de données brutes", STEPS_LOG)
        gc.collect()  # Collecte des objets non utilisés pour libérer de la mémoire

