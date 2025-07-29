import logging
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
import datetime
from typing import Dict, Union, Any
import dotenv
from os import getenv

class CustomLogger:
    def __init__(self):
        # Chargement des variables d'environnement
        dotenv.load_dotenv()

        # Création du logger principal
        self.logger = logging.getLogger("CustomLogger")
        self.logger.setLevel(logging.DEBUG)

        # Handler Debug → console
        debug_handler = logging.StreamHandler()
        debug_handler.setLevel(logging.DEBUG)
        debug_handler.setFormatter(logging.Formatter('%(asctime)s - DEBUG - %(message)s'))
        self.logger.addHandler(debug_handler)

        # Handler Info → fichier
        info_handler = logging.FileHandler('info.log')
        info_handler.setLevel(logging.INFO)
        info_handler.setFormatter(logging.Formatter('%(asctime)s - INFO - %(message)s'))
        self.logger.addHandler(info_handler)

        # Handler Warning → fichier
        warning_handler = logging.FileHandler('warning.log')
        warning_handler.setLevel(logging.WARNING)
        warning_handler.setFormatter(logging.Formatter('%(asctime)s - WARNING - %(message)s'))
        self.logger.addHandler(warning_handler)

        # Handler Critical → fichier
        critical_handler = logging.FileHandler('critical.log')
        critical_handler.setLevel(logging.CRITICAL)
        critical_handler.setFormatter(logging.Formatter('%(asctime)s - CRITICAL - %(message)s'))
        self.logger.addHandler(critical_handler)

        # Handler Alert (utilise WARNING) → fichier
        alert_handler = logging.FileHandler('alert.log')
        alert_handler.setLevel(logging.WARNING)
        alert_handler.setFormatter(logging.Formatter('%(asctime)s - ALERT - %(message)s'))
        self.logger.addHandler(alert_handler)

        # Connexion MongoDB pour le log de suivi
        USERNAME = getenv('MONGO_USERNAME')
        PWD = getenv('MONGO_PWD')
        HOST = getenv('MONGO_HOST', 'log-container')
        MONGO_PORT = getenv('MONGO_PORT', '27017')
        MONGO_DB = getenv('MONGO_DB', 'logDB')
        MONGO_URI = f'mongodb://{USERNAME}:{PWD}@{HOST}:{MONGO_PORT}/{MONGO_DB}?authSource=admin'
        self.mongo_client: MongoClient[Any] = MongoClient(MONGO_URI)  # type: ignore
        self.db: Database[Dict[str, Union[str, datetime.datetime]]] = self.mongo_client[MONGO_DB]
        self.tracking_collection: Collection[Dict[str, Union[str, datetime.datetime]]] = self.db["trackingLogs"]

    def log_debug(self, message: str):
        self.logger.debug(message)

    def log_info(self, message: str):
        self.logger.info(message)

    def log_warning(self, message: str):
        self.logger.warning(message)

    def log_critical(self, message: str):
        self.logger.critical(message)

    def log_alert(self, message: str):
        # Optionnel : alerte = warning + traitement spécial
        self.logger.warning(message)

    def log_tracking(self, user_id: str, action: str):
        log_entry: Dict[str, Union[str, datetime.datetime]] = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.datetime.now()
        }
        self.tracking_collection.insert_one(log_entry)
