import pandas as pd
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, year
from os import makedirs
from os.path import abspath, dirname, join as join_os, exists as exists_os
from typing import Tuple
from functions import functions_lufthansa as f_l
from functions import functions_time_weather as f_tw
from typing import Any
from logs import log

DATA_LOG = 'data.log'

# Fonction de traitement d'un fichier d'aeroports (csv)
def airports_process(airports_file: str) -> str:
    """
    Fonction pour traiter un fichier d'aéroports au format CSV.
    Cette fonction charge le fichier CSV, le nettoie et le transforme en DataFrame pandas.
    Elle supprime les doublons et les lignes avec des valeurs manquantes,
    et renomme les colonnes pour une meilleure lisibilité.
    ------------------
    :param airports_file: Chemin vers le fichier CSV des aéroports.
    ------------------
    :raises ValueError: Si le fichier n'existe pas ou n'est pas un fichier CSV valide.
    ------------------
    :return: Chemin vers le fichier parquet contenant les informations des aéroports.
    """
    if not exists_os(airports_file):
        raise ValueError(f"Le fichier {airports_file} n'existe pas.")

    df: pd.DataFrame = pd.read_csv(filepath_or_buffer=airports_file, sep=",", header=0) # type: ignore
    if df.empty:
        raise ValueError(f"Le fichier {airports_file} est vide.")

    df = df.drop_duplicates()  # Suppression des doublons
    df = df.dropna(subset=['iata', 'name', 'latitude', 'longitude', 'city']) # type: ignore  # Suppression des lignes avec des valeurs manquantes

    #Conservation des seules colonnes souhaitées
    df = df[[
        'iata', 'name',
        'latitude', 'longitude', 'altitude',
        'city', 'country', 'type',
        'timezone', 'timezone_offset']] # type: ignore
    
    # Renommage des colonnes pour une meilleure lisibilité
    df = df.rename(columns={
        'latitude': 'lat',
        'longitude': 'long',
        'altitude': 'alt',
        'timezone': 'tz',
        'timezone_offset': 'utc'
    })

    # Dépôt du fichier traité dans le dossier 'processed'
    import data
    path = join_os(dirname(data.__file__), 'processed')

    # Création du dossier 'processed' s'il n'existe pas
    if not exists_os(path):
        makedirs(path)
    file_name = 'airports.parquet'
    parquet_file = join_os(path, file_name)
    df.to_parquet(parquet_file, index=False)

    # Affichage du message de confirmation
    log(f"Fichier traité et enregistré sous : {parquet_file}", DATA_LOG)

    # Retourne le chemin du fichier parquet traité
    return parquet_file


# Fonction pour ajouter un aéroport à un fichier parquet
# Cette fonction prend en entrée le nom du fichier parquet, les informations de l'aéroport,
# et ajoute une nouvelle entrée pour l'aéroport dans le fichier parquet.

