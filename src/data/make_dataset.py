from os import listdir, makedirs, remove
from os.path import join as join_os, abspath, basename, dirname, exists as exists_os
from functions import functions_treatement as f_t
from functions import functions_chargement as f_c
from logs import log
import pandas as pd

# Création d'un log de départ
DATA_LOG = 'data.log'
log('Début du traitement des données', DATA_LOG)

#Création du dossier de données si il n'existe pas
data_dir = join_os(abspath(join_os(dirname(__file__),'..','..')), 'data')
if not exists_os(data_dir):
    makedirs(data_dir)
    # Création du fichier d'initialisation pour le dossier data
    with open(join_os(data_dir, '__init__.py'), 'w') as f:
        f.write('# Dossier de donnees pour le projet Airlines\n')

import data

data_path = dirname(data.__file__)

# Téléchargement de la donnée ou récupération des fichiers existants
data_raw = join_os(data_path, 'raw')
if not exists_os(join_os(data_raw, 'Combined_Flights_2018.parquet')):
    flights_files = f_c.download_data(source='robikscube/flight-delay-dataset-20182022', format='.parquet')
    airports_file = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')
else:
    flights_files = [join_os(data_raw, file) for file in listdir(data_raw) if file.endswith('.parquet')]
    airports_file = join_os(data_raw, 'airport.csv')

# Chemins des données brutes et traitées
data_raw_path = join_os(data_path, 'raw')
data_processed_path = join_os(data_path, 'processed')

# Vérification de l'existence du fichier des aéroports traités sinon, on le crée à partir du CSV si oui, on charge le fichier Parquet existant
if not exists_os(join_os(data_processed_path, 'airports.parquet')):
    airports_csv = join_os(data_raw_path, 'airport.csv')
    airports = f_t.airports_process(airports_csv)
    log(f'Fichier airports.csv traité et enregistré dans {join_os(data_processed_path, "airports.parquet")}', DATA_LOG)
else:
    airports = join_os(data_processed_path, 'airports.parquet')

# Création de la liste des fichiers de vols qui seront traités
new_datas_path: list[str] = []

# Traitement des données de vols et récupération des informations géographiques
for flight in flights_files:
    error = True
    while error:
        file_name = basename(flight)
        log(f'Traitement du fichier {file_name}...', DATA_LOG)
        df, error, file_path = f_t.get_flight_geo_info(flights_file=flight, airports_file=airports)
        log(f'erreurs rencontrées : {error}', DATA_LOG)
        new_datas_path.append(file_path)
        # Si une erreur est rencontrée, on ajoute les aéroports manquants et on relance le traitement
        if error:
            log(f'Erreur lors du traitement du fichier {flight}, récupération des aéroports manquants...', DATA_LOG)
            aa = f_t.airports_add(flight, airports)
            if not aa:
                log(f'Erreur lors de l\'ajout des aéroports manquants pour le fichier {flight}.\nLes aéroports sont absents dans la base Lufthansa.\nLes lignes en question ont été supprimées.', DATA_LOG)
                break

log('Traitement des données de vols terminé.', DATA_LOG)

# Traitement des données et nettoyage des fichiers
for data in new_datas_path:
    # Animation de la progression en attente
    f_t.airplane_animation()

    # Prétraitement des données
    df: pd.DataFrame = f_t.process_flight_dataframe(data)
    
# Suppression des fichiers .parquet n'ayant pas 'processed' dans leur nom
for file in listdir(data_processed_path):
    if file.endswith('.parquet') and 'processed' not in file:
        try:
            remove(join_os(data_processed_path, file))
            log(f"Suppression du fichier {file}", DATA_LOG)
        except Exception as e:
            log(f"Erreur lors de la suppression du fichier {file} : {e}", DATA_LOG)