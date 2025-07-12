import os
from dotenv import load_dotenv

# Création du chemin absolu du fichier .env
env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '.env'))

# Injection des variables d'environnement depuis le fichier .env
load_dotenv(env_path, override=True)


class Config:
    # Gestion de la base de données
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")
    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")
    # Gestion de l'API de la Lufthansa
    API_KEY_L = os.getenv("API_KEY")
    API_SECRET_L = os.getenv("API_SECRET")
