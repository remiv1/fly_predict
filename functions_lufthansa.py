import requests
import os
from dotenv import load_dotenv # type: ignore
import time


def get_lufthansa_access_token() -> str:
    """
    Récupère un token d'accès pour l'API Lufthansa.
    """
    # Charger les variables d'environnement depuis le fichier .env
    load_dotenv()

    # Récupération des variables d'environnement
    API_KEY = os.getenv('API_KEY')
    if not API_KEY: raise ValueError('Il n\'y a pas de variable d\'environnement API_KEY définie.')
    API_SECRET = os.getenv('API_SECRET')
    if not API_SECRET: raise ValueError('Il n\'y a pas de variable d\'environnement API_SECRET définie.')
    API_URL = os.getenv('API_URL')
    if not API_URL: raise ValueError('Il n\'y a pas de variable d\'environnement API_URL définie.')

    #Création de l'URL pour obtenir le token
    TOKEN_URL = API_URL + '/oauth/token'

    # Préparation des en-têtes et des données pour la requête
    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    # Préparation des données pour la requête
    data = {
        'client_id': API_KEY,
        'client_secret': API_SECRET,
        'grant_type': 'client_credentials'
    }

    # Envoi de la requête pour obtenir le token
    response = requests.post(TOKEN_URL, headers=headers, data=data)

    # Vérification de la réponse
    if response.status_code == 200:
        return response.json().get('access_token')
    else:
        raise requests.exceptions.HTTPError(
            f'Erreur lors de la récupération du token : {response.status_code}, {response.text}'
        )

def get_airports(token: str, iatas: list[str]) -> list['str']:
    """
    Récupère la liste des aéroports depuis l'API Lufthansa.
    """
    API_URL = os.getenv('API_URL')
    if not API_URL: raise ValueError('Il n\'y a pas de variable d\'environnement API_URL définie.')
    token = get_lufthansa_access_token() if not token else token
    data = []
    for iata in iatas:
        url = f'{API_URL}/mds-references/airports/{iata}'
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        }
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
            data.append(response.json())
        else:
            print(f"Erreur: {response.status_code}, {response.text}")
            data = [''] * len(iatas)
    return data

