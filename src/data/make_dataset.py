import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c

# Téléchargement de la donnée
flights_files = f_c.download_data(source='robikscube/flight-delay-dataset-20182022', format='.parquet')
airports_file = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')

# Traitement des données aéroports et récupération du chemin fichier
airports = f_t.airports_process(airports_file[0])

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
    df.to_parquet(os.path.join(flight, '..', 'processed', file_name))

# Traitement des données et nettoyage des fichiers
new_datas = [
    'flights_completed_2018.parquet',
    'flights_completed_2019.parquet',
    'flights_completed_2020.parquet',
    'flights_completed_2021.parquet',
    'flights_completed_2022.parquet'
]
for i in new_datas:
    df, error = f_t.get_flight_geo_info(fichier_vols=i, fichier_aeroports=airports)
    if error:
        print(f"Erreur lors du traitement du fichier {i}")
    else:
        df.to_parquet(i)

# Vérification de la complétude des aéroports

# Ajout éventuel des aéroports manquants

# Prétraitement des données

