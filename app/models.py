from sqlalchemy import Column, Integer, String, Date, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func

Base = declarative_base()

class User(Base):
    def __init__(self, Prenom: str ='', Nom: str ='', mail: str = '', identifiant: str = '', shaMdp: str = '', Début: str = '', Fin: str = '', falseTest: int=0, Locked: bool=False):
        self.Prenom = Prenom
        self.Nom = Nom
        self.mail = mail
        self.identifiant = identifiant
        self.shaMdp = shaMdp
        self.Début = Début
        self.Fin = Fin
        self.falseTest = falseTest
        self.Locked = Locked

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

    def __repr__(self):
        return (f"<User(id={self.id}, Prenom='{self.Prenom}', Nom='{self.Nom}', "
            f"mail='{self.mail}', identifiant='{self.identifiant}', "
            f"shaMdp='{self.shaMdp}', "
            f"Début={self.Début}, Fin={self.Fin}, Locked={self.Locked})>")
