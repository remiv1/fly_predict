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
    return render_template('dashboard.html')