import pandas as pd
from logs import log
from app import db_session
from app.models import Airport, Flight, Departure, Arrival
from functions.functions_treatement import airplane_animation

local_session = db_session

DB_LOG = "database.log"

@airplane_animation
def airports_inject(parquet_file: str) -> bool:
    """
    Fonction pour injecter les données des aéroports dans la base de données.
    Elle lit un fichier parquet contenant les informations des aéroports et les insère dans la table 'aeroports'.
    """
    # Chargement des données
    df = pd.read_parquet(parquet_file)
    log(f'Chargement de {len(df)} lignes depuis {parquet_file}', DB_LOG)  # type: ignore

    try:

        # Gestion sous forme de dictionnaire pour les colonnes
        airports_data = df.to_dict(orient='records') # type: ignore

        # Création des objets à partir des dictionnaires
        airports_objects = [Airport(**data) for data in airports_data] # type: ignore

        # Ajout des objets à la session
        local_session.bulk_save_objects(airports_objects)   # type: ignore

        local_session.commit()
        log(f"{len(airports_objects)} aéroports insérés dans la base de données.", DB_LOG)  # type: ignore
        return_value = True
    except Exception as e:
        local_session.rollback()
        log(f"Erreur lors de l'insertion des aéroports : {e}", DB_LOG)
        return_value = False
    finally:
        local_session.close()
    return return_value

@airplane_animation
def flights_inject(parquet_file: str) -> bool:
    """
    Fonction pour injecter les données des vols dans la base de données.
    Elle lit un fichier parquet contenant les informations des vols et les insère dans la table 'vols'.
    """
    # Chargement des données
    df = pd.read_parquet(parquet_file)
    df['id_meteo'] = 0
    df = df.iloc[:, list(range(18)) + [-2, -1]].copy() #récupérations des seules colonnes de vol
    df = df.rename(columns={'iata_o': 'origine', 'iata_d': 'destination'})  # Renommage de la colonne 'iata_o' en 'origine' et 'iata_d' en 'destination'
    df_departure = df[['origine', 'depart_prevu', 'depart',
                       'tps_avant_decollage', 'heure_decollage']].copy()  # Sélection des colonnes pertinentes pour les départs
    df_arrival = df[['destination', 'arrivee_prevue', 'arrivee',
                     'tps_apres_aterrissage', 'heure_aterrissage']].copy()  # Sélection des colonnes pertinentes pour les arrivées
    df_flights = df[['date', 'jour_semaine', 'est_annule', 'est_detourne', 'distance', 'immat',
                     'cie_marketing', 'cie_operante', 'est_jumeau', 'id_meteo']].copy()  # Sélection des colonnes pertinentes pour les vols
    log(f'Chargement de {len(df)} lignes depuis {parquet_file}', DB_LOG)  # type: ignore

    try:
        # Gestion sous forme de dictionnaire pour les colonnes
        flights_data = df_flights.to_dict(orient='records')  # type: ignore
        departures_data = df_departure.to_dict(orient='records')  # type: ignore
        arrivals_data = df_arrival.to_dict(orient='records')  # type: ignore

        # Création des objets à partir des dictionnaires
        #departures_objects = [Departure(**data) for data in departures_data]  # type: ignore
        #arrivals_objects = [Arrival(**data) for data in arrivals_data]  # type: ignore
        flights_objects = [     # type: ignore
            Flight(     # type: ignore
                **data, # type: ignore
                depart=Departure(**dep_data),   # type: ignore
                arrivee=Arrival(**arr_data) # type: ignore
            ) for data, dep_data, arr_data in zip(flights_data, departures_data, arrivals_data)
        ]  # type: ignore

        # Ajout des objets à la session
        local_session.bulk_save_objects(flights_objects)  # type: ignore

        local_session.commit()
        log(f"{len(flights_objects)} vols insérés dans la base de données.", DB_LOG)  # type: ignore
        return_value = True
    except Exception as e:
        local_session.rollback()
        log(f"Erreur lors de l'insertion des vols : {e}", DB_LOG)
        return_value = False
    finally:
        local_session.close()
    return return_value
