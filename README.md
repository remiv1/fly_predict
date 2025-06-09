DST Airlines - Prévision des retards de vol

******************************************************************************
*                              - Description -                               *
******************************************************************************

Ce projet vise à prédire les retards des vols en exploirant des données en temps réel issues de l'API Lufthansa.
L'objectif est de créer un outil permettant d'anticiper les retards en fonction de divers paramètres (aeroport, horaires, météo...).


******************************************************************************
*                          - Structure du projet -                           *
******************************************************************************

------------

    ├── LICENSE
    ├── README.md          <- The top-level README for developers using this project.
    ├── data
    │   ├── external       <- Data from third party sources.
    │   ├── interim        <- Intermediate data that has been transformed.
    │   ├── processed      <- The final, canonical data sets for modeling.
    │   └── raw            <- The original, immutable data dump.
    │
    ├── logs               <- Logs from training and predicting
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
    ├── static             <- Static files such as images, CSS, and JavaScript
    |    ├── css           <- CSS files for styling
    |    ├── js            <- JavaScript files for interactivity
    |    └── images        <- Images used in the application
    |
    ├── templates          <- HTML templates for Flask
    |
    ├── routes             <- Flask routes for handling requests
    │    ├── __init__.py   <- Initializes the routes module
    │    ├── main.py       <- Main route for the application
    │    └── api.py        <- API routes for data retrieval and predictions
    |
    ├── app.py             <- The main Flask app file
    
******************************************************************************
*                         - Technologies utilisées -                         *
******************************************************************************

* Langage :             Python
* Bases de données :    TODO
* API :                 TODO
* ML :                  TODO
* Déploiement :         Docker, Github Actions

******************************************************************************
*                       - Installation et utilisation -                      *
******************************************************************************

        Cloner le dépôt
        _______________

git clone https://github.com/DataScientest-Studio/mai25_bootcamp_de_airlines.git
cd DST-Airlines

        Installer les dépendances
        _________________________

pip install -r requirements.txt

        Lancer l'application
        ____________________

docker-compose up --build

******************************************************************************
*                               - Workflow Git -                             *
******************************************************************************

* Branches :
        $ main (stable)
        $ dev (en cours)
        $ data collection
        $ model training
* Pull requests : Toute modification passe par une PR avec revue de l'équipe.
* Issues : Répartition des tâches et suivi

******************************************************************************
*                           - Membres de l'équipe -                          *
******************************************************************************
* Alumni
        $ Namir CHELGHOUM 
            µ 
        $ Rémi VERSCHUUR
            µ HTML/CSS/Flask/MariaDB
        $ Romain FIOU
            µ
        $ Samuel BABO
            µ
* Cadres
        $ Vincent V
        $ NicoTheDataSherpa

******************************************************************************
*                            - Prochaines étapes -                           *
******************************************************************************

* Test de l'API Lufthansa
* Mettre en place la structure de données
* Développer les modèles prédictifs
* Déployer l'application et automatiser le monitoring 
