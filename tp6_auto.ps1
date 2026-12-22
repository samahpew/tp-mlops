# tp6_auto.ps1 - TP 6, etapes 4, 5, 6 et 8 en une commande.
# Prerequis : MLflow (port 5000) et H2O (port 54321) deja lances,
# et src\h2o_automl.py deja execute (etape 2).
$ErrorActionPreference = 'Stop'
$env:PYTHONIOENCODING = 'utf-8'
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5000'
$dossier = (Get-Location).Path
$py = Join-Path $dossier '.venv\Scripts\python.exe'

function Port-Ouvert($port) {
    try {
        $c = New-Object System.Net.Sockets.TcpClient
        $c.Connect('127.0.0.1', $port)
        $c.Close()
        return $true
    } catch { return $false }
}

function Attendre-Port($port, $secondes) {
    $fin = (Get-Date).AddSeconds($secondes)
    while ((Get-Date) -lt $fin) {
        if (Port-Ouvert $port) { return $true }
        Start-Sleep -Seconds 3
    }
    return $false
}

function Executer($etiquette, [scriptblock]$bloc) {
    Write-Host ""
    Write-Host "=== $etiquette ===" -ForegroundColor Cyan
    & $bloc
    if ($LASTEXITCODE -ne 0) { throw "Echec : $etiquette" }
}

function Lancer-Service($modele, $port) {
    $cmd = "Set-Location '$dossier'; & .\.venv\Scripts\Activate.ps1; `$env:MLFLOW_TRACKING_URI='http://127.0.0.1:5000'; mlflow models serve -m 'models:/${modele}@production' -p $port --env-manager local"
    Start-Process powershell -ArgumentList "-NoExit -ExecutionPolicy Bypass -Command `"$cmd`""
    Write-Host "Service $modele lance dans une nouvelle fenetre (port $port). Attente..."
}

if (-not (Test-Path $py)) { throw "Lancez ce script depuis le dossier tp-mlops (.venv introuvable)." }
if (-not (Port-Ouvert 5000)) { throw "MLflow ne repond pas sur le port 5000. Lancez-le d'abord." }
if (-not (Port-Ouvert 54321)) { throw "H2O ne repond pas sur le port 54321. Lancez-le d'abord (etape 1)." }
foreach ($p in 8100, 8101) {
    if (Port-Ouvert $p) { throw "Le port $p est deja utilise : fermez l'ancienne fenetre du service (Ctrl+C) puis relancez." }
}
New-Item -ItemType Directory -Force reports | Out-Null

# --- Etapes 4 et 5 : modele H2O ---
Executer 'Etape 4 : promouvoir fraude-h2o' { & $py src\promouvoir.py fraude-h2o }
Lancer-Service 'fraude-h2o' 8100
if (-not (Attendre-Port 8100 300)) { throw "Le service H2O (port 8100) n'a pas demarre. Regardez sa fenetre." }
Start-Sleep -Seconds 5
Executer 'Etape 5 : client sur le service H2O (port 8100)' { & $py src\client.py 8100 }

# --- Etape 6 : FLAML ---
Executer 'Etape 6 : AutoML FLAML et enregistrement' { & $py src\flaml_automl.py }
Executer 'Etape 6 : promouvoir fraude-flaml' { & $py src\promouvoir.py fraude-flaml }
Lancer-Service 'fraude-flaml' 8101
if (-not (Attendre-Port 8101 180)) { throw "Le service FLAML (port 8101) n'a pas demarre. Regardez sa fenetre." }
Start-Sleep -Seconds 5
Executer 'Etape 6 : client sur le service FLAML (port 8101)' { & $py src\client.py 8101 }

# --- Etape 8 : tableau comparatif ---
Executer 'Etape 8 : tableau comparatif' { & $py src\comparaison.py }

Write-Host ""
Write-Host "Termine. Restent a faire a la main : etape 3 (H2O Flow), etape 7 (panne), captures, questions." -ForegroundColor Green
