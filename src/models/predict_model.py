import pandas as pd
from joblib import load

# Chargement du modèle et de l'encodeur
model = load("models/flight_model.joblib")
encoder = load("models/encoder.joblib")

# Nouvelles données
new_data = pd.read_csv("data/vols_nouveaux.csv")

# Encodage
X_new = encoder.transform(new_data)

# Prédiction
predictions = model.predict(X_new)

# Résultat
new_data["retard_prédit"] = predictions
new_data.to_csv("data/vols_prédits.csv", index=False)
