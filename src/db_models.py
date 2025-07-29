from sqlalchemy import Column, DateTime, Integer, String, Date, Boolean, Float, SmallInteger, Time, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import time, date

DB_LOG = 'database.log'

Base = declarative_base()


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


class Departure():
    def __init__(self, origine: str, depart_prevu: time, depart: time | None = None,
                 tps_avant_decollage: int | None = None, heure_decollage: time | None = None, retard_depart: int | None = None):
        self.origine = origine
        self.depart_prevu = depart_prevu
        self.depart = depart
        self.tps_avant_decollage = tps_avant_decollage
        self.heure_decollage = heure_decollage
        self.retard_depart = retard_depart


class Arrival():
    def __init__(self, destination: str, arrivee_prevue: time, arrivee: time | None = None,
                 tps_apres_aterrissage: int | None = None, heure_aterrissage: time | None = None, retard_arrivee: int | None = None):
        self.destination = destination
        self.arrivee_prevue = arrivee_prevue
        self.arrivee = arrivee
        self.tps_apres_aterrissage = tps_apres_aterrissage
        self.heure_aterrissage = heure_aterrissage
        self.retard_arrivee = retard_arrivee


class Flight(Base):
    '''
    Classe de modèle pour les vols
    Cette classe représente un vol dans la base de données.
    Attributs :
        - id_vol (int): Identifiant unique du vol (clé primaire)
        - date (Date): Date du vol
        - jour_semaine (int): Jour de la semaine du vol (0=dimanche, 6=samedi)
        - est_annule (bool): Indicateur si le vol est annulé
        - est_detourne (bool): Indicateur si le vol est détourné
        - origine (str): Code IATA de l'aéroport d'origine
        - destination (str): Code IATA de l'aéroport de destination
        - depart_prevu (Time): Heure de départ prévue
        - arrivee_prevue (Time): Heure d'arrivée prévue
        - depart (Time): Heure de départ effective
        - arrivee (Time): Heure d'arrivée effective
        - distance (int): Distance du vol en kilomètres
        - cie_marketing (str): Code IATA de la compagnie aérienne marketing
        - cie_operante (str): Code IATA de la compagnie aérienne opérante
        - tps_avant_decollage (int): Temps avant le décollage en minutes
        - tps_apres_aterrissage (int): Temps après l'atterrissage en minutes
        - immat (str): Immatriculation de l'avion
        - est_jumeau (bool): Indicateur si le vol est un jumeau (code-share)
    '''
    __tablename__ = 'vols'
    id_vol = Column(Integer(), primary_key=True, autoincrement=True)
    date_vol = Column(Date(), nullable=False)
    jour_semaine = Column(SmallInteger(), nullable=False)
    est_annule = Column(Boolean(), nullable=False)
    est_detourne = Column(Boolean(), nullable=False)
    origine = Column(String(3), ForeignKey('aeroports.iata'), nullable=False)
    destination = Column(String(3), ForeignKey('aeroports.iata'), nullable=False)
    depart_prevu = Column(Time(), nullable=False)
    arrivee_prevue = Column(Time(), nullable=False)
    depart = Column(Time(), nullable=True)
    arrivee = Column(Time(), nullable=True)
    distance = Column(Float(), nullable=False)
    immat = Column(String(10), nullable=False)
    cie_marketing = Column(String(3), nullable=False)
    cie_operante = Column(String(3), nullable=False)
    tps_avant_decollage = Column(Time(), nullable=True)
    tps_apres_aterrissage = Column(Time(), nullable=True)
    heure_decollage = Column(Time(), nullable=True)
    heure_aterrissage = Column(Time(), nullable=True)
    est_jumeau = Column(Boolean(), default=False)
    id_meteo = Column(Integer(), nullable=True, default=0)
    retard_depart = Column(Integer(), nullable=True, default=0)
    retard_arrivee = Column(Integer(), nullable=True, default=0)

    def __init__(self, date_vol: date, depart: Departure, arrivee: Arrival, jour_semaine: int, id: int | None = None,
                 est_annule: bool = False, est_detourne: bool = False, distance: int = 0, immat: str = '',
                 cie_marketing: str = '', cie_operante: str = '', est_jumeau: bool = False, id_meteo: int = 0):
        self.id = id
        self.date_vol = date_vol
        self.jour_semaine = jour_semaine
        self.origine = depart.origine
        self.destination = arrivee.destination
        self.est_annule = est_annule
        self.est_detourne = est_detourne
        self.depart_prevu = depart.depart_prevu
        self.arrivee_prevue = arrivee.arrivee_prevue
        self.depart = depart.depart
        self.arrivee = arrivee.arrivee
        self.distance = distance
        self.cie_marketing = cie_marketing
        self.cie_operante = cie_operante
        self.tps_avant_decollage = depart.tps_avant_decollage
        self.tps_apres_aterrissage = arrivee.tps_apres_aterrissage
        self.heure_decollage = depart.heure_decollage
        self.heure_aterrissage = arrivee.heure_aterrissage
        self.immat = immat
        self.est_jumeau = est_jumeau
        self.id_meteo = id_meteo

    def __repr__(self):
        return (f"<Flight(id={self.id}, date={self.date_vol}, "
                f"origine='{self.origine}', destination='{self.destination}', "
                f"depart_prevu={self.depart_prevu}, arrivee_prevue={self.arrivee_prevue}, "
                f"immat='{self.immat}', est_jumeau={self.est_jumeau}, id_meteo={self.id_meteo})>")


