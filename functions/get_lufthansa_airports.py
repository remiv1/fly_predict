from datetime import datetime, timedelta, timezone
import time
import requests
import os
import pandas as pd
import math
from dotenv import load_dotenv
from typing import List, Dict, Any, Tuple
from logs import log

load_dotenv()

LOG_LUFTHANSA = "lufthansa.log"
CLIENT_ID = os.getenv("API_KEY")
CLIENT_SECRET = os.getenv("API_SECRET")
API_URL = os.getenv("API_URL")

def get_access_token() -> str:
    """
    Récupère un token d'accès OAuth2 pour l'API Lufthansa.
    """
    url = f"{API_URL}/v1/oauth/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data: Dict[str, Any] = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    response = requests.post(url, headers=headers, data=data)
    response.raise_for_status()
    return response.json()["access_token"]

def get_all_airports(token: str, limit: int = 100) -> List[Dict[str, Any]]:
    """
    Récupère tous les aéroports connus par Lufthansa via l'API, en paginant les résultats.
    Args:
        token (str): Token d'accès OAuth2.
        limit (int): Nombre d'aéroports par page (max 100).
    Returns:
        list: Liste représentant les aéroports.
    """
    url = f"{API_URL}/references/airports"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }
    airports: List[Dict[str, Any]] = []
    offset = 0
    while True:
        time.sleep(2)  # Respecter le quota de 1000 requêtes par heure
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        airport_list = data.get("AirportResource", {}).get("Airports", {}).get("Airport", [])
        if not airport_list:
            break
        airports.extend(airport_list)
        # Affichage pour debug
        log(f"Récupérés : {len(airport_list)} aéroports (offset={offset})", LOG_LUFTHANSA)
        if len(airport_list) < limit:
            break
        offset += limit
    log(f"Total récupéré : {len(airports)} aéroports.", LOG_LUFTHANSA)
    return airports

def save_airport_codes(airports: List[Dict[str, Any]], filename: str="lufthansa_airports.csv")-> None:
    """
    Extrait les codes d'aéroports et les sauvegarde dans un fichier CSV.
    Args:
        airports (list): Liste de dictionnaires d'aéroports.
        filename (str): Nom du fichier CSV de sortie.
    """
    codes = [a.get("AirportCode") for a in airports if a.get("AirportCode")]
    df = pd.DataFrame({"AirportCode": codes})
    df.to_csv(filename, index=False)
    print(f"{len(codes)} codes d'aéroports enregistrés dans {filename}")


def airport_is_supported(airport_code: str, token: str, date: Any) -> bool:
    url = f"{API_URL}/operations/flightstatus/departures/{airport_code}/{date}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    response = requests.get(url, headers=headers)
    
    print(response.text)

    if response.status_code == 404 or response.status_code == 400:
        return False
    response.raise_for_status()
    return True

def filter_supported_airports(token: str, airport_codes: List[str], date: Any) -> List[str]:
    supported: List[str] = []
    for i, code in enumerate(airport_codes):
        print(f"[{i+1}/{len(airport_codes)}] Test de {code}...", end=' ')
        try:
            if airport_is_supported(code, token, date):
                print("Supporté")
                supported.append(code)
            else:
                print("Non supporté")
        except Exception as e:
            print(f"Erreur pour {code} :", e)
        time.sleep(3.6)  # respecter quota 1000/h
    return supported


def main_airports_get() -> None:
    """
    Point d'entrée du script : authentification, récupération et sauvegarde des aéroports.
    """
    token = get_access_token()
    
    df: pd.DataFrame = pd.read_csv("lufthansa_airports.csv")  # type: ignore
    airport_codes: List[str] = df["AirportCode"].dropna().unique().tolist() # type: ignore

    # Date utilisée pour le test (peu importe laquelle, tant qu’elle est valide)
    date_str = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")

    valid_codes: List[str] = filter_supported_airports(token, airport_codes, date_str)  # type: ignore
    save_airport_codes(valid_codes)  # type: ignore

def get_airport_coordinates(airport_code: str, token: str) -> Tuple[float, float]:
    """
    Récupère les coordonnées géographiques d'un aéroport.
    Args:
        airport_code (str): Code de l'aéroport.
        token (str): Token d'accès OAuth2.
    Returns:
        tuple: Latitude et longitude de l'aéroport.
    """
    url = f"https://api.lufthansa.com/v1/references/airports/{airport_code}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    data = response.json()
    airport = data.get("AirportResource", {}).get("Airports", {}).get("Airport", {})
    
    latitude = airport.get("Position", {}).get("Coordinate", {}).get("Latitude")
    longitude = airport.get("Position", {}).get("Coordinate", {}).get("Longitude")

    return latitude, longitude

def calcul_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calcule la distance entre deux points géographiques.
    """
    RAYON_TERRE = 6371  # Rayon de la Terre en km
    
    difference_lat = lat2 - lat1
    difference_lon = lon2 - lon1

    a = math.sin(difference_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(difference_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = RAYON_TERRE * c
    return distance

if __name__ == "__main__":
    main_airports_get()