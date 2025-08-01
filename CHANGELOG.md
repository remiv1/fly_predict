# Changelog - DST Airlines

Toutes les modifications importantes de ce projet seront documentées dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/lang/fr/).

## [Non publié]

### Ajouté

- 🧪 Suite complète de tests unitaires pour les modules `functions/`
- 🐧 Script bash `run_tests.sh` pour Linux/Unix/macOS
- 🪟 Script PowerShell `run_tests.ps1` pour Windows  
- 🛠️ Makefile avec commandes de développement pour Linux/macOS
- 📖 Documentation complète mise à jour (README.md)
- 📝 Guide de contribution (CONTRIBUTING.md)
- 🔧 Configuration Git (`.gitattributes`)
- 📊 Fichiers CSV de test pour validation des fonctions
- 🐳 Amélioration de la documentation Docker

### Modifié

- 📋 Restructuration complète du README avec emojis et badges
- 📁 Documentation de la structure réelle du projet
- 🧪 Configuration des tests avec support multiplateforme
- 📚 Documentation des APIs et du workflow Git

### Technique

- ✅ Tests couvrant les modules : `functions_time_weather`, `functions_treatement`, `is_supported`
- 🔍 Validation des formats de données CSV pour les aéroports
- 🌐 Mocks pour les APIs externes (Lufthansa, OpenMeteo)
- 📦 Gestion automatique des environnements virtuels Python

## [0.1.0] - 2025-07-24 (Version initiale)

### Ajouté

- 🚀 Structure initiale du projet
- 📊 Modules de traitement des données (`functions/`)
- 🌐 Interface Flask (`interface/`)
- 🔌 API FastAPI (`routes/`)
- 🤖 Pipeline Machine Learning (`src/`)
- 📊 Notebooks d'exploration (`notebooks/`)
- 🐳 Configuration Docker Compose
- 📋 Requirements et configuration de base

### Fonctionnalités principales

- 📥 Téléchargement automatique des données Kaggle
- 🧹 Nettoyage et transformation des datasets
- 🌤️ Intégration API météo(pour les altitudes) et Lufthansa
- 🔮 Modèles de prédiction des retards
- 🖥️ Interface web pour les prédictions
- 📡 API REST pour l'intégration

---

## Format des versions

Les versions suivent le format `MAJOR.MINOR.PATCH` :

- **MAJOR** : Changements incompatibles de l'API
- **MINOR** : Nouvelles fonctionnalités compatibles
- **PATCH** : Corrections de bugs compatibles

## Types de changements

- **Ajouté** : Nouvelles fonctionnalités
- **Modifié** : Changements de fonctionnalités existantes  
- **Déprécié** : Fonctionnalités bientôt supprimées
- **Supprimé** : Fonctionnalités supprimées
- **Corrigé** : Corrections de bugs
- **Sécurité** : Vulnérabilités corrigées
