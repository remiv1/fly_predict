#!/bin/bash

# Charge les variables du fichier .env
export $(grep -v '^#' .env | xargs)

# Génère le fichier init-mongo.js
envsubst < ./mongo/init-mongo.template.js > ./mongo/init-mongo.js

echo "✅ init-mongo.js généré avec succès"
