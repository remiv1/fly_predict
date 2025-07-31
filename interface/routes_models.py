from os import listdir, getenv
import re
import pandas as pd
from datetime import datetime
from models import Vol
from flask import Blueprint, request, jsonify, render_template, Response, make_response, session
from typing import Dict, List, Any
import requests
from logs import log

CLIENT_ID = getenv("API_KEY")
CLIENT_SECRET = getenv("API_SECRET")
API_URL = getenv("API_URL")
MODEL_PATH = '/app/src/models/'
FEATURES_PATH = '/app/src/features/'
USE_LOG = 'use.log'
bp_back: Blueprint = Blueprint('bp_back',
                               __name__,
                               url_prefix='/api')


def get_access_token():
    """
    Récupère un token d'accès OAuth2 pour l'API Lufthansa.
    """
    url = f"{API_URL}/oauth/token"
    headers = {"Content-Type": "application/x-www-form-urlencoded"}
    data: Dict[str, str | None] = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "grant_type": "client_credentials"
    }
    response = requests.post(url, headers=headers, data=data)
    response.raise_for_status()
    return response.json()["access_token"]


def get_schedule(origin: str | None, destination: str | None, date: str | None, bearer_token: str | None, limite: int | None) -> Any:
    """
    Récupère les horaires de vol entre deux aéroports pour une date donnée.
    """
    bearer_token = get_access_token() if not bearer_token else bearer_token

    # Formatage de la date pour l'API
    if date:
        date = datetime.strptime(date, '%Y-%m-%d').strftime('%Y-%m-%d')
    else:
        date = datetime.now().strftime('%Y-%m-%d')
    
    # Construction de l'URL de l'API
    url = f"{API_URL}/operations/schedules/{origin}/{destination}/{date}"
    headers = {
        "Accept": "application/json",
        "Authorization": f"Bearer {bearer_token}",
        "X-Originating-IP": "83.113.156.228"
    }
    params: Dict[str, Any] = {
        "directFlights": "1",
        "limit": limite
    }

    # Envoi de la requête GET à l'API
    response = requests.get(url, headers=headers, params=params)

    # Vérification de la réponse
    if response.status_code == 200:
        data = response.json()
        vols = Vol.construire_vols(data, date)
        return vols
    else:
        print("Erreur :", response.status_code)
        return []


def last_model_regress(folder: str = MODEL_PATH) -> str:
    """
    Retourne le nom du dernier modèle de régression utilisé.
    """
    pattern = re.compile(r'(\d{4}-\d{2}-\d{2})_model_regress\.joblib$')
    latest_file: str | None = None
    latest_date = datetime.min
    for filename in listdir(folder):
        match = pattern.match(filename)
        if match:
            file_date = datetime.strptime(match.group(1), '%Y-%m-%d')
            if file_date > latest_date:
                latest_date = file_date
                latest_file = filename
    if latest_file:
        latest_file = f"{folder}{latest_file}"
    else:
        raise FileNotFoundError("Aucun modèle de régression trouvé dans le dossier spécifié.")
    return latest_file


def last_feature_regress(folder: str = FEATURES_PATH) -> str:
    """
    Retourne le nom du dernier fichier de caractéristiques utilisé pour la régression.
    """
    pattern = re.compile(r'(\d{4}-\d{2}-\d{2})_ct_regression\.joblib$')
    latest_file: str | None = None
    latest_date = datetime.min
    for filename in listdir(folder):
        match = pattern.match(filename)
        if match:
            file_date = datetime.strptime(match.group(1), '%Y-%m-%d')
            if file_date > latest_date:
                latest_date = file_date
                latest_file = filename
    if latest_file:
        latest_file = f"{folder}{latest_file}"
    else:
        raise FileNotFoundError("Aucun modèle de régression trouvé dans le dossier spécifié.")
    return latest_file


def last_model_class(folder: str = MODEL_PATH) -> str:
    """
    Retourne le nom du dernier modèle de classification utilisé.
    """
    pattern = re.compile(r'(\d{4}-\d{2}-\d{2})_model_class\.joblib$')
    latest_file: str | None = None
    latest_date = datetime.min
    for filename in listdir(folder):
            match = pattern.match(filename)
            if match:
                file_date = datetime.strptime(match.group(1), '%Y-%m-%d')
                if file_date > latest_date:
                    latest_date = file_date
                    latest_file = filename
    if latest_file:
        latest_file = f"{folder}{latest_file}"
    else:
        raise FileNotFoundError("Aucun modèle de classification trouvé dans le dossier spécifié.")
    return latest_file


def last_features_class(folder: str = FEATURES_PATH) -> list[str | None]:
    """
    Retourne le nom des derniers fichiers de caractéristiques utilisés pour la classification.
    """
    pattern = [
        re.compile(r'(\d{4}-\d{2}-\d{2})_ct_classification\.joblib$'),
        re.compile(r'(\d{4}-\d{2}-\d{2})_le_classification\.joblib$')
    ]
    latest_files: list[str | None] = [None, None]
    latest_dates = [datetime.min, datetime.min]
    for filename in listdir(folder):
        for i, pat in enumerate(pattern):
            match = pat.match(filename)
            if match:
                file_date = datetime.strptime(match.group(1), '%Y-%m-%d')
                if file_date > latest_dates[i]:
                    latest_dates[i] = file_date
                    latest_files[i] = filename
    if None in latest_files:
        raise FileNotFoundError("Aucun fichier de caractéristiques de classification trouvé dans le dossier spécifié.")
    for i, filename in enumerate(latest_files):
        latest_files[i] = f"{folder}{filename}"
    return latest_files


