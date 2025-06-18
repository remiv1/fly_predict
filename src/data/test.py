import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import functions_treatement as f_t
import functions_chargement as f_c

airports_files = f_c.download_data(source='maroofabdullah/airports-csv', format='.csv')

f_t.airports_process(airports_file=airports_files[0])