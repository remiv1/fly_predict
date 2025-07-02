import requests
import os
import pandas as pd
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv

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

    for flight in flights:
        dep = flight.get("Departure", {})
        sch = dep.get("ScheduledTimeLocal", {}).get("DateTime")
        est = dep.get("EstimatedTimeLocal", {}).get("DateTime")

        if sch and est and est > sch:
            delayed.append({
                "FlightNumber": flight.get("FlightIdentification", {}).get("FlightNumber"),
                "DepartureAirport": dep.get("AirportCode"),
                "Scheduled": sch,
                "Estimated": est,
                "DelayMinutes": (datetime.fromisoformat(est) - datetime.fromisoformat(sch)).seconds // 60
            })
    return delayed

def save_to_csv(flights, airport, date_str):
    df = pd.DataFrame(flights)
    filename = f"delayed_flights_LH_{airport}_{date_str}.csv"
    df.to_csv(filename, index=False)
    print(f"{len(flights)} vols retardés enregistrés dans {filename}")

def main():
    try:
        token = get_access_token()
        # Charger la liste des aéroports connus
        airports_df = pd.read_csv("lufthansa_airports.csv")
        airport_codes = airports_df["AirportCode"].dropna().unique().tolist()
        # Sélectionner 10 aéroports aléatoires
        selected_airports = random.sample(airport_codes, 10)
        date_str = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%dT%H:00")
        for airport in selected_airports:
            print(f"Recherche des vols en retard pour {airport}...")
            try:
                data = get_flights_departing(airport, date_str, token)
                delayed_flights = extract_delayed_flights(data)
                save_to_csv(delayed_flights, airport, date_str)
            except Exception as e:
                print(f"Erreur pour {airport} :", e)
    except Exception as e:
        print("Erreur générale :", e)

if __name__ == "__main__":
    main()