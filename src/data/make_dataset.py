import sys
import os
from os.path import join, abspath
import pandas as pd
import logging

logging.basicConfig(
    filename='data_log.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c

# Téléchargement de la donnée
flights_files = f_c.download_data(source='robikscube/flight-delay-dataset-20182022', format='.parquet')
airports_file = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')

# Chemins des données brutes et traitées
data_raw_path = join(abspath(join(os.path.dirname(__file__),'..','..')), 'data', 'raw')
data_processed_path = join(abspath(join(os.path.dirname(__file__),'..','..')), 'data', 'processed')

# Vérification de l'existence du fichier des aéroports traités sinon, on le crée à partir du CSV si oui, on charge le fichier Parquet existant
if not os.path.exists(join(data_processed_path, 'airports.parquet')):
    airports_csv = join(data_raw_path, 'airport.csv')
    airports = f_t.airports_process(airports_csv)
else:
    airports = join(data_processed_path, 'airports.parquet')

# Traitement des données de vols et récupération des informations géographiques
for flight in flights_files:
    error = True
    while error:
        file_name = os.path.basename(flight)
        print(f'Traitement du fichier {file_name}...')
        df, error = f_t.get_flight_geo_info(flights_file=flight, airports_file=airports)
        print(f'erreurs rencontrées : {error}')

        # Si une erreur est rencontrée, on ajoute les aéroports manquants et on relance le traitement
        if error:
            print(f'Erreur lors du traitement du fichier {flight}, récupération des aéroports manquants...')
            aa = f_t.airports_add(flight, airports)
            if not aa:
                logging.warning(f'Erreur lors de l\'ajout des aéroports manquants pour le fichier {flight}.\nLes aéroports sont absents dans la base Lufthansa.\nLes lignes en question ont été supprimées.')
                break

print('Traitement des données de vols terminé.')

# Traitement des données et nettoyage des fichiers
new_datas = [
    'flights_completed_2018.parquet',
    'flights_completed_2019.parquet',
    'flights_completed_2020.parquet',
    'flights_completed_2021.parquet',
    'flights_completed_2022.parquet'
]

for data in new_datas:
    # Prétraitement des données
    df: pd.DataFrame = f_t.process_flight_dataframe(join(data_processed_path, data))