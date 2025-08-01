from typing import TypeVar
from dotenv import load_dotenv
from os import getenv
from os.path import dirname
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
SAVE_DIR: str = dirname(data.__file__) if hasattr(data, '__file__') else "data"
LUFTHANSA_LOG = "api_lufthansa.log"