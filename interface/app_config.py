from os.path import dirname, join as join_os, exists as exists_os
from os import getenv
from dotenv import load_dotenv

# Création du chemin absolu du fichier .env
ENV_PATH = join_os(dirname(__file__), '.env')

# Injection des variables d'environnement depuis le fichier .env
def verify_env() -> bool:
    """Vérifie si le fichier .env existe et charge les variables d'environnement."""
    load_dotenv(ENV_PATH, override=True)
    if not exists_os(ENV_PATH):
        raise FileNotFoundError(f"Le fichier .env n'a pas été trouvé à l'emplacement : {ENV_PATH}")
    db_user: str | None = getenv("DB_USER")
    db_password: str | None = getenv("DB_PASSWORD")
    db_host: str | None = getenv("DB_HOST")
    db_name: str | None = getenv("DB_NAME")
    if db_user is None or db_password is None or db_host is None or db_name is None:
        raise ValueError("Les variables d'environnement DB_USER, DB_PASSWORD, DB_HOST et DB_NAME doivent être définies.")
    return True


class Configuration():
    """Configuration de l'application."""
    def __init__(self) -> None:
        load_dotenv(ENV_PATH, override=True)
        # Chargement des variables d'environnement
        db_port_env: str | None = getenv("DB_PORT")
        if db_port_env is not None:
            try:
                self.db_port: int = int(db_port_env)
            except ValueError:
                self.db_port: int = 3306
        else:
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
            raise ValueError("Une ou plusieurs variables d'environnement de base de données (DB_USER, DB_PASSWORD, DB_HOST, DB_NAME) ne sont pas définies.")
