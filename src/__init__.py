import data
from os.path import dirname, join as join_os, abspath

STEPS_LOG = 'steps.log'
TEXT_FILE_STEPS = join_os(dirname(data.__file__), 'steps_completed.txt')
DATA_FILE = join_os(dirname(data.__file__), 'processed', 'flights.parquet')
ENV_PATH = join_os(abspath(join_os(dirname(__file__), '..')), '.env')
COL_HEURES = ['depart', 'arrivee', 'depart_prevu', 'arrivee_prevue', 'heure_decollage', 'heure_aterrissage']
FEAT_LOG = 'features.log'
MODEL_LOG = 'models.log'
CONFIG_LOG = 'config.log'
DB_LOG = 'database.log'
FORMAT_DATE = '%Y-%m-%d'