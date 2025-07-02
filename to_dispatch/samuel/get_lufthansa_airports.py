"""
Script pour récupérer la liste complète des codes d'aéroports connus par Lufthansa via leur API officielle.

Fonctionnalités :
- Authentification OAuth2 pour obtenir un token d'accès à l'API Lufthansa.
- Récupération paginée de tous les aéroports disponibles via l'endpoint /v1/references/airports.
- Sauvegarde de la liste des codes d'aéroports dans un fichier CSV.
- Affichage du nombre d'aéroports récupérés à chaque page et du total final.

Utilisation :
1. Renseignez vos identifiants API_KEY et API_SECRET dans un fichier .env.
2. Exécutez ce script pour générer le fichier lufthansa_airports.csv contenant tous les codes d'aéroports Lufthansa.

Auteur : Bootcamp Airlines
Date : 2025-07-02
"""

import requests
import os
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("API_KEY")
CLIENT_SECRET = os.getenv("API_SECRET")

def get_access_token():
    """
    Récupère un token d'accès OAuth2 pour l'API Lufthansa.
    """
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

def get_all_airports(token, limit=100):
    """
    Récupère tous les aéroports connus par Lufthansa via l'API, en paginant les résultats.
    Args:
        token (str): Token d'accès OAuth2.
        limit (int): Nombre d'aéroports par page (max 100).
    Returns:
        list: Liste de dictionnaires représentant les aéroports.
    """
    url = "https://api.lufthansa.com/v1/references/airports"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json"
    }
    airports = []
    offset = 0
    while True:
        params = {"limit": limit, "offset": offset}
        response = requests.get(url, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        airport_list = data.get("AirportResource", {}).get("Airports", {}).get("Airport", [])
        if not airport_list:
            break
        airports.extend(airport_list)
        # Affichage pour debug
        print(f"Récupérés : {len(airport_list)} aéroports (offset={offset})")
        if len(airport_list) < limit:
            break
        offset += limit
    print(f"Total récupéré : {len(airports)} aéroports.")
    return airports

def save_airport_codes(airports, filename="lufthansa_airports.csv"):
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

def main():
    """
    Point d'entrée du script : authentification, récupération et sauvegarde des aéroports.
    """
    token = get_access_token()
    airports = get_all_airports(token)
    save_airport_codes(airports)

if __name__ == "__main__":
    main()
