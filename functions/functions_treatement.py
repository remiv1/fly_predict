import pandas as pd
import numpy as np
from datetime import timedelta
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, year
from os import makedirs
from os.path import abspath, dirname, join as join_os, exists as exists_os
from typing import Tuple
from functions import functions_lufthansa as f_l
from functions.functions_time_weather import int_to_time
from typing import Any
from logs import log
import threading
import time
import os
from functools import wraps

DATA_LOG = 'data.log'

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def airplane_animation(func: Any) -> Any:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        stop_animation = False

        def animate():
            plane = "🛬"
            space = " " * 5
            altitude = ["     ", "        ", "           "]
            width = 60
            i = 0
            while not stop_animation:
                clear()
                print(altitude[0] + space * (i % width) + plane)
                print(altitude[1] + space * ((width - i) % width) + plane)
                print(altitude[2] + space * ((i // 2) % width) + plane)
                time.sleep(0.1)
                i += 1
            clear()
            print("🛬 Atterrissage réussi !")

        thread = threading.Thread(target=animate)
        thread.start()
        try:
            result = func(*args, **kwargs)
        finally:
            stop_animation = True
            thread.join()
        return result

    return wrapper

# Fonction de traitement d'un fichier d'aeroports (csv)
def airports_process(airports_file: str) -> str:
    '''
    Traite un fichier CSV d'aéroports pour le convertir en fichier parquet.
    -------------------
    :param airports_file: Chemin vers le fichier CSV des aéroports.
    -------------------
    :raises ValueError: Si le fichier n'existe pas ou est vide.
    -------------------
    colonnes conservées :
        - iata: Code IATA de l'aéroport
        - nom: Nom de l'aéroport
        - latitude: Latitude de l'aéroport
        - longitude: Longitude de l'aéroport
        - altitude: Altitude de l'aéroport
        - ville: Ville de l'aéroport
        - pays: Pays de l'aéroport
        - type: Type de l'aéroport
        - tz: Fuseau horaire de l'aéroport
        - utc: Décalage horaire de l'aéroport
    -------------------
    :return: Chemin vers le fichier parquet contenant les informations des aéroports.
    -------------------
    '''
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
        'name': 'nom',
        'city': 'ville',
        'country': 'pays',
        'timezone': 'tz',
        'timezone_offset': 'utc'
    })

    # Dépôt du fichier traité dans le dossier 'processed'
    import data # type: ignore
    path = join_os(dirname(data.__file__), 'processed')

    # Création du dossier 'processed' s'il n'existe pas
    if not exists_os(path):
        makedirs(path)
    file_name = 'airports.parquet'
    parquet_file_name = join_os(path, file_name)
    df.to_parquet(parquet_file_name, index=False)

    # Affichage du message de confirmation
    log(f"Fichier traité et enregistré sous : {parquet_file_name}", DATA_LOG)

    # Retourne le chemin du fichier parquet traité
    return parquet_file_name


# Fonction pour ajouter un aéroport à un fichier parquet
# Cette fonction prend en entrée le nom du fichier parquet, les informations de l'aéroport,
# et ajoute une nouvelle entrée pour l'aéroport dans le fichier parquet.

# Ajout d'aéroports au fichier parquet en fonction des codes IATA par liste
def airports_add(flights_parquet: str, airports_parquet: str) -> bool:
    '''
    Ajoute une liste d'aéroports à un fichier parquet existant.
    Cette fonction charge un fichier parquet contenant des informations sur les aéroports,
    ainsi qu'un fichier parquet contenant des informations sur les vols.
    Elle identifie les aéroports manquants dans le fichier des aéroports
    en comparant les codes IATA présents dans le fichier des vols.
    Si des aéroports manquants sont trouvés, elle les récupère via l'API Lufthansa
    récupère les altitudes par l'API Open Elevation,
    traite les données des aéroports manquants,
    et les ajoute au fichier parquet des aéroports.
    ------------------
    :param flights_parquet: Chemin vers le fichier parquet des vols.
    :param airports_parquet: Chemin vers le fichier parquet des aéroports.
    ------------------
    :raises ValueError: Si le fichier parquet des aéroports n'existe pas ou n'est pas un fichier parquet valide.
    ------------------
    :return: bool
        - True si des aéroports ont été ajoutés avec succès,
    '''
    # Charger le fichier parquet existant
    df_airports = pd.read_parquet(airports_parquet)

    #Trouver la liste des aéroports manquants dans le fichier des aéroports
    lost_airports = airports_get_missing(flights_file=flights_parquet, airport_file=airports_parquet)

    # Ajout des aéroports manquants s'il y en a
    if len(lost_airports) != 0:
        new_airports, airports_unknown = f_l.get_airports(lost_airports)
        # suppression des lignes contenant des aéroports inconnus
        if any(airport.strip() for airport in airports_unknown):
            log(f'Les aéroports suivants sont inconnus, ils ne seront pas traités : {airports_unknown}', DATA_LOG)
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
                    'nom': airport['Name'],  # type: ignore  # Nom de l'aéroport
                    'latitude': airport['Latitude'],  # type: ignore  # Latitude de l'aéroport
                    'longitude': airport['Longitude'],  # type: ignore  # Longitude de l'aéroport
                    'ville': airport['City'],  # type: ignore  # Ville de l'aéroport
                    'pays': airport['Country'],  # type: ignore  # Pays de l'aéroport
                    'altitude': airport['Altitude'],  # type: ignore  # Altitude de l'aéroport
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
    ------------------
    :param flights_file: Chemin vers le fichier parquet des vols.
    :param airport_file: Chemin vers le fichier parquet des aéroports.
    ------------------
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
    ------------------
    Création de fichier flights_completed_<year>.parquet
    Colonnes conservées :
        - date: Date du vol
        - jour_semaine: Jour de la semaine du vol
        - origine: Code IATA de l'aéroport de départ
        - destination: Code IATA de l'aéroport d'arrivée
        - est_annule: Indicateur si le vol est annulé (1) ou non (0)
        - est_detourne: Indicateur si le vol est détourné (1) ou non (0)
        - depart_prevu: Heure de départ prévue (format HHMM)
        - arrivee_prevue: Heure d'arrivée prévue (format HHMM)
        - depart: Heure de départ réelle (format HHMM)
        - arrivee: Heure d'arrivée réelle (format HHMM)
        - distance: Distance du vol en miles
        - cie_marketing: Code IATA de la compagnie aérienne de marketing
        - cie_operante: Code IATA de la compagnie aérienne opérante
        - immat: Numéro d'immatriculation de l'avion
        - tps_avant_decollage: Temps avant le décollage (en minutes)
        - tps_apres_atterrissage: Temps après l'atterrissage (en minutes)
        - heure_decollage: Heure de décollage (format HHMM)
        - heure_atterrissage: Heure d'atterrissage (format HHMM)
        - iata_o: Code IATA de l'aéroport de départ (détails géographiques)
        - nom_o: Nom de l'aéroport de départ
        - latitude_o: Latitude de l'aéroport de départ
        - longitude_o: Longitude de l'aéroport de départ
        - ville_o: Ville de l'aéroport de départ
        - pays_o: Pays de l'aéroport de départ
        - altitude_o: Altitude de l'aéroport de départ
        - tz_o: Fuseau horaire de l'aéroport de départ
        - utc_o: Décalage horaire de l'aéroport de départ
        - iata_d: Code IATA de l'aéroport d'arrivée (détails géographiques)
        - nom_d: Nom de l'aéroport d'arrivée
        - latitude_d: Latitude de l'aéroport d'arrivée
        - longitude_d: Longitude de l'aéroport d'arrivée
        - ville_d: Ville de l'aéroport d'arrivée
        - pays_d: Pays de l'aéroport d'arrivée
        - altitude_d: Altitude de l'aéroport d'arrivée
        - tz_d: Fuseau horaire de l'aéroport d'arrivée
        - utc_d: Décalage horaire de l'aéroport d'arrivée
    ------------------
    :return: DataFrame contenant les informations de vols avec les détails géographiques des aéroports
    :return: byte si retour 0, pas d'erreur, si retour 1, erreur
    :rtype: Tuple[pd.DataFrame, bytes]
    ------------------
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
        'Origin': 'origine',
        'Dest': 'destination',
        'Cancelled': 'est_annule',
        'Diverted': 'est_detourne',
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
            'iata', 'nom', 'latitude', 'longitude',
            'ville', 'pays', 'altitude',
            'tz', 'utc'
    ]
    df_airports = df_airports.select(*airports_columns)

    # Rénomage des colonnes pour les aéroports de départ et d'arrivée
    # pour éviter les conflits de noms lors de la join_osture
    # '_o' pour l'aéroport de départ et '_d' pour l'aéroport d'arrivée
    airports_columns_renamed_o = {
        'iata': 'iata_o',
        'nom': 'nom_o',
        'latitude': 'latitude_o',
        'longitude': 'longitude_o',
        'ville': 'ville_o',
        'pays': 'pays_o',
        'altitude': 'altitude_o',
        'tz': 'tz_o',
        'utc': 'utc_o'
    }
    airports_columns_renamed_d = {
        'iata': 'iata_d',
        'nom': 'nom_d',
        'latitude': 'latitude_d',
        'longitude': 'longitude_d',
        'ville': 'ville_d',
        'pays': 'pays_d',
        'altitude': 'altitude_d',
        'tz': 'tz_d',
        'utc': 'utc_d'
    }

    # Création d'un df commun avec l'aéroport de départ et d'arrivée et les codes et points latitide/longitude
    df_flights_completed = df_flights.join(
        df_airports,
        df_flights['origine'] == df_airports['iata'],
        how='inner',
    ).withColumnsRenamed(airports_columns_renamed_o).join(
        df_airports,
        df_flights['destination'] == df_airports['iata'],
        how='inner'
    ).withColumnsRenamed(airports_columns_renamed_d)
    final_flight_count = df_flights_completed.count()  # Nombre de vols après traitement

    # Création du chemin pour enregistrer le fichier parquet
    path = join_os(abspath(join_os(dirname(__file__), '..')), 'data', 'processed')
    if not exists_os(path):
        makedirs(path)
    import data # type: ignore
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

    # Retourne le DataFrame final avec les informations de vols et d'aéroports
    return df, error, file_path

