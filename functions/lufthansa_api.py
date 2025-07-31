import requests
from requests.auth import HTTPBasicAuth
import os
from os.path import dirname, join as join_os, exists as exists_os
import pandas as pd
from datetime import datetime, timedelta, timezone, time as datetime_time
from dotenv import load_dotenv
from logs import log
import time
import data
from typing import List, Dict, Any, Tuple
from functions.get_lufthansa_airports import calcul_distance
from functions.functions_database import flights_inject
from functions.functions_treatement import process_flight_dataframe

load_dotenv()

CLIENT_ID: str = os.getenv("API_KEY", "LH_API_KEY")
CLIENT_SECRET: str = os.getenv("API_SECRET", "LH_API_SECRET")
BASE_API_URL: str = os.getenv('API_URL', 'https://api.lufthansa.com/v1')
SAVE_DIR: str = dirname(data.__file__) if hasattr(data, '__file__') else "data"
LUFTHANSA_LOG = "api_lufthansa.log"

def get_access_token():
    '''Récupère le token d'accès pour l'API Lufthansa'''
    url = f"{BASE_API_URL}/oauth/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {"grant_type": "client_credentials"}

    # Envoie la requête pour obtenir le token
    response = requests.post(
        url,
        headers=headers,
        data=data,
        auth=HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)
    )

    # Log les retours de la requête
    log(f"Lufthansa API responded with status: {response.status_code}", LUFTHANSA_LOG)
    log(f"Lufthansa API response: {response.text}", LUFTHANSA_LOG)

    response.raise_for_status()
    return response.json()["access_token"]

def get_flights_departing(airport_code: str, date: str, token: str) -> requests.Response:
    """Récupère les vols partant d'un aéroport donné pour une date spécifique."""
    url = f"{BASE_API_URL}/operations/flightstatus/departures/{airport_code}/{date}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response

