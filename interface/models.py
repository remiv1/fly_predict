from sqlalchemy import Column, Integer, String, Date, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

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