import unittest
import pandas as pd
import sys
import os
from pathlib import Path

# Ajouter le répertoire racine du projet au chemin Python
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from functions.functions_time_weather import (
    convert_timedelta, 
    int_to_time, 
    time_to_string, 
    periode_jour
)


class TestFunctionsTimeWeather(unittest.TestCase):
    
    def setUp(self):
        """Prépare les données de test."""
        self.test_data_path = Path(__file__).parent / "data"
        
        # Créer un DataFrame avec des données timedelta pour les tests
        self.df_timedelta = pd.DataFrame({
            'duration_td': [
                pd.Timedelta(hours=1, minutes=30),
                pd.Timedelta(hours=2, minutes=45, seconds=30),
                pd.Timedelta(hours=0, minutes=45),
                pd.Timedelta(hours=3, minutes=15, seconds=45)
            ],
            'delay_td': [
                pd.Timedelta(minutes=15),
                pd.Timedelta(hours=0, minutes=0),
                pd.Timedelta(hours=1, minutes=20),
                pd.Timedelta(minutes=30, seconds=15)
            ],
            'other_column': ['A', 'B', 'C', 'D']
        })
    
    def test_int_to_time_valid_cases(self):
        """Test la conversion d'entiers HHMM en Timedelta."""
        # Cas normaux
        self.assertEqual(int_to_time(1430), pd.Timedelta(hours=14, minutes=30))
        self.assertEqual(int_to_time(900), pd.Timedelta(hours=9, minutes=0))
        self.assertEqual(int_to_time(2359), pd.Timedelta(hours=23, minutes=59))
        self.assertEqual(int_to_time(0), pd.Timedelta(hours=0, minutes=0))
        self.assertEqual(int_to_time(100), pd.Timedelta(hours=1, minutes=0))
    
    def test_int_to_time_edge_cases(self):
        """Test la conversion avec des cas limites."""
        # Minuit
        self.assertEqual(int_to_time(0), pd.Timedelta(hours=0, minutes=0))
        # Une minute avant minuit
        self.assertEqual(int_to_time(2359), pd.Timedelta(hours=23, minutes=59))
        # Heures avec minutes nulles
        self.assertEqual(int_to_time(1200), pd.Timedelta(hours=12, minutes=0))
    
    def test_time_to_string(self):
        """Test la conversion de Timedelta en string."""
        self.assertEqual(time_to_string(pd.Timedelta(hours=1, minutes=30)), "01:30:00")
        self.assertEqual(time_to_string(pd.Timedelta(hours=12, minutes=45, seconds=30)), "12:45:30")
        self.assertEqual(time_to_string(pd.Timedelta(hours=0, minutes=5, seconds=15)), "00:05:15")
        self.assertEqual(time_to_string(pd.Timedelta(hours=23, minutes=59, seconds=59)), "23:59:59")
    
    def test_periode_jour(self):
        """Test la détermination de la période du jour."""
        # Matin (6h-12h)
        self.assertEqual(periode_jour("06:00:00"), "matin")
        self.assertEqual(periode_jour("09:30:15"), "matin")
        self.assertEqual(periode_jour("11:59:59"), "matin")
        
        # Après-midi (12h-18h)
        self.assertEqual(periode_jour("12:00:00"), "aprem")
        self.assertEqual(periode_jour("15:30:45"), "aprem")
        self.assertEqual(periode_jour("17:59:59"), "aprem")
        
        # Soir (18h-22h)
        self.assertEqual(periode_jour("18:00:00"), "soir")
        self.assertEqual(periode_jour("20:15:30"), "soir")
        self.assertEqual(periode_jour("21:59:59"), "soir")
        
        # Nuit (22h-6h)
        self.assertEqual(periode_jour("22:00:00"), "nuit")
        self.assertEqual(periode_jour("00:30:15"), "nuit")
        self.assertEqual(periode_jour("05:59:59"), "nuit")
        self.assertEqual(periode_jour("23:30:00"), "nuit")
    
    def test_convert_timedelta_valid_columns(self):
        """Test la conversion des colonnes timedelta en string."""
        df_copy = self.df_timedelta.copy()
        
        # Convertir les colonnes spécifiées
        result_df = convert_timedelta(df_copy, ['duration_td', 'delay_td'])
        
        # Vérifier que les colonnes ont été converties en strings
        self.assertIsInstance(result_df['duration_td'].iloc[0], str)
        self.assertIsInstance(result_df['delay_td'].iloc[0], str)
        
        # Vérifier les valeurs converties
        self.assertEqual(result_df['duration_td'].iloc[0], "01:30:00")
        self.assertEqual(result_df['duration_td'].iloc[1], "02:45:30")
        self.assertEqual(result_df['delay_td'].iloc[0], "00:15:00")
        
        # Vérifier que les autres colonnes ne sont pas affectées
        self.assertEqual(result_df['other_column'].iloc[0], 'A')
    
    def test_convert_timedelta_nonexistent_columns(self):
        """Test avec des colonnes qui n'existent pas."""
        df_copy = self.df_timedelta.copy()
        
        # Essayer de convertir une colonne qui n'existe pas
        result_df = convert_timedelta(df_copy, ['nonexistent_column'])
        
        # Le DataFrame devrait rester inchangé
        pd.testing.assert_frame_equal(result_df, self.df_timedelta)
    
    def test_convert_timedelta_with_null_values(self):
        """Test avec des valeurs nulles."""
        df_with_nulls = self.df_timedelta.copy()
        df_with_nulls.loc[1, 'duration_td'] = None
        
        result_df = convert_timedelta(df_with_nulls, ['duration_td'])
        
        # Vérifier que les valeurs nulles restent nulles
        self.assertIsNone(result_df['duration_td'].iloc[1])
        # Vérifier que les autres valeurs sont converties
        self.assertEqual(result_df['duration_td'].iloc[0], "01:30:00")
    
    def test_integration_with_csv_data(self):
        """Test d'intégration avec des données CSV."""
        csv_file = self.test_data_path / "test_time_data.csv"
        
        if csv_file.exists():
            df = pd.read_csv(csv_file)
            
            # Tester int_to_time avec les données du CSV
            for _, row in df.iterrows():
                departure_td = int_to_time(row['departure_time'])
                arrival_td = int_to_time(row['arrival_time'])
                
                # Vérifier que les objets Timedelta sont créés
                self.assertIsInstance(departure_td, pd.Timedelta)
                self.assertIsInstance(arrival_td, pd.Timedelta)
                
                # Tester time_to_string
                departure_str = time_to_string(departure_td)
                arrival_str = time_to_string(arrival_td)
                
                # Vérifier le format de sortie
                self.assertRegex(departure_str, r'\d{2}:\d{2}:\d{2}')
                self.assertRegex(arrival_str, r'\d{2}:\d{2}:\d{2}')
                
                # Tester periode_jour
                departure_period = periode_jour(departure_str)
                arrival_period = periode_jour(arrival_str)
                
                self.assertIn(departure_period, ['matin', 'aprem', 'soir', 'nuit'])
                self.assertIn(arrival_period, ['matin', 'aprem', 'soir', 'nuit'])


if __name__ == '__main__':
    unittest.main()
