import requests
from requests.auth import HTTPBasicAuth
import os
import pandas as pd
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from logs import log
import time

from functions.get_lufthansa_airports import get_airport_coordinates, calcul_distance
from functions.functions_database import flights_inject

load_dotenv()

CLIENT_ID = os.getenv("API_KEY")
CLIENT_SECRET = os.getenv("API_SECRET")

save_dir = "data/processed"

LUFTHANSA_LOG = "api_lufthansa.log"

def get_access_token():
    url = "https://api.lufthansa.com/v1/oauth/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {"grant_type": "client_credentials"}

    response = requests.post(
        url,
        headers=headers,
        data=data,
        auth=HTTPBasicAuth(CLIENT_ID, CLIENT_SECRET)
    )

    log(f"Lufthansa API responded with status: {response.status_code}", LUFTHANSA_LOG)
    log(f"Lufthansa API response: {response.text}", LUFTHANSA_LOG)

    response.raise_for_status()
    return response.json()["access_token"]

def get_flights_departing(airport_code, date, token):
    url = f"https://api.lufthansa.com/v1/operations/flightstatus/departures/{airport_code}/{date}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def extract_delayed_flights(data, token):
    delayed = []
    flights = data.get("FlightStatusResource", {}).get("Flights", {}).get("Flight", [])

    log(f"Nombre de vols récupérés : {len(flights)}", LUFTHANSA_LOG)
    for flight in flights:
        # Extrait de l'aéroport de départ
        dep = flight.get("Departure", {})
        sch_dep = dep.get("ScheduledTimeLocal", {}).get("DateTime")
        act_dep = dep.get("ActualTimeLocal", {}).get("DateTime")
        
        # Extrait de l'aéroport d'arrivée
        arr = flight.get("Arrival", {})
        sch_arr = arr.get("ScheduledTimeLocal", {}).get("DateTime")
        act_arr = arr.get("ActualTimeLocal", {}).get("DateTime")
        
        # Coordonnées des aéroports
        lat_dep, long_dep = get_airport_coordinates(dep.get("AirportCode"), token)
        lat_arr, long_arr = get_airport_coordinates(arr.get("AirportCode"), token)

        flight_date = dep.get("ScheduledTimeLocal", {}).get("DateTime")
        flight_date = datetime.strptime(flight_date, "%Y-%m-%dT%H:%M")
        day = flight_date.isoweekday()
                
        if sch_arr and act_arr and sch_arr < act_arr:
            delayed.append({
                "date": flight_date,
                "jour_semaine": day,
                "origine": dep.get("AirportCode"),
                "destination": arr.get("AirportCode"),
                "depart_prevu": datetime.strptime(sch_dep, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "arrivee_prevue": datetime.strptime(sch_arr, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "depart": datetime.strptime(act_dep, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "arrivee": datetime.strptime(act_arr, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "temps_avant_decollage": (datetime.fromisoformat(act_dep) - datetime.fromisoformat(sch_dep)).seconds // 60,
                "heure_decollage": datetime.strptime(act_dep, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "temps_apres_aterrissage": (datetime.fromisoformat(act_arr) - datetime.fromisoformat(sch_arr)).seconds // 60,
                "heure_aterrissage": datetime.strptime(act_arr, "%Y-%m-%dT%H:%M").strftime("%H:%M:%S"),
                "est_annule": True if flight.get("FlightStatus").get("Code") == "CD" else False,
                "est_detourne": True if flight.get("FlightStatus").get("Code") == "RT" else False,
                "cie_marketing": flight.get("MarketingCarrier", {}).get("AirlineID"),
                "cie_operante": flight.get("OperatingCarrier", {}).get("AirlineID"),
                "est_jumeau": False,
                "immat": "N/A",
                "distance": calcul_distance(lat_dep, long_dep, lat_arr, long_arr),
                "DelayMinutes": (datetime.fromisoformat(act_arr) - datetime.fromisoformat(sch_arr)).seconds // 60
            })
    return delayed

def save_to_csv(flights, filename):
    if save_dir and not os.path.exists(save_dir):
        os.makedirs(save_dir)
    df = pd.DataFrame(flights)
    df.to_csv(filename, index=False)
    log(f"{len(flights)} vols retardés enregistrés dans {filename}", LUFTHANSA_LOG)

def save_to_parquet(flights, filename):
    if save_dir and not os.path.exists(save_dir):
        os.makedirs(save_dir)
    df = pd.DataFrame(flights)
    df.to_parquet(filename, index=False)
    log(f"{len(flights)} vols retardés enregistrés dans {filename}", LUFTHANSA_LOG)

def retrieve_delayed_flights():
    try:
        token = get_access_token()
        # Charger la liste des aéroports connus
        airports_df = pd.read_csv("valid_lufthansa_airports_partial.csv")
        airport_codes = airports_df["AirportCode"].dropna().unique().tolist()
        date_str = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%dT%H:00")
        all_delayed_flights = []
        filename = f"{save_dir}/delayed_flights_LH_{date_str.replace(':', '-')}_processed.parquet"
        
        for airport in airport_codes:
            log(f"Recherche des vols en retard pour {airport}...", LUFTHANSA_LOG)
            try:
                data = get_flights_departing(airport, date_str, token)
                delayed_flights = extract_delayed_flights(data, token)
                all_delayed_flights.extend(delayed_flights)
            except Exception as e:
                log(f"Erreur pour {airport} : {e}", LUFTHANSA_LOG)
            time.sleep(0.75)  # Pause de 750 ms pour respecter la limite de 5 requêtes/sec
        # Sauvegarde dans un seul fichier parquet
        save_to_parquet(all_delayed_flights, filename)
        flights_inject(filename)

    except Exception as e:
        log(f"Erreur générale : {e}", LUFTHANSA_LOG)