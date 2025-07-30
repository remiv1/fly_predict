from os import listdir, getenv
import re
import joblib
import pandas as pd
from datetime import datetime
from models import User
from models import Vol
from flask import Blueprint, request, jsonify, render_template, Response, make_response, session, g
from typing import Dict, List, Any
import requests
from logs import log
from logs.Logger import CustomLogger
import json

CLIENT_ID = getenv("API_KEY")
CLIENT_SECRET = getenv("API_SECRET")
API_URL = getenv("API_URL")
bp_board: Blueprint = Blueprint('bp_board',
                               __name__,
                               url_prefix='/admin')

@bp_board.route('/', methods=['GET'])
def accueil_admin():
    """
    Page d'accueil de l'interface administrateur.
    """
    return render_template('accueil.html', contenu_en_cours='admin')

@bp_board.route('/get_users', methods=['GET'])
def get_users():
    users = g.db_session.query(User).all()
    return render_template('accueil.html', contenu_en_cours='admin', context='users', users=users)

@bp_board.route('/dashboard', methods=['GET'])
def dashboard():
    """
    Affiche le tableau de bord avec un graphique de l'activité des utilisateurs.
    """
    try:
        lg = CustomLogger()
        logs = lg.get_summary_logs()
        
        if not logs:
            return render_template('accueil.html', contenu_en_cours='admin', context='dashboard', chart_data=None)

        df = pd.DataFrame(logs)
        
        # Convertir les dates en chaînes de caractères pour le JSON
        df['_id'] = df['_id'].astype(str)

        chart_data = {
            'labels': df['_id'].tolist(),
            'datasets': [{
                'label': 'Activités par jour',
                'data': df['count'].tolist(),
                'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                'borderColor': 'rgba(75, 192, 192, 1)',
                'borderWidth': 1
            }]
        }
        
        return render_template('accueil.html', contenu_en_cours='admin', context='dashboard', chart_data=json.dumps(chart_data))
    except Exception as e:
        # En cas d'erreur, retourner le template sans données
        return render_template('accueil.html', contenu_en_cours='admin', context='dashboard', chart_data=None, error=str(e))

@bp_board.route('/add_sample_data', methods=['POST'])
def add_sample_data():
    """
    Route pour ajouter des données d'exemple (à utiliser uniquement pour les tests).
    """
    try:
        lg = CustomLogger()
        lg.add_sample_data()
        return jsonify({"status": "success", "message": "Données d'exemple ajoutées avec succès"})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})