# Ajout d'aéroports au fichier parquet en fonction des codes IATA par liste
def airports_add(flights_parquet: str, airports_parquet: str) -> bool:
    """
    Ajoute une liste d'aéroports à un fichier parquet existant.
    Cette fonction charge un fichier parquet contenant des informations sur les aéroports,
    ainsi qu'un fichier parquet contenant des informations sur les vols.
    Elle identifie les aéroports manquants dans le fichier des aéroports
    en comparant les codes IATA présents dans le fichier des vols.
    Si des aéroports manquants sont trouvés, elle les récupère via l'API Lufthansa
    et les ajoute au fichier parquet des aéroports.
    ------------------
    :param flights_parquet: Chemin vers le fichier parquet des vols.
    :param airports_parquet: Chemin vers le fichier parquet des aéroports.
    ------------------
    :raises ValueError: Si le fichier parquet des aéroports n'existe pas ou n'est pas un fichier parquet valide.
    ------------------
    :return: bool
        - True si des aéroports ont été ajoutés avec succès,
    """
    # Charger le fichier parquet existant
    df_airports = pd.read_parquet(airports_parquet)

    #Trouver la liste des aéroports manquants dans le fichier des aéroports
    lost_airports = airports_get_missing(flights_file=flights_parquet, airport_file=airports_parquet)

    # Ajout des aéroports manquants s'il y en a
    if len(lost_airports) != 0:
        new_airports, airports_unknown = f_l.get_airports(lost_airports)
        # suppression des lignes contenant des aéroports inconnus
        if any(airport.strip() for airport in airports_unknown):
            log(f"Les aéroports suivants sont inconnus, ils ne seront pas traités : {airports_unknown}", DATA_LOG)
            return_value: bool = False
        else:
            return_value: bool = True

        # Traitement des nouveaux aéroports trouvés
        log(f"Nombre d'aéroports manquants trouvés : {len(new_airports)}", DATA_LOG)
        log(f'{len(new_airports)} aéroports trouvés dans l\'API Lufthansa.', DATA_LOG)
        if len(new_airports) != 0:
            for airport in new_airports:
                datas: dict[str, Any] = {
                    'iata': airport['IATA'],  # type: ignore  # Code IATA de l'aéroport
                    'name': airport['Name'],  # type: ignore  # Nom de l'aéroport
                    'lat': airport['Latitude'],  # type: ignore  # Latitude de l'aéroport
                    'long': airport['Longitude'],  # type: ignore  # Longitude de l'aéroport
                    'city': airport['City'],  # type: ignore  # Ville de l'aéroport
                    'country': airport['Country'],  # type: ignore  # Pays de l'aéroport
                    'alt': airport['Altitude'],  # type: ignore  # Altitude de l'aéroport
                    'utc': airport['Timezone'],  # type: ignore  # Fuseau horaire de l'aéroport
                    'type': airport['Type'],  # type: ignore  # Type de l'aéroport
                    'tz': airport['TzDatabaseTimeZone']  # type: ignore  # Fuseau horaire de la base de données
                }

                # Ajout des données de l'aéroport au DataFrame
                df_airports = pd.concat(
                    [df_airports, pd.DataFrame([datas])],
                    ignore_index=True
                )
            # Enregistrement du DataFrame mis à jour dans le fichier parquet
            df_airports.to_parquet(airports_parquet)
    else:
        return_value: bool = True
    
    return return_value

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
    lost_airports = df_flights[~df_flights['Origin'].isin(df_airports['iata'])]['Origin'].unique() # type: ignore
    log(f'Nombre d\'aéroports manquants : {len(lost_airports)}', DATA_LOG) # type: ignore
    return lost_airports.tolist() # type: ignore

# Création de la fonction de transformation des données de vols et d'aéroports
def get_flight_geo_info(flights_file: str, airports_file: str, error: bool = True) -> Tuple[pd.DataFrame, bool, str]:
    '''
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
    '''
    spark = SparkSession.builder \
        .appName("AirLines") \
        .master('local[*]') \
        .getOrCreate()

    # Chargement des données
    df_flights = spark.read.parquet(flights_file)
    df_airports = spark.read.parquet(airports_file)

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
            'iata', 'name', 'lat', 'long',
            'city', 'country', 'alt',
            'tz', 'utc'
    ]
    df_airports = df_airports.select(*airports_columns)

    # Rénomage des colonnes pour les aéroports de départ et d'arrivée
    # pour éviter les conflits de noms lors de la join_osture
    # '_o' pour l'aéroport de départ et '_d' pour l'aéroport d'arrivée
    airports_columns_renamed_o = {
        'iata': 'iata_o',
        'name': 'name_o',
        'lat': 'lat_o',
        'long': 'long_o',
        'city': 'city_o',
        'country': 'country_o',
        'alt': 'alt_o',
        'tz': 'tz_o',
        'utc': 'utc_o'
    }
    airports_columns_renamed_d = {
        'iata': 'iata_d',
        'name': 'name_d',
        'lat': 'lat_d',
        'long': 'long_d',
        'city': 'city_d',
        'country': 'country_d',
        'alt': 'alt_d',
        'tz': 'tz_d',
        'utc': 'utc_d'
    }

    # Création d'un df commun avec l'aéroport de départ et d'arrivée et les codes et points latitide/longitude
    df_flights_completed = df_flights.join(
        df_airports,
        df_flights['o'] == df_airports['iata'],
        how='inner',
    ).withColumnsRenamed(airports_columns_renamed_o).join(
        df_airports,
        df_flights['d'] == df_airports['iata'],
        how='inner'
    ).withColumnsRenamed(airports_columns_renamed_d)
    final_flight_count = df_flights_completed.count()  # Nombre de vols après traitement

    # Création du chemin pour enregistrer le fichier parquet
    path = join_os(abspath(join_os(dirname(__file__), '..')), 'data', 'processed')
    if not exists_os(path):
        makedirs(path)
    import data
    file_name = f'flights_completed_{year_val}.parquet'
    file_path = join_os(dirname(data.__file__), 'processed', file_name)
    df_flights_completed.repartition(4).write.mode('overwrite').parquet(file_path)
    log(f'Fichier traité et enregistré sous : {file_path}', DATA_LOG)

    # Vérification de l'absence de pertes de données
    if initial_flight_count == final_flight_count:
        message = f'Le nombre de vols traités est le même : {initial_flight_count} vols.'
        df = pd.read_parquet(file_path)  # relecture du fichier parquet pour le retourner en DataFrame pandas
        error = False  # Pas d'erreur
    else:
        message = f'Attention, le nombre de vols traités a changé : \n -- {initial_flight_count} vols avant traitement,\n -- {final_flight_count} vols après traitement.'
        df = pd.read_parquet(file_path)  # retour du DF qui sera retraité par la suite
        if error:
            error = True

    # Affichage du message de confirmation
    log(message, DATA_LOG)

    # Fermeture de la session Spark
    spark.stop()
    print("Session Spark fermée.")

    # Retourne le DataFrame final avec les informations de vols et d'aéroports
    return df, error, file_path


