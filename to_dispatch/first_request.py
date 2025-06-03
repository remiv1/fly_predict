import requests
import os
from dotenv import load_dotenv

load_dotenv()

# Remplace par ta clé API
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is not set.")

API_SECRET = os.getenv("API_SECRET")
if not API_SECRET:
    raise ValueError("API_SECRET environment variable is not set.")

TOKEN_URL = "https://api.lufthansa.com/v1/oauth/token"

headers = {
    'Content-Type': 'application/x-www-form-urlencoded'
}

data = {
    'client_id': API_KEY,
    'client_secret': API_SECRET,
    'grant_type': 'client_credentials'
}

response = requests.post(TOKEN_URL, headers=headers, data=data)

if response.status_code == 200:
    token = response.json().get('access_token')
    print('Le token a été récupéré avec succès.')
else:
    print(f'Erreur : {response.status_code}, {response.text}')

# URL de l'API Lufthansa (exemple)
BASE_URL = "https://api.lufthansa.com/v1/mds-references/airports/cdg?lang=FR"

# En-têtes de la requête
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/json"
}

# Envoi de la requête
response = requests.get(f"{BASE_URL}", headers=headers)

# Vérification de la réponse
if response.status_code == 200:
    data = response.json()
    with open("to_dispatch/flight_status.json", 'a') as f:
        import json
        json.dump(data, f, indent=4)
else:
    print(f"Erreur: {response.status_code}, {response.text}")