from flask import render_template, request, redirect, url_for, session
from app import app
from app.models import User
from app.__init__ import db_session
import hashlib

@app.route('/')
def accueil():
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
        username = request.form('username')
        password = request.form('password')
        password = hashlib.sha256(password.encode()).hexdigest()
        
        # Rechercher l'utilisateur dans la base de données
        user = db_session.query(User).filter(User.identifiant == username).first()

        if user and user.shaMdp == password:
            # Authentification réussie
            session['identifiant'] = username
            session['prenom'] = user.Prenom
            session['nom'] = user.Nom
            session['mail'] = user.mail
            user.falseTest = 0
            db_session.commit()
            return redirect(url_for('accueil'))
        elif not user:
            # L'utilisateur n'existe pas
            mes = f'L\'utilisateur {username} n\'existe pas. Créez un compte.'
        else:
            if user.falseTest == '' or user.falseTest == 0:
                user.falseTest = 1
                reste = 2
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'
            elif user.falseTest >= 2:
                user.Locked = True
                user.falseTest = 3
                db_session.commit()
                mes = f'Votre compte {username} est bloqué. Contactez l\'administrateur.'
            else:
                user.falseTest += 1
                reste = 3 - user.falseTest
                db_session.commit()
                mes = f'Identifiant ou mot de passe incorrect. Il vous reste {reste} essais.'
            return redirect(url_for('login', message=mes))
    else:
        return redirect(url_for('login', message=message))
