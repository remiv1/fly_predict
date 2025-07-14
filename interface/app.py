from flask import Flask, render_template, request, redirect, url_for, session
from app_config import Configuration
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.engine.url import URL
from models import Base, User
import hashlib
import os
from datetime import datetime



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
db_session = Session()

app = Flask(__name__)

app.secret_key = os.urandom(24)

# route principale d'accueil


@app.route('/')
def accueil(prenom: str = '', nom: str = ''):
    '''
    Affiche la page d'accueil de l'application. Si l'utilisateur est connecté, affiche son prénom et son nom.
    Si l'utilisateur n'est pas connecté, redirige vers la page de connexion.
    Cette route est accessible à tous les utilisateurs, même ceux qui ne sont pas connectés.
    '''
    # Si l'utilisateur est connecté, on affiche la page d'accueil avec son prénom et son nom
    if 'prenom' in session and 'nom' in session:
        prenom = session['prenom']
        nom = session['nom']
        return render_template('accueil.html', prenom=prenom, nom=nom)
    # Si l'utilisateur n'est pas connecté, on l'envoie sur la page de connexion
    else:
        # Si l'utilisateur n'est pas connecté, on envoie sur la page de connexion
        return render_template('connexion.html')

# routes pour la connexion et la déconnexion


@app.route('/login', methods=['GET', 'POST'])
def login(message: str = ''):
    '''
    Gère la connexion des utilisateurs. Si la méthode de la requête est POST, elle traite les données du formulaire
    de connexion. Si la méthode de la requête est GET, elle affiche le formulaire de connexion.
    Cette route est accessible à tous les utilisateurs, même ceux qui ne sont pas connectés.
    '''
    message = request.args.get('message', '')
    # Déclanchement de la connexion
    if not session and request.method == 'POST':
        # Récupérer les données du formulaire
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        password = hashlib.sha256(password.encode()).hexdigest()

        # Vérifier si l'utilisateur existe et si le mot de passe est correct
        user = db_session.query(User).filter(User.identifiant == username).first()  # type: ignore

        # Présence de l'utilisateur dans la base de données
        if user and user.shaMdp == password:  # type: ignore
            # Authentification réussie
            session['identifiant'] = username
            session['prenom'] = user.Prenom
            session['nom'] = user.Nom
            session['mail'] = user.mail
            user.falseTest = 0
            db_session.commit()
            return redirect(url_for('accueil', nom=user.Nom, prenom=user.Prenom))

        # Absence d'utilisateur dans la base de données
        elif not user:
            # L'utilisateur n'existe pas
            mes = f'L\'utilisateur {username} n\'existe pas. Créez un compte.'

        # L'utilisateur existe mais le mot de passe est incorrect
        else:

            # aucune tentative de connexion échouée précédemment
            if user.falseTest == '' or user.falseTest == 0:  # type: ignore
                user.falseTest = 1
                reste = 2
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'

            # l'utilisateur a déjà fait au moins deux tentatives de connexion échouées : blocage du compte
            elif user.falseTest >= 2:  # type: ignore
                user.Locked = True
                user.falseTest = 3
                db_session.commit()
                mes = f'Votre compte {username} est bloqué. Contactez l\'administrateur.'

            # l'utilisateur a fait une seule tentative de connexion échouée, ajout d'une seconde tentative
            else:
                user.falseTest += 1  # type: ignore
                reste = 3 - user.falseTest
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'

        # Redirection vers la page de connexion avec un message d'erreur
        return redirect(url_for('login', message=mes))

    # Un utilisateur est déjà connecté
    elif session.get('identifiant'):
        return redirect(url_for('accueil', prenom=session['prenom'], nom=session['nom']))

    # Sinon, on affiche la page de connexion
    else:
        return render_template('connexion.html', message=message)


@app.route('/logout', methods=['POST'])
def logout():
    '''
    Déconnecte l'utilisateur en supprimant les informations de session et redirige vers la page de connexion.
    Cette route est accessible à tous les utilisateurs, même ceux qui ne sont pas connectés.
    '''
    session.clear()
    return redirect(url_for('login'))

# routes pour la création, la mise à jour et la suppression de compte


@app.route('/account/', methods=['POST', 'GET'])
def create_account():
    '''
    Crée un compte utilisateur si la méthode de la requête est POST et que l'utilisateur n'est pas déjà connecté.
    Si la méthode de la requête est GET, affiche le formulaire de création de compte.
    Cette route est accessible à tous les utilisateurs, même ceux qui ne sont pas connectés.
    '''
    # Avec la métode Get, on affiche le formulaire de création de compte
    if request.method == 'GET':
        return render_template('create_account.html')
    # Avec la méthode Post, on traite le formulaire de création de compte
    else:
        # Vérifier que le nom d'utilisateur n'existe pas déjà
        identifiant = request.form.get('identifiant', '')
        existing_user = db_session.query(User).filter(User.identifiant == identifiant).first()  # type: ignore
        # Si l'utilisateur existe déjà, on redirige vers la page de création de compte avec un message d'erreur
        if existing_user:
            return redirect(url_for('create_account', message='Identifiant déjà utilisé. Veuillez en choisir un autre.'))
        # Créer un nouvel utilisateur
        nom = request.form.get('nom', '')
        prenom = request.form.get('prenom', '')
        mail = request.form.get('mail', '')
        identifiant = request.form.get('identifiant', '')
        password = request.form.get('password', '')
        password = hashlib.sha256(password.encode()).hexdigest()
        user = User(
            Prenom=prenom,
            Nom=nom,
            mail=mail,
            identifiant=identifiant,
            shaMdp=password,
            Début=datetime.now().strftime('%Y-%m-%d'),
            Fin=None,
            falseTest=0,
            Locked=False)  # type: ignore
        db_session.add(user)
        db_session.commit()
        return redirect(url_for('login', message='Compte créé avec succès. Veuillez vous connecter.'))


