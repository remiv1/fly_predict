# Configuration pour les tests unitaires

import sys
from pathlib import Path

# Ajouter le répertoire racine du projet au chemin Python
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Répertoires de test
TEST_DATA_DIR = Path(__file__).parent / "data"
TEMP_TEST_DIR = Path(__file__).parent / "temp"

# Constantes pour les tests
SAMPLE_AIRPORTS = [
    {'iata': 'LHR', 'nom': 'London Heathrow Airport', 'ville': 'London', 'pays': 'GB'},
    {'iata': 'CDG', 'nom': 'Charles de Gaulle International Airport', 'ville': 'Paris', 'pays': 'FR'},
    {'iata': 'FRA', 'nom': 'Frankfurt am Main Airport', 'ville': 'Frankfurt am Main', 'pays': 'DE'},
    {'iata': 'MAD', 'nom': 'Madrid-Barajas Airport', 'ville': 'Madrid', 'pays': 'ES'},
    {'iata': 'ZUR', 'nom': 'Zurich Airport', 'ville': 'Zurich', 'pays': 'CH'}
]

SAMPLE_TIME_DATA = [
    {'hhmm': 1430, 'expected_hours': 14, 'expected_minutes': 30},
    {'hhmm': 900, 'expected_hours': 9, 'expected_minutes': 0},
    {'hhmm': 2359, 'expected_hours': 23, 'expected_minutes': 59},
    {'hhmm': 0, 'expected_hours': 0, 'expected_minutes': 0}
]

SAMPLE_PERIOD_DATA = [
    {'time': '06:00:00', 'expected_period': 'matin'},
    {'time': '12:30:00', 'expected_period': 'aprem'},
    {'time': '19:45:00', 'expected_period': 'soir'},
    {'time': '23:30:00', 'expected_period': 'nuit'},
    {'time': '03:15:00', 'expected_period': 'nuit'}
]

def setup_test_environment():
    """Configure l'environnement de test."""
    # Créer les répertoires de test si nécessaire
    TEST_DATA_DIR.mkdir(exist_ok=True)
    TEMP_TEST_DIR.mkdir(exist_ok=True)
    
def cleanup_test_environment():
    """Nettoie l'environnement de test."""
    import shutil
    if TEMP_TEST_DIR.exists():
        shutil.rmtree(TEMP_TEST_DIR)
