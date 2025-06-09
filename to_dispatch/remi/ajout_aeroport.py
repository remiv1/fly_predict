import pandas as pd

def ajout_aeroport(fichier_parquet: str, name: str, icao: str, latitude: float, longitude: float,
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
