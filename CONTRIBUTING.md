# Guide de contribution - DST Airlines

## 🚀 Démarrage rapide pour les développeurs

### Configuration de l'environnement de développement

#### Linux/macOS
```bash
# Cloner le projet
git clone https://github.com/DataScientest-Studio/mai25_bootcamp_de_airlines.git
cd mai25_bootcamp_de_airlines

# Configuration automatique avec Makefile
make dev-setup

# Ou manuellement
python3 -m venv venv
source venv/bin/activate
pip install -r requirements-app.txt
cp model-env.txt .env
```

#### Windows
```powershell
# Cloner le projet
git clone https://github.com/DataScientest-Studio/mai25_bootcamp_de_airlines.git
cd mai25_bootcamp_de_airlines

# Configuration de l'environnement
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements-app.txt
copy model-env.txt .env
```

### Variables d'environnement requises

Créer et configurer le fichier `.env` :

```bash
# Base de données
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_NAME=airlines

# API Lufthansa
API_KEY=your_lufthansa_api_key
API_SECRET=your_lufthansa_api_secret

# API Kaggle
KAGGLE_API_USERNAME=your_kaggle_username
KAGGLE_API_SECRET=your_kaggle_api_token

# Optionnel - Configuration Flask
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your_secret_key_for_sessions
```

## 🧪 Tests et qualité du code

### Exécution des tests

#### Multiplateforme
```bash
# Tous les tests
python tests/run_tests.py

# Test spécifique
python -m unittest tests.test_functions_time_weather -v
```

#### Linux/macOS
```bash
# Avec le script bash
./run_tests.sh                    # Tous les tests
./run_tests.sh -v test_module     # Test spécifique
./run_tests.sh --list             # Lister les tests

# Avec Makefile
make test                         # Tous les tests
make test-coverage               # Avec couverture de code
make test-watch                  # Mode watch
```

#### Windows
```powershell
# Avec le script PowerShell
.\run_tests.ps1                  # Tous les tests
.\run_tests.ps1 test_module      # Test spécifique
```

### Écriture de nouveaux tests

1. Créer un fichier `test_*.py` dans le dossier `tests/`
2. Hériter de `unittest.TestCase`
3. Ajouter les données de test dans `tests/data/` si nécessaire

Exemple :
```python
import unittest
import sys
from pathlib import Path

# Ajouter le répertoire racine au path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from functions.ma_fonction import ma_fonction

class TestMaFonction(unittest.TestCase):
    def test_cas_normal(self):
        result = ma_fonction("input")
        self.assertEqual(result, "expected_output")
    
    def test_cas_erreur(self):
        with self.assertRaises(ValueError):
            ma_fonction("invalid_input")

if __name__ == '__main__':
    unittest.main()
```

## 🔧 Développement

### Structure des modules

#### `functions/` - Modules fonctionnels
- **Nommage :** `functions_*.py`
- **Purpose :** Logique métier réutilisable
- **Tests :** Obligatoires dans `tests/test_functions_*.py`

#### `interface/` - Frontend Flask
- **Routes :** `routes_*.py`
- **Templates :** `templates/*.html` avec Jinja2
- **Statiques :** `static/` pour CSS, JS, images

#### `routes/` - Backend API
- **FastAPI :** API REST documentée automatiquement
- **Sécurité :** Authentification JWT dans `security.py`

#### `src/` - Machine Learning
- **Pipeline ML :** De la donnée brute aux prédictions
- **Modèles :** Entraînement et inférence

### Conventions de code

#### Python
- **Style :** PEP 8
- **Formatage :** Black + isort
- **Linting :** flake8 + pylint
- **Type hints :** Recommandés pour les nouvelles fonctions

```bash
# Formatage automatique (Linux/macOS)
make format

# Vérification qualité
make lint
```

#### Git
- **Branches :** `feature/nom-fonctionnalite`, `bugfix/nom-bug`
- **Commits :** Messages en français, descriptifs
- **PR :** Obligatoire avec revue de code

### APIs et intégrations

#### API Lufthansa
```python
from functions.functions_lufthansa import get_airport_info

# Récupérer les infos d'un aéroport
airport_data = get_airport_info("CDG")
```

#### API Météo
```python
from functions.functions_time_weather import get_weather_data

# Récupérer les données météo
weather = get_weather_data(latitude=48.8566, longitude=2.3522, date="2025-01-01")
```

#### Base de données
```python
from functions.functions_database import execute_query

# Exécuter une requête
results = execute_query("SELECT * FROM airports WHERE iata = %s", ("CDG",))
```

## 🐳 Docker et déploiement

