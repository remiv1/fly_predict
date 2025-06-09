import pandas as pd

def ajout_aeroport(fichier_parquet: str, name: str, iata: str, icao: str, latitude: float, longitude: float,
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
    max_airport_id = df_airports['AirportID'].max() if not df_airports.empty else 0

    # Ajouter une entrée pour l'aéroport
    datas = {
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

def get_lost_aeroports(flights_file: str, airport_file: str) -> list:
    """
    Récupère les aéroports d'un fichier de vols dont les informations dans le fichier aéroports sont manquantes.
    """
    df_flies = pd.read_parquet(flights_file)
    df_airports = pd.read_parquet(airport_file)
    # Récupérer les aéroports manquants
    lost_airports = df_flies[~df_flies['Origin'].isin(df_airports['IATA'])]['Origin'].unique()
    print(f"Nombre d'aéroports manquants : {len(lost_airports)}")
    return lost_airports.tolist()
'''
test = get_lost_aeroports(
    flights_file='parquet_non_traites/Combined_Flights_2022.parquet',
    airport_file='parquet_traites/airports.parquet'
)
print(f"Les aéroports manquants sont : {test}")


ajout_aeroport(
    fichier_parquet='parquet_traites/airports.parquet',
    name='Kearney Regional Airport',
    iata='EAR',
    icao='KEAR',
    latitude=40.72694,
    longitude=-9900667,
    city='Kearney',
    country='USA',
    altitude=2131,
    timezone=-5,
    dst='',
    type_='airport',
    tz_database_time_zone='America/Chicago'
)
ajout_aeroport(
    fichier_parquet='parquet_traites/airports.parquet',
    name='Willinston Basin International Airport',
    iata='XWA',
    icao='KXWA',
    latitude=48.25972,
    longitude=-103.75056,
    city='Williston',
    country='USA',
    altitude=2353,
    timezone=-5,
    dst='',
    type_='airport',
    tz_database_time_zone='America/Denver'
)
'''