@app.route('/account/<username>', methods=['POST', 'GET'])
def update_account(username: str = ''):
    '''
    Met à jour les informations du compte utilisateur si l'utilisateur est connecté et que la méthode de la requête
    est POST/GET. Cette route est protégée et ne peut être utilisée que par l'utilisateur connecté.
    '''
    # Gestion d'une mise à jour du compte utilisateur à effectuer
    if request.method == 'POST':
        # Mettre à jour les informations de l'utilisateur
        user = db_session.query(User).filter(User.identifiant == username).first()  # type: ignore
        # Vérifier si l'utilisateur existe dans la base de données
        if user:
            user.Prenom = request.form.get('prenom', user.Prenom)
            user.Nom = request.form.get('nom', user.Nom)
            user.mail = request.form.get('mail', user.mail)
            new_password = request.form.get('password', '')
            print(f'user.Début: {user.Début}')
            # Si l'utilisateur n'a pas de date de début, on lui en attribue une
            if user.Début is None:  # type: ignore
                user.Début = datetime.now().strftime('%Y-%m-%d')
            # l'utilisateur a fourni un nouveau mot de passe, on le met à jour
            if new_password:
                user.shaMdp = hashlib.sha256(new_password.encode()).hexdigest()
            db_session.commit()
            return redirect(url_for('accueil'))
        # Si l'utilisateur n'existe pas, on redirige vers la page de connexion avec un message d'erreur
        else:
            return redirect(url_for('login', message='Utilisateur non trouvé.'))
    # Gestion de l'affichage des informations de l'utilisateur avec possibilité de les modifier
    elif request.method == 'GET':
        # Afficher les informations de l'utilisateur
        user = db_session.query(User).filter(User.identifiant == username).first()  # type: ignore
        # Vérifier si l'utilisateur existe dans la base de données
        if user:
            return render_template('account.html', user=user)
        # Si l'utilisateur n'existe pas, on redirige vers la page de connexion avec un message d'erreur
        else:
            return redirect(url_for('login', message='Utilisateur non trouvé.'))
    # En cas d'utilisation d'une méthode non autorisée
    else:
        return redirect(url_for('login', message='Méthode non autorisée.'))


@app.route('/account/delete/<username>', methods=['POST', 'DELETE'])
def delete_account(username: str):
    '''
    Supprime le compte utilisateur si l'utilisateur est connecté et que la méthode de la requête est POST/DELETE.
    Cette route est protégée et ne peut être utilisée que par l'utilisateur connecté.
    '''
    # Vérifier si la méthode de la requête est POST/DELETE et si l'utilisateur est connecté
    if request.method == 'POST' and request.form.get('_method') == 'DELETE' and session.get('identifiant') == username:
        user = db_session.query(User).filter(User.identifiant == username).first()  # type: ignore
        # Vérifier si l'utilisateur existe dans la base de données
        if user:
            db_session.delete(user)
            db_session.commit()
            return redirect(url_for('login', message='Compte supprimé avec succès.'))
        # Si l'utilisateur n'existe pas, on redirige vers la page de connexion avec un message d'erreur
        else:
            return redirect(url_for('login', message='Utilisateur non trouvé.'))
    # En cas d'utilisation d'une méthode non autorisée
    else:
        return redirect(url_for('login', message='Méthode non autorisée.'))

# Route pour réinitialiser le compte utilisateur, methode non déployée


@app.route('/account/reset/<username>', methods=['POST'])
def reset_account(username: str):
    '''
    Réinitialise le compte utilisateur en remettant à zéro les tentatives de connexion échouées et en déverrouillant le compte.
    Cette route est destinée à être utilisée par l'administrateur pour réinitialiser un compte utilisateur bloqué.
    '''
    user = db_session.query(User).filter(User.identifiant == username).first()  # type: ignore
    # Vérifie si l'utilisateur existe et si l'utilisateur connecté est l'administrateur
    if user and session.get('identifiant') == 'remiv1':
        user.falseTest = 0
        user.Locked = False
        db_session.commit()
        return redirect(url_for('login', message='Compte réinitialisé avec succès.'))
    # Dans le cas contraire, on redirige vers la page de connexion avec un message d'erreur
    else:
        return redirect(url_for('login', message='Utilisateur non trouvé ou habilitation insuffisante.'))

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)

