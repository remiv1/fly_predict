#!/bin/bash
# Script Bash pour exécuter les tests unitaires sous Linux/Unix
# Usage: ./run_tests.sh [nom_du_test]

set -e  # Arrêter le script en cas d'erreur

# Couleurs pour l'affichage
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Fonction pour afficher des messages colorés
print_info() {
    echo -e "${CYAN}$1${NC}"
}

print_success() {
    echo -e "${GREEN}$1${NC}"
}

print_error() {
    echo -e "${RED}$1${NC}"
}

print_warning() {
    echo -e "${YELLOW}$1${NC}"
}

# Aller au répertoire du script
cd "$(dirname "$0")"

# Chemin vers l'exécutable Python dans l'environnement virtuel
PYTHON_EXE="./venv/bin/python"

# Vérifier que l'environnement virtuel existe, sinon utiliser python global
if [ ! -f "$PYTHON_EXE" ]; then
    print_warning "Environnement virtuel non trouvé, utilisation de Python global."
    PYTHON_EXE="python3"
    # Vérifier que python3 est disponible
    if ! command -v "$PYTHON_EXE" &> /dev/null; then
        PYTHON_EXE="python"
        if ! command -v "$PYTHON_EXE" &> /dev/null; then
            print_error "Erreur: Python non trouvé."
            print_warning "Veuillez installer Python ou créer un environnement virtuel:"
            echo "python3 -m venv venv"
            echo "source venv/bin/activate"
            echo "pip install -r requirements-app.txt"
            exit 1
        fi
    fi
fi

# Vérifier que les dépendances sont installées
print_info "Vérification des dépendances..."
if ! $PYTHON_EXE -c "import pandas, numpy, requests" 2>/dev/null; then
    print_error "Erreur: Dépendances manquantes."
    print_warning "Installation des dépendances nécessaires..."
    $PYTHON_EXE -m pip install pandas numpy pyarrow requests python-dotenv
fi

print_success "=== Exécution des tests unitaires ==="

# Vérifier les arguments
if [ $# -eq 0 ]; then
    # Exécuter tous les tests
    print_info "Exécution de tous les tests..."
    $PYTHON_EXE tests/run_tests.py
elif [ "$1" = "--help" ] || [ "$1" = "-h" ]; then
    # Afficher l'aide
    echo "Usage: $0 [options] [nom_du_test]"
    echo ""
    echo "Options:"
    echo "  -h, --help     Afficher cette aide"
    echo "  -l, --list     Lister les tests disponibles"
    echo "  -v, --verbose  Mode verbose"
    echo ""
    echo "Exemples:"
    echo "  $0                                    # Tous les tests"
    echo "  $0 test_functions_time_weather        # Test spécifique"
    echo "  $0 -v test_functions_treatement       # Test avec mode verbose"
    exit 0
elif [ "$1" = "--list" ] || [ "$1" = "-l" ]; then
    # Lister les tests disponibles
    print_info "Tests disponibles :"
    echo "  • test_functions_time_weather"
    echo "  • test_functions_treatement"
    echo "  • test_is_supported"
    echo ""
    print_info "Fichiers CSV de test :"
    ls -la tests/data/*.csv 2>/dev/null || echo "  Aucun fichier CSV trouvé"
    exit 0
elif [ "$1" = "--verbose" ] || [ "$1" = "-v" ]; then
    # Mode verbose avec un test spécifique
    if [ $# -eq 2 ]; then
        TEST_NAME="$2"
        print_info "Exécution du test en mode verbose: $TEST_NAME"
        $PYTHON_EXE -m unittest "tests.$TEST_NAME" -v
    else
        print_info "Exécution de tous les tests en mode verbose..."
        $PYTHON_EXE -m unittest discover tests -v
    fi
else
    # Exécuter un test spécifique
    TEST_NAME="$1"
    print_info "Exécution du test: $TEST_NAME"
    $PYTHON_EXE -m unittest "tests.$TEST_NAME" -v
fi

# Vérifier le code de sortie
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    print_success ""
    print_success "✅ Tous les tests ont réussi!"
else
    print_error ""
    print_error "❌ Certains tests ont échoué."
fi

exit $EXIT_CODE
