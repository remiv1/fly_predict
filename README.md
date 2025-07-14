# DST Airlines - Prévision des retards de vol

## Description

Ce projet vise à prédire les retards des vols en exploitant des données historiques de vols d'avions.
L'objectif est de créer un outil permettant d'anticiper les retards en fonction de divers paramètres (aeroport, horaires, météo...).

## Structure du projet

```md
Mai25_bootcamp_de_airlines
    └── .github                <- GitHub specific files, including workflows for CI/CD
        ├── LICENSE
        ├── README.md          <- The top-level README for developers using this project.
        ├── data
        │   ├── external       <- Data from third party sources.
        │   ├── interim        <- Intermediate data that has been transformed.
        │   ├── processed      <- The final, canonical data sets for modeling.
        │   └── raw            <- The original, immutable data dump.
        │
        ├── logs               <- Logs from structure, training and predicting
        │
        ├── models             <- Trained and serialized models, model predictions, or model summaries
        │
        ├── notebooks          <- Jupyter notebooks. Naming convention is a number (for ordering),
        │                         the creator's initials, and a short `-` delimited description, e.g.
        │                         `1.0-jqp-initial-data-exploration`.
        │
        ├── references         <- Data dictionaries, manuals, and all other explanatory materials.
        │
        ├── reports            <- Generated analysis as HTML, PDF, LaTeX, etc.
        │   └── figures        <- Generated graphics and figures to be used in reporting
        │
        ├── requirements.txt   <- The requirements file for reproducing the analysis environment, e.g.
        │                         generated with `pip freeze > requirements.txt`
        │
        ├── src                <- Source code for use in this project.
        │   ├── __init__.py    <- Makes src a Python module
        │   │
        │   ├── data           <- Scripts to download or generate data
        │   │   └── make_dataset.py
        │   │
        │   ├── features       <- Scripts to turn raw data into features for modeling
        │   │   └── build_features.py
        │   │
        │   ├── models         <- Scripts to train models and then use trained models to make
        │   │   │                 predictions
        │   │   ├── predict_model.py
        │   │   └── train_model.py
        │   │
        │   ├── visualization  <- Scripts to create exploratory and results oriented visualizations
        │   │   └── visualize.py
        │   └── config         <- Describe the parameters used in train_model.py and predict_model.py
        |
        ├── app                <- Flask application files
        │    │
        │    ├── __init__.py   <- Initializes the Flask app and brings together all components
        │    ├── models.py     <- Classes for handling data models
        │    ├── routes.py     <- Routes for the Flask application
        │    ├── static        <- Static files such as images, CSS, and JavaScript
        │    │    ├── css      <- CSS files for styling
        │    │    ├── js       <- JavaScript files for interactivity
        │    │    └── images   <- Images used in the application
        │    └── templates     <- HTML templates for rendering views
        │
        ├── app.py             <- The main Flask app file
        └── docker-compose.yml <- Docker Compose file for container orchestration
```

## Technologies utilisées

* Langage :             Python
* Bases de données :    MariaDB
* API :                 Flask en front, Lufthansa API, FastAPI en back
* ML :                  RandomForestClassifier, HistGradientBoostingRegressor
* Déploiement :         Docker, Github Actions
* Version Java :        17 ou inférieure

## Installation et utilisation

### Cloner le dépôt

```bash

git clone https://github.com/DataScientest-Studio/mai25_bootcamp_de_airlines.git
cd DST-Airlines
```

### Installer les dépendances

```bash
pip install -r requirements.txt

```

### Configurer la base de données

Créer un fichier `.env` à la racine du projet avec les variables d'environnement suivantes :
DB_USER, DB_PASSWORD, DB_HOST, DB_NAME,
API_KEY (Clé Lufthansa API), API_SECRET (Secret Lufthansa API)

```bash
touch .env
cat model-env.txt > .env
```

### Lancer l'application

```bash
docker-compose up --build
```

## Workflow Git

* Branches :
        - main (stable)
        - dev (en cours)
        - data collection
        - model training
* Pull requests :
        - Toute modification passe par une PR avec revue de l'équipe.
* Issues :
        - Répartition des tâches et suivi

## Membres de l'équipe

* Alumni
        - Namir CHELGHOUM
                - (A définir)
        - Rémi VERSCHUUR
                - HTML/CSS/Flask/MariaDB
        - Romain FIOU
                - (A définir)
        - Samuel BABO
                - (A définir)
* Cadres
        - Vincent V
        - NicoTheDataSherpa
