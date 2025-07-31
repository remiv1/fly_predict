from os.path import join as join_os, abspath, dirname, exists as exists_os
from os import makedirs

# Création du dossier de données si il n'existe pas
data_dir = join_os(abspath(join_os(dirname(__file__), '..', '..')), 'data')
if not exists_os(data_dir):
    makedirs(data_dir)
    # Création du fichier d'initialisation pour le dossier data
    with open(join_os(data_dir, '__init__.py'), 'w') as f:
        f.write('# Dossier de donnees pour le projet Airlines\n')
else:
    with open(join_os(data_dir, '__init__.py'), 'a') as f:
        f.write('# Dossier de donnees pour le projet Airlines\n')

from src.data import make_dataset   # type: ignore
