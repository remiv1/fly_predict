# DST Airlines - Prévision des retards de vol ✈️

[![Python](https://img.shields.io/badge/Python-3.12+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-teal.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Tests](https://img.shields.io/badge/Tests-Passing-brightgreen.svg)](#tests-unitaires)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 📋 Description

Ce projet vise à prédire les retards des vols en exploitant des données historiques de vols d'avions.
L'objectif est de créer un outil intelligent permettant d'anticiper les retards en fonction de divers paramètres :

- ✈️ **Données des aéroports** (codes IATA, géolocalisation, altitude)
- 🕒 **Horaires de vol** (heures de départ/arrivée, durées)
- 🌤️ **Conditions météorologiques** (température, pression, humidité)
- 📊 **Historique des retards** par compagnie et destination
- 🚦 **Trafic aérien** et congestion des aéroports

Le système utilise des algorithmes de machine learning pour fournir des prédictions précises et aide les compagnies aériennes à mieux planifier leurs opérations.

## 🏗️ Structure du projet

```text
Mai25_bootcamp_de_airlines/
├── 📁 data/
│   ├── raw/                    <- Données brutes originales (fichiers Parquet Kaggle)
│   └── processed/              <- Données nettoyées prêtes pour le ML
│
├── 📁 functions/               <- Modules fonctionnels du projet
│   ├── functions_chargement.py      <- Téléchargement et extraction des données
│   ├── functions_treatement.py      <- Nettoyage et transformation des données
│   ├── functions_time_weather.py    <- Gestion du temps et météo
│   ├── functions_database.py        <- Interactions avec la base de données
│   ├── functions_lufthansa.py       <- Integration API Lufthansa
│   └── is_supported.py              <- Vérification support aéroports
│
├── 📁 interface/               <- Application Flask (Frontend)
│   ├── app.py                       <- Application Flask principale
│   ├── routes_front.py              <- Routes pour l'interface utilisateur
│   ├── routes_models.py             <- Routes pour les prédictions
│   ├── models.py                    <- Modèles de données Flask
│   ├── database.py                  <- Configuration base de données
│   ├── static/                      <- Fichiers statiques (CSS, JS, images)
│   └── templates/                   <- Templates HTML Jinja2
│
├── 📁 routes/                  <- API Backend (FastAPI)
│   ├── api.py                       <- Routes API principales
│   ├── main.py                      <- Point d'entrée FastAPI
│   └── security.py                  <- Authentification et sécurité
│
├── 📁 src/                     <- Code source ML et traitement
│   ├── data/                        <- Scripts de génération de données
│   ├── features/                    <- Extraction de caractéristiques
│   ├── models/                      <- Entraînement et prédiction ML
│   ├── visualization/               <- Génération de graphiques
│   └── big_api/                     <- API étendue
│
├── 📁 tests/                   <- Tests unitaires
│   ├── data/                        <- Fichiers CSV de test
│   ├── test_functions_*.py          <- Tests des modules functions/
│   ├── run_tests.py                 <- Script d'exécution des tests
│   └── README.md                    <- Documentation des tests
│
├── 📁 notebooks/               <- Notebooks Jupyter d'exploration
│   ├── data_exploration.ipynb       <- Exploration des données
│   ├── model.ipynb                  <- Développement des modèles
│   └── api_lufthansa.ipynb          <- Tests API Lufthansa
│
├── 📁 logs/                    <- Fichiers de journalisation
├── 📁 documentation/           <- Documentation technique
│
├── 🐳 docker-compose.yml       <- Orchestration des conteneurs
├── 🐳 Dockerfile.*             <- Images Docker spécialisées
├── 📋 requirements-*.txt       <- Dépendances Python
├── 🧪 run_tests.sh             <- Script de tests (Linux/Unix)
├── 🧪 run_tests.ps1            <- Script de tests (Windows)
├── ⚙️ entrypoint.py            <- Point d'entrée principal
└── 📖 README.md                <- Ce fichier
```

## 🛠️ Technologies utilisées

### Backend & Infrastructure

- **Langage :** Python 3.12+
- **Framework Web :** Flask (Frontend) + FastAPI (Backend API)
- **Base de données :** MariaDB
- **Conteneurisation :** Docker & Docker Compose
- **CI/CD :** GitHub Actions

### Machine Learning

- **Algorithmes :** RandomForestClassifier, HistGradientBoostingRegressor
- **Librairies :** scikit-learn, pandas, numpy
- **Traitement de données :** Apache Spark (pour les gros volumes)

### APIs et Services

- **API Météo :** OpenMeteo
- **API Aéroports :** Lufthansa Group API
- **Gestion des logs :** Module logging personnalisé

### Frontend

- **Templates :** Jinja2
- **Styles :** CSS3, Bootstrap
- **JavaScript :** Vanilla JS

## 🚀 Installation et utilisation

### Prérequis système

- **Docker** & **Docker Compose** installés
- **Python 3.12+** (pour le développement local)
- **Git** pour cloner le repository
- **24GB RAM** recommandés pour Docker Desktop (Windows)

### 🔧 Configuration Docker (Windows)

Créer un fichier `.wslconfig` dans le dossier utilisateur (`C:\Users\<VotreNomUtilisateur>`) :

```ini
[wsl2]
memory=24GB
processors=12
swap=4GB
```

### 📥 Installation

1. **Cloner le repository**

```bash
git clone https://github.com/DataScientest-Studio/mai25_bootcamp_de_airlines.git
cd mai25_bootcamp_de_airlines
```

2. **Configurer les variables d'environnement**

```bash
# Créer le fichier .env
cp model-env.txt .env

# Éditer .env avec vos clés API
# DB_USER, DB_PASSWORD, DB_HOST, DB_NAME
# API_KEY (Clé Lufthansa API)
# API_SECRET (Secret Lufthansa API)
# KAGGLE_API_USERNAME, KAGGLE_API_SECRET
```

3. **Lancer avec Docker**

```bash
docker-compose up --build
```

### 🔑 Configuration des APIs

#### API Lufthansa

1. Créer un compte sur [Lufthansa Developer Portal](https://developer.lufthansa.com/)
2. Créer une application et récupérer les clés `API_KEY` et `API_SECRET`
3. Ajouter ces clés dans le fichier `.env`

#### API Kaggle (pour les données)

1. Créer un compte sur [Kaggle](https://www.kaggle.com/)
2. Aller dans Account → API → Create New API Token
3. Ajouter `KAGGLE_API_USERNAME` et `KAGGLE_API_SECRET` dans `.env`

## 🧪 Tests unitaires

Le projet inclut une suite complète de tests unitaires pour assurer la qualité du code.

### ⚡ Démarrage rapide des tests

```bash
# Installation des dépendances de test
pip install -r tests/requirements-tests.txt

# Exécution de tous les tests
python tests/run_tests.py
```

### Structure des tests

```text
tests/
├── data/                            <- Fichiers CSV de test
├── test_functions_time_weather.py   <- Tests gestion temps/météo (8 tests)
├── test_functions_treatement.py     <- Tests traitement données (6 tests)
├── test_config.py                   <- Configuration et utilitaires
├── run_tests.py                     <- Script Python multiplateforme
├── requirements-tests.txt           <- Dépendances pour les tests
├── README.md                        <- Documentation détaillée
└── TROUBLESHOOTING.md               <- Guide de dépannage
```

### Exécution des tests

#### 🎯 Recommandé (multiplateforme)

```bash
python tests/run_tests.py              # Tous les tests (14 tests)
python -m pytest tests/ -v             # Avec pytest
python -m unittest discover tests -v   # Avec unittest
```

#### Linux/Unix/macOS

```bash
./run_tests.sh                    # Tous les tests
./run_tests.sh test_functions_time_weather  # Test spécifique
./run_tests.sh --list             # Lister les tests disponibles
./run_tests.sh --help             # Aide
```

#### Windows

```powershell
.\run_tests.ps1                   # Tous les tests
.\run_tests.ps1 test_module       # Test spécifique
```

### Status des tests

✅ **Tous les tests passent** (14/14)
- ✅ Fonctions de traitement des données
- ✅ Gestion du temps et météo  
- ✅ Conversion de formats de données
- ✅ Validation des codes IATA
- ✅ Gestion des erreurs et exceptions
- ✅ Tests avec données CSV réelles

### Dépendances requises

Les tests nécessitent les packages suivants (installés automatiquement via `requirements-tests.txt`) :
```
pandas, numpy, requests, python-dotenv, openmeteo-requests, 
retry-requests, requests-cache, pytest, pyspark, pyarrow, kagglehub
```

### 🔧 Dépannage

Si vous rencontrez des problèmes, consultez le [guide de dépannage](tests/TROUBLESHOOTING.md).

## 🌐 Architecture du système

### Microservices

1. **Frontend Flask** (`interface/`) - Interface utilisateur web
2. **API Backend** (`routes/`) - API REST avec FastAPI
3. **Traitement ML** (`src/`) - Pipeline de machine learning
4. **Base de données** - MariaDB pour persistance

### Flux de données

```text
Données Kaggle → functions/chargement → data/raw →
functions/treatement → data/processed → src/models →
API predictions → interface/templates → Utilisateur
```

## 📊 Pipeline Machine Learning

### 1. Collecte de données

- **Source :** Kaggle datasets (données historiques de vols)
- **APIs :** Lufthansa (aéroports), OpenMeteo (météo)
- **Format :** Parquet pour les performances

### 2. Préprocessing

- Nettoyage des données manquantes
- Normalisation des codes aéroports (IATA)
- Feature engineering (période jour, conditions météo)

### 3. Modèles

- **Classification :** Retard oui/non
- **Régression :** Durée du retard en minutes
- **Validation croisée** et optimisation hyperparamètres

### 4. Déploiement

- API REST pour prédictions temps réel
- Interface web pour visualisation
- Monitoring des performances

## 🐳 Déploiement Docker

### Services configurés

- **app** - Application Flask frontend
- **api** - API FastAPI backend  
- **db** - Base de données MariaDB
- **log** - Base de données MongoDB pour les traces utilisateurs

### Commandes utiles

```bash
# Lancer en mode développement
docker-compose up

# Lancer en arrière-plan
docker-compose up -d

# Voir les logs
docker-compose logs -f app

# Arrêter les services
docker-compose down

# Reconstruire après modifications
docker-compose up --build
```

## 🔄 Workflow Git

### Branches

- **`main`** - Version stable en production
- **`last_sprint`** - Version de développement actuelle
- **`feature/*`** - Nouvelles fonctionnalités
- **`bugfix/*`** - Corrections de bugs

### Processus de développement

1. Créer une branche depuis `last_sprint`
2. Développer et tester localement
3. Créer une Pull Request
4. Revue de code par l'équipe
5. Merge après validation

## 📁 Modules fonctionnels

### `functions/`

- **`functions_chargement.py`** - Téléchargement automatisé des données Kaggle
- **`functions_treatement.py`** - Nettoyage et transformation des datasets
- **`functions_time_weather.py`** - Gestion des fuseaux horaires et météo
- **`functions_database.py`** - ORM et requêtes optimisées
- **`functions_lufthansa.py`** - Interface avec l'API Lufthansa
- **`is_supported.py`** - Validation des codes aéroports

### `interface/`

- Interface web responsive avec Flask
- Templates Jinja2 pour le rendu dynamique
- Gestion des sessions utilisateur
- Visualisations interactives des prédictions

### `routes/`

- API REST avec FastAPI
- Documentation automatique (Swagger)
- Authentification JWT
- Rate limiting et sécurité

## 📝 Logging et monitoring

### Configuration des logs

```python
# Utilisation du module logs/
from logs import log
log("Message d'information", "data.log")
```

### Niveaux de logging

- **INFO** - Opérations normales
- **WARNING** - Situations inattendues
- **ERROR** - Erreurs récupérables
- **CRITICAL** - Erreurs système

## 🤝 Contributeurs

### Équipe Alumni DataScientest

- **Namir CHELGHOUM** - Base de données (MariaDB, SQL ALchemy)
- **Rémi VERSCHUUR** - Frontend (HTML/CSS/Flask) & Base de données (MariaDB, MongoDB), Modèles ML, Déploiement Docker
- **Romain FIOU** - Backend API
- **Samuel BABO** - Machine Learning & Analyse de données

### Encadrement

- **Vincent V** - Mentor technique
- **NicoTheDataSherpa** - Coach projet

## 📞 Support et contact

- **Issues GitHub** - Pour les bugs et demandes de fonctionnalités
- **Discussions** - Pour les questions générales
- **Documentation** - Dossier `documentation/` pour guides détaillés

## 📄 License

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

<div align="center">
  <strong>🚀 DST Airlines - Prédictions de vols intelligentes</strong><br>
  <em>Développé avec ❤️ par les élèves DataScientest</em>
</div>
