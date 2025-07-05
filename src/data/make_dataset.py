from os.path import dirname, join as join_os, exists
from functions import functions_treatement as f_t
from functions import functions_database as f_db
import data

# Vérification des étapes déjà réalisées
TEXT_FILE_STEPS = join_os(dirname(data.__file__), 'steps_completed.txt')

# Création d'un fichier texte avec un nombre (0 lors de la première exécution)
if not exists(TEXT_FILE_STEPS):
    with open(TEXT_FILE_STEPS, 'w') as f:
        f.write('0')
        steps_completed = 0
else:
    with open(TEXT_FILE_STEPS, 'r') as f:
        steps_completed = int(f.read().strip())

# Si aucune étape n'est réalisée, on initialise le traitement des données :
#  -- Création du fichier parquet des aéroports
#  -- Création des fichiers parquet de vols
if steps_completed == 0:
    airports_file, flights_files = f_t.init_processed_data()
    with open(TEXT_FILE_STEPS, 'w') as f:
        f.write(str(1))
    steps_completed = 1
else:
    airports_file = join_os(dirname(data.__file__), 'processed', 'airports.parquet')
    flights_files: list[str] = []
    for i in[2018, 2019, 2020, 2021, 2022]:
        flights_files.append(join_os(dirname(data.__file__), 'processed', f'flights_completed_{i}_processed.parquet'))

# Passage à l'injection des données dans la base de données
if steps_completed == 1:
    database = f_db.airports_inject(airports_file)
    if database:
        with open(TEXT_FILE_STEPS, 'w') as f:
            f.write(str(2))
    steps_completed = 2

# Injection des données des vols dans la base de données
if steps_completed == 2:
    return_values: list[bool] = []
    print(flights_files)
    for flights_file in flights_files:
        database = f_db.flights_inject(flights_file)
        return_values.append(database)
    if False not in return_values:
        with open(TEXT_FILE_STEPS, 'w') as f:
            f.write(str(3))
    steps_completed = 3
    
