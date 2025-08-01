import logging
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.collection import Collection
import datetime
from typing import Dict, Union, Any, List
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
        PWD = getenv('MONGO_INITDB_ROOT_PASSWORD')
        HOST = getenv('MONGO_HOST', 'log-container')
        MONGO_PORT = getenv('MONGO_PORT', '27017')
        MONGO_DB = getenv('MONGO_INITDB_DATABASE', 'logDB')
        MONGO_URI = f'mongodb://log_user_db:{PWD}@{HOST}:{MONGO_PORT}/{MONGO_DB}?authSource=admin'
        self.mongo_client: MongoClient[Any] = MongoClient(MONGO_URI)  # type: ignore
        self.db: Database[Dict[str, Union[str, datetime.datetime]]] = self.mongo_client[MONGO_DB]
        self.tracking_collection: Collection[Dict[str, Union[str, datetime.datetime]]] = self.db["trackingLogs"]

    def log_debug(self, message: str):
        '''
        Enregistre un message de débogage dans les logs en console.
        :param message: Message de débogage à enregistrer
        :return: None
        '''
        self.logger.debug(message)

    def log_info(self, message: str):
        '''
        Enregistre un message d'information dans les logs en fichier texte.
        :param message: Message d'information à enregistrer
        :return: None
        '''
        self.logger.info(message)

    def log_warning(self, message: str):
        '''
        Enregistre un message d'avertissement dans les logs en fichier texte.
        :param message: Message d'avertissement à enregistrer
        :return: None
        '''
        self.logger.warning(message)

    def log_critical(self, message: str):
        '''
        Enregistre un message critique dans les logs en fichier texte.
        :param message: Message critique à enregistrer
        :return: None
        '''
        self.logger.critical(message)

    def log_alert(self, message: str):
        '''
        Enregistre un message d'alerte dans les logs en fichier texte.
        :param message: Message d'alerte à enregistrer
        :return: None
        '''
        self.logger.warning(message)

    def log_tracking(self, user_id: str, action: str):
        '''
        Enregistre un log de suivi utilisateur dans la base de données MongoDB.
        :param user_id: Identifiant de l'utilisateur
        :param action: Action effectuée par l'utilisateur
        :return: None
        '''
        log_entry: Dict[str, Union[str, datetime.datetime]] = {
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.datetime.now()
        }
        self.tracking_collection.insert_one(log_entry)
    
    def get_summary_logs(self) -> List[Dict[str, Any]]:
        '''
        Récupère un résumé des logs de suivi groupés par jour.
        :return: Liste de dictionnaires avec la date et le nombre d'actions
        '''
        pipeline = [
            {
                "$group": {
                    "_id": {
                        "$dateToString": { "format": "%Y-%m-%d", "date": "$timestamp" }
                    },
                    "count": { "$sum": 1 }
                }
            },
            {
                "$sort": { "_id": 1 }
            }
        ]
        return list(self.tracking_collection.aggregate(pipeline))
    
    def add_sample_data(self):
        '''
        Ajoute des données d'exemple pour tester le tableau de bord.
        '''
        import random
        from datetime import timedelta
        
        sample_data = []
        for i in range(10):
            date = datetime.datetime.now() - timedelta(days=i)
            for j in range(random.randint(1, 10)):
                sample_data.append({
                    "user_id": f"user_{random.randint(1, 5)}",
                    "action": random.choice(["connexion", "deconnexion", "prediction", "consultation"]),
                    "timestamp": date - timedelta(hours=random.randint(0, 23), minutes=random.randint(0, 59))
                })
        
        if sample_data:
            self.tracking_collection.insert_many(sample_data)
    
    def get_tracking_logs(self, user_id: str | None = None,
                          action: str | None = None, since: datetime.datetime | None = None,
                          limit: int = 100) -> List[Dict[str, Union[str, datetime.datetime]]]:
        '''
        Récupère les logs de suivi en fonction des critères spécifiés.
        :param user_id: Identifiant de l'utilisateur (optionnel)
        :param action: Action effectuée par l'utilisateur (optionnel)
        :param since: Date de début pour filtrer les logs (optionnel)
        :param limit: Nombre maximum de logs à retourner (par défaut 100)
        :return: Liste de logs de suivi correspondant aux critères
        '''
        query: Dict[str, Any] = {}

        if user_id:
            query["user_id"] = user_id
        if action:
            query["action"] = action
        if since:
            query["timestamp"] = {"$gte": since}

        cursor = self.tracking_collection.find(query).sort("timestamp", -1).limit(limit)
        return list(cursor)
