from os.path import dirname, join as join_os
from os import getenv

ENV_PATH = join_os(dirname(__file__), '.env')
DB_LOG = 'database.log'
USE_LOG = 'use.log'
LOGIN = 'routes.login'
ACCUEIL = 'routes.accueil'
CLIENT_ID = getenv("API_KEY")
CLIENT_SECRET = getenv("API_SECRET")
API_URL = getenv("API_URL")
MODEL_PATH = '/interface/src/models/'
FEATURES_PATH = '/interface/src/features/'
