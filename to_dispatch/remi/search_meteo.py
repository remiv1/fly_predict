from pyspark.sql import SparkSession, DataFrame
from pyspark.sql.functions import col, to_date, year

# Création de la fonction de transformation des données de vols et d'aéroports
def donnes_vol_depart_arrivee_geo(fichier_vols: str, fichier_aeroports: str) -> DataFrame:
    """
    Fonction pour charger les données de vols et d'aéroports, 
    et créer un DataFrame avec les informations de départ et d'arrivée géographiques.
    
    :param fichier_vols: Chemin vers le fichier parquet des vols
    :param fichier_aeroports: Chemin vers le fichier parquet des aéroports
    :type fichier_vols: str
    :type fichier_aeroports: str
    -----
    Création de fichier flights_completed_<year>.parquet
    -----
    :return: DataFrame contenant les informations de vols avec les détails géographiques des aéroports
    :rtype: pyspark.sql.DataFrame
    -----
    Exemple d'utilisation :
    df_flights_completed = donnes_vol_depart_arrivee_geo(
        'path/to/flights.parquet',
        'path/to/airports.parquet'
    )
    -----
    Cette fonction charge les données de vols et d'aéroports, crée un DataFrame combiné
    avec les informations géographiques des aéroports de départ et d'arrivée.
    -----
    """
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

    depart = df_flights.count() # Nombre de vols avant traitement

    # Conservation de seulement les colonnes nécessaires
    columns_flights = [
            'FlightDate', 'DayOfWeek', 'Origin', 'Dest',
            'Cancelled', 'Diverted', 'CRSDepTime',
            'CRSArrTime', 'DepTime', 'ArrTime',
            'Distance', 'IATA_Code_Marketing_Airline',
            'IATA_Code_Operating_Airline', 'Tail_Number', 'TaxiOut',
            'TaxiIn', 'WheelsOff', 'WheelsOn'
    ]
    df_flights = df_flights.select(*columns_flights)
    # Rénomage des colonnes pour plus de clarté
    columns_flights_renamed = {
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
    df_flights = df_flights.withColumnsRenamed(columns_flights_renamed)

    # Filtrage du DataFrame des aéroports
    columns_airports = [
            'IATA', 'Latitude', 'Longitude',
            'City', 'Country', 'Altitude',
            'Timezone'
    ]
    df_airports = df_airports.select(*columns_airports)

    # Rénomage des colonnes pour les aéroports de départ et d'arrivée
    # pour éviter les conflits de noms lors de la jointure
    # '_o' pour l'aéroport de départ et '_d' pour l'aéroport d'arrivée
    columns_airports_renamed_o = {
        'IATA': 'IATA_o',
        'Latitude': 'lat_o',
        'Longitude': 'long_o',
        'City': 'ville_o',
        'Country': 'pays_o',
        'Altitude': 'alt_o',
        'Timezone': 'utc_o'
    }
    columns_airports_renamed_d = {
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
    ).withColumnsRenamed(columns_airports_renamed_o).join(
        df_airports,
        df_flights['d'] == df_airports['IATA'],
        how='inner'
    ).withColumnsRenamed(columns_airports_renamed_d)
    arrivee = df_flights_completed.count()  # Nombre de vols après traitement

    #Ecriture des résultats dans un fichier parquet
    nom_fichier = f'flights_completed_{year_val}.parquet'
    df_flights_completed.repartition(3).write.mode('overwrite').parquet(nom_fichier)
    if depart == arrivee:
        message = f"Le nombre de vols traités est le même : {depart} vols."
    else:
        message = f"Le nombre de vols traités est différent : {depart} vols au début du traitement, {arrivee} vols à l'arrivée."
    print(message)

    # Fermeture de la session Spark
    spark.stop()

    # Retourne le DataFrame final avec les informations de vols et d'aéroports
    return df_flights_completed

def nettoyage_donnees_vols(parquet: str) -> DataFrame:
    """
    Fonction de nettoyage des données de vols.
    
    :param parquet: fichier parquet issu de la fonction donnes_vol_depart_arrivee_geo
    :type parquet: str
    :return: DataFrame pré-traité
    :rtype: pyspark.sql.DataFrame
    enregistrement dans le fichier flights_pre_traited_<year>.parquet
    -----
    Exemple d'utilisation :
    df_pretraite = pre_traitement('flights_completed_<year>.parquet')
    -----
    Cette fonction sera utilisée pour nettoyer les données de vols.
    """
    # Ici, vous pouvez ajouter des opérations de pré-traitement spécifiques si nécessaire

    spark = SparkSession.builder \
        .appName("AirLines") \
        .config("spark.master", "local[*]") \
        .getOrCreate()
    
    # Chargement du fichier parquet
    df = spark.read.parquet(parquet)

    # Vérification de la présence de doublons

    # Suppression des doublons basés sur les colonnes 'date', 'o', 'd', 'depart_prevu', 'arrivee_prevue'

    # Vérifications de NaNs dans le fichier

    # Validation des éléments de remplacement ou de la suppression des lignes avec des NaNs
    # Vérification de la concommitance des NaNs dans les différentes colonnes

    # Enregistrement du DataFrame nettoyé dans un nouveau fichier parquet

    # Retour du DataFrame nettoyé
    return df