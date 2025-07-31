import pandas as pd
from logs import log
from src.db_config import Session
from src.db_models import Airport, Flight, Departure, Arrival
from typing import Iterator, TypeVar, List

local_session = Session()

T = TypeVar('T')

DB_LOG = "database.log"


def batches_generator(data_list: List[T], batch_size: int = 5000) -> Iterator[List[T]]:
    for i in range(0, len(data_list), batch_size):
        yield data_list[i:i + batch_size]


def airports_inject(parquet_file: str) -> bool:
    """
    Fonction pour injecter les données des aéroports dans la base de données.
    Elle lit un fichier parquet contenant les informations des aéroports et les insère dans la table 'aeroports'.
    """
    # Chargement des données
    df = pd.read_parquet(parquet_file)
    df = df.drop_duplicates(subset='iata')
    log(f'Chargement de {len(df)} lignes depuis {parquet_file}', DB_LOG)  # type: ignore

    try:

        # Gestion sous forme de dictionnaire pour les colonnes
        airports_data = df.to_dict(orient='records')  # type: ignore

        # Création des objets à partir des dictionnaires
        airports_objects = [Airport(**data) for data in airports_data]  # type: ignore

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


def flights_inject(parquet_file: str) -> list[bool]:
    """
    Fonction pour injecter les données des vols dans la base de données.
    Elle lit un fichier parquet contenant les informations des vols et les insère dans la table 'vols'.
    """
    # Définition de la taille des lots pour l'insertion
    BATCH_SIZE = 5000

    # Chargement des données
    log(f'Chargement des données depuis {parquet_file}', DB_LOG)
    df = pd.read_parquet(parquet_file)
    df['id_meteo'] = 0

    df = df.iloc[:, list(range(18) + [-2, -1])].copy()  # type: ignore

    # Sélection des colonnes pertinentes pour les départs, arrivées et vols
    df_departure = df[['origine', 'depart_prevu', 'depart',
                       'tps_avant_decollage', 'heure_decollage']].copy()  # Sélection des colonnes pertinentes pour les départs
    df_arrival = df[['destination', 'arrivee_prevue', 'arrivee', 'tps_apres_aterrissage',
                     'heure_aterrissage']].copy()  # Sélection des colonnes pertinentes pour les arrivées
    df_flights = df[['date_vol', 'jour_semaine', 'est_annule', 'est_detourne', 'distance', 'immat', 'cie_marketing',
                     'cie_operante', 'est_jumeau', 'id_meteo']].copy()  # Sélection des colonnes pertinentes pour les vols
    log(f'Chargement de {len(df)} lignes depuis {parquet_file}', DB_LOG)  # type: ignore

    # Gestion sous forme de dictionnaire pour les colonnes
    log(f'Création des dictionnaires depuis {parquet_file}', DB_LOG)
    log('...vols...', DB_LOG)
    flights_data = df_flights.to_dict(orient='records')  # type: ignore
    log('...départs...', DB_LOG)
    departures_data = df_departure.to_dict(orient='records')  # type: ignore
    log('...arrivées...', DB_LOG)
    arrivals_data = df_arrival.to_dict(orient='records')  # type: ignore
    zipped_datas = zip(flights_data, departures_data, arrivals_data)
    return_value: list[bool] = []
    log(f'Création des objets de vol, départ et arrivée par batchs de {BATCH_SIZE}', DB_LOG)

    # Création d'objets par batches à partir des dictionnaires
    for i, batch in enumerate(batches_generator(list(zipped_datas), BATCH_SIZE)):   # type: ignore
        # Création des objets à partir des dictionnaires
        flights_objects = [     # type: ignore
            Flight(     # type: ignore
                **data,  # type: ignore
                depart=Departure(**dep_data),   # type: ignore
                arrivee=Arrival(**arr_data)  # type: ignore
            ) for data, dep_data, arr_data in batch
        ]
        try:
            # Ajout des objets à la session
            local_session.bulk_save_objects(flights_objects)  # type: ignore
            local_session.commit()
            return_value.append(True)
        except Exception as e:
            local_session.rollback()
            log(f"Erreur lors de l'insertion des vols : {e}", DB_LOG)
            return_value.append(False)
        finally:
            local_session.close()
    log(f"{len(return_value)} batches de vols insérés dans la base de données.", DB_LOG)
    log(f"Nombre total de vols insérés : {sum(return_value) * BATCH_SIZE}", DB_LOG)

    return return_value

def regular_flights_inject(parquet_file: str) -> list[bool]:
    """
    Fonction pour injecter les données des vols dans la base de données.
    Elle lit un fichier parquet contenant les informations des vols et les insère dans la table 'vols'.
    """
    # Définition de la taille des lots pour l'insertion
    BATCH_SIZE = 5000

    # Chargement des données
    log(f'Chargement des données depuis {parquet_file}', DB_LOG)
    df = pd.read_parquet(parquet_file)
    df['id_meteo'] = 0

    # Sélection des colonnes pertinentes pour les départs, arrivées et vols
    df_departure = df[['origine', 'depart_prevu', 'depart',
                       'tps_avant_decollage', 'heure_decollage']].copy()  # Sélection des colonnes pertinentes pour les départs
    df_arrival = df[['destination', 'arrivee_prevue', 'arrivee', 'tps_apres_aterrissage',
                     'heure_aterrissage']].copy()  # Sélection des colonnes pertinentes pour les arrivées
    df_flights = df[['date_vol', 'jour_semaine', 'est_annule', 'est_detourne', 'distance', 'immat', 'cie_marketing',
                     'cie_operante', 'est_jumeau', 'id_meteo']].copy()  # Sélection des colonnes pertinentes pour les vols
    log(f'Chargement de {len(df)} lignes depuis {parquet_file}', DB_LOG)  # type: ignore

    # Gestion sous forme de dictionnaire pour les colonnes
    log(f'Création des dictionnaires depuis {parquet_file}', DB_LOG)
    log('...vols...', DB_LOG)
    flights_data = df_flights.to_dict(orient='records')  # type: ignore
    log('...départs...', DB_LOG)
    departures_data = df_departure.to_dict(orient='records')  # type: ignore
    log('...arrivées...', DB_LOG)
    arrivals_data = df_arrival.to_dict(orient='records')  # type: ignore
    zipped_datas = zip(flights_data, departures_data, arrivals_data)
    return_value: list[bool] = []
    log(f'Création des objets de vol, départ et arrivée par batchs de {BATCH_SIZE}', DB_LOG)

    # Création d'objets par batches à partir des dictionnaires
    for i, batch in enumerate(batches_generator(list(zipped_datas), BATCH_SIZE)):   # type: ignore
        # Création des objets à partir des dictionnaires
        flights_objects = [     # type: ignore
            Flight(     # type: ignore
                **data,  # type: ignore
                depart=Departure(**dep_data),   # type: ignore
                arrivee=Arrival(**arr_data)  # type: ignore
            ) for data, dep_data, arr_data in batch
        ]
        try:
            # Ajout des objets à la session
            local_session.bulk_save_objects(flights_objects)  # type: ignore
            local_session.commit()
            return_value.append(True)
        except Exception as e:
            local_session.rollback()
            log(f"Erreur lors de l'insertion des vols : {e}", DB_LOG)
            return_value.append(False)
        finally:
            local_session.close()
    log(f"{len(return_value)} batches de vols insérés dans la base de données.", DB_LOG)
    log(f"Nombre total de vols insérés : {sum(return_value) * BATCH_SIZE}", DB_LOG)

    return return_value