@airplane_animation
def process_flight_dataframe(parquet: str) -> pd.DataFrame:
    '''
    Traite un fichier parquet de données de vols pour nettoyer les informations:
    - Supprime les doublons en gardant la ligne la plus complète
    - Gère les données manquantes
    - Convertit les heures et dates dans le format approprié
    - Crée une colonne 'jumeau' pour les vols 'code-share'
    - Convertit les chaînes de caractères en minuscules
    - Sépare les vols annulés, détournés et autres
    - Calcule la durée du vol et la durée prévue
    - Détecte les outliers de vitesse et les corrige
    - Enregistre le DataFrame nettoyé dans un nouveau fichier parquet.
    -------------------
    :param parquet: Chemin vers le fichier parquet à traiter.
    -------------------
    :raises ValueError: Si le fichier parquet n'existe pas ou est vide.
    -------------------
    :return: DataFrame pandas contenant les données de vols traitées.
    -------------------
    Exemple d'utilisation :
    df_flights_processed = process_flight_dataframe('path/to/flights.parquet')
    '''

    # Lecture du fichier parquet avec pandas
    df: pd.DataFrame = pd.read_parquet(parquet)

    # Nombre d'entrées avant le traitement
    _initial_count = df.shape[0]

    # Création d'une variable de comparaison pour les doublons
    _colonnes_comparaison: list[str] = ['date', 'origine', 'destination', 'depart_prevu', 'arrivee_prevue', 'immat']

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

    # Suppression des dernières lignes avec des NaNs (en général 0 à 5 lignes)
    df = df.dropna() # type: ignore

    # Conversion de immat en chaîne de caractères si elle existe dans le DataFrame
    if 'immat' in df.columns:
        df['immat'] = df['immat'].astype(str)

    # Conversion des chaînes de caractères en minuscules
    str_cols = df.select_dtypes(include='object').columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.lower()

    # Separation des vols annulés, détournés et autres
    df_annules = df[df['est_annule'] == 1].copy()  # type: ignore
    df_detournes = df[df['est_detourne'] == 1].copy()  # type: ignore
    df_autres = df[(df['est_annule'] == 0) & (df['est_detourne'] == 0)].copy()  # type: ignore

    # Création d'une colonne 'duree_vol' pour la durée du vol et 'duree_prevue' pour la durée prévue initialement
    df_autres['duree_vol'] = np.where(
        df_autres['arrivee'] < df_autres['depart'],
        df_autres['arrivee'] - df_autres['depart'] + pd.Timedelta(days=1),
        df_autres['arrivee'] - df_autres['depart']
    )
    df_autres['duree_prevue'] = np.where(
        df_autres['arrivee_prevue'] < df_autres['depart_prevu'],
        df_autres['arrivee_prevue'] - df_autres['depart_prevu'] + pd.Timedelta(days=1),
        df_autres['arrivee_prevue'] - df_autres['depart_prevu']
    )

    # Vérification des valeurs négatives dans 'duree_vol'
    valeurs_negatives: pd.DataFrame = df_autres[df_autres['duree_vol'] < pd.Timedelta(0)]
    if not valeurs_negatives.empty:
        log('Valeurs négatives dans \'duree_vol\':', DATA_LOG)
        log(valeurs_negatives[['date', 'origine', 'destination', 'depart', 'arrivee', 'duree_vol']], DATA_LOG)  # type: ignore

    val_neg: pd.DataFrame = df_autres[df_autres['duree_prevue'] < pd.Timedelta(0)]
    if not val_neg.empty:
        log('Valeurs négatives dans \'duree_prevue\':', DATA_LOG)
        log(val_neg[['date', 'origine', 'destination', 'depart_prevu', 'arrivee_prevue', 'duree_prevue']], DATA_LOG)    # type: ignore

    # Calcul des vitesses et détection des outliers
    df_autres['vitesse_presumee'] = df_autres['distance'] / df_autres['duree_vol'].dt.total_seconds() * 3600  # en miles/h
    Q1 = df_autres['vitesse_presumee'].quantile(0.25)   # type: ignore
    Q3 = df_autres['vitesse_presumee'].quantile(0.75)   # type: ignore
    IQR = Q3 - Q1

    # Détection des outliers
    df_autres['is_outlier'] = (
        (df_autres['vitesse_presumee'] < (Q1 - 1.5 * IQR)) |
        (df_autres['vitesse_presumee'] > (Q3 + 1.5 * IQR))
    )

    # Recalcul de l'arrivée du vol pour les outliers
    df_autres.loc[df_autres['is_outlier'], 'arrivee'] = (
        df_autres.loc[df_autres['is_outlier'], 'depart'] +
        df_autres.loc[df_autres['is_outlier'], 'duree_prevue'].apply(lambda x: timedelta(seconds=x.total_seconds()))    # type: ignore
    )

    # Concatenation de toutes les dataframes sans perdre aucune des données de chacune
    df_final = pd.concat([df_annules, df_detournes, df_autres], ignore_index=True, sort=False)  # type: ignore

    # Suppression des colonnes inutiles après traitement
    colonnes_a_supprimer: list[str] = [
        'is_outlier', 'vitesse_presumee', 'duree_prevue', 'duree_vol'
    ]
    df = df_final.drop(columns=colonnes_a_supprimer, errors='ignore')  # type: ignore

    # Nombre d'entrées après le traitement
    _final_count = df.shape[0]

    # Inscription des informations de traitement dans le log
    log(f'Nombre d\'entrées supprimées lors du traitement final : {_initial_count - _final_count}', DATA_LOG)

    # Envoi de la DataFrame nettoyée dans un fichier parquet avec gestion d'erreur explicite    
    try:
        output_path: str = parquet.replace(".parquet", "_processed.parquet")
        df.to_parquet(output_path, engine='pyarrow')
        log(f"Parquet écrit avec succès dans : {output_path}", DATA_LOG)
    except Exception as e:
        log(f"Erreur lors de l'écriture du parquet : {e}", DATA_LOG)
        raise

    # Retour de la fonction
    return df
