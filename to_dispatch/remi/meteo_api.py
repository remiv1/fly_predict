import openmeteo_requests

import pandas as pd
import requests_cache
from retry_requests import retry
from datetime import datetime, timedelta

def recup_meteo(latitude: float, longitude: float, date: str, hour: str) -> pd.DataFrame:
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
    cache_session = requests_cache.CachedSession('.cache', expire_after = -1)
    retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
    openmeteo = openmeteo_requests.Client(session = retry_session) # type: ignore

    # Modification de l'heure en arrondissant à l'heure la plus proche
    hour = datetime.strptime(hour, '%H:%M:%S') # type: ignore
    hour = hour.replace(minute=0, second=0) + timedelta(hours=1) if hour.minute >= 30 else hour.replace(minute=0, second=0) # type: ignore
    hour = hour.strftime('%H:%M:%S')    # type: ignore
    print(f"Fetching weather data for {latitude}, {longitude} on {date} at {hour}")

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": date,
        "end_date": date,
        "hourly": ["temperature_2m", "rain", "snowfall", "cloud_cover_low", "cloud_cover_mid", "cloud_cover_high", "wind_speed_10m", "soil_temperature_0_to_7cm"]
    }
    responses = openmeteo.weather_api(url, params=params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]

    # Process hourly data. The order of variables needs to be the same as requested.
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
        start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),  # type: ignore
        end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True), # type: ignore
        freq = pd.Timedelta(seconds = hourly.Interval()),               # type: ignore
        inclusive = "left"
    )}

    hourly_data["temperature_2m"] = hourly_temperature_2m               # type: ignore      
    hourly_data["rain"] = hourly_rain                                   # type: ignore      
    hourly_data["snowfall"] = hourly_snowfall                           # type: ignore      
    hourly_data["cloud_cover_low"] = hourly_cloud_cover_low             # type: ignore      
    hourly_data["cloud_cover_mid"] = hourly_cloud_cover_mid             # type: ignore      
    hourly_data["cloud_cover_high"] = hourly_cloud_cover_high           # type: ignore      
    hourly_data["wind_speed_10m"] = hourly_wind_speed_10m               # type: ignore      
    hourly_data["soil_temperature_0_to_7cm"] = hourly_soil_temperature_0_to_7cm  # type: ignore

    hourly_dataframe = pd.DataFrame(data = hourly_data)

    # Suppression du df des lignes ou l'heure n'est pas égale à l'heure demandée
    if hour:
        hourly_dataframe = hourly_dataframe[hourly_dataframe['date'].dt.strftime('%H:%M:%S') == hour]

    return hourly_dataframe
