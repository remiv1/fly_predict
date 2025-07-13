import requests
import os
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime, timedelta
import time

load_dotenv()

CLIENT_ID = os.getenv("API_KEY")
CLIENT_SECRET = os.getenv("API_SECRET")

VALID_FILE = "valid_lufthansa_airports_partial.csv"
INVALID_FILE = "invalid_lufthansa_airports_partial.csv"
SOURCE_FILE = "lufthansa_airports.csv"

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

def airport_is_supported(airport_code, date_str, token):
    url = f"https://api.lufthansa.com/v1/operations/flightstatus/departures/{airport_code}/{date_str}"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    print(f"DEBUG {airport_code} status: {response.status_code}")
    print(f"DEBUG {airport_code} response: {response.text[:200]}")  # Affiche début réponse
    if response.status_code == 200:
        return True
    elif response.status_code == 404:
        return False
    else:
        response.raise_for_status()

def save_code(filename, code):
    with open(filename, "a") as f:
        f.write(f"{code}\n")

def load_existing_codes(filename):
    if not os.path.exists(filename):
        return set()
    return set(pd.read_csv(filename)["AirportCode"].dropna().tolist())

def main():
    token = get_access_token()

    if not os.path.exists(SOURCE_FILE):
        print(f"Fichier source {SOURCE_FILE} manquant.")
        return

    all_codes = pd.read_csv(SOURCE_FILE)["AirportCode"].dropna().unique().tolist()
    valid_codes = load_existing_codes(VALID_FILE)
    invalid_codes = load_existing_codes(INVALID_FILE)

    already_tested = valid_codes.union(invalid_codes)
    to_test = [code for code in all_codes if code not in already_tested]

    print(f"Total à tester : {len(to_test)} (déjà testés : {len(already_tested)})")

    # Date pour le test API
    date_str = (datetime.utcnow() - timedelta(days=1)).strftime("%Y-%m-%dT08:00")

    for i, code in enumerate(to_test, start=1):
        print(f"[{i}/{len(to_test)}] Test de {code}...", end=" ")
        try:
            if airport_is_supported(code, date_str, token):
                print("✅ supporté")
                save_code(VALID_FILE, code)
            else:
                print("❌ non supporté")
                save_code(INVALID_FILE, code)
        except Exception as e:
            print(f"⚠️ Erreur : {e}")
        time.sleep(3.6)  # respecter 1000 requêtes/h
        
def load_existing_codes(filename):
    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        return set()
    try:
        return set(pd.read_csv(filename)["AirportCode"].dropna().tolist())
    except KeyError:
        return set()

if __name__ == "__main__":
    main()