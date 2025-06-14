from flask import render_template, request, redirect, url_for, session
from app import app
from app.models import User
from app.__init__ import db_session
import hashlib
import os

app.secret_key = os.urandom(24)

@app.route('/')
def accueil(prenom=None, nom=None):
    if 'prenom' in session and 'nom' in session:
        prenom = session['prenom']
        nom = session['nom']
        return render_template('accueil.html', prenom=prenom, nom=nom)
    else:
        # Si l'utilisateur n'est pas connecté, on envoie sur la page de connexion
        return render_template('connexion.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    message = request.args.get('message', '')
    if request.method == 'POST':
        # Récupérer les données du formulaire
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        password = hashlib.sha256(password.encode()).hexdigest()

        # Vérifier si l'utilisateur existe et si le mot de passe est correct
        user = db_session.query(User).filter(User.identifiant == username).first()

        if user and user.shaMdp == password: # type: ignore
            # Authentification réussie
            session['identifiant'] = username
            session['prenom'] = user.Prenom
            session['nom'] = user.Nom
            session['mail'] = user.mail
            user.falseTest = 0
            db_session.commit()
            return redirect(url_for('accueil', nom=user.Nom, prenom=user.Prenom))
        elif not user:
            # L'utilisateur n'existe pas
            mes = f'L\'utilisateur {username} n\'existe pas. Créez un compte.'
        else:
            if user.falseTest == '' or user.falseTest == 0: # type: ignore
                user.falseTest = 1
                reste = 2
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'
            elif user.falseTest >= 2: # type: ignore
                user.Locked = True
                user.falseTest = 3
                db_session.commit()
                mes = f'Votre compte {username} est bloqué. Contactez l\'administrateur.'
            else:
                user.falseTest += 1 # type: ignore
                reste = 3 - user.falseTest
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'
        return redirect(url_for('login', message=mes))
    else:
        return render_template('connexion.html', message=message)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/account/', methods=['POST', 'GET'])
def create_account():
    if request.method == 'GET':
        return render_template('create_account.html')
    else:
        nom = request.form.get('nom', '')
        prenom = request.form.get('prenom', '')
        mail = request.form.get('mail', '')
        identifiant = request.form.get('identifiant', '')
        password = request.form.get('password', '')
        password = hashlib.sha256(password.encode()).hexdigest()
        user = User(Prenom=prenom, Nom=nom, mail=mail, identifiant=identifiant, shaMdp=password)
        db_session.add(user)
        db_session.commit()
        return redirect(url_for('/', message='Compte créé avec succès. Veuillez vous connecter.'))

@app.route('/account/<username>', methods=['PUT', 'GET'])
def update_account(username):
    if request.method == 'PUT':
        # Mettre à jour les informations de l'utilisateur
        user = db_session.query(User).filter(User.identifiant == username).first()
        if user:
            user.Prenom = request.form.get('prenom', user.Prenom)
            user.Nom = request.form.get('nom', user.Nom)
            user.mail = request.form.get('mail', user.mail)
            new_password = request.form.get('password', '')
            if new_password:
                user.shaMdp = hashlib.sha256(new_password.encode()).hexdigest()
            db_session.commit()
            return redirect(url_for('accueil'))
        else:
            return redirect(url_for('login', message='Utilisateur non trouvé.'))
    elif request.method == 'GET':
        # Afficher les informations de l'utilisateur
        user = db_session.query(User).filter(User.identifiant == username).first()
        if user:
            return render_template('account.html', user=user)
        else:
            return redirect(url_for('login', message='Utilisateur non trouvé.'))
    else:
        return redirect(url_for('login', message='Méthode non autorisée.'))

@app.route('/account/delete/<username>', methods=['DELETE'])
def delete_account(username):
    user = db_session.query(User).filter(User.identifiant == username).first()
    if user:
        db_session.delete(user)
        db_session.commit()
        return redirect(url_for('login', message='Compte supprimé avec succès.'))
    else:
        return redirect(url_for('login', message='Utilisateur non trouvé.'))

@app.route('/account/reset/<username>', methods=['POST'])
def reset_account(username):
    user = db_session.query(User).filter(User.identifiant == username).first()
    if user:
        user.falseTest = 0
        user.Locked = False
        db_session.commit()
        return redirect(url_for('login', message='Compte réinitialisé avec succès.'))
    else:
        return redirect(url_for('login', message='Utilisateur non trouvé.'))

