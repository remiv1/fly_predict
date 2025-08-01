from typing import TypeVar
from dotenv import load_dotenv
from os import getenv, makedirs
from os.path import dirname, join as join_os, abspath
import data

DATA_LOG = 'data.log'
DB_LOG = "database.log"
T = TypeVar('T')
BATCH_SIZE_INJECT = 5000
CONFIG_LOG = 'config.log'
AIRPORT_FILE = 'airports.parquet'
load_dotenv()
LOG_LUFTHANSA = "lufthansa.log"
VALID_FILE = "valid_lufthansa_airports_partial.csv"
INVALID_FILE = "invalid_lufthansa_airports_partial.csv"
SOURCE_FILE = "lufthansa_airports.csv"
CLIENT_ID: str = getenv("API_KEY", "LH_API_KEY")
CLIENT_SECRET: str = getenv("API_SECRET", "LH_API_SECRET")
BASE_API_URL: str = getenv('API_URL', 'https://api.lufthansa.com/v1')
if not hasattr(data, '__file__'):
    makedirs(join_os(abspath(join_os(dirname(__file__), '..')), 'data'), exist_ok=True)
    with open(join_os(abspath(join_os(dirname(__file__), '..')), 'data', '__init__.py'), 'w') as f:
        f.write('')
SAVE_DIR: str = dirname(data.__file__)
LUFTHANSA_LOG = "api_lufthansa.log"