def process_flight_dataframe(parquet: str) -> pd.DataFrame:
    
    #Lecture du fichier parquet avec pandas
    df: pd.DataFrame = pd.read_parquet(parquet)

    # Création d'une variable de comparaison pour les doublons
    _colonnes_comparaison: list[str] = ['date', 'o', 'd', 'depart_prevu', 'arrivee_prevue', 'immat']

    # Suppression des doublons en gardant la ligne la plus complète
    df['nb_nan'] = df.isna().sum(axis=1)    # type: ignore
    df = (
        df
        .sort_values(by='nb_nan') # type: ignore
        .drop_duplicates(subset=_colonnes_comparaison, keep='first')
        .drop(columns='nb_nan')
        .sort_index()   # type: ignore
    )

    # Variables de colonnes suivant le traitement
    data_to_fill = [
        'depart', 'arrivee',
        'tps_avant_decollage', 'tps_apres_atterrissage',
        'heure_decollage', 'heure_atterrissage'
    ]
    data_to_date = ['date']
    data_to_time = [
        'depart_prevu', 'arrivee_prevue', 'depart', 'arrivee', 'tps_avant_decollage',
        'tps_apres_atterrissage', 'heure_decollage', 'heure_atterrissage'
    ]

    # Gestion des données manquantes. Les immat manquantes sont remplacées par 'UNKNOWN'
    df['immat'] = df['immat'].fillna('UNKNOWN')  # type: ignore
    for col in data_to_fill:
        df[col] = df[col].fillna(0).astype(int) # type: ignore

    for col in data_to_time:
        df[col] = df[col].apply(int_to_time)    # type: ignore

    for col in data_to_date:
        df[col] = pd.to_datetime(df[col], format='%Y-%m-%d')    # type: ignore

    # Suppression de la colonne 'immat' dans la liste de référence des colonnes de comparaison
    _colonnes_comparaison.pop(-1)

    # Création d'une colonne 'jumeau' pour indiquer les vols 'code-share' au modèle
    df['jumeau'] = df.duplicated(subset=_colonnes_comparaison, keep=False)  # type: ignore

    #Suppression des dernières lignes avec des NaNs (en général 0 à 5 lignes)
    df = df.dropna() # type: ignore

    df.info()

    #Conversion de immat en chaîne de caractères si elle existe dans le DataFrame
    if 'immat' in df.columns:
        df['immat'] = df['immat'].astype(str)
    
    #Conversion des chaînes de caractères en minuscules   
    str_cols = df.select_dtypes(include='object').columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.lower()

    #Envoi de la DataFrame nettoyée dans un fichier parquet avec gestion d'erreur explicite    
    try:
        output_path = parquet.replace(".parquet", "_processed.parquet")
        df.to_parquet(output_path, engine='pyarrow')
        print(f"Parquet écrit avec succès dans : {output_path}")
    except Exception as e:
        print(f"Erreur lors de l'écriture du parquet : {e}")
        raise

    #Retour de la fonction
    return df
