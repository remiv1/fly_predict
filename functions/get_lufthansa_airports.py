import time
from datetime import datetime
import requests
import os
import pandas as pd
import math
from dotenv import load_dotenv
from typing import List, Dict, Any, Tuple
from logs import log
from os.path import join as join_os, dirname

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

def get_all_airports(token: str, limit: int = 100) -> Tuple[List[Dict[str, Any]], int, datetime]:
    """
    Récupère tous les aéroports connus par Lufthansa via l'API, en paginant les résultats.
    Args:
        token (str): Token d'accès OAuth2.
        limit (int): Nombre d'aéroports par page (max 100).
    Returns:
        list: Liste représentant les aéroports.
    """
    log("Récupération des aéroports Lufthansa...", LOG_LUFTHANSA)
    url = f"{API_URL}/references/airports"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }

    # Création des variables pour la pagination
    airports: List[Dict[str, Any]] = []
    offset, calls = 0, 0
    not_last_airport = True
    initial_time_hour, initial_time_second = datetime.now(), datetime.now()
    requests_per_second, requests_per_hour = 0, 0

    # Boucle pour récupérer les aéroports par lots
    while not_last_airport:
        from functions.lufthansa_api import limits_respect

        # Validation des limites de requêtes
        log(f"Récupération des aéroports, offset: {offset}, limit: {limit}", LOG_LUFTHANSA)
        requests_per_second, requests_per_hour, initial_time_second, initial_time_hour = limits_respect(
            requests_per_second, requests_per_hour, initial_time_second, initial_time_hour)
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, headers=headers, params=params)

        # Mise à jour des compteurs de requêtes
        requests_per_second += 1
        requests_per_hour += 1
        calls += 1

        # Lève une exception si la réponse n'est pas valide
        response.raise_for_status()

        # Récupération des données JSON
        data = response.json().get("AirportResource", {}).get("Airports", {}).get("Airport", [])

        # Vérification que nous cherchons les derniers aéroports
        if len(data) < limit:
            not_last_airport = False

        # Ajout des aéroports à la liste
        for d in data:
            # Vérification de la présence du code aéroport
            if not d.get("AirportCode"):
                not_last_airport = False
                break

            # Création d'un dictionnaire pour l'aéroport et remplissage du dictionnaire
            airport_concat: Dict[str, Any] = {}
            airport_concat['AirportCode'] = d["AirportCode"]
            airport_concat['latitude'] = d.get("Position", {}).get("Coordinate", {}).get("Latitude")
            airport_concat['longitude'] = d.get("Position", {}).get("Coordinate", {}).get("Longitude")
            log(f"Aéroport récupéré: {airport_concat}", LOG_LUFTHANSA)
            airports.extend([airport_concat])
        offset += limit
    return airports, requests_per_hour, initial_time_hour

def save_airport_codes(airports: List[Dict[str, Any]],
                       filename: str="valid_lufthansa_airports_partial.csv")-> None:    # type: ignore 
    """
    Extrait les codes d'aéroports et les sauvegarde dans un fichier CSV.
    Args:
        airports (list): Liste de dictionnaires d'aéroports.
        filename (str): Nom du fichier CSV de sortie.
    """
    import data
    filename: str = join_os(dirname(data.__file__), 'processed', filename)
    codes = [a.get("AirportCode") for a in airports]
    latitudes = [a.get("latitude") for a in airports]
    longitudes = [a.get("longitude") for a in airports]
    df = pd.DataFrame({
        "AirportCode": codes,
        "Latitude": latitudes,
        "Longitude": longitudes
    })

    # Enregistrement du fichier CSV
    df.to_csv(filename, index=False)
    print(f"{len(codes)} codes d'aéroports enregistrés dans {filename}")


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