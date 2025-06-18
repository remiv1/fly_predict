import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, year
import os
from typing import Tuple
from dotenv import load_dotenv # type: ignore
import time
import requests


# Fonction pour ajouter un aéroport à un fichier parquet
# Cette fonction prend en entrée le nom du fichier parquet, les informations de l'aéroport,
# et ajoute une nouvelle entrée pour l'aéroport dans le fichier parquet.

# Ajout d'aéroports au fichier parquet en fonction des codes IATA par liste
def airports_add(fichier_parquet: str, airports: list[str]) -> None:
    """
    Ajoute une liste d'aéroports à un fichier parquet existant.
    Cette fonction charge un fichier parquet contenant des informations sur les aéroports,
    ajoute des entrées pour les aéroports demandés, et enregistre le DataFrame mis à jour
    dans le même fichier parquet.
    
    :param fichier_parquet: Chemin vers le fichier parquet des aéroports.
    :param airports: Liste de codes IATA des aéroports à ajouter.
    """
    # Charger le fichier parquet existant
    df_airports = pd.read_parquet(fichier_parquet)

    # Récupération de l'ID maximum existant
    max_airport_id = df_airports['AirportID'].max() if not df_airports.empty else 0  # type: ignore

    # ouverture des variables d'environnement
    load_dotenv()

    API_KEY = os.getenv("API_KEY")
    if not API_KEY:
        raise ValueError("API_KEY environment variable is not set.")

    API_SECRET = os.getenv("API_SECRET")
    if not API_SECRET:
        raise ValueError("API_SECRET environment variable is not set.")

    TOKEN_URL = "https://api.lufthansa.com/v1/oauth/token"

    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    data = {
        'client_id': API_KEY,
        'client_secret': API_SECRET,
        'grant_type': 'client_credentials'
    }

    response = requests.post(TOKEN_URL, headers=headers, data=data)
    if response.status_code == 200:
        token = response.json().get('access_token')
        print('Le token a été récupéré avec succès.')
    else:
        print(f'Erreur : {response.status_code}, {response.text}')
        return

    # API pour récupérer les informations des aéroports
    for iata in airports:
        response = requests.get(f"https://api.example.com/airports/{iata}")
        if response.status_code == 200:
            airport_data = response.json()
            # Remplir les informations de l'aéroport
            datas = {
                'AirportID': max_airport_id + 1,
                'IATA': iata,
                'Name': airport_data.get('name', ''),
                'ICAO': airport_data.get('icao', ''),
                'Latitude': airport_data.get('latitude', None),
                'Longitude': airport_data.get('longitude', None),
            }
        else:
            # Gérer les erreurs de l'API
            print(f"Erreur lors de la récupération des données pour l'aéroport {iata}")
            continue

    # Ajouter les aéroports
    for iata in airports:
        datas = {
            'AirportID': max_airport_id + 1,
            'IATA': iata,
            'Name': '',  # Nom vide par défaut, à remplir plus tard
            'ICAO': '',  # ICAO vide par défaut, à remplir plus tard
            'Latitude': None,  # Latitude vide par défaut
            'Longitude': None,  # Longitude vide par défaut
            'City': '',  # Ville vide par défaut
            'Country': '',  # Pays vide par défaut
            'Altitude': None,  # Altitude vide par défaut
            'Timezone': '',  # Fuseau horaire vide par défaut
            'DST': '',  # DST vide par défaut
            'Type': '',  # Type vide par défaut
            'TzDatabaseTimeZone': ''  # Fuseau horaire de la base de données vide par défaut
        }
        df_airports = pd.concat(
            [df_airports, pd.DataFrame([datas])],
            ignore_index=True
        )
        max_airport_id += 1

    df_airports["Timezone"] = df_airports["Timezone"].astype(str)
    df_airports.to_parquet(fichier_parquet)

