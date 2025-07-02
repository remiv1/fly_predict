from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
import json
import hashlib
import secrets
import string

Base = declarative_base()

class Tokens(Base):
    '''
    Modèle de base de données pour les tokens de sécurité.
    Il stocke le type de token, le token haché et la date de création.
    ------------------
    :param type_token: Le type de token (ex. 'admin_db', 'user_admin', ...)
    :type type_token: str
    :param hashed_token: Le token haché (SHA-256)
    :type hashed_token: str
    :param created_at: La date de création du token
    :type created_at: datetime
    ------------------
    :return: Un objet Token avec les informations du token
    :rtype: Tokens
    ------------------
    '''

    #Déclaration de la tables et de ses attributs
    __tablename__ = '90_tokens'
    __table_args__ = {'extend_existing': True}
    id = Column(Integer, primary_key=True)
    type_token = Column(String(50), nullable=False)
    hashed_token = Column(String(64), nullable=False)  # SHA-256 hash length
    created_at = Column(DateTime, default=func.now())

    def __init__(self, type_token: str, hashed_token: str):
        self.type_token = type_token
        self.hashed_token = hashed_token
        self.created_at = func.now()

    def create_token(self, type_token: str)-> str:
        '''
        Creation d'un token de sécurité.
        Il prend en entrée le type de token (ex. 'admin_db', 'user_admin', ...)
        et retourne le token qui correspond
        ------------------
        :param type_token: Le type de token à créer
        :type type_token: str
        ------------------
        :return: Un token de sécurité sous forme de chaîne JSON
        :rtype: JSON string
        ------------------
        '''
        # Création des liste de caractères à utiliser pour le token
        alphabet = string.ascii_letters + string.digits
        special_characters = '!@#$%^&*()-_=+{}[]:;"\'<>.,?/'
        
        # Combine combine les deux types dans une chaîne de 12 caractères
        all_chars = alphabet + special_characters
        token = ''.join(secrets.choice(all_chars) for _ in range(16))
        
        # Hashe le jeton avec SHA-256
        hashed_token = hashlib.sha256(token.encode()).hexdigest()

        # Convertie le token en JSON avec le type de token
        result = json.dumps({type_token: hashed_token})

        return result

    def verify_token(self, token: str) -> bool:
        '''
        Vérifie que le token fourni correspond au dernier token qui correspond à ce type
        dans la base de données.
        ------------------
        :param token: Le token à vérifier
        :type token: str (json string {"type_token": "hashed_token"})
        ------------------
        :return: True si le token est valide, False sinon
        :rtype: bool
        ------------------
        '''
        # Récupération du token dans deux variables
        try:
            token_data = json.loads(token)
            type_token = list(token_data.keys())[0]
            hashed_token = token_data[type_token]
        except (json.JSONDecodeError, IndexError):
            return False  # Si le JSON est invalide ou vide, retourne False
        
        # Recherche du dernier token dans la base de données
        last_token = 'token_from_db'  # Simuler la récupération du dernier token de la base de données

        # Comparaison des tokens
        result = hashed_token == last_token

        return result
