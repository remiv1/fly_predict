from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import URL
from src.db_models import Base
from logs import log
from os.path import dirname, join as join_os, exists as exists_os, abspath
from os import getenv
from dotenv import load_dotenv

# Gestion des logs
CONFIG_LOG = 'config.log'

# Création du chemin absolu du fichier .env
ENV_PATH = join_os(abspath(join_os(dirname(__file__), '..')), '.env')

# Injection des variables d'environnement depuis le fichier .env
def verify_env() -> bool:
    """Vérifie si le fichier .env existe et charge les variables d'environnement."""
    if not exists_os(ENV_PATH):
        log(f"Le fichier .env n'a pas été trouvé à l'emplacement : {ENV_PATH}", CONFIG_LOG)
        return False
    
    load_dotenv(ENV_PATH, override=True)
    
    required_vars = ["DB_USER", "DB_PASSWORD", "DB_HOST", "DB_NAME", "DB_PORT"]
    for var in required_vars:
        if getenv(var) is None:
            log(f"Variable d'environnement manquante dans le .env : {var}", CONFIG_LOG)
            return False
            
    log("Toutes les variables d'environnement de la base de données sont présentes.", CONFIG_LOG)
    return True


class Configuration():
    """Configuration de l'application."""
    def __init__(self) -> None:
        load_dotenv(ENV_PATH, override=True)
        # Chargement des variables d'environnement
        db_port_env: str | None = getenv("DB_PORT")
        if db_port_env:
            try:
                self.db_port: int = int(db_port_env)
            except ValueError:
                log(f"DB_PORT '{db_port_env}' n'est pas un entier valide. Utilisation du port par défaut 3306.", CONFIG_LOG)
                self.db_port: int = 3306
        else:
            log("DB_PORT n'est pas défini. Utilisation du port par défaut 3306.", CONFIG_LOG)
            self.db_port: int = 3306
        if verify_env():
            self.db_name: str = getenv("DB_NAME", "airlines")
            self.db_user: str = getenv("DB_USER", "root")
            self.db_password: str = getenv("DB_PASSWORD", "root")
            self.db_host: str = getenv("DB_HOST", "localhost")
            self.api_key_l: str = getenv("API_URL", "default_api_key")
            self.api_secret_l: str = getenv("API_SECRET", "default_api_secret")
        else:
            self.api_key_l: str = "default_api_key"
        if not all([self.db_user, self.db_password, self.db_host, self.db_name]):
            log("Une ou plusieurs variables d'environnement de base de données ne sont pas définies.", CONFIG_LOG)
            raise ValueError("Une ou plusieurs variables d'environnement de base de données (DB_USER, DB_PASSWORD, DB_HOST, DB_NAME) ne sont pas définies.")


conf: Configuration = Configuration()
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
log(f"Connexion à la base de données {conf.db_name} sur {conf.db_host}:{conf.db_port} avec l'utilisateur {conf.db_user}", CONFIG_LOG)

# Créer les tables de la base de données
Base.metadata.create_all(engine)
log("Tables créées avec succès dans la base de données.", CONFIG_LOG)

# Créer une session de base de données
Session = sessionmaker(bind=engine)
log("Session de base de données créée avec succès.", CONFIG_LOG)