### Développement local avec Docker

```bash
# Linux/macOS
make docker-up        # Lancer les services
make docker-logs      # Voir les logs
make docker-down      # Arrêter

# Windows/Multiplateforme
docker-compose up -d
docker-compose logs -f
docker-compose down
```

### Services disponibles
- **app** (port 5000) - Interface Flask
- **api** (port 8000) - API FastAPI  
- **db** (port 3306) - MariaDB
- **adminer** (port 8080) - Interface DB (optionnel)

### Debugging avec Docker

```bash
# Accéder à un conteneur
docker-compose exec app bash

# Voir les logs d'un service spécifique
docker-compose logs -f app

# Redémarrer un service
docker-compose restart app
```

## 📊 Pipeline de données

### Workflow complet

1. **Téléchargement** (`functions_chargement.py`)
   ```python
   from functions.functions_chargement import download_data
   files = download_data("dataset-source", ".parquet")
   ```

2. **Nettoyage** (`functions_treatement.py`)
   ```python
   from functions.functions_treatement import airports_process
   processed_file = airports_process("data/raw/airports.csv")
   ```

3. **Feature Engineering** (`src/features/`)
   ```python
   from src.features.build_features import create_time_features
   features = create_time_features(df)
   ```

4. **Entraînement** (`src/models/`)
   ```python
   from src.models.train_model import train_delay_model
   model = train_delay_model(X_train, y_train)
   ```

### Ajout de nouvelles sources de données

1. Créer une fonction dans `functions_chargement.py`
2. Ajouter le nettoyage dans `functions_treatement.py`
3. Créer les tests correspondants
4. Documenter dans `documentation/`

## 🚨 Debugging et logging

### Utilisation des logs
```python
from logs import log

# Dans vos fonctions
log("Information importante", "data.log")
log("Erreur critique", "error.log")
```

### Niveaux de log disponibles
- **INFO** - Opérations normales
- **WARNING** - Situations inattendues
- **ERROR** - Erreurs récupérables  
- **CRITICAL** - Erreurs système

### Consultation des logs
```bash
# Linux/macOS
make logs                    # Tous les logs
tail -f logs/data.log       # Log spécifique

# Windows
Get-Content logs\data.log -Wait
```

## 🔒 Sécurité

### Bonnes pratiques
- ❌ Jamais de clés API dans le code
- ✅ Utiliser les variables d'environnement
- ✅ Valider toutes les entrées utilisateur
- ✅ Utiliser HTTPS en production

### Vérification de sécurité
```bash
# Linux/macOS
make security-check

# Manuel
pip install safety bandit
safety check                 # Vulnérabilités des dépendances
bandit -r functions/         # Analyse statique du code
```

## 📈 Performance et monitoring

### Profiling
```bash
# Linux/macOS
make profile

# Manuel
python -m cProfile -o stats.prof interface/app.py
```

### Monitoring en production
- **Logs centralisés** dans `logs/`
- **Métriques** via les endpoints `/health`
- **Alertes** configurées dans GitHub Actions

## 🤝 Contribution

### Workflow de contribution

1. **Fork** le repository
2. **Créer** une branche feature
3. **Développer** avec tests
4. **Tester** localement
5. **Créer** une Pull Request
6. **Revue** par l'équipe
7. **Merge** après validation

### Template de PR

```markdown
## Description
Brève description des changements

## Type de changement
- [ ] Bug fix
- [ ] Nouvelle fonctionnalité  
- [ ] Breaking change
- [ ] Documentation

## Tests
- [ ] Tests unitaires ajoutés/modifiés
- [ ] Tests passent localement
- [ ] Tests d'intégration OK

## Checklist
- [ ] Code formaté (black, isort)
- [ ] Pas de warnings linting
- [ ] Documentation mise à jour
- [ ] Variables d'environnement documentées
```

## 📚 Ressources utiles

### Documentation technique
- **FastAPI :** https://fastapi.tiangolo.com/
- **Flask :** https://flask.palletsprojects.com/
- **Pandas :** https://pandas.pydata.org/docs/
- **Docker :** https://docs.docker.com/

### APIs utilisées
- **Lufthansa :** https://developer.lufthansa.com/
- **OpenMeteo :** https://open-meteo.com/en/docs
- **Kaggle :** https://kaggle.com/docs/api

### Communauté
- **Issues GitHub :** Pour bugs et features
- **Discussions :** Pour questions générales
- **Team Slack :** Communication équipe (privé)

---

💡 **Besoin d'aide ?** N'hésitez pas à ouvrir une issue ou contacter l'équipe !
