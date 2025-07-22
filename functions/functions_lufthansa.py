import requests
import os
from dotenv import load_dotenv  # type: ignore
import time
from typing import Any
from functions import functions_time_weather as f_tw
from logs import log

DATA_LOG = 'data.log'
CONFIG_LOG = 'config.log'

def get_lufthansa_access_token() -> str:
    '''
    Récupère un token d'accès pour l'API Lufthansa.
    -----------------
    Parameters:
    Aucun.
    -----------------
    Raises:
    ValueError --> Si les variables d'environnement nécessaires ne sont pas définies.
    requests.exceptions.HTTPError --> Si la requête pour obtenir le token échoue.
    -----------------
    Returns:
    str --> Le token d'accès pour l'API Lufthansa.
    -----------------
    '''
    # Charger les variables d'environnement depuis le fichier .env
    load_dotenv()

    # Récupération des variables d'environnement
    API_KEY = os.getenv('API_KEY')
    if not API_KEY:
        log("Aucune clé API trouvée dans les variables d'environnement.", CONFIG_LOG)
        raise ValueError('Il n\'y a pas de variable d\'environnement API_KEY définie.')
    API_SECRET = os.getenv('API_SECRET')
    if not API_SECRET:
        log("Aucun secret API trouvé dans les variables d'environnement.", CONFIG_LOG)
        raise ValueError('Il n\'y a pas de variable d\'environnement API_SECRET définie.')
    API_URL = os.getenv('API_URL')
    if not API_URL:
        log("Aucune URL API trouvée dans les variables d'environnement.", CONFIG_LOG)
        raise ValueError('Il n\'y a pas de variable d\'environnement API_URL définie.')

    # Création de l'URL pour obtenir le token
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
        log("Token d'accès récupéré avec succès.", CONFIG_LOG)
        return response.json().get('access_token')
    else:
        log(f'Erreur lors de la récupération du token : {response.status_code}, {response.text}', CONFIG_LOG)
        raise requests.exceptions.HTTPError(
            f'Erreur lors de la récupération du token : {response.status_code}, {response.text}'
        )


def get_airports(iatas: list[str]) -> tuple[list[Any], list[str]]:
    '''
    Récupère la liste des aéroports depuis l'API Lufthansa.
    -----------------
    Parameters:
    iatas : list[str] --> Liste des codes IATA des aéroports à récupérer.
    -----------------
    Returns:
    tuple[list[Any], list[str]] -->
        - data : Liste des données des aéroports récupérés.
        - data_empty : Liste des codes IATA pour lesquels aucune donnée n'a été trouvée.
    '''
    # Récupération du token d'accès
    log("Récupération du token d'accès pour l'API Lufthansa", CONFIG_LOG)
    token: str = get_lufthansa_access_token()

    # Charger les variables d'environnement depuis le fichier .env
    load_dotenv()
    API_URL = os.getenv('API_URL')
    if not API_URL:
        log("Aucune URL API trouvée dans les variables d'environnement.", DATA_LOG)
        raise ValueError('Il n\'y a pas de variable d\'environnement API_URL définie.')

    # Création des listes pour stocker les données de retour
    data: list[Any] = []
    data_empty: list[str] = []

    # Filtrer les entrées vides et convertir en majuscules les autres
    iatas = [iata.upper() for iata in iatas if iata]
    log(f"Récupération des aéroports pour les IATA suivants : {iatas}", DATA_LOG)

    # Création de batchs de travail pour éviter de surcharger l'API
    if len(iatas) > 5:
        iatas_batch: list[list[str]] = [iatas[i:i + 5] for i in range(0, len(iatas), 5)]
    else:
        iatas_batch = [iatas]
    for iatas in iatas_batch:
        for iata in iatas:
            url = f'{API_URL}/mds-references/airports/{iata}'
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            }
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                data_list = response.json().get('AirportResource', {}).get('Airports', {}).get('Airport', {})
                data.append({
                    'IATA': data_list.get('AirportCode', '0'),
                    'Name': data_list.get('Names', {}).get('Name', [])[0].get('$', '0'),
                    'Latitude': data_list.get('Position', {}).get('Coordinate', {}).get('Latitude', '0'),
                    'Longitude': data_list.get('Position', {}).get('Coordinate', {}).get('Longitude', '0'),
                    'City': data_list.get('CityCode', '0'),
                    'Country': data_list.get('CountryCode', '0'),
                    'Timezone': data_list.get('UtcOffset', '0'),
                    'Type': data_list.get('LocationType', '0'),
                    'TzDatabaseTimeZone': data_list.get('TimeZoneId', '0')
                })
                data[-1]['Altitude'] = f_tw.get_altitude(data[-1]['Latitude'], data[-1]['Longitude'])
                data_empty.append('')
            else:
                log(
                    f'Erreur lors de la récupération de l\'aéroport {iata}: \n{response.status_code}, {response.text}', DATA_LOG)
                data_empty.append(iata)

        time.sleep(1)  # Pause pour éviter de surcharger l'API

    # Retourner les données et les codes IATA pour lesquels aucune donnée n'a été trouvée
    return data, data_empty
