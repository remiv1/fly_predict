# Script PowerShell pour exécuter les tests unitaires
# Usage: .\run_tests.ps1 [nom_du_test]

param(
    [string]$TestName = ""
)

# Aller au répertoire du projet
Set-Location $PSScriptRoot

# Chemin vers l'exécutable Python dans l'environnement virtuel
$pythonExe = ".\venv\Scripts\python.exe"

# Vérifier que l'environnement virtuel existe
if (-not (Test-Path $pythonExe)) {
    Write-Host "Erreur: Environnement virtuel non trouvé. Exécutez d'abord:" -ForegroundColor Red
    Write-Host "python -m venv venv" -ForegroundColor Yellow
    Write-Host ".\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
    Write-Host "pip install -r requirements-app.txt" -ForegroundColor Yellow
    exit 1
}

Write-Host "=== Exécution des tests unitaires ===" -ForegroundColor Green

if ($TestName -eq "") {
    # Exécuter tous les tests
    Write-Host "Exécution de tous les tests..." -ForegroundColor Cyan
    & $pythonExe "tests/run_tests.py"
} else {
    # Exécuter un test spécifique
    Write-Host "Exécution du test: $TestName" -ForegroundColor Cyan
    & $pythonExe "-m" "unittest" "tests.$TestName" "-v"
}

$exitCode = $LASTEXITCODE

if ($exitCode -eq 0) {
    Write-Host "`n✅ Tous les tests ont réussi!" -ForegroundColor Green
} else {
    Write-Host "`n❌ Certains tests ont échoué." -ForegroundColor Red
}

exit $exitCode
