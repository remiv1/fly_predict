import unittest
import pandas as pd
import sys
import os
import tempfile
import shutil
from pathlib import Path

# Ajouter le répertoire racine du projet au chemin Python
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from functions.functions_treatement import airports_process


class TestFunctionsTraitement(unittest.TestCase):
    
    def setUp(self):
        """Prépare les données de test."""
        self.test_data_path = Path(__file__).parent / "data"
        self.temp_dir = tempfile.mkdtemp()
        
        # Créer un répertoire temporaire pour les données de test
        self.temp_data_dir = Path(self.temp_dir) / "data"
        self.temp_data_dir.mkdir(exist_ok=True)
        
        # Créer un dossier processed dans le répertoire temporaire
        self.temp_processed_dir = self.temp_data_dir / "processed"
        self.temp_processed_dir.mkdir(exist_ok=True)
        
        # Créer un fichier __init__.py pour que le module data soit reconnu
        init_file = self.temp_data_dir / "__init__.py"
        init_file.write_text("")
    
    def tearDown(self):
        """Nettoie après les tests."""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_airports_process_valid_file(self):
        """Test le traitement d'un fichier d'aéroports valide."""
        # Créer un fichier CSV de test
        test_csv_content = """id,ident,type,name,latitude,longitude,elevation_ft,continent,iso_country,iso_region,city,scheduled_service,gps_code,iata,local_code,home_link,wikipedia_link,keywords,altitude,country
1,EGGW,large_airport,London Luton Airport,51.8746,-0.368333,526,EU,GB,GB-ENG,London,yes,EGGW,LTN,EGGW,http://www.london-luton.co.uk/,https://en.wikipedia.org/wiki/London_Luton_Airport,"Luton Airport",526,GB
2,EGLL,large_airport,London Heathrow Airport,51.4706,-0.461941,83,EU,GB,GB-ENG,London,yes,EGLL,LHR,EGLL,http://www.heathrowairport.com/,https://en.wikipedia.org/wiki/London_Heathrow_Airport,"Heathrow Airport",83,GB
3,LFPG,large_airport,Charles de Gaulle International Airport,49.012798,2.55,392,EU,FR,FR-J,Paris,yes,LFPG,CDG,LFPG,http://www.aeroportsdeparis.fr/,https://en.wikipedia.org/wiki/Charles_de_Gaulle_Airport,"Paris Airport",392,FR
"""
        
        test_csv_file = self.temp_data_dir / "test_airports.csv"
        with open(test_csv_file, 'w', encoding='utf-8') as f:
            f.write(test_csv_content)
        
        # Modifier temporairement le module data pour pointer vers notre répertoire de test
        import data
        original_file = data.__file__
        data.__file__ = str(self.temp_data_dir / "__init__.py")
        
        try:
            # Tester la fonction
            result_file = airports_process(str(test_csv_file))
            
            # Vérifier que le fichier parquet a été créé
            self.assertTrue(os.path.exists(result_file))
            self.assertTrue(result_file.endswith('.parquet'))
            
            # Charger et vérifier le contenu du fichier parquet
            df_result = pd.read_parquet(result_file)
            
            # Vérifier les colonnes attendues
            expected_columns = ['iata', 'nom', 'latitude', 'longitude', 'altitude', 'ville', 'pays']
            self.assertEqual(list(df_result.columns), expected_columns)
            
            # Vérifier le nombre de lignes (3 aéroports valides)
            self.assertEqual(len(df_result), 3)
            
            # Vérifier quelques valeurs spécifiques
            self.assertIn('LTN', df_result['iata'].values)
            self.assertIn('LHR', df_result['iata'].values)
            self.assertIn('CDG', df_result['iata'].values)
            
            # Vérifier que les noms de colonnes ont été renommés
            self.assertIn('London Luton Airport', df_result['nom'].values)
            self.assertIn('London', df_result['ville'].values)
            self.assertIn('GB', df_result['pays'].values)
            
        finally:
            # Restaurer le module data original
            data.__file__ = original_file
    
    def test_airports_process_file_not_found(self):
        """Test avec un fichier qui n'existe pas."""
        nonexistent_file = "nonexistent_file.csv"
        
        with self.assertRaises(ValueError) as context:
            airports_process(nonexistent_file)
        
        self.assertIn("n'existe pas", str(context.exception))
    
    def test_airports_process_empty_file(self):
        """Test avec un fichier vide."""
        # Créer un fichier CSV vide (avec seulement les headers)
        empty_csv_content = """id,ident,type,name,latitude,longitude,elevation_ft,continent,iso_country,iso_region,city,scheduled_service,gps_code,iata,local_code,home_link,wikipedia_link,keywords,altitude,country
"""
        
        empty_csv_file = self.temp_data_dir / "empty_airports.csv"
        with open(empty_csv_file, 'w', encoding='utf-8') as f:
            f.write(empty_csv_content)
        
        with self.assertRaises(ValueError) as context:
            airports_process(str(empty_csv_file))
        
        self.assertIn("est vide", str(context.exception))
    
    def test_airports_process_with_invalid_iata(self):
        """Test avec des codes IATA invalides (\\N)."""
        # Créer un fichier CSV avec des codes IATA invalides
        csv_with_invalid_iata = """id,ident,type,name,latitude,longitude,elevation_ft,continent,iso_country,iso_region,city,scheduled_service,gps_code,iata,local_code,home_link,wikipedia_link,keywords,altitude,country
1,EGGW,large_airport,London Luton Airport,51.8746,-0.368333,526,EU,GB,GB-ENG,London,yes,EGGW,LTN,EGGW,http://www.london-luton.co.uk/,https://en.wikipedia.org/wiki/London_Luton_Airport,"Luton Airport",526,GB
2,INVALID,large_airport,Invalid Airport,40.0,-3.0,1000,EU,ES,ES-M,Madrid,yes,INVALID,\\N,INVALID,,,1000,ES
3,EGLL,large_airport,London Heathrow Airport,51.4706,-0.461941,83,EU,GB,GB-ENG,London,yes,EGLL,LHR,EGLL,http://www.heathrowairport.com/,https://en.wikipedia.org/wiki/London_Heathrow_Airport,"Heathrow Airport",83,GB
"""
        
        test_csv_file = self.temp_data_dir / "test_airports_with_invalid.csv"
        with open(test_csv_file, 'w', encoding='utf-8') as f:
            f.write(csv_with_invalid_iata)
        
        # Modifier temporairement le module data
        import data
        original_file = data.__file__
        data.__file__ = str(self.temp_data_dir / "__init__.py")
        
        try:
            result_file = airports_process(str(test_csv_file))
            df_result = pd.read_parquet(result_file)
            
            # Vérifier que l'aéroport avec le code IATA invalide a été exclu
            self.assertEqual(len(df_result), 2)  # Seulement 2 aéroports valides
            self.assertNotIn('\\N', df_result['iata'].values)
            self.assertIn('LTN', df_result['iata'].values)
            self.assertIn('LHR', df_result['iata'].values)
            
        finally:
            data.__file__ = original_file
    
    def test_airports_process_with_missing_values(self):
        """Test avec des valeurs manquantes dans les colonnes critiques."""
        csv_with_missing_values = """id,ident,type,name,latitude,longitude,elevation_ft,continent,iso_country,iso_region,city,scheduled_service,gps_code,iata,local_code,home_link,wikipedia_link,keywords,altitude,country
1,EGGW,large_airport,London Luton Airport,51.8746,-0.368333,526,EU,GB,GB-ENG,London,yes,EGGW,LTN,EGGW,http://www.london-luton.co.uk/,https://en.wikipedia.org/wiki/London_Luton_Airport,"Luton Airport",526,GB
2,MISSING,large_airport,,51.0,-0.5,500,EU,GB,GB-ENG,,yes,MISSING,MSS,MISSING,,,500,GB
3,EGLL,large_airport,London Heathrow Airport,51.4706,-0.461941,83,EU,GB,GB-ENG,London,yes,EGLL,LHR,EGLL,http://www.heathrowairport.com/,https://en.wikipedia.org/wiki/London_Heathrow_Airport,"Heathrow Airport",83,GB
"""
        
        test_csv_file = self.temp_data_dir / "test_airports_with_missing.csv"
        with open(test_csv_file, 'w', encoding='utf-8') as f:
            f.write(csv_with_missing_values)
        
        import data
        original_file = data.__file__
        data.__file__ = str(self.temp_data_dir / "__init__.py")
        
        try:
            result_file = airports_process(str(test_csv_file))
            df_result = pd.read_parquet(result_file)
            
            # Vérifier que les lignes avec des valeurs manquantes ont été exclues
            self.assertEqual(len(df_result), 2)  # Seulement 2 aéroports valides
            self.assertNotIn('MSS', df_result['iata'].values)  # L'aéroport avec des valeurs manquantes doit être exclu
            
        finally:
            data.__file__ = original_file
    
    def test_integration_with_test_csv(self):
        """Test d'intégration avec le fichier CSV de test créé."""
        test_csv_file = self.test_data_path / "test_airports.csv"
        
        if test_csv_file.exists():
            # Lire le fichier CSV de test
            df_original = pd.read_csv(test_csv_file)
            
            # Vérifier qu'il contient les données attendues
            self.assertGreater(len(df_original), 0)
            self.assertIn('iata', df_original.columns)
            self.assertIn('name', df_original.columns)
            
            # Vérifier qu'il y a des codes IATA valides et invalides
            valid_iata = df_original[df_original['iata'] != '\\N']
            invalid_iata = df_original[df_original['iata'] == '\\N']
            
            self.assertGreater(len(valid_iata), 0)
            self.assertGreater(len(invalid_iata), 0)


if __name__ == '__main__':
    unittest.main()
