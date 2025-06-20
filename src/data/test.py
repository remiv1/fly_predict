import sys
import os
from os.path import join, abspath

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c

data_raw_path = join(abspath(join(os.path.dirname(__file__),'..','..')), 'data', 'raw')
airports_csv = join(data_raw_path, 'airport.csv')
airports = f_t.airports_process(airports_csv)

# Création des noms de fichiers pour les données de vols
flights_files = []
for year in range(2018, 2023):
    flights_files.append(join(data_raw_path, f'Combined_Flights_{year}.parquet'))

# Traitement des données de vols et récupération des informations géographiques
for flight in flights_files:
    file_name = os.path.basename(flight)
    print(f'Traitement du fichier {file_name}...')
    df, error = f_t.get_flight_geo_info(fichier_vols=flight, fichier_aeroports=airports)
    # Si une erreur est rencontrée, on ajoute les aéroports manquants et on relance le traitement
    if error:
        print(f'Erreur lors du traitement du fichier {flight}, récupération des aéroports manquants...')
        f_t.airports_add(flight, airports)
        df, error = f_t.get_flight_geo_info(fichier_vols=flight, fichier_aeroports=airports)

    # Récupération du millésime des vols à partir de la colonne date
    year = df['date'].dt.year[0]

    # Enregistrement du DataFrame traité en format Parquet
    file_access = join(abspath(join(flight, '..',)), 'processed', file_name)
    df.to_parquet(file_access)

    print(f'Fichier {file_name} traité et enregistré avec succès pour l\'année {year}.\n Document déposé dans {file_access}.\n')
