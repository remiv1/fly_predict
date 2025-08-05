import pandas as pd
import numpy as np
import shutil
import gc
from datetime import timedelta, time
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, year
from os import makedirs, listdir, remove as remove_file
from os.path import abspath, dirname, join as join_os, exists as exists_os, basename
from functions import functions_lufthansa as f_l, functions_chargement as f_c, DATA_LOG, AIRPORT_FILE
from functions.functions_time_weather import int_to_time, time_to_string
from typing import Any, Tuple, List
from logs import log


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
    -------------------
    :return: Chemin vers le fichier parquet contenant les informations des aéroports.
    -------------------
    '''
    if not exists_os(airports_file):
        raise ValueError(f"Le fichier {airports_file} n'existe pas.")

    df: pd.DataFrame = pd.read_csv(filepath_or_buffer=airports_file, sep=",", header=0)  # type: ignore
    if df.empty:
        raise ValueError(f"Le fichier {airports_file} est vide.")

    # Nettoyage des données
    df = df.loc[~(df['iata'] == '\\N')]  # Suppression des lignes sans code IATA # type: ignore
    # type: ignore  # Suppression des lignes avec des valeurs manquantes
    df = df.dropna(subset=['iata', 'name', 'latitude', 'longitude', 'city'])    # type: ignore

    # Conservation des seules colonnes souhaitées
    df = df[[
        'iata', 'name',
        'latitude', 'longitude', 'altitude',
        'city', 'country']]  # type: ignore

    # Renommage des colonnes pour une meilleure lisibilité
    df = df.rename(columns={
        'name': 'nom',
        'city': 'ville',
        'country': 'pays'
    })

    # Dépôt du fichier traité dans le dossier 'processed'
    import data  # type: ignore
    path = join_os(dirname(data.__file__), 'processed')

    # Création du dossier 'processed' s'il n'existe pas
    if not exists_os(path):
        makedirs(path)
    file_name = AIRPORT_FILE
    parquet_file_name = join_os(path, file_name)
    df.to_parquet(parquet_file_name, index=False)

    # Affichage du message de confirmation
    log(f"Fichier traité et enregistré sous : {parquet_file_name}", DATA_LOG)

    # Retourne le chemin du fichier parquet traité
    return parquet_file_name


# Ajout d'aéroports au fichier parquet en fonction des codes IATA par liste
def airports_add(flights_parquet: str, airports_parquet: str, initial: bool = True) -> Tuple[bool, str, str]:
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
    :return: str
        - Chemin vers le fichier de nouveaux aéroports.
    :return: str
        - Chemin vers le fichier parquet de l'ensemble des aéroports mis à jour.
    '''
    # Charger le fichier parquet existant
    log(f"Chargement du fichier parquet des aéroports : {airports_parquet}", DATA_LOG)
    df_airports = pd.read_parquet(airports_parquet)

    # Trouver la liste des aéroports manquants dans le fichier des aéroports
    lost_airports = airports_get_missing(flights_file=flights_parquet, airport_file=airports_parquet, initial=initial)  # type: ignore
    airport_file_name: str = airports_parquet

    # Ajout des aéroports manquants s'il y en a
    if len(lost_airports) != 0:
        log(f"Recherche des aéroports manquants dans l'API Lufthansa pour les IATA : {lost_airports}", DATA_LOG)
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
                    'altitude': airport['Altitude']  # type: ignore  # Altitude de l'aéroport
                }

                # Ajout des données de l'aéroport au DataFrame
                df_airports = pd.concat(
                    [df_airports, pd.DataFrame([datas])],
                    ignore_index=True
                )
            # Enregistrement du DataFrame mis à jour dans le fichier parquet
            if initial:
                df_airports.to_parquet(airports_parquet)
            else:
                airport_file_name = airports_parquet.replace('.parquet', '_added.parquet')
                df_airports.to_parquet(airport_file_name, index=False)
                df_airports.to_parquet(airports_parquet, method='append', index=False)  # type: ignore
    else:
        return_value: bool = True

    return return_value, airport_file_name, airports_parquet


