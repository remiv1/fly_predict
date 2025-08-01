from flask import Flask, g
import os
from database import Session
from waitress import serve

def register_blueprints():
    """
    Enregistre les blueprints de l'application.
    """
    from routes_front import bp
    from routes_models import bp_back
    from routes_dashboard import bp_board
    app.register_blueprint(bp)
    app.register_blueprint(bp_back)
    app.register_blueprint(bp_board)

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

if __name__ == "__main__":
    register_blueprints()
    serve(app, host='0.0.0.0', port=5000)

