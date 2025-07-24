from sqlalchemy import Column, Integer, String, Date, Boolean, Float
from sqlalchemy.sql import func
from typing import Dict, Any, List
from datetime import datetime
from database import Base, Session
from logs import log

from math import sin, cos, radians, atan2, sqrt
import numpy as np

DB_LOG = 'database.log'
USE_LOG = 'use.log'

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371  # Rayon de la Terre en kilomètres

    # Convertir les coordonnées en radians
    phi1 = radians(lat1)
    phi2 = radians(lat2)
    delta_phi = radians(lat2 - lat1)
    delta_lambda = radians(lon2 - lon1)

    # Formule de Haversine
    a = sin(delta_phi / 2)**2 + cos(phi1) * cos(phi2) * sin(delta_lambda / 2)**2

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    distance = R * c
    return distance


class Airport(Base):
    '''
    Classe de modèle pour les aéroports
    Cette classe représente un aéroport dans la base de données.
    Attributs :
        - iata (str): Code IATA de l'aéroport (clé primaire)
        - nom (str): Nom de l'aéroport
        - latitude (float): Latitude de l'aéroport
        - longitude (float): Longitude de l'aéroport
        - altitude (int): Altitude de l'aéroport en pieds
        - ville (str): Ville où se situe l'aéroport
        - pays (str): Pays où se situe l'aéroport
        - utc (int): Décalage horaire UTC de l'aéroport
        - tz (str): Fuseau horaire de l'aéroport
    '''
    __tablename__ = 'aeroports'
    iata = Column(String(3), primary_key=True)
    nom = Column(String(255), nullable=False)
    latitude = Column(Float(), nullable=False)
    longitude = Column(Float(), nullable=False)
    altitude = Column(Float(), nullable=False)
    ville = Column(String(100), nullable=False)
    pays = Column(String(100), nullable=False)

    def __init__(
            self, iata: str, nom: str,
            latitude: float, longitude: float, altitude: int,
            ville: str, pays: str):
        self.iata = iata
        self.nom = nom
        self.latitude = latitude
        self.longitude = longitude
        self.altitude = altitude
        self.ville = ville
        self.pays = pays

    def __repr__(self):
        return (f"<Airport(iata='{self.iata}', nom='{self.nom}', "
                f"latitude={self.latitude}, longitude={self.longitude}, "
                f"altitude={self.altitude}, ville='{self.ville}', "
                f"pays='{self.pays}')>")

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
    def __init__(self, compagnie: str='', numero: str='', depart: str='', arrivee: str='',
                 heure_depart: str='dateT12:00', heure_arrivee: str='dateT12:00',
                 date_vol: str | None = None, aircraft: str | None = None) -> None:
        """
        Initialise un vol.
        """
        self.compagnie = compagnie
        self.numero = numero
        self.depart = depart
        self.arrivee = arrivee
        self.heure_depart = heure_depart.split("T")[1]
        self.heure_arrivee = heure_arrivee.split("T")[1]
        self.date_vol = date_vol
        self.aircraft = aircraft
        depart_h = int(self.heure_depart.split(":")[0]) if self.heure_depart else None
        if not depart_h:
            self.depart_prevu_periode = None
        elif 6 <= depart_h < 12:
            self.depart_prevu_periode = "matin"
        elif 12 <= depart_h < 18:
            self.depart_prevu_periode = "apres-midi"
        elif 18 <= depart_h < 22:
            self.depart_prevu_periode = "soir"
        elif depart_h >= 22 or depart_h < 6:
            self.depart_prevu_periode = "nuit"
        if date_vol is None:
            mois_vol = datetime.now().month
            jour_vol = datetime.now().weekday()
        else:
            mois_vol = datetime.strptime(date_vol, "%Y-%m-%d").date().month
            jour_vol = datetime.strptime(date_vol, "%Y-%m-%d").date().weekday()
        if mois_vol in [12, 1, 2]:
            self.saison_vol = "hiver"
        elif mois_vol in [3, 4, 5]:
            self.saison_vol = "printemps"
        elif mois_vol in [6, 7, 8]:
            self.saison_vol = "ete"
        else:
            self.saison_vol = "automne"
        heure_depart_h, heure_depart_m = map(int, self.heure_depart.split(":"))
        heure_arrivee_h, heure_arrivee_m = map(int, self.heure_arrivee.split(":"))
        self.depart_prevu_sin: float = np.sin(2 * np.pi * (heure_depart_h * 60 + heure_depart_m)/1440)
        self.depart_prevu_cos: float = np.cos(2 * np.pi * (heure_depart_h * 60 + heure_depart_m)/1440)
        self.arrivee_prevue_sin: float = np.sin(2 * np.pi * (heure_arrivee_h * 60 + heure_arrivee_m)/1440)
        self.arrivee_prevue_cos: float = np.cos(2 * np.pi * (heure_arrivee_h * 60 + heure_arrivee_m)/1440)
        self.est_weekend = jour_vol >= 5
        self.latitude_depart: float | None = None
        self.longitude_depart: float | None = None
        self.latitude_arrivee: float | None = None
        self.longitude_arrivee: float | None = None
        self.pays_o: str | None = None
        self.pays_d: str | None = None
        self.distance: float | None = None

    def enrichir_geo(self) -> None:
        """
        Méthode pour enrichir les données géographiques du vol.
        Cette méthode peut être étendue pour inclure des informations géographiques supplémentaires.
        """
        session = Session()
        try:
            # Récupération des informations géographiques de départ
            depart_info = session.query(Airport).filter_by(iata=self.depart).first()
            if depart_info:
                self.latitude_depart = depart_info.latitude  # type: ignore
                self.longitude_depart = depart_info.longitude  # type: ignore
                self.pays_d = depart_info.pays  # type: ignore
        except Exception as e:
            log(f"Erreur lors de la récupération des informations géographiques de départ : {e}", USE_LOG)

        try:
            # Récupération des informations géographiques d'arrivée
            arrivee_info = session.query(Airport).filter_by(iata=self.arrivee).first()
            if arrivee_info:
                self.latitude_arrivee = arrivee_info.latitude   # type: ignore
                self.longitude_arrivee = arrivee_info.longitude  # type: ignore
                self.pays_o = arrivee_info.pays # type: ignore
        except Exception as e:
            log(f"Erreur lors de la récupération des informations géographiques d'arrivée : {e}", USE_LOG)
        finally:
            session.close()

        # Calcul de la distance entre les deux aéroports
        if None not in (self.latitude_depart, self.longitude_depart, self.latitude_arrivee, self.longitude_arrivee):
            self.distance = haversine(
                self.latitude_depart, self.longitude_depart,    # type: ignore
                self.latitude_arrivee, self.longitude_arrivee   # type: ignore
            )
        else:
            self.distance = None

    def to_dict(self) -> Dict[str, Any]:
        """
        Convertit un vol en dictionnaire. Utile pour la sérialisation JSON et le débogage.
        """
        return {
            "depart_prevu_periode": self.depart_prevu_periode,
            "saison_vol": self.saison_vol,
            "est_weekend": self.est_weekend,
            "origine": self.depart,
            "destination": self.arrivee,
            "distance": self.distance,
            "pays_o": self.pays_o,
            "pays_d": self.pays_d,
            "depart_prevu_sin": self.depart_prevu_sin,
            "depart_prevu_cos": self.depart_prevu_cos,
            "arrivee_prevue_sin": self.arrivee_prevue_sin,
            "arrivee_prevue_cos": self.arrivee_prevue_cos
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
            date_vol=date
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