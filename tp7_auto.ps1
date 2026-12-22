# tp7_auto.ps1 - TP 7 : Prefect (etapes 1 a 5) et preparation de Node-RED (etapes 6 a 8)
# A lancer depuis C:\Users\dell\Desktop\tp-mlops :
#   powershell -ExecutionPolicy Bypass -File .\tp7_auto.ps1
$ErrorActionPreference = 'Stop'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONUTF8 = '1'
$env:MLFLOW_TRACKING_URI = 'http://127.0.0.1:5000'
$dossier = (Get-Location).Path
$py = Join-Path $dossier '.venv\Scripts\python.exe'
$prefect = Join-Path $dossier '.venv\Scripts\prefect.exe'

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

function Nouvelle-Fenetre($commande) {
    $cmd = "`$env:PYTHONUTF8='1'; Set-Location '$dossier'; & .\.venv\Scripts\Activate.ps1; $commande"
    Start-Process powershell -ArgumentList "-NoExit -ExecutionPolicy Bypass -Command `"$cmd`""
}

# --- Verifications ---
if (-not (Test-Path $py)) { throw "Lancez ce script depuis le dossier tp-mlops (.venv introuvable)." }
if (-not (Test-Path $prefect)) { throw "Prefect n'est pas installe : activez .venv puis tapez  pip install prefect" }
if (-not (Get-Command node-red.cmd -ErrorAction SilentlyContinue)) {
    throw "Node-RED n'est pas installe : installez Node.js LTS (winget install OpenJS.NodeJS.LTS), rouvrez PowerShell, puis  npm install -g node-red"
}
if (-not (Port-Ouvert 5000)) { throw "MLflow ne repond pas sur le port 5000. Lancez-le d'abord." }
foreach ($p in 4200, 1880) {
    if (Port-Ouvert $p) { throw "Le port $p est deja utilise : fermez l'ancienne fenetre (Ctrl+C) puis relancez." }
}
New-Item -ItemType Directory -Force reports | Out-Null
Executer 'Parametres de reference (300 arbres, profondeur 12)' { & $py src\set_params.py 300 12 }

# --- Etape 1 : serveur Prefect ---
Write-Host ""
Write-Host "=== Etape 1 : serveur Prefect (fenetre 1) ===" -ForegroundColor Cyan
Nouvelle-Fenetre 'prefect server start'
if (-not (Attendre-Port 4200 240)) { throw "Le serveur Prefect n'a pas demarre. Regardez sa fenetre." }
Start-Sleep -Seconds 5
Executer 'Etape 1 : adresse du serveur' { & $prefect config set PREFECT_API_URL=http://127.0.0.1:4200/api }

# --- Etape 2 : workflow normal ---
Executer 'Etape 2 : workflow (doit reussir)' { & $py flow_mlops.py }

# --- Etape 3 : arret sur la regle de qualite ---
Write-Host ""
Write-Host "=== Etape 3 : modele degrade (profondeur 2), le workflow doit ECHOUER ===" -ForegroundColor Cyan
& $py src\set_params.py 300 2
$code = 0
try {
    $ErrorActionPreference = 'Continue'
    & $py flow_mlops.py
    $code = $LASTEXITCODE
} finally {
    $ErrorActionPreference = 'Stop'
    & $py src\set_params.py 300 12
}
if ($code -eq 0) { throw "Le workflow aurait du echouer sur la regle de qualite." }
Write-Host "OK : le workflow s'est arrete (code de sortie $code), params.yaml est remis a 12." -ForegroundColor Green
Executer 'Etape 3 : relance avec le bon modele (cache DVC)' { & $py flow_mlops.py }

# --- Etape 4 : deploiement planifie et worker ---
Write-Host ""
Write-Host "=== Etape 4 : deploiement hebdomadaire et worker ===" -ForegroundColor Cyan
try {
    $ErrorActionPreference = 'Continue'
    & $prefect work-pool create --type process pool-tp 2>&1 | Out-Host
} finally { $ErrorActionPreference = 'Stop' }
Executer 'Etape 4 : deploiement' {
    & $prefect --no-prompt deploy flow_mlops.py:reentrainement --name hebdomadaire --pool pool-tp --cron '0 6 * * 1'
}
Nouvelle-Fenetre 'prefect worker start --pool pool-tp'
Write-Host "Worker lance dans une nouvelle fenetre (fenetre 2)."
Start-Sleep -Seconds 8

# --- Etapes 6 a 8 : Node-RED ---
$id = (& $py src\get_deployment_id.py | Select-Object -Last 1).Trim()
Write-Host "Identifiant du deploiement : $id"
Executer 'Flux Node-RED : generation de nodered\flows.json' { & $py src\make_flows.py $id }

if (-not (Port-Ouvert 8101)) {
    Write-Host "Service du modele FLAML (port 8101) : demarrage..."
    Nouvelle-Fenetre "`$env:MLFLOW_TRACKING_URI='http://127.0.0.1:5000'; mlflow models serve -m 'models:/fraude-flaml@production' -p 8101 --env-manager local"
    if (-not (Attendre-Port 8101 240)) { throw "Le service FLAML (port 8101) n'a pas demarre. Regardez sa fenetre." }
}

Write-Host ""
Write-Host "=== Node-RED (fenetre 4) ===" -ForegroundColor Cyan
Nouvelle-Fenetre "node-red.cmd -u '$dossier\nodered' flows.json"
if (-not (Attendre-Port 1880 180)) { throw "Node-RED n'a pas demarre. Regardez sa fenetre." }

Write-Host ""
Write-Host "Termine. Ouvrez :" -ForegroundColor Green
Write-Host "  Prefect  : http://127.0.0.1:4200   (Runs, Deployments)"
Write-Host "  Node-RED : http://127.0.0.1:1880   (deux onglets de flux deja prets, cliquez sur Deploy si besoin)"
Write-Host "A faire a la main : captures, clic sur le bouton du flux 1, panne du service 8101 (Ctrl+C), synthese, questions."
