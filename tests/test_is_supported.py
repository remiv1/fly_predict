import unittest
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock
import pandas as pd

# Ajouter le répertoire racine du projet au chemin Python
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from functions.is_supported import (
    get_access_token,
    airport_is_supported,
    save_code,
    load_existing_codes
)


class TestIsSupported(unittest.TestCase):
    
    def setUp(self):
        """Prépare les données de test."""
        self.test_data_path = Path(__file__).parent / "data"
        self.test_airport_codes = ['LHR', 'CDG', 'FRA', 'MAD', 'ZUR']
        self.test_date = '2024-07-24'
        self.mock_token = 'mock_access_token_12345'
    
    @patch('functions.is_supported.requests.post')
    def test_get_access_token_success(self, mock_post):
        """Test la récupération réussie d'un token d'accès."""
        # Configurer le mock
        mock_response = MagicMock()
        mock_response.json.return_value = {"access_token": self.mock_token}
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        # Tester la fonction
        token = get_access_token()
        
        # Vérifications
        self.assertEqual(token, self.mock_token)
        mock_post.assert_called_once()
        
        # Vérifier les paramètres de l'appel
        call_args = mock_post.call_args
        self.assertIn('https://api.lufthansa.com/v1/oauth/token', call_args[0])
        self.assertIn('client_credentials', str(call_args))
    
    @patch('functions.is_supported.requests.post')
    def test_get_access_token_failure(self, mock_post):
        """Test l'échec de récupération du token d'accès."""
        # Configurer le mock pour lever une exception
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = Exception("API Error")
        mock_post.return_value = mock_response
        
        # Tester que la fonction lève une exception
        with self.assertRaises(Exception):
            get_access_token()
    
    @patch('functions.is_supported.requests.get')
    def test_airport_is_supported_true(self, mock_get):
        """Test quand un aéroport est supporté (statut 200)."""
        # Configurer le mock pour retourner un statut 200
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = '{"FlightStatusResource": {"Flights": {"Flight": []}}}'
        mock_get.return_value = mock_response
        
        # Tester la fonction
        result = airport_is_supported('LHR', self.test_date, self.mock_token)
        
        # Vérifications
        self.assertTrue(result)
        mock_get.assert_called_once()
        
        # Vérifier l'URL construite
        call_args = mock_get.call_args
        self.assertIn('LHR', call_args[0][0])
        self.assertIn(self.test_date, call_args[0][0])
    
    @patch('functions.is_supported.requests.get')
    def test_airport_is_supported_false(self, mock_get):
        """Test quand un aéroport n'est pas supporté (statut 404)."""
        # Configurer le mock pour retourner un statut 404
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = '{"ProcessingErrors": {"ProcessingError": {"Type": "INVALID_DATA"}}}'
        mock_get.return_value = mock_response
        
        # Tester la fonction
        result = airport_is_supported('XXX', self.test_date, self.mock_token)
        
        # Vérifications
        self.assertFalse(result)
    
    @patch('functions.is_supported.requests.get')
    def test_airport_is_supported_error(self, mock_get):
        """Test quand l'API retourne une erreur (autre que 404)."""
        # Configurer le mock pour retourner un statut 500
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = Exception("Server Error")
        mock_get.return_value = mock_response
        
        # Tester que la fonction lève une exception
        with self.assertRaises(Exception):
            airport_is_supported('LHR', self.test_date, self.mock_token)
    
    def test_save_code(self):
        """Test la sauvegarde d'un code dans un fichier."""
        import tempfile
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as temp_file:
            temp_filename = temp_file.name
        
        try:
            # Sauvegarder quelques codes
            save_code(temp_filename, 'LHR')
            save_code(temp_filename, 'CDG')
            save_code(temp_filename, 'FRA')
            
            # Lire le fichier et vérifier le contenu
            with open(temp_filename, 'r') as f:
                content = f.read()
            
            self.assertIn('LHR\n', content)
            self.assertIn('CDG\n', content)
            self.assertIn('FRA\n', content)
            
        finally:
            # Nettoyer
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
    
    def test_load_existing_codes_file_exists(self):
        """Test le chargement des codes existants depuis un fichier CSV."""
        import tempfile
        
        # Créer un fichier CSV temporaire avec des codes d'aéroport
        csv_content = """AirportCode
LHR
CDG
FRA
MAD
ZUR"""
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_file.write(csv_content)
            temp_filename = temp_file.name
        
        try:
            # Tester la fonction
            codes = load_existing_codes(temp_filename)
            
            # Vérifications
            self.assertIsInstance(codes, set)
            self.assertEqual(len(codes), 5)
            self.assertIn('LHR', codes)
            self.assertIn('CDG', codes)
            self.assertIn('FRA', codes)
            self.assertIn('MAD', codes)
            self.assertIn('ZUR', codes)
            
        finally:
            # Nettoyer
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
    
    def test_load_existing_codes_file_not_exists(self):
        """Test le chargement des codes depuis un fichier qui n'existe pas."""
        nonexistent_file = "nonexistent_file.csv"
        
        # Tester la fonction
        codes = load_existing_codes(nonexistent_file)
        
        # Vérifications
        self.assertIsInstance(codes, set)
        self.assertEqual(len(codes), 0)
    
    def test_load_existing_codes_with_null_values(self):
        """Test le chargement des codes avec des valeurs nulles."""
        import tempfile
        
        # Créer un fichier CSV avec des valeurs nulles
        csv_content = """AirportCode
LHR
CDG

FRA
MAD"""
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_file.write(csv_content)
            temp_filename = temp_file.name
        
        try:
            # Tester la fonction
            codes = load_existing_codes(temp_filename)
            
            # Vérifications - les valeurs nulles doivent être supprimées
            self.assertIsInstance(codes, set)
            self.assertEqual(len(codes), 4)  # Seulement les codes non-null
            self.assertIn('LHR', codes)
            self.assertIn('CDG', codes)
            self.assertIn('FRA', codes)
            self.assertIn('MAD', codes)
            
        finally:
            # Nettoyer
            if os.path.exists(temp_filename):
                os.remove(temp_filename)
    
    def test_integration_airport_codes(self):
        """Test d'intégration avec une liste d'aéroports."""
        test_airports = ['LHR', 'CDG', 'FRA', 'XXX', 'YYY']
        
        # Créer un fichier CSV temporaire
        csv_content = "AirportCode\n" + "\n".join(test_airports)
        
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as temp_file:
            temp_file.write(csv_content)
            temp_filename = temp_file.name
        
        try:
            # Charger les codes
            loaded_codes = load_existing_codes(temp_filename)
            
            # Vérifier que tous les codes sont chargés
            for airport in test_airports:
                self.assertIn(airport, loaded_codes)
            
            # Tester la sauvegarde d'un nouveau code
            save_code(temp_filename, 'NEW')
            
            # Vérifier que le nouveau code a été ajouté
            with open(temp_filename, 'r') as f:
                content = f.read()
            self.assertIn('NEW', content)
            
        finally:
            # Nettoyer
            if os.path.exists(temp_filename):
                os.remove(temp_filename)


if __name__ == '__main__':
    unittest.main()