def airports_get_missing(flights_file: str, airport_file: str, initial: bool = True) -> list[str]:  # type: ignore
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
    log(f"Chargement des fichiers : {flights_file} et {airport_file}", DATA_LOG)

    # Récupérer les aéroports manquants
    if initial:
        log(f"Récupération des aéroports manquants dans le fichier de vols : {flights_file}", DATA_LOG)
        lost_airports = df_flights[~df_flights['Origin'].isin(df_airports['iata'])]['Origin'].unique()  # type: ignore
        log(f'Nombre d\'aéroports manquants : {len(lost_airports)}', DATA_LOG)  # type: ignore
        return lost_airports.tolist()  # type: ignore
    else:
        log(f"Récupération des aéroports manquants dans le fichier de vols : {flights_file}", DATA_LOG)
        lost_airports_origine = df_flights[~df_flights['origine'].isin(df_airports['iata'])]['origine'].unique()  # type: ignore
        lost_airports_destination = df_flights[~df_flights['destination'].isin(df_airports['iata'])]['destination'].unique()  # type: ignore
        lost_airports = np.concatenate((lost_airports_origine, lost_airports_destination))  # type: ignore
        lost_airports = np.unique(lost_airports)  # type: ignore
        log(f'Nombre total d\'aéroports manquants : {len(lost_airports)}', DATA_LOG)  # type: ignore
        return lost_airports.tolist()  # type: ignore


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
        - tps_apres_aterrissage: Temps après l'aterrissage (en minutes)
        - heure_decollage: Heure de décollage (format HHMM)
        - heure_aterrissage: Heure d'aterrissage (format HHMM)
        - iata_o: Code IATA de l'aéroport de départ (détails géographiques)
        - nom_o: Nom de l'aéroport de départ
        - latitude_o: Latitude de l'aéroport de départ
        - longitude_o: Longitude de l'aéroport de départ
        - ville_o: Ville de l'aéroport de départ
        - pays_o: Pays de l'aéroport de départ
        - altitude_o: Altitude de l'aéroport de départ
        - iata_d: Code IATA de l'aéroport d'arrivée (détails géographiques)
        - nom_d: Nom de l'aéroport d'arrivée
        - latitude_d: Latitude de l'aéroport d'arrivée
        - longitude_d: Longitude de l'aéroport d'arrivée
        - ville_d: Ville de l'aéroport d'arrivée
        - pays_d: Pays de l'aéroport d'arrivée
        - altitude_d: Altitude de l'aéroport d'arrivée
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

    # suppression de la colonne 'year' car elle n'est pas nécessaire pour le traitement
    df_flights = df_flights.drop('year')

    initial_flight_count = df_flights.count()  # Nombre de vols avant traitement

    # Conservation de seulement les colonnes nécessaires
    flights_columns = [
        'FlightDate', 'DayOfWeek', 'Origin', 'Dest',
        'Cancelled', 'Diverted', 'CRSDepTime',
        'CRSArrTime', 'DepTime', 'ArrTime',
        'Distance', 'IATA_Code_Marketing_Airline',
        'IATA_Code_Operating_Airline', 'Tail_Number', 'TaxiOut',
        'TaxiIn', 'WheelsOff', 'WheelsOn', 'ArrDelay', 'DepDelay'
    ]
    df_flights = df_flights.select(*flights_columns)
    # Rénomage des colonnes pour plus de clarté
    flights_columns_renamed = {
        'FlightDate': 'date_vol',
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
        'TaxiIn': 'tps_apres_aterrissage',
        'WheelsOff': 'heure_decollage',
        'WheelsOn': 'heure_aterrissage',
        'DepDelay': 'retard_depart',
        'ArrDelay': 'retard_arrivee'
    }
    df_flights = df_flights.withColumnsRenamed(flights_columns_renamed)

    # Filtrage du DataFrame des aéroports
    airports_columns = [
        'iata', 'nom', 'latitude', 'longitude',
        'ville', 'pays', 'altitude'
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
        'altitude': 'altitude_o'
    }
    airports_columns_renamed_d = {
        'iata': 'iata_d',
        'nom': 'nom_d',
        'latitude': 'latitude_d',
        'longitude': 'longitude_d',
        'ville': 'ville_d',
        'pays': 'pays_d',
        'altitude': 'altitude_d'
    }

    # Création d'un df commun avec l'aéroport de départ et d'arrivée et les codes et points latitide/longitude
    df_flights_completed = df_flights.join(
        df_airports,
        df_flights['origine'] == df_airports['iata'],
        how='inner'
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
    import data  # type: ignore
    file_name = f'flights_completed_{year_val}.parquet'
    file_path = join_os(dirname(data.__file__), 'processed', file_name)
    df_flights_completed.write.mode('overwrite').parquet(file_path)

    # Vérification de l'absence de pertes de données
    if initial_flight_count == final_flight_count:
        message = f'Le nombre de vols traités est le même : {initial_flight_count} vols.'
        df = pd.read_parquet(file_path)  # relecture du fichier parquet pour le retourner en DataFrame pandas
        error = False  # Pas d'erreur
        shutil.rmtree(file_path)  # Suppression du fichier parquet pour éviter les doublons
    else:
        message = (f'Attention, le nombre de vols traités a changé : \n -- {initial_flight_count} vols avant traitement,'
                   f'\n -- {final_flight_count} vols après traitement.')
        df = pd.read_parquet(file_path)  # retour du DF qui sera retraité par la suite
        if error:
            error = True

    # Affichage du message de confirmation
    log(message, DATA_LOG)

    # Fermeture de la session Spark
    spark.stop()
    del spark
    gc.collect()

    # Retourne le DataFrame final avec les informations de vols et d'aéroports
    return df, error, file_path


def process_flight_dataframe(df: pd.DataFrame, filename: str, initial: bool = True) -> Tuple[pd.DataFrame, str]:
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
    - Supprime les lignes avec des NaNs si initial est True.
    -------------------
    :param df: DataFrame pandas contenant les données de vols à traiter.
    :param filename: Chemin vers le fichier parquet à traiter.
    :param initial: Booléen indiquant si c'est le traitement initial (True) ou un traitement ultérieur (False).
    -------------------
    :raises ValueError: Si le DataFrame est vide ou si le fichier parquet n'existe pas.
    -------------------
    :return: DataFrame pandas contenant les données de vols traitées.
    :return: Chemin du fichier parquet traité.
    -------------------
    Exemple d'utilisation :
    df_flights_processed = process_flight_dataframe(df, 'path/to/flights.parquet', initial=False)
    '''

    # Nombre d'entrées avant le traitement
    log(f"Traitement du fichier : {filename}", DATA_LOG)
    _initial_count = df.shape[0]

    # Création d'une variable de comparaison pour les doublons
    _colonnes_comparaison: list[str] = [
        'date_vol', 'origine', 'destination',
        'depart_prevu', 'arrivee_prevue', 'immat'
    ]

    # Suppression des doublons en gardant la ligne la plus complète
    df['nb_nan'] = df.isna().sum(axis=1)    # type: ignore
    df = (
        df
        .sort_values(by='nb_nan')  # type: ignore
        .drop_duplicates(subset=_colonnes_comparaison, keep='first')
        .drop(columns='nb_nan')
        .sort_index()   # type: ignore
    )

    # Variables de colonnes suivant le traitement
    data_to_fill = [
        'depart', 'arrivee',
        'tps_avant_decollage', 'tps_apres_aterrissage',
        'heure_decollage', 'heure_aterrissage', 'depart_prevu',
        'arrivee_prevue', 'retard_depart', 'retard_arrivee'
    ]
    data_to_date = ['date_vol']
    data_to_time = [
        'depart_prevu', 'arrivee_prevue', 'depart', 'arrivee', 'tps_avant_decollage',
        'tps_apres_aterrissage', 'heure_decollage', 'heure_aterrissage'
    ]
    data_outliers = ['retard_depart', 'retard_arrivee']

    # Gestion des outliers sur les retards
    for column in data_outliers:
        Q1 = df[column].quantile(0.25)  # type: ignore
        Q3 = df[column].quantile(0.75)  # type: ignore
        IQR = Q3 - Q1
        df[f'is_outlier_{column}'] = (
            (df[column] < (Q1 - 1.5 * IQR)) |
            (df[column] > (Q3 + 1.5 * IQR))
        )
    df = df[df[[f'is_outlier_{col}' for col in data_outliers]].any(axis=1) == False]
    log(f"Nombre d'outliers supprimés : {df.shape[0] - _initial_count}", DATA_LOG)

    # Gestion des données manquantes. Les immat manquantes sont remplacées par 'UNKNOWN'
    df['immat'] = df['immat'].fillna('UNKNOWN')  # type: ignore
    for column in data_to_fill:
        try:
            df[column] = df[column].fillna(0).astype(int)  # type: ignore
        except TypeError as t:
            if "int() argument must be a string, a bytes-like object or a real number" in str(t):
                df[column] = df[column].fillna(time(0))  # type: ignore
        except Exception as e:
            log(f"Erreur lors de la conversion de {column} en entier : {e}", DATA_LOG)

    if initial:
        for column in data_to_time:
            try:
                df[column] = df[column].apply(int_to_time).fillna(pd.Timedelta(0))    # type: ignore
            except Exception as e:
                log(f"Erreur lors de la conversion de {column} en temps : {e}", DATA_LOG)

    for column in data_to_date:
        try:
            df[column] = pd.to_datetime(df[column], format='%Y-%m-%d')    # type: ignore
        except Exception as e:
            log(f"Erreur lors de la conversion de {column} en date : {e}", DATA_LOG)

    # Suppression de la colonne 'immat' dans la liste de référence des colonnes de comparaison
    _colonnes_comparaison.pop(-1)

    # Création d'une colonne 'jumeau' pour indiquer les vols 'code-share' au modèle
    df['est_jumeau'] = df.duplicated(subset=_colonnes_comparaison, keep=False)  # type: ignore


    # Suppression des dernières lignes avec des NaNs (en général 0 à 9 lignes)
    if initial:
        df = df.dropna()  # type: ignore

        # Conversion de immat en chaîne de caractères si elle existe dans le DataFrame
        if 'immat' in df.columns:
            df['immat'] = df['immat'].astype(str)

        # Création d'une colonne 'duree_vol' pour la durée du vol et 'duree_prevue' pour la durée prévue initialement
        df['duree_vol'] = np.where(
            df['arrivee'] < df['depart'],
            df['arrivee'] - df['depart'] + pd.Timedelta(days=1),
            df['arrivee'] - df['depart']
        )
        df['duree_prevue'] = np.where(
            df['arrivee_prevue'] < df['depart_prevu'],
            df['arrivee_prevue'] - df['depart_prevu'] + pd.Timedelta(days=1),
            df['arrivee_prevue'] - df['depart_prevu']
        )

        # Vérification des valeurs négatives dans 'duree_vol'
        valeurs_negatives: pd.DataFrame = df.loc[df['duree_vol'] < pd.Timedelta(0)]
        if not valeurs_negatives.empty:
            log('Valeurs négatives dans \'duree_vol\':', DATA_LOG)
            log(valeurs_negatives[['date_vol', 'origine', 'destination',
                'depart', 'arrivee', 'duree_vol']], DATA_LOG)  # type: ignore

        val_neg: pd.DataFrame = df.loc[df['duree_prevue'] < pd.Timedelta(0)]
        if not val_neg.empty:
            log('Valeurs négatives dans \'duree_prevue\':', DATA_LOG)
            log(val_neg[['date_vol', 'origine', 'destination', 'depart_prevu',
                'arrivee_prevue', 'duree_prevue']], DATA_LOG)    # type: ignore

        # Calcul des vitesses et détection des outliers
        df['vitesse_presumee'] = df['distance'] / df['duree_vol'].dt.total_seconds() * 3600  # en miles/h
        Q1 = df['vitesse_presumee'].quantile(0.25)   # type: ignore
        Q3 = df['vitesse_presumee'].quantile(0.75)   # type: ignore
        IQR = Q3 - Q1   # type: ignore

        # Détection des outliers
        df['is_outlier'] = (
            (df['vitesse_presumee'] < (Q1 - 1.5 * IQR)) |
            (df['vitesse_presumee'] > (Q3 + 1.5 * IQR))
        )

        # Recalcul de l'arrivée du vol pour les outliers
        df.loc[df['is_outlier'], 'arrivee'] = (
            df.loc[df['is_outlier'], 'depart'] +
            df.loc[df['is_outlier'], 'duree_prevue'].apply(lambda x: timedelta(seconds=x.total_seconds()))    # type: ignore
        )

        # Suppression des colonnes inutiles après traitement
        colonnes_a_supprimer: list[str] = [
            'is_outlier', 'vitesse_presumee', 'duree_prevue',
            'duree_vol', 'is_outlier_retard_depart', 'is_outlier_retard_arrivee'
        ]
        df = df.drop(columns=colonnes_a_supprimer, errors='ignore')  # type: ignore
    else:
        for column in data_to_date:
            df[column] = df[column].astype(str)

    # Conversion des colonnes de type heure en chaîne de caractères
    for column in data_to_time:
        try:
            df[column] = df[column].fillna(pd.Timedelta(0)).apply(time_to_string).astype(str)    # type: ignore
        except Exception as e:
            log(f"Erreur lors de la conversion de {column} en chaîne de caractères : {e}", DATA_LOG)

    # Nombre d'entrées après le traitement
    _final_count = df.shape[0]

    # Inscription des informations de traitement dans le log
    log(f'Nombre d\'entrées supprimées lors du traitement final : {_initial_count - _final_count}', DATA_LOG)

    # Envoi de la DataFrame nettoyée dans un fichier parquet avec gestion d'erreur explicite
    try:
        output_path: str = filename.replace(".parquet", "_processed.parquet")
        df.to_parquet(output_path, engine='pyarrow')
        log(f"Parquet écrit avec succès dans : {output_path}", DATA_LOG)
    except Exception as e:
        log(f"Erreur lors de l'écriture du parquet : {e}", DATA_LOG)
        raise

    # Retour de la fonction
    return df, output_path


def init_processed_data() -> Tuple[str, list[str]]:
    '''Initialise le dossier de données et crée un log de départ pour le traitement des données
    pour enfin procéder au pré-traitement et au traitement des données de vols et d'aéroports.
    
    :return: Tuple contenant le chemin du fichier des aéroports et une liste des fichiers de vols traités.
    '''
    # Création d'un log de départ
    DATA_LOG = 'data.log'
    log('Début du traitement des données', DATA_LOG)

    import data  # type: ignore

    data_path = dirname(data.__file__)

    # Téléchargement de la donnée ou récupération des fichiers existants
    data_raw_path = join_os(data_path, 'raw')
    data_processed_path = join_os(data_path, 'processed')
    if not exists_os(join_os(data_raw_path, 'Combined_Flights_2018.parquet')):
        flights_files = sorted(f_c.download_data(source='robikscube/flight-delay-dataset-20182022', format='.parquet'))
    else:
        flights_files = sorted([join_os(data_raw_path, file) for file in listdir(data_raw_path) if file.endswith('.parquet')])
    if not exists_os(join_os(data_raw_path, 'airport.csv')):
        airports_file = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')
        log(f'Fichier airports.csv traité et enregistré dans {join_os(data_processed_path, "airports.parquet")}', DATA_LOG)
        airports = airports_process(airports_file[0])
        log(f'Fichier airports.csv traité et enregistré dans {airports}', DATA_LOG)
    elif not exists_os(join_os(data_processed_path, AIRPORT_FILE)):
        airports_file = join_os(data_raw_path, 'airport.csv')
        airports = airports_process(airports_file)
        log(f'Fichier airports.csv traité et enregistré dans {airports}', DATA_LOG)
    else:
        airports = join_os(data_processed_path, AIRPORT_FILE)

    # Traitement des données de vols et récupération des informations géographiques
    flights_return: list[str] = []
    for raw_flights_file in flights_files:
        error = True
        while error:
            file_name = basename(raw_flights_file)
            log(f'Traitement du fichier {file_name}...', DATA_LOG)
            df, error, silver_flights_file = get_flight_geo_info(flights_file=raw_flights_file, airports_file=airports)
            log(f'erreurs rencontrées en pré-traitement : {error}', DATA_LOG)
            # Si une erreur est rencontrée, on ajoute les aéroports manquants et on relance le traitement
            if error:
                log(
                    f'Erreur lors du traitement du fichier {raw_flights_file}, récupération des aéroports manquants...',
                    DATA_LOG)
                aa, _, _ = airports_add(raw_flights_file, airports)
                if not aa:
                    log(
                        f'Erreur lors de l\'ajout des aéroports manquants pour le fichier {raw_flights_file}.\n'
                        f'Les aéroports sont absents dans la base Lufthansa.\nLes lignes en question ont été supprimées.',
                        DATA_LOG)
                    _, gold_flight_file = process_flight_dataframe(df, silver_flights_file)
                    flights_return.append(gold_flight_file)
                    shutil.rmtree(silver_flights_file)
                    break
            # Sinon, on procède au traitement final du DataFrame
            else:
                _, gold_flight_file = process_flight_dataframe(df, silver_flights_file)
                flights_return.append(gold_flight_file)

    log('Traitement des données de vols terminé.', DATA_LOG)
    return airports, flights_return


def create_flights_dataset(flights_files: list[str]) -> bool:
    '''Crée un fichier de données unique à partir des fichiers de vols traités.
    -------------------
    :param flights_files: Liste des fichiers de vols à traiter.
    :return: Chemin du fichier de données créé.
    '''
    import data

    # Chargement des données
    log(f"Chargement des fichiers de vols : {flights_files}", DATA_LOG)
    dfs: List[pd.DataFrame] = []
    for flights_file in flights_files:
        log(f"Chargement du fichier : {flights_file}", DATA_LOG)
        df = pd.read_parquet(flights_file)
        dfs.append(df)
    
    # Concaténation des DataFrames
    log("Concaténation des DataFrames de vols", DATA_LOG)
    all_flights = pd.concat(dfs, ignore_index=True)

    # Sauvegarde du fichier de données
    log("Sauvegarde du fichier de données de vols", DATA_LOG)
    output_path = join_os(dirname(data.__file__), 'processed', 'flights.parquet')

    try:
        all_flights.to_parquet(output_path, index=False)
        log(f"Fichier de données créé avec succès : {output_path}", DATA_LOG)
        # Suppression des fichiers intermédiaires
        for flights_file in flights_files:
            try:
                remove_file(flights_file)
                log(f"Fichier intermédiaire supprimé avec succès : {flights_file}", DATA_LOG)
            except Exception as e:
                log(f"Erreur lors de la suppression du fichier {flights_file} : {e}", DATA_LOG)
        return True
    except Exception as e:
        log(f"Erreur lors de la création du fichier de données : {e}", DATA_LOG)
        return False


def remove_raw_data_files() -> List[bool]:
    '''Supprime les fichiers bruts de données pour libérer de l'espace disque.
    -------------------
    :return: None
    '''
    import data

    raw_data_path = join_os(dirname(data.__file__), 'raw')
    if exists_os(raw_data_path):
        return_log: List[bool] = []
        for file in listdir(raw_data_path):
            file_path = join_os(raw_data_path, file)
            try:
                remove_file(file_path)
                log(f"Fichier brut supprimé avec succès : {file_path}", DATA_LOG)
                return_log.append(True)
            except Exception as e:
                log(f"Erreur lors de la suppression du fichier {file_path} : {e}", DATA_LOG)
                return_log.append(False)
        return return_log
    else:
        log(f"Aucun fichier brut à supprimer dans : {raw_data_path}", DATA_LOG)
        return [True]
    