def extract_flights(flights_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Extrait les informations des vols à partir des données récupérées."""
    flights_list: List[Dict[str, Any]] = []
    df_airports = pd.read_csv(join_os(dirname(data.__file__), 'processed', 'valid_lufthansa_airports_partial.csv'))  # type: ignore
    log(f"Extract_flights, data: {flights_data}", LUFTHANSA_LOG)
    
    flights = flights_data.get("FlightStatusResource", {}).get("Flights", {}).get("Flight", [])
    log(f"Extract_flights, Nombre de vols dans les données : {len(flights)}", LUFTHANSA_LOG)
    for flight in flights:

        # Extrait de l'aéroport de départ
        dep = flight.get("Departure", {})
        sch_dep_str = dep.get("ScheduledTimeLocal", {}).get("DateTime")
        act_dep_str = dep.get("ActualTimeLocal", {}).get("DateTime")
        sch_dep_dt = datetime.strptime(sch_dep_str, "%Y-%m-%dT%H:%M") if sch_dep_str else None
        sch_dep = sch_dep_dt.time() if sch_dep_dt else datetime_time(0, 0, 0)
        act_dep_dt = datetime.strptime(act_dep_str, "%Y-%m-%dT%H:%M") if act_dep_str else None
        act_dep = act_dep_dt.time() if act_dep_dt else datetime_time(0, 0, 0)

        # Extrait de l'aéroport d'arrivée
        arr = flight.get("Arrival", {})
        sch_arr_str = arr.get("ScheduledTimeLocal", {}).get("DateTime")
        act_arr_str = arr.get("ActualTimeLocal", {}).get("DateTime")
        sch_arr_dt = datetime.strptime(sch_arr_str, "%Y-%m-%dT%H:%M") if sch_arr_str else None
        sch_arr = sch_arr_dt.time() if sch_arr_dt else datetime_time(0, 0, 0)
        act_arr_dt = datetime.strptime(act_arr_str, "%Y-%m-%dT%H:%M") if act_arr_str else None
        act_arr = act_arr_dt.time() if act_arr_dt else datetime_time(0, 0, 0)

        # Coordonnées des aéroports
        lat_dep: float = df_airports[df_airports["AirportCode"] == dep.get("AirportCode")]["Latitude"].values[0]   # type: ignore
        long_dep: float = df_airports[df_airports["AirportCode"] == dep.get("AirportCode")]["Longitude"].values[0]  # type: ignore
        lat_arr: float = df_airports[df_airports["AirportCode"] == arr.get("AirportCode")]["Latitude"].values[0]   # type: ignore
        long_arr: float = df_airports[df_airports["AirportCode"] == arr.get("AirportCode")]["Longitude"].values[0]  # type: ignore

        flight_date = sch_dep_dt.date() if sch_dep_dt else None
        log(f"Extract_flights, Date du vol : {flight_date}", LUFTHANSA_LOG)
        day = flight_date.isoweekday() if flight_date else None
        log(f"Extract_flights, Jour de la semaine : {day}", LUFTHANSA_LOG)
                
        flights_list.append({
            "date_vol": flight_date,
            "jour_semaine": day,
            "est_annule": True if flight.get("FlightStatus").get("Code") == "CD" else False,
            "est_detourne": True if flight.get("FlightStatus").get("Code") == "RT" else False,
            "origine": dep.get("AirportCode"),
            "destination": arr.get("AirportCode"),
            "depart_prevu": sch_dep,
            "arrivee_prevue": sch_arr,
            "depart": act_dep if act_dep else datetime_time(0, 0, 0),
            "arrivee": act_arr if act_arr else datetime_time(0, 0, 0),
            "distance": calcul_distance(lat_dep, long_dep, lat_arr, long_arr),  # type: ignore
            "immat": flight.get("Equipment", {}).get("AircraftRegistration"),
            "cie_marketing": flight.get("MarketingCarrier", {}).get("AirlineID"),
            "cie_operante": flight.get("OperatingCarrier", {}).get("AirlineID"),
            "tps_avant_decollage": datetime_time(0, 0, 0),
            "tps_apres_aterrissage": datetime_time(0, 0, 0),
            "heure_decollage": act_dep if act_dep else datetime_time(0, 0, 0),
            "heure_aterrissage": act_arr if act_arr else datetime_time(0, 0, 0),
            "est_jumeau": False,
            "id_meteo": 0,
            "retard_depart": (act_dep_dt - sch_dep_dt).seconds // 60 if act_dep_dt and sch_dep_dt else 0,
            "retard_arrivee": (act_arr_dt - sch_arr_dt).seconds // 60 if act_arr_dt and sch_arr_dt else 0
        })
        log(f"Extract_flights, Vol traité : {flight}", LUFTHANSA_LOG)
    return flights_list

def save_to_csv(flights: List[Dict[str, Any]], filename: str) -> None:
    """Sauvegarde les vols dans un fichier CSV."""
    if SAVE_DIR and not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)
    df = pd.DataFrame(flights)
    df.to_csv(filename, index=False)
    log(f"{len(flights)} vols enregistrés dans {filename}", LUFTHANSA_LOG)

def save_to_parquet(flights: List[Dict[str, Any]], filename: str) -> None:
    """Sauvegarde les vols dans un fichier Parquet."""
    if SAVE_DIR and not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)
    df = pd.DataFrame(flights)
    df.to_parquet(filename, index=False)
    log(f"{len(flights)} vols enregistrés dans {filename}", LUFTHANSA_LOG)

def limits_respect(requests_per_second: int,
                   requests_per_hour: int,
                   initial_time_seconds: datetime,
                   initial_time_hour: datetime) -> Tuple[int, int, datetime, datetime]:
    if requests_per_second == 5:
        elapsed_time = (datetime.now() - initial_time_seconds).total_seconds()
        if elapsed_time < 1:
            time.sleep(1 - elapsed_time)
        requests_per_second = 0
        initial_time_seconds = datetime.now()
    if requests_per_hour == 1000:
        elapsed_time = (datetime.now() - initial_time_hour).total_seconds()
        if elapsed_time < 3600:
            time.sleep(3600 - elapsed_time)
        requests_per_hour = 0
        initial_time_hour = datetime.now()
    return requests_per_second, requests_per_hour, initial_time_seconds, initial_time_hour

def retrieve_flights() -> bool:
    """Récupère les vols Lufthansa et les enregistre dans un fichier."""
    import data
    AIRPORTS_CSV = join_os(dirname(data.__file__), 'processed', 'valid_lufthansa_airports_partial.csv')
    try:
        log('retrieve_flights, ...récup token...', LUFTHANSA_LOG)
        token = get_access_token()
        # Charger la liste des aéroports connus s'il n'existe pas
        if not exists_os(AIRPORTS_CSV):
            # Si le fichier n'existe pas, on le crée avec un contenu vide
            from functions.get_lufthansa_airports import get_all_airports, save_airport_codes
            airports, requests_per_hour, initial_time_hour = get_all_airports(token)
            log("retrieve_flights, Le fichier valid_lufthansa_airports_partial.csv n'existe pas. Création d'un fichier vide.", LUFTHANSA_LOG)
            save_airport_codes(airports, AIRPORTS_CSV)
        else:
            initial_time_hour = datetime.now()
            requests_per_hour = 0

        # Lecture du fichier CSV des aéroports
        airports_df: pd.DataFrame = pd.read_csv(AIRPORTS_CSV) # type: ignore

        # Récupération des codes d'aéroport
        airport_codes: List[str] = airports_df["AirportCode"].dropna().unique().tolist()    # type: ignore

        # Création des dates pour la requête
        date_str = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%dT%H:00")

        # Création de la liste pour stocker tous les vols et du nom du fichier de sauvegarde
        all_flights: List[Dict[str, Any]] = []
        filename_raw = f"{SAVE_DIR}/raw/flights_LH_{date_str.replace(':', '-')}.parquet"
        filename_processed = f"{SAVE_DIR}/processed/flights_LH_{date_str.replace(':', '-')}.parquet"

        # Boucle de récupération des vols pour chaque aéroport
        requests_per_second = 0
        initial_time_seconds = datetime.now()
        for i, airport in enumerate(airport_codes):   # type: ignore
            if requests_per_hour == 5:
                break
            requests_per_second, requests_per_hour, initial_time_seconds, initial_time_hour = \
                limits_respect(requests_per_second, requests_per_hour, initial_time_seconds, initial_time_hour)    # type: ignore
            log(f'initial_time_seconds: {initial_time_seconds}, initial_time_hour: {initial_time_hour}', LUFTHANSA_LOG)
            log(f'requests_per_second: {requests_per_second}, requests_per_hour: {requests_per_hour}', LUFTHANSA_LOG)
            try:
                response_return = get_flights_departing(airport, date_str, token)  # type: ignore
                log(f"retrieve_flights, Vols récupérés pour l'aéroport {airport}: {data}", LUFTHANSA_LOG)
                if response_return.status_code == 200:
                    data = response_return.json()
                    requests_per_hour += 1
                    requests_per_second += 1
                    flights = extract_flights(data)
                    all_flights.extend(flights)
            except Exception as e:
                log(f"Erreur pour {airport} : {e}", LUFTHANSA_LOG)
                
        # Sauvegarde dans un seul fichier parquet
        save_to_parquet(all_flights, filename_raw)
        log(f"retrieve_flights, {len(all_flights)} vols extraits et sauvegardés dans {filename_raw}", LUFTHANSA_LOG)
        df = pd.read_parquet(filename_raw)
        _, filename_processed = process_flight_dataframe(df, filename_raw, False)
        flights_inject(filename_processed, False)
        return True

    except Exception as e:
        log(f"Erreur générale : {e}", LUFTHANSA_LOG)
        return False