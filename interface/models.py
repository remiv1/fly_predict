from sqlalchemy import Column, Integer, String, Date, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from typing import Dict, Any, List
from datetime import datetime

DB_LOG = 'database.log'

Base = declarative_base()


class Vol:
    """    Classe représentant un vol.
    Attributs :
        - compagnie (str): Code de la compagnie aérienne.
        - numero (str): Numéro du vol.
        - depart (str): Code IATA de l'aéroport de départ.
        - arrivee (str): Code IATA de l'aéroport d'arrivée.
        - heure_depart (str): Heure de départ au format ISO 8601.
        - heure_arrivee (str): Heure d'arrivée au format ISO 8601.
        - date (str): Date du vol au format ISO 8601.
        - aircraft (str | None): Code de l'avion, peut être None si non fourni.
    """
    def __init__(self, compagnie: str, numero: str, depart: str, arrivee: str,
                 heure_depart: str, heure_arrivee: str, date: str | None, aircraft: str | None = None):
        """
        Initialise un vol.
        """
        self.compagnie = compagnie
        self.numero = numero
        self.depart = depart
        self.arrivee = arrivee
        self.heure_depart = heure_depart
        self.heure_arrivee = heure_arrivee
        self.date = date
        self.aircraft = aircraft

    def to_dict(self) -> Dict[str, Any]:
        """
        Convertit un vol en dictionnaire.
        """
        return {
            "compagnie": self.compagnie,
            "numero": self.numero,
            "depart": self.depart,
            "arrivee": self.arrivee,
            "heure_depart": self.heure_depart,
            "heure_arrivee": self.heure_arrivee,
            "date": self.date,
            "aircraft": self.aircraft
        }
    
    @classmethod
    def from_segment(cls, segment: Dict[str, Any], date: str) -> 'Vol':
        """
        Crée un vol à partir d'un segment de réponse de l'API.
        """
        return cls(
            compagnie=segment["MarketingCarrier"]["AirlineID"],
            numero=segment["MarketingCarrier"]["FlightNumber"],
            depart=segment["Departure"]["AirportCode"],
            arrivee=segment["Arrival"]["AirportCode"],
            heure_depart=segment["Departure"]["ScheduledTimeLocal"]["DateTime"],
            heure_arrivee=segment["Arrival"]["ScheduledTimeLocal"]["DateTime"],
            aircraft=segment.get("Equipment", {}).get("AircraftCode", None),
            date=date
        )

    @classmethod
    def construire_vols(cls, data: Dict[str, Any], date: str | None) -> List['Vol']:
        """
        Construit une liste de vols à partir des données de l'API.
        """
        vols: List['Vol'] = []
        raw_schedule_data = data.get("ScheduleResource", {}).get("Schedule")
        schedule_data: List[Dict[str, Any]]

        if isinstance(raw_schedule_data, dict):
            if raw_schedule_data:
                # Si c'est un dictionnaire, on le transforme en liste
                schedule_data = [raw_schedule_data]
        elif isinstance(raw_schedule_data, list):
            schedule_data = raw_schedule_data   # type: ignore
        else:
            schedule_data = []

        for schedule in schedule_data:  # type: ignore
            flights = schedule.get("Flight", [])
            if isinstance(flights, dict):
                flights = [flights]  # type: ignore
            for segment in flights:  # type: ignore
                vols.append(cls.from_segment(segment, date))    # type: ignore

        return vols


class User(Base):
    '''
    Classe de modèle pour les utilisateurs
    Cette classe représente un utilisateur du site dans la base de données.
    Attributs :
        - id (int): Identifiant unique de l'utilisateur (clé primaire)
        - Prenom (str): Prénom de l'utilisateur
        - Nom (str): Nom de l'utilisateur
        - mail (str): Adresse e-mail de l'utilisateur
        - identifiant (str): Identifiant de connexion de l'utilisateur
        - shaMdp (str): Mot de passe haché de l'utilisateur
        - Début (Date): Date de début de validité du compte utilisateur
        - Fin (Date): Date de fin de validité du compte utilisateur
        - falseTest (int): Nombre de tentatives de connexion échouées
        - Locked (bool): Indicateur de verrouillage du compte utilisateur
    '''
    __tablename__ = '99_Users'
    id = Column(Integer, primary_key=True)
    Prenom = Column(String(255), nullable=False)
    Nom = Column(String(255), nullable=False)
    mail = Column(String(255), nullable=False)
    identifiant = Column(String(25), nullable=True)
    shaMdp = Column(String(255), nullable=False)
    Début = Column(Date, nullable=True, default=func.current_date())
    Fin = Column(Date, nullable=True)
    falseTest = Column(Integer, nullable=True, default=0)
    Locked = Column(Boolean, nullable=True, default=False)

    def __init__(self, Prenom: str = '', Nom: str = '', mail: str = '',
                 identifiant: str = '', shaMdp: str = '', Début: str = '',
                 Fin: str = '', falseTest: int = 0, Locked: bool = False):
        self.Prenom = Prenom
        self.Nom = Nom
        self.mail = mail
        self.identifiant = identifiant
        self.shaMdp = shaMdp
        self.Début = Début
        self.Fin = Fin
        self.falseTest = falseTest
        self.Locked = Locked

    def __repr__(self):
        return (f"<User(id={self.id}, Prenom='{self.Prenom}', Nom='{self.Nom}', "
                f"mail='{self.mail}', identifiant='{self.identifiant}', "
                f"shaMdp='{self.shaMdp}', "
                f"Début={self.Début}, Fin={self.Fin}, Locked={self.Locked})>")