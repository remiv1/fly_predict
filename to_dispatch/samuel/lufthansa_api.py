import requests
import os
import pandas as pd
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
import time

load_dotenv()

CLIENT_ID = os.getenv("API_KEY")
CLIENT_SECRET = os.getenv("API_SECRET")

def get_access_token():
    url = "https://api.lufthansa.com/v1/oauth/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }

    response = requests.post(url, headers=headers, data=data)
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

def extract_delayed_flights(data):
    delayed = []
    flights = data.get("FlightStatusResource", {}).get("Flights", {}).get("Flight", [])

    print(f"Nombre de vols récupérés : {len(flights)}")
    for flight in flights:
        dep = flight.get("Departure", {})
        sch_dep = dep.get("ScheduledTimeLocal", {}).get("DateTime")
        est_dep = dep.get("ActualTimeLocal", {}).get("DateTime")
        
        arr = flight.get("Arrival", {})
        sch_arr = arr.get("ScheduledTimeLocal", {}).get("DateTime")
        est_arr = arr.get("ActualTimeLocal", {}).get("DateTime")
                
        if sch_arr and est_arr and sch_arr < est_arr:
            print(f"Numéro du vol retardé : {flight.get('OperatingCarrier', {}).get('FlightNumber')}")
            delayed.append({
                "FlightNumber": flight.get("OperatingCarrier", {}).get("FlightNumber"),
                "DepartureAirport": dep.get("AirportCode"),
                "ArrivalAirport": arr.get("AirportCode"),
                "ScheduledDeparture": sch_dep,
                "EstimatedDeparture": est_dep,
                "ScheduledArrival": sch_arr,
                "EstimatedArrival": est_arr,
                "DelayMinutes": (datetime.fromisoformat(est_arr) - datetime.fromisoformat(sch_arr)).seconds // 60
            })
    return delayed

def save_to_csv(flights, filename):
    df = pd.DataFrame(flights)
    df.to_csv(filename, index=False)
    print(f"{len(flights)} vols retardés enregistrés dans {filename}")

def main():
    try:
        token = get_access_token()
        # Charger la liste des aéroports connus
        airports_df = pd.read_csv("valid_lufthansa_airports_partial.csv")
        airport_codes = airports_df["AirportCode"].dropna().unique().tolist()
        # Sélectionner 50 aéroports aléatoires
        # selected_airports = random.sample(airport_codes, 50)
        date_str = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%dT%H:00")
        all_delayed_flights = []
        # try:
        #     print(f"Recherche des vols en retard pour CDG...")
        #     data = get_flights_departing("CDG", date_str, token)
        #     print(data.json())
        #     print(f"Vols récupérés pour CDG le {date_str}")
        #     delayed_flights = extract_delayed_flights(data)
        #     for flight in delayed_flights:
        #         flight["Airport"] = "FRA"
        #     all_delayed_flights.extend(delayed_flights)
        # except Exception as e:
        #     print(f"Erreur lors de la récupération des vols pour CDG : {e}")
        #     return
        
        for airport in airport_codes:
            print(f"Recherche des vols en retard pour {airport}...")
            try:
                data = get_flights_departing(airport, date_str, token)
                delayed_flights = extract_delayed_flights(data)
                for flight in delayed_flights:
                    flight["Airport"] = airport
                all_delayed_flights.extend(delayed_flights)
            except Exception as e:
                print(f"Erreur pour {airport} :", e)
            time.sleep(0.25)  # Pause de 250 ms pour respecter la limite de 5 requêtes/sec
        # Sauvegarde dans un seul fichier CSV
        save_to_csv(all_delayed_flights, f"delayed_flights_LH_{date_str.replace(":", "-")}.csv")
    except Exception as e:
        print("Erreur générale :", e)

if __name__ == "__main__":
    main()