class Weather(Base):
    '''
    Classe de modèle pour les données météorologiques
    Cette classe représente les données météorologiques associées à un vol.
    Attributs :
        - id_meteo (int): Identifiant unique des données météorologiques (clé primaire)
        - date (DateTime): Date et heure des données météorologiques
        - temperature (float): Température en degrés Celsius
        - vent (float): Vitesse du vent en km/h
        - humidite (float): Humidité en pourcentage
        - pression (float): Pression atmosphérique en hPa
    '''
    __tablename__ = 'meteo'
    id_meteo = Column(Integer(), primary_key=True, autoincrement=True)
    temperature_2m = Column(Float(), nullable=False)
    pluie = Column(Float(), nullable=False)
    neige = Column(Float(), nullable=False)
    nuages_bas = Column(Float(), nullable=False)
    nuages_moyens = Column(Float(), nullable=False)
    nuages_haut = Column(Float(), nullable=False)
    vent_10m = Column(Integer(), nullable=False)
    temp_sol_7cm = Column(Float(), nullable=False)

    def __init__(self, id_meteo: int, temperature_2m: float,
                 pluie: float, neige: float,
                 nuages_bas: float, nuages_moyens: float, nuages_haut: float,
                 vent_10m: float, temp_sol_7cm: float):
        self.id_meteo = id_meteo
        self.temperature_2m = temperature_2m
        self.pluie = pluie
        self.neige = neige
        self.nuages_bas = nuages_bas
        self.nuages_moyens = nuages_moyens
        self.nuages_haut = nuages_haut
        self.vent_10m = vent_10m
        self.temp_sol_7cm = temp_sol_7cm

    def __repr__(self):
        return (f"<Weather(id_meteo={self.id_meteo}, "
                f"temperature_2m={self.temperature_2m}, pluie={self.pluie}, "
                f"neige={self.neige}, vent_10m={self.vent_10m})>")


class Airplane(Base):
    '''
    Classe de modèle pour les avions
    Cette classe représente un avion dans la base de données.
    Attributs :
        - immat (str): Immatriculation de l'avion (clé primaire)
        - modele (str): Modèle de l'avion
        - constructeur (str): Constructeur de l'avion
        - capacite (int): Capacité en passagers de l'avion
    '''
    __tablename__ = 'avions'
    immat = Column(String(10), primary_key=True)
    modele = Column(String(50), nullable=False)
    constructeur = Column(String(50), nullable=False)
    annee_fabrication = Column(Integer(), nullable=False)
    derniere_revision = Column(DateTime(), nullable=True)
    capacite = Column(Integer(), nullable=False)

    def __init__(
            self,
            immat: str,
            modele: str,
            constructeur: str,
            capacite: int,
            annee_fabrication: int,
            derniere_revision: date | None = None):
        self.immat = immat
        self.modele = modele
        self.constructeur = constructeur
        self.capacite = capacite
        self.annee_fabrication = annee_fabrication
        self.derniere_revision = derniere_revision

    def __repr__(self):
        return (f"<Airplane(immat='{self.immat}', modele='{self.modele}', "
                f"constructeur='{self.constructeur}', capacite={self.capacite}, "
                f"annee_fabrication={self.annee_fabrication}, "
                f"derniere_revision={self.derniere_revision})>")
