from os.path import join as join_os, abspath, dirname, exists as exists_os
from os import makedirs

# Création du dossier de données si il n'existe pas
data_dir = join_os(abspath(join_os(dirname(__file__), '..')), 'data')
if not exists_os(data_dir):
    makedirs(data_dir)
    # Création du fichier d'initialisation pour le dossier data
    with open(join_os(data_dir, '__init__.py'), 'w') as f:
        f.write('# Dossier de donnees pour le projet Airlines\n')
else:
    with open(join_os(data_dir, '__init__.py'), 'a') as f:
        f.write('# Dossier de donnees pour le projet Airlines\n')

import data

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