# deprecated: cette fonction est remplacée par airports_add
def airport_add(fichier_parquet: str, name: str, iata: str, icao: str, latitude: float, longitude: float,
                   city: str, country: str, altitude: int, timezone: int, dst: str,
                   type_: str, tz_database_time_zone: str) -> None:
    """
    Ajoute un aéroport à un fichier parquet existant.
    Cette fonction charge un fichier parquet contenant des informations sur les aéroports,
    ajoute une entrée pour l'aéroport demandé, et enregistre le DataFrame mis à jour
    dans le même fichier parquet.
    """
    # Charger le fichier parquet existant
    df_airports = pd.read_parquet(fichier_parquet)

    #Récupération de l'ID maximum existant
    max_airport_id = df_airports['AirportID'].max() if not df_airports.empty else 0 # type: ignore

    # Ajouter une entrée pour l'aéroport
    datas = { # type: ignore
        'AirportID': max_airport_id + 1,
        'IATA': iata,
        'Name': name,
        'ICAO': icao,
        'Latitude': latitude,
        'Longitude': longitude,
        'City': city,
        'Country': country,
        'Altitude': altitude,
        'Timezone': timezone,
        'DST': dst,
        'Type': type_,
        'TzDatabaseTimeZone': tz_database_time_zone
    }
    df_airports = pd.concat(
        [df_airports, pd.DataFrame([datas])],
        ignore_index=True
    )
    df_airports["Timezone"] = df_airports["Timezone"].astype(str)
    df_airports.to_parquet(fichier_parquet)

# Récupération des aéroports manquants dans le fichier de vols et dans le fichier des aéroports
def airports_get_missing(flights_file: str, airport_file: str) -> list[str]: # type: ignore
    '''
    Récupère les aéroports d'un fichier de vols dont les informations dans le fichier aéroports sont manquantes.
    Cette fonction charge les fichiers parquet des vols et des aéroports,
    identifie les aéroports présents dans le fichier de vols mais absents dans le fichier aéroports,
    et retourne une liste des codes IATA de ces aéroports manquants.

    :param flights_file: Chemin vers le fichier parquet des vols.
    :param airport_file: Chemin vers le fichier parquet des aéroports.

    :return: Liste des codes IATA des aéroports manquants.
    :rtype: list
    '''
    # Charger les fichiers parquet
    df_flights = pd.read_parquet(flights_file)
    df_airports = pd.read_parquet(airport_file)

    # Récupérer les aéroports manquants
    lost_airports = df_flights[~df_flights['Origin'].isin(df_airports['IATA'])]['Origin'].unique() # type: ignore
    print(f"Nombre d'aéroports manquants : {len(lost_airports)}") # type: ignore
    return lost_airports.tolist() # type: ignore

