from flask import Flask, g
from app_config import Configuration
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import URL
from models import Base
import os
import routes
import routes_models

conf: Configuration = Configuration()

db_url = URL.create(
    drivername="mysql+mysqlconnector",
    username=conf.db_user,
    password=conf.db_password,
    host=conf.db_host,
    port=conf.db_port,
    database=conf.db_name,
    query={"charset": "utf8mb4"}
)

# Créer l'engin SQLAlchemy
engine = create_engine(db_url, echo=False)

# Créer les tables de la base de données
Base.metadata.create_all(engine)

# Créer une session de base de données
Session = sessionmaker(bind=engine)

app = Flask(__name__)

app.secret_key = os.urandom(24)

@app.before_request
def before_request():
    g.db_session = Session()

@app.teardown_appcontext
def teardown_db_session(exception: BaseException | None=None)-> None:
    """
    Ferme la session de base de données à la fin de chaque requête.
    """
    db_session = g.pop('db_session', None)
    if db_session is not None:
        if exception:
            db_session.rollback()
        db_session.close()

app.register_blueprint(routes.bp)   # type: ignore
app.register_blueprint(routes_models.bp_back)  # type: ignore

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)

