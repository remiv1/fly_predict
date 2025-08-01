# Makefile pour DST Airlines
# Facilite la gestion du projet sur Linux/Unix

.PHONY: help install test clean docker-build docker-up docker-down docker-logs lint format docs

# Variables
PYTHON = python3
PIP = pip3
DOCKER_COMPOSE = docker-compose
VENV = venv

# Aide par défaut
help:
	@echo "🚀 DST Airlines - Commandes disponibles:"
	@echo ""
	@echo "📦 Installation et configuration:"
	@echo "  make install         - Installer les dépendances Python"
	@echo "  make venv            - Créer l'environnement virtuel"
	@echo "  make requirements    - Installer depuis requirements.txt"
	@echo ""
	@echo "🧪 Tests et qualité du code:"
	@echo "  make test            - Exécuter tous les tests"
	@echo "  make test-coverage   - Tests avec rapport de couverture"
	@echo "  make test-watch      - Tests en mode watch"
	@echo "  make lint            - Vérifier la qualité du code"
	@echo "  make format          - Formater le code automatiquement"
	@echo ""
	@echo "🐳 Docker:"
	@echo "  make docker-build    - Construire les images Docker"
	@echo "  make docker-up       - Lancer les services"
	@echo "  make docker-down     - Arrêter les services"
	@echo "  make docker-logs     - Voir les logs"
	@echo "  make docker-clean    - Nettoyer les containers/images"
	@echo ""
	@echo "📚 Documentation:"
	@echo "  make docs            - Générer la documentation"
	@echo "  make docs-serve      - Servir la documentation localement"
	@echo ""
	@echo "🧹 Nettoyage:"
	@echo "  make clean           - Nettoyer les fichiers temporaires"
	@echo "  make clean-all       - Nettoyage complet"

# Installation
install: venv requirements
	@echo "✅ Installation terminée"

venv:
	@echo "📦 Création de l'environnement virtuel..."
	$(PYTHON) -m venv $(VENV)
	@echo "✅ Environnement virtuel créé dans ./$(VENV)"
	@echo "💡 Activez-le avec: source $(VENV)/bin/activate"

requirements:
	@echo "📥 Installation des dépendances..."
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install -r requirements-app.txt
	$(VENV)/bin/pip install -r requirements-api.txt
	@echo "✅ Dépendances installées"

# Tests
test:
	@echo "🧪 Exécution des tests..."
	./run_tests.sh
	@echo "✅ Tests terminés"

test-module:
	@echo "🧪 Exécution d'un module de test spécifique..."
	@read -p "Nom du module de test: " module; \
	./run_tests.sh $$module

test-coverage:
	@echo "🧪 Tests avec couverture de code..."
	$(VENV)/bin/python -m pytest tests/ --cov=functions --cov=src --cov-report=html --cov-report=term
	@echo "📊 Rapport disponible dans htmlcov/index.html"

test-watch:
	@echo "👀 Tests en mode watch (redémarrage automatique)..."
	$(VENV)/bin/python -m pytest-watch tests/

# Qualité du code
lint:
	@echo "🔍 Vérification de la qualité du code..."
	$(VENV)/bin/flake8 functions/ src/ interface/ routes/
	$(VENV)/bin/pylint functions/ src/ interface/ routes/
	@echo "✅ Vérification terminée"

format:
	@echo "🎨 Formatage du code..."
	$(VENV)/bin/black functions/ src/ interface/ routes/ tests/
	$(VENV)/bin/isort functions/ src/ interface/ routes/ tests/
	@echo "✅ Code formaté"

# Docker
docker-build:
	@echo "🐳 Construction des images Docker..."
	$(DOCKER_COMPOSE) build
	@echo "✅ Images construites"

docker-up:
	@echo "🚀 Lancement des services Docker..."
	$(DOCKER_COMPOSE) up -d
	@echo "✅ Services démarrés"
	@echo "🌐 Interface web: http://localhost:5000"
	@echo "📡 API: http://localhost:8000"

docker-down:
	@echo "🛑 Arrêt des services Docker..."
	$(DOCKER_COMPOSE) down
	@echo "✅ Services arrêtés"

docker-logs:
	@echo "📋 Logs des conteneurs..."
	$(DOCKER_COMPOSE) logs -f

