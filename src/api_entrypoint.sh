#!/bin/bash
# filepath: src/entrypoint.sh

echo "=== Initialisation des données ==="
python3 ./app/src/data/__init__.py
if [ $? -ne 0 ]; then
    echo "Erreur lors de l'initialisation des données"
    exit 1
fi

echo "=== Initialisation des modèles ==="
python3 ./app/src/models/__init__.py
if [ $? -ne 0 ]; then
    echo "Erreur lors de l'initialisation des modèles"
    exit 1
fi

echo "=== Démarrage des APIs FastAPI ==="

# Démarrer Small API en arrière-plan
echo "Démarrage de Small API sur le port 8000..."
cd /usr/src/app && uvicorn app.src.small_api.small_api:app --host 0.0.0.0 --port 8000 &

# Démarrer Big API en arrière-plan
echo "Démarrage de Big API sur le port 8001..."
cd /usr/src/app && uvicorn app.src.big_api.big_api:app --host 0.0.0.0 --port 8001 &

wait