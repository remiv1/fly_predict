# Tests Unitaires - Airlines Project

Ce dossier contient les tests unitaires pour les fonctions du projet Airlines.

## Structure des tests

```
tests/
├── data/                           # Fichiers CSV de test
│   ├── test_airports.csv          # Données d'aéroports pour les tests
│   ├── empty_airports.csv         # Fichier vide pour tester les cas d'erreur
│   ├── test_time_data.csv         # Données de temps pour les tests
│   └── test_timedelta_data.csv    # Données timedelta pour les tests
├── test_functions_time_weather.py # Tests pour functions_time_weather.py
├── test_functions_treatement.py   # Tests pour functions_treatement.py
├── test_is_supported.py          # Tests pour is_supported.py
├── test_config.py                 # Configuration des tests
├── run_tests.py                   # Script pour exécuter tous les tests
└── README.md                      # Ce fichier
```

## Fichiers CSV de test

### test_airports.csv
Contient des données d'aéroports pour tester la fonction `airports_process()` :
- Aéroports valides avec tous les champs requis
- Un aéroport avec un code IATA invalide (`\N`)
- Différents pays et villes pour vérifier le renommage des colonnes

### empty_airports.csv
Fichier avec seulement les en-têtes, pour tester la gestion des fichiers vides.

### test_time_data.csv
Données de temps au format HHMM pour tester les fonctions de conversion :
- Heures de départ et d'arrivée
- Durées en minutes
- Heures programmées

### test_timedelta_data.csv
Données avec des objets timedelta pour tester les conversions de format.

## Tests disponibles

### test_functions_time_weather.py
Tests pour les fonctions de traitement du temps et météo :
- `int_to_time()` : Conversion HHMM vers Timedelta
- `time_to_string()` : Conversion Timedelta vers string
- `periode_jour()` : Détermination de la période de la journée
- `convert_timedelta()` : Conversion des colonnes timedelta en DataFrame

### test_functions_treatement.py
Tests pour les fonctions de traitement des données :
- `airports_process()` : Traitement des fichiers CSV d'aéroports
- Test avec fichiers valides, invalides, vides
- Test du filtrage des codes IATA invalides
- Test de la gestion des valeurs manquantes

### test_is_supported.py
Tests pour les fonctions d'API Lufthansa :
- `get_access_token()` : Récupération du token d'authentification
- `airport_is_supported()` : Vérification du support d'un aéroport
- `save_code()` et `load_existing_codes()` : Gestion des fichiers de codes

## Comment exécuter les tests

### Prérequis
1. Configurer l'environnement virtuel Python :
```bash
python -m venv venv
# Sur Windows
.\venv\Scripts\Activate.ps1
# Sur Linux/macOS
source venv/bin/activate

# Installer les dépendances
pip install pandas numpy pyarrow requests python-dotenv
```

### Exécuter tous les tests

#### Multiplateforme (recommandé)
```bash
# Avec le script Python
python tests/run_tests.py

# Avec unittest directement
python -m unittest discover tests -v
```

#### Linux/macOS/Unix
```bash
# Avec le script bash
./run_tests.sh                    # Tous les tests
./run_tests.sh --help             # Afficher l'aide
./run_tests.sh --list             # Lister les tests disponibles
./run_tests.sh -v test_module     # Test spécifique en mode verbose

# Avec Makefile
make test                         # Tous les tests
make test-coverage               # Avec rapport de couverture
make test-watch                  # Mode watch (redémarrage auto)
```

#### Windows PowerShell
```powershell
# Avec le script PowerShell
.\run_tests.ps1                  # Tous les tests
.\run_tests.ps1 test_module      # Test spécifique
.\run_tests.ps1 -h              # Aide (si disponible)
```

### Exécuter un test spécifique
```bash
# Exemples pour différents modules
python -m unittest tests.test_functions_time_weather -v
python -m unittest tests.test_functions_treatement -v
python -m unittest tests.test_is_supported -v

# Ou avec les scripts
./run_tests.sh test_functions_time_weather    # Linux/macOS
.\run_tests.ps1 test_functions_time_weather   # Windows
```

## Prérequis

Assurez-vous d'avoir installé les dépendances suivantes dans votre environnement virtuel :
- pandas
- numpy
- pyarrow (pour les fichiers parquet)
- requests
- python-dotenv
- openmeteo-requests (pour les tests weather)
- retry-requests (pour les tests weather)
- requests-cache (pour les tests weather)

Installation rapide :
```bash
pip install pandas numpy pyarrow requests python-dotenv openmeteo-requests retry-requests requests-cache
```

## Configuration

Les tests utilisent des mocks pour éviter les appels réels aux APIs externes. Les variables d'environnement nécessaires pour les tests d'API sont mockées automatiquement.

**Important :** Les fichiers CSV de test ont été configurés pour correspondre exactement aux noms de colonnes attendus par les fonctions :
- `latitude` (pas `latitude_deg`)
- `longitude` (pas `longitude_deg`) 
- `city` (pas `municipality`)
- `country` (pas `iso_country`)
- `altitude` (colonne ajoutée)

## Couverture des tests

Les tests couvrent :
- ✅ Cas normaux de fonctionnement
- ✅ Cas d'erreur et exceptions
- ✅ Gestion des valeurs nulles/manquantes
- ✅ Validation des formats de données
- ✅ Tests d'intégration avec les fichiers CSV
- ✅ Mocking des APIs externes

## Ajout de nouveaux tests

Pour ajouter de nouveaux tests :

1. Créer un nouveau fichier `test_*.py` dans le dossier `tests/`
2. Hériter de `unittest.TestCase`
3. Ajouter les données de test nécessaires dans `tests/data/`
4. Utiliser les constantes de `test_config.py` si nécessaire
5. Exécuter les tests pour vérifier qu'ils passent

Exemple :
```python
import unittest
from test_config import PROJECT_ROOT
import sys
sys.path.insert(0, str(PROJECT_ROOT))

class TestNouvelleFunction(unittest.TestCase):
    def test_fonction_valide(self):
        # Votre test ici
        pass

if __name__ == '__main__':
    unittest.main()
```
