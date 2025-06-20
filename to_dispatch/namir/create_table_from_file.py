import os
import pandas as pd
from sqlalchemy import inspect, create_engine
from sqlalchemy.exc import SQLAlchemyError
from tqdm import tqdm

def table_exists(engine, table_name):
    inspector = inspect(engine)
    return table_name in inspector.get_table_names()

def get_engine():
    user = os.getenv("POSTGRES_USER", "nom d'utilisateur")
    pw   = os.getenv("POSTGRES_PASSWORD", "mot de passe")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db   = os.getenv("POSTGRES_DB", "Nom de la BDD")
    url = f"postgresql+psycopg2://{user}:{pw}@{host}:{port}/{db}"
    return create_engine(url)

def main():
    # Paramètre 
    file_path = input("Chemin du fichier de données : ").strip()
    table_name = input("Nom de la table à créer : ").strip()
    
    # Chargement d'un fichier .parquet ou .csv
    print(f"Lecture de {file_path}…")
    if file_path.endswith(".parquet"):
        df = pd.read_parquet(file_path)
    elif file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        print("Fichier .parquet ou .csv uniquement)")
        return
    print(f"{len(df)} lignes et {len(df.columns)} colonnes chargées :")
    print(df.columns.tolist())

    # Connexion
    print("Connexion à PostgreSQL")
    engine = get_engine()

    # Vérification de la table
    if table_exists(engine, table_name):
        print(f"La table `{table_name}` existe déjà.")
    else:
        print(f"La table `{table_name}` n'existe pas encore.")

    # Insertion des données
    chunk_size = 100_000
    total = len(df)
    try:
        if total <= chunk_size:
            print(f"Écriture totale dans `{table_name}`…")
            df.to_sql(table_name, engine, if_exists="replace", index=False)
        else:
            print(f"Écriture par tranches de {chunk_size} lignes…")
            df.iloc[0:0].to_sql(table_name, engine, if_exists="replace", index=False)
            for start in tqdm(range(0, total, chunk_size), desc="Insertion", unit="chunk"):
                end = min(start + chunk_size, total)
                df.iloc[start:end].to_sql(table_name, engine, if_exists="append", index=False)
        print(f"Table `{table_name}` créée/mise à jour avec {total} lignes.")
    except SQLAlchemyError as e:
        print(f"Erreur SQL : {e}")
    except Exception as e:
        print(f"Une erreur est survenue : {e}")

if __name__ == "__main__":
    main()