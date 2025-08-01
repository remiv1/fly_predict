import openmeteo_requests  # type: ignore
from typing import Any
import pandas as pd
import requests_cache
from retry_requests import retry  # type: ignore
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from logs import log
from functions import DATA_LOG


def convert_timedelta(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    '''
    Convertit les colonnes d'un DataFrame contenant des durées au format timedelta en chaînes de caractères au format HH:MM:SS.
    ---------------
    :param df: Le DataFrame à modifier
        :type df: pd.DataFrame
    :param columns: La liste des colonnes à convertir
        :type columns: list[str]
    ---------------
    :return: Le DataFrame modifié
        :rtype: pd.DataFrame
    ---------------
    Exemple:
    >>> df = pd.DataFrame({'durée': [pd.Timedelta(hours=1, minutes=30), pd.Timedelta(hours=2, minutes=45)]})
    >>> convert_timedelta(df, ['durée'])
    >>> print(df)
    '''
    for col in columns:
        if col in df.columns:
            df[col] = df[col].apply(    # type: ignore
                lambda x: str(pd.to_timedelta(x)).split(" ")[-1] if pd.notnull(x) else None  # type: ignore
            )
    return df


def int_to_time(hhmm: int) -> pd.Timedelta:
    '''
    Récupère une durée au format HHMM et la convertit en pd.Timedelta.
    ---------------
    :param hhmm: Durée au format HHMM (ex: 1230 pour 12h30)
    :type hhmm: int
    ---------------
    :return: Chaîne de caractères représentant la durée au format HH:MM:SS
    :rtype: pd.Timedelta
    ---------------
    Exemple:
    >>> int_to_time(1230)
    Timedelta('0 days 12:30:00')
    '''
    hh = hhmm // 100
    mm = hhmm % 100
    return pd.Timedelta(hours=hh, minutes=mm)


def time_to_string(timedelta: pd.Timedelta) -> str:
    '''
    Convertit un objet pd.Timedelta en chaîne de caractères au format HH:MM:SS.
    ---------------
    :param timedelta: L'objet pd.Timedelta à convertir
    :type timedelta: pd.Timedelta
    ---------------
    :return: Chaîne de caractères représentant la durée au format HH:MM:SS
    :rtype: str
    ---------------
    Exemple:
    >>> time_to_string(pd.Timedelta(hours=1, minutes=30))
    '01:30:00'
    '''
    total_seconds = int(timedelta.total_seconds())
    hours, remainder = divmod(total_seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}"


def periode_jour(h: str) -> str:
    '''
    Détermine la période de la journée en fonction de l'heure donnée.
    ---------------
    :param h: Heure au format 'HH:MM:SS'
    :type h: str
    ---------------
    :return: Période de la journée ('matin', 'aprem', 'soir', 'nuit')
    :rtype: str
    '''
    dt = pd.to_datetime(h, format='%H:%M:%S', errors='coerce')  # type: ignore
    hr = dt.hour
    if 6 <= hr < 12: return 'matin'
    elif 12 <= hr < 18: return 'aprem'
    elif 18 <= hr < 22: return 'soir'
    else: return 'nuit'


def time_to_float(time_str: pd.Timestamp) -> float:
    '''
    Convertit une chaîne de caractères représentant une heure au format 'HH:MM:SS'
    en un nombre décimal représentant le nombre d'heures.
    ---------------
    :param time_str: Heure au format 'HH:MM:SS'
    :type time_str: pd.Timestamp
    ---------------
    :return: Nombre d'heures en format décimal
    :rtype: float
    ---------------
    Exemple:
    >>> time_to_float('12:30:00')
    12.5
    '''
    h, m, s = map(int, time_str.split(':')) # type: ignore
    return h * 60 + m + s / 60


def get_altitude(latitude: float, longitude: float) -> float:
    '''
    Récupère l'altitude d'une localisation donnée en utilisant l'API Open-Elevation.

    :param latitude: Latitude de la localisation
    :param longitude: Longitude de la localisation
    :return: Altitude en mètres
    :rtype: float
    '''
    # Charger les variables d'environnement depuis le fichier .env
    load_dotenv()

    # Setup the Open-Elevation API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after=-1)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)

    url: str = os.getenv('GEO_API_URL')  # type: ignore
    if not url:
        log("La variable d'environnement GEO_API_URL n'est pas définie.", DATA_LOG)
        raise ValueError("La variable d'environnement GEO_API_URL n'est pas définie.")
    params: dict[str, str] = {
        "locations": f"{latitude},{longitude}"
    }

    response = retry_session.get(url, params=params)  # type: ignore

    if response.status_code == 200:
        data = response.json()
        if data['results']:
            elevation_meters = data['results'][0]['elevation']
            elevation_feet = elevation_meters * 3.28084
            return elevation_feet
        else:
            log(f"Aucune donnée d'altitude trouvée pour les coordonnées {latitude}, {longitude}.", DATA_LOG)
            raise ValueError("No elevation data found for the given coordinates.")
    else:
        log(f"Erreur lors de la récupération des données d'altitude : {response.status_code} - {response.text}", DATA_LOG)
        raise ValueError(f"Error fetching elevation data: {response.status_code} - {response.text}")


def recup_meteo(latitude: float, longitude: float, date: str, hour: str) -> pd.DataFrame:   # type: ignore
    '''
    Récupère les données météorologiques pour une localisation donnée à une heure et une date spécifique.

    :param latitude: Latitude de la localisation
    :param longitude: Longitude de la localisation
    :param date: Date au format 'YYYY-MM-DD'
    :param hour: Heure au format 'HH:MM:SS'
    :return: DataFrame contenant les données météorologiques pour l'heure entourant l'heure demandée à la date demandée
    :rtype: pd.DataFrame
    '''
    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after=-1)
    retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
    openmeteo = openmeteo_requests.Client(session=retry_session)  # type: ignore

    # Modification de l'heure en arrondissant à l'heure la plus proche
    hour = datetime.strptime(hour, '%H:%M:%S')  # type: ignore
    hour: datetime = hour.replace(minute=0,
                        second=0) + timedelta(hours=1) if hour.minute >= 30 else hour.replace(minute=0,
                                                                                              second=0)  # type: ignore
    hour = hour.strftime('%H:%M:%S')    # type: ignore

    # Récupération des données météorologiques par l'API Open-Meteo
    URL_METEO = os.getenv('METEO_API_URL')
    params: dict[str, Any] = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": date,
        "end_date": date,
        "hourly": [
            "temperature_2m",
            "rain",
            "snowfall",
            "cloud_cover_low",
            "cloud_cover_mid",
            "cloud_cover_high",
            "wind_speed_10m",
            "soil_temperature_0_to_7cm"
        ]
    }
    responses = openmeteo.weather_api(URL_METEO, params=params)   # type: ignore

    # Récupération de la première localisation dans la réponse
    response = responses[0]

    # Récupération des données horaires
    hourly = response.Hourly()
    hourly_temperature_2m = hourly.Variables(0).ValuesAsNumpy()             # type: ignore
    hourly_rain = hourly.Variables(1).ValuesAsNumpy()                       # type: ignore
    hourly_snowfall = hourly.Variables(2).ValuesAsNumpy()                   # type: ignore
    hourly_cloud_cover_low = hourly.Variables(3).ValuesAsNumpy()            # type: ignore
    hourly_cloud_cover_mid = hourly.Variables(4).ValuesAsNumpy()            # type: ignore
    hourly_cloud_cover_high = hourly.Variables(5).ValuesAsNumpy()           # type: ignore
    hourly_wind_speed_10m = hourly.Variables(6).ValuesAsNumpy()             # type: ignore
    hourly_soil_temperature_0_to_7cm = hourly.Variables(7).ValuesAsNumpy()  # type: ignore

    hourly_data = {"date": pd.date_range(
        start=pd.to_datetime(hourly.Time(), unit="s", utc=True),  # type: ignore
        end=pd.to_datetime(hourly.TimeEnd(), unit="s", utc=True),  # type: ignore
        freq=pd.Timedelta(seconds=hourly.Interval()),               # type: ignore
        inclusive="left"
    )}

    hourly_data["temperature_2m"] = hourly_temperature_2m               # type: ignore
    hourly_data["rain"] = hourly_rain                                   # type: ignore
    hourly_data["snowfall"] = hourly_snowfall                           # type: ignore
    hourly_data["cloud_cover_low"] = hourly_cloud_cover_low             # type: ignore
    hourly_data["cloud_cover_mid"] = hourly_cloud_cover_mid             # type: ignore
    hourly_data["cloud_cover_high"] = hourly_cloud_cover_high           # type: ignore
    hourly_data["wind_speed_10m"] = hourly_wind_speed_10m               # type: ignore
    hourly_data["soil_temperature_0_to_7cm"] = hourly_soil_temperature_0_to_7cm  # type: ignore

    hourly_dataframe = pd.DataFrame(data=hourly_data)

    # Suppression du df des lignes ou l'heure n'est pas égale à l'heure demandée
    if hour:
        hourly_dataframe = hourly_dataframe[hourly_dataframe['date'].dt.strftime('%H:%M:%S') == hour]

    return hourly_dataframe
