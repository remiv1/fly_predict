#!/usr/bin/env python3
"""
Script pour exécuter tous les tests unitaires du projet.
"""

import unittest
import sys
from pathlib import Path

# Ajouter le répertoire racine du projet au chemin Python
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def run_all_tests():
    """Exécute tous les tests unitaires."""
    # Découvrir et exécuter tous les tests
    loader = unittest.TestLoader()
    test_dir = Path(__file__).parent
    suite = loader.discover(str(test_dir), pattern='test_*.py')
    
    # Exécuter les tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Retourner le code de sortie approprié
    return 0 if result.wasSuccessful() else 1

def run_specific_test(test_module: str):
    """Exécute un module de test spécifique."""
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName(test_module)
    
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    return 0 if result.wasSuccessful() else 1

if __name__ == '__main__':
    if len(sys.argv) > 1:
        # Exécuter un test spécifique
        test_module = sys.argv[1]
        exit_code = run_specific_test(test_module)
    else:
        # Exécuter tous les tests
        print("=== Exécution de tous les tests unitaires ===")
        exit_code = run_all_tests()
    
    sys.exit(exit_code)
