import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c

# Téléchargement de la donnée
flights_files = f_c.download_data(source='robikscube/flight-delay-dataset-20182022', format='.parquet')
airports_files = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')

# Conservation des seules colonnes nécessaires
airports = ''
for i in flights_files:
    df, error = f_t.get_flight_geo_info(fichier_vols=i, fichier_aeroports=airports)
    if error:
        print(f"Erreur lors du traitement du fichier {i}")
        f_t.airports_get_missing(i, airports)
        # Créer une requête API pour récupérer les aéroports manquants

        # Créer une requête API pour récupérer l'altitude des aéroports manquants
    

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

