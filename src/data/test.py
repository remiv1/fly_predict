import sys
import os
from os.path import join, abspath
import pandas as pd

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c



data_raw_path = join(abspath(join(os.path.dirname(__file__),'..','..')), 'data', 'raw')
data_processed_path = join(abspath(join(os.path.dirname(__file__),'..','..')), 'data', 'processed')

# Traitement des données et nettoyage des fichiers
new_datas = [
    'flights_completed_2018.parquet',
    'flights_completed_2019.parquet',
    'flights_completed_2020.parquet',
    'flights_completed_2021.parquet',
    'flights_completed_2022.parquet'
]

for data in new_datas:
    
    # Prétraitement des données
    df: pd.DataFrame = f_t.process_flight_dataframe(join(data_processed_path, data))