docker-clean:
	@echo "🧹 Nettoyage Docker..."
	$(DOCKER_COMPOSE) down -v --remove-orphans
	docker system prune -f
	@echo "✅ Nettoyage terminé"

# Base de données
db-init:
	@echo "🗄️ Initialisation de la base de données..."
	$(DOCKER_COMPOSE) exec db mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS airlines;"
	@echo "✅ Base de données initialisée"

db-backup:
	@echo "💾 Sauvegarde de la base de données..."
	$(DOCKER_COMPOSE) exec db mysqldump -u root -p airlines > backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "✅ Sauvegarde créée"

db-restore:
	@echo "🔄 Restauration de la base de données..."
	@read -p "Fichier de sauvegarde: " backup; \
	$(DOCKER_COMPOSE) exec -T db mysql -u root -p airlines < $$backup
	@echo "✅ Base de données restaurée"

# Documentation
docs:
	@echo "📚 Génération de la documentation..."
	$(VENV)/bin/sphinx-build -b html documentation/ docs/_build/html/
	@echo "✅ Documentation générée dans docs/_build/html/"

docs-serve:
	@echo "🌐 Service de documentation local..."
	cd docs/_build/html && python -m http.server 8080
	@echo "📖 Documentation disponible sur http://localhost:8080"

# Développement
dev-setup: install
	@echo "🛠️ Configuration de l'environnement de développement..."
	$(VENV)/bin/pip install pytest pytest-cov pytest-watch flake8 pylint black isort sphinx
	cp model-env.txt .env
	@echo "✅ Environnement de développement configuré"
	@echo "💡 N'oubliez pas de configurer vos clés API dans .env"

dev-run:
	@echo "🚀 Lancement en mode développement..."
	$(VENV)/bin/python interface/app.py

# Données
data-download:
	@echo "📥 Téléchargement des données..."
	$(VENV)/bin/python -c "from functions.functions_chargement import download_data; download_data('dataset-source', '.parquet')"
	@echo "✅ Données téléchargées"

data-process:
	@echo "⚙️ Traitement des données..."
	$(VENV)/bin/python -c "from functions.functions_treatement import airports_process; airports_process('data/raw/airports.csv')"
	@echo "✅ Données traitées"

# Nettoyage
clean:
	@echo "🧹 Nettoyage des fichiers temporaires..."
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	@echo "✅ Nettoyage terminé"

clean-all: clean docker-clean
	@echo "🧹 Nettoyage complet..."
	rm -rf $(VENV)/
	rm -rf logs/*.log
	@echo "✅ Nettoyage complet terminé"

# Déploiement
deploy-staging:
	@echo "🚀 Déploiement en staging..."
	git push origin staging
	@echo "✅ Déploiement staging terminé"

deploy-prod:
	@echo "🚀 Déploiement en production..."
	@echo "⚠️  Êtes-vous sûr ? (y/N)"
	@read -r confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		git push origin main; \
		echo "✅ Déploiement production terminé"; \
	else \
		echo "❌ Déploiement annulé"; \
	fi

# Monitoring
logs:
	@echo "📋 Logs de l'application..."
	tail -f logs/*.log

status:
	@echo "📊 Status des services..."
	$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "🐳 Images Docker:"
	docker images | grep mai25
	@echo ""
	@echo "💾 Espace disque:"
	df -h

# Maintenance
update:
	@echo "🔄 Mise à jour des dépendances..."
	$(VENV)/bin/pip install --upgrade pip
	$(VENV)/bin/pip install --upgrade -r requirements-app.txt
	$(VENV)/bin/pip install --upgrade -r requirements-api.txt
	@echo "✅ Dépendances mises à jour"

security-check:
	@echo "🔐 Vérification de sécurité..."
	$(VENV)/bin/pip install safety bandit
	$(VENV)/bin/safety check
	$(VENV)/bin/bandit -r functions/ src/ interface/ routes/
	@echo "✅ Vérification de sécurité terminée"

# Performance
profile:
	@echo "⚡ Profiling des performances..."
	$(VENV)/bin/python -m cProfile -o profile_stats.prof interface/app.py
	@echo "📊 Résultats dans profile_stats.prof"

benchmark:
	@echo "🏃 Tests de performance..."
	$(VENV)/bin/python -m pytest tests/ --benchmark-only
	@echo "✅ Benchmarks terminés"
