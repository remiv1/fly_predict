from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from sqlalchemy.engine.url import URL
from app_config import Configuration

conf: Configuration = Configuration()

Base = declarative_base()
db_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=conf.db_user,
    password=conf.db_password,
    host=conf.db_host,
    port=conf.db_port,
    database=conf.db_name,
    query={"charset": "utf8mb4"}
)

# Créer l'engin SQLAlchemy
engine = create_engine(db_url, echo=False)

# Créer les tables de la base de données
Base.metadata.create_all(engine)

# Créer une session de base de données
Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
