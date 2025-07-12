from flask import Flask
from app.config import Config
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import URL
from app.models import Base

app = Flask(__name__)

conf = Config()

db_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=conf.DB_USER,
    password=conf.DB_PASSWORD,
    host=conf.DB_HOST,
    port=3306,
    database=conf.DB_NAME,
    query={"charset": "utf8mb4"}
)

# Créer l'engin SQLAlchemy
engine = create_engine(db_url, echo=False)

# Créer les tables de la base de données
Base.metadata.create_all(engine)

# Créer une session de base de données
Session = sessionmaker(bind=engine)
db_session = Session()

from .routes import *  # noqa: E402,F403,F401