def get_regress_prediction(data: Dict[str, Any]) -> Response:
    """
    Fait une prédiction sur les données envoyées en POST.
    """
    # Chargement des derniers paramètres de vectorisation
    column_transformer_file = last_feature_regress()
    column_transformer = joblib.load(column_transformer_file)  # type: ignore

    # Chargement du dernier modèle de régression
    model_regress = joblib.load(last_model_regress())  # type: ignore

    df: pd.DataFrame = pd.DataFrame([data])
    transformed = column_transformer.transform(df)  # type: ignore

    try:
        prediction: List[float] = model_regress.predict(transformed)  # type: ignore
    except Exception as e:
        response = make_response(jsonify({"error": str(e)}))
        response.status_code = 400
        return response
    response = make_response(jsonify({"prediction": prediction.flatten().tolist()}))    # type: ignore
    response.status_code = 200
    return response


def get_class_prediction(data: Dict[str, Any]) -> Response:
    """
    Fait une prédiction sur les données envoyées en POST.
    """
    # Chargement des derniers paramètres de vectorisation
    column_transformer_file, label_encoder_file = last_features_class()
    column_transformer = joblib.load(column_transformer_file)  # type: ignore
    label_encoder = joblib.load(label_encoder_file)  # type: ignore

    # Chargement du dernier modèle de classification
    model_class = joblib.load(last_model_class())  # type: ignore

    df: pd.DataFrame = pd.DataFrame([data])
    transformed = column_transformer.transform(df)  # type: ignore

    try:
        prediction = model_class.predict(transformed)  # type: ignore
    except Exception as e:
        response = make_response(jsonify({"error": str(e)}))
        response.status_code = 400
        return response

    label_returned: Any = label_encoder.inverse_transform(prediction)[0]  # type: ignore
    response = make_response(jsonify({"prediction": str(label_returned)}))  # type: ignore
    response.status_code = 200
    return response


@bp_back.route('/prediction', methods=['GET', 'POST'])
def predict():
    """
    Route pour faire des prédictions de régression ou de classification.
    """
    if request.method == 'GET':
        return render_template('accueil.html', contenu_en_cours='formulaire')
    elif request.method == 'POST':
        # Création d'instance du Vol
        vol_to_predict: Vol = Vol()

        # Création d'une référence au formulaire
        form = request.form.get

        # Récupération des données du formulaire
        vol_to_predict.compagnie = form('compagnie', default='')
        vol_to_predict.numero = form('numero', default='')
        vol_to_predict.date_vol = form('date_vol', default='')
        vol_to_predict.depart = form('depart', default='')
        vol_to_predict.arrivee = form('arrivee', default='')
        vol_to_predict.heure_depart = 'dateT' + form('heure_depart', default='')
        vol_to_predict.heure_arrivee = 'dateT' + form('heure_arrivee', default='')
        vol_to_predict.aircraft = form('aircraft', default='')
        vol_to_predict.enrichir_geo()

        # Création du dictionnaire de données à envoyer pour la prédiction
        vol_features = vol_to_predict.to_dict()

        # Transformation en features pour la prédiction
        type_return = get_class_prediction(vol_features)
        class_prediction: str = type_return.json['prediction']  # type: ignore
        match class_prediction:
            case 'annule':
                return render_template('accueil.html', contenu_en_cours='resultats', resultat_type='annule')
            case 'detourne':
                return render_template('accueil.html', contenu_en_cours='resultats', resultat_type='detourne')
            case _: # type: ignore
                regress_prediction: Response = get_regress_prediction(vol_features)
                log(f'Prédiction de classification : {class_prediction}\nuser_session : {session["idsession"]}', USE_LOG)
                log(f'Prédiction de régression : {regress_prediction.json}\nuser_session : {session["idsession"]}', USE_LOG)
                if regress_prediction.status_code == 200:
                    depart: float = regress_prediction.json['prediction'][0]    # type: ignore
                    depart = f'{int(round(depart))//60} heures {int(round(depart))%60} minutes'    # type: ignore
                    arrivee: float = regress_prediction.json['prediction'][1]   # type: ignore
                    arrivee = f'{int(round(arrivee))//60} heures {int(round(arrivee))%60} minutes'   # type: ignore
                    return render_template('accueil.html', contenu_en_cours='resultats', depart=depart, arrivee=arrivee, resultat_type='Vol maintenu, horaires sous réserve.')
                else:
                    return render_template('accueil.html', contenu_en_cours='erreur')

    else:
        return jsonify({"error": "Méthode non autorisée"}), 405
    
@bp_back.route('/rechercher_vols', methods=['POST'])
def rechercher_vols():
    depart: str | None = request.form.get('depart')
    destination = request.form.get('destination')
    date = request.form.get('date')
    log(f'Recherche de vols : {depart} vers {destination} le {date}\nuser_session : {session["idsession"]}', USE_LOG)
    vols = get_schedule(origin=depart, destination=destination, date=date, bearer_token=None, limite=20)  # appel API Lufthansa
    return render_template('accueil.html', contenu_en_cours='formulaire', vols=vols)

@bp_back.route('/airports', methods=['GET'])
def search_airports():
    query = request.args.get('query', '', type=str.strip)

    # Création d'une session SQLAlchemy
    from models import Airport
    from database import Session
    session = Session()

    if not query or len(query) < 2:
        return jsonify([])
    
    results = (
        session.query(Airport)
        .filter(Airport.nom.ilike(f'%{query}%'))    # type: ignore
        .order_by(Airport.nom.asc())    # type: ignore
        .limit(10)
        .all()
    )

    airports = [
        {"name": airport.nom, "iata": airport.iata}
        for airport in results
    ]

    session.close()
    return jsonify(airports)