# Création de la fonction de transformation des données de vols et d'aéroports
def get_flight_geo_info(fichier_vols: str, fichier_aeroports: str) -> Tuple[pd.DataFrame, int]:
    """
    Fonction pour charger les données de vols et d'aéroports, 
    et créer un DataFrame avec les informations de départ et d'arrivée géographiques,
    retourne le dataframe pandas et dépose les données dans un fichier parquet.
    
    :param fichier_vols: Chemin vers le fichier parquet des vols
    :param fichier_aeroports: Chemin vers le fichier parquet des aéroports
    :type fichier_vols: str
    :type fichier_aeroports: str
    -----
    Création de fichier flights_completed_<year>.parquet
    -----
    :return: DataFrame contenant les informations de vols avec les détails géographiques des aéroports
    :return: si retour 0, pas d'erreur, si retour 1, erreur
    :rtype: Tuple[pd.DataFrame, bytes]
    -----
    Exemple d'utilisation :
    df_flights_completed = donnes_vol_depart_arrivee_geo(
        'path/to/flights.parquet',
        'path/to/airports.parquet'
    )
    """
    error = 0
    spark = SparkSession.builder \
        .appName("AirLines") \
        .config("spark.master", "local[*]") \
        .getOrCreate()

    # Chargement des données
    df_flights = spark.read.parquet(fichier_vols)
    df_airports = spark.read.parquet(fichier_aeroports)

    # récupération de l'année à partir de la colonne 'FlightDate'
    df_flights = df_flights.withColumn('FlightDate', to_date(col('FlightDate')))
    
    # récupération de l'année dans une variable
    year_val = df_flights.select(year(col('FlightDate'))).distinct().collect()[0][0]

    #suppression de la colonne 'year' car elle n'est pas nécessaire pour le traitement
    df_flights = df_flights.drop('year')

    initial_flight_count = df_flights.count() # Nombre de vols avant traitement

    # Conservation de seulement les colonnes nécessaires
    flights_columns = [
            'FlightDate', 'DayOfWeek', 'Origin', 'Dest',
            'Cancelled', 'Diverted', 'CRSDepTime',
            'CRSArrTime', 'DepTime', 'ArrTime',
            'Distance', 'IATA_Code_Marketing_Airline',
            'IATA_Code_Operating_Airline', 'Tail_Number', 'TaxiOut',
            'TaxiIn', 'WheelsOff', 'WheelsOn'
    ]
    df_flights = df_flights.select(*flights_columns)
    # Rénomage des colonnes pour plus de clarté
    flights_columns_renamed = {
        'FlightDate': 'date',
        'DayOfWeek': 'jour_semaine',
        'Origin': 'o',
        'Dest': 'd',
        'Cancelled': 'annule',
        'Diverted': 'detourne',
        'CRSDepTime': 'depart_prevu',
        'CRSArrTime': 'arrivee_prevue',
        'DepTime': 'depart',
        'ArrTime': 'arrivee',
        'Distance': 'distance',
        'IATA_Code_Marketing_Airline': 'cie_marketing',
        'IATA_Code_Operating_Airline': 'cie_operante',
        'Tail_Number': 'immat',
        'TaxiOut': 'tps_avant_decollage',
        'TaxiIn': 'tps_apres_atterrissage',
        'WheelsOff': 'heure_decollage',
        'WheelsOn': 'heure_atterrissage'
    }
    df_flights = df_flights.withColumnsRenamed(flights_columns_renamed)

    # Filtrage du DataFrame des aéroports
    airports_columns = [
            'IATA', 'Latitude', 'Longitude',
            'City', 'Country', 'Altitude',
            'Timezone'
    ]
    df_airports = df_airports.select(*airports_columns)

    # Rénomage des colonnes pour les aéroports de départ et d'arrivée
    # pour éviter les conflits de noms lors de la jointure
    # '_o' pour l'aéroport de départ et '_d' pour l'aéroport d'arrivée
    airports_columns_renamed_o = {
        'IATA': 'IATA_o',
        'Latitude': 'lat_o',
        'Longitude': 'long_o',
        'City': 'ville_o',
        'Country': 'pays_o',
        'Altitude': 'alt_o',
        'Timezone': 'utc_o'
    }
    airports_columns_renamed_d = {
        'IATA': 'IATA_d',
        'Latitude': 'lat_d',
        'Longitude': 'long_d',
        'City': 'ville_d',
        'Country': 'pays_d',
        'Altitude': 'alt_d',
        'Timezone': 'utc_d'
    }

    # Création d'un df commun avec l'aéroport de départ et d'arrivée et les codes et points latitide/longitude
    df_flights_completed = df_flights.join(
        df_airports,
        df_flights['o'] == df_airports['IATA'],
        how='inner',
    ).withColumnsRenamed(airports_columns_renamed_o).join(
        df_airports,
        df_flights['d'] == df_airports['IATA'],
        how='inner'
    ).withColumnsRenamed(airports_columns_renamed_d)
    final_flight_count = df_flights_completed.count()  # Nombre de vols après traitement

    #Ecriture des résultats dans un fichier parquet
    path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'processed')
    if not os.path.exists(path):
        os.makedirs(path)
    file_name = f'flights_completed_{year_val}.parquet'
    df_flights_completed.repartition(4).write.mode('overwrite').parquet(os.path.join(path, file_name))
    if initial_flight_count == final_flight_count:
        message = f'Le nombre de vols traités est le même : {initial_flight_count} vols.'
    else:
        message = f'Le nombre de vols traités est différent : {initial_flight_count} vols au début du traitement, {final_flight_count} vols à l\'arrivée.'
        error += 1
    print(message)

    # Fermeture de la session Spark
    spark.stop()

    # Retourne le DataFrame final avec les informations de vols et d'aéroports
    return df_flights_completed.toPandas(), error


def process_flight_dataframe(parquet: str) -> pd.DataFrame:
    
    #Lecture du fichier parquet avec pandas
    df = pd.read_parquet(parquet)

    # Suppression des doublons basés sur les colonnes 'date', 'o', 'd', 'depart_prevu', 'arrivee_prevue'
    df = df.drop_duplicates(subset=['date', 'o', 'd', 'depart_prevu', 'arrivee_prevue'])

    # Replacement des NaNs par 0 pour les vols annulés et détournés
    df.loc[df['annule'] == True] = df.loc[df['annule'] == True].fillna(0) # type: ignore
    df.loc[df['detourne'] == True] = df.loc[df['detourne'] == True].fillna(0) # type: ignore

    #Suppression des dernières lignes avec des NaNs (en général 0 à 5 lignes)
    df = df.dropna() # type: ignore

    #Envoi de la DataFrame nettoyée dans un fichier parquet
    df.to_parquet(parquet)

    #Retour de la fonction
    return df
