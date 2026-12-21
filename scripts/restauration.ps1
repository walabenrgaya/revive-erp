# Restaure une sauvegarde faite par scripts\sauvegarde.ps1, sur ce PC ou sur un autre.
# Remplace la base Odoo et tout n8n par le contenu de la sauvegarde.
#
# Sur un autre PC : installer Docker Desktop, cloner le dépôt, puis depuis le dossier revive-erp :
#   powershell -ExecutionPolicy Bypass -File scripts\restauration.ps1 -Dossier "E:\revive-2026-12-21_1200"
param(
    [Parameter(Mandatory = $true)][string]$Dossier,
    [string]$Base = "db_projet"
)
# Les erreurs de Docker sont vérifiées par leur code de retour (Confirmer-Etape)
$ErrorActionPreference = "Continue"
Set-Location (Split-Path $PSScriptRoot -Parent)

function Confirmer-Etape([string]$message) {
    if ($LASTEXITCODE -ne 0) { throw "Échec : $message (code $LASTEXITCODE)" }
}

$debut = Get-Date
$Dossier = (Resolve-Path $Dossier).Path
foreach ($fichier in "$Base.zip", "n8n-data.tgz") {
    if (-not (Test-Path (Join-Path $Dossier $fichier))) { throw "Fichier manquant dans la sauvegarde : $fichier" }
}

Write-Host "1/4 Configuration..."
if (-not (Test-Path .env)) { Copy-Item -ErrorAction Stop (Join-Path $Dossier "config\.env") .env; Write-Host "   .env copié depuis la sauvegarde" }
if (-not (Test-Path config\odoo.conf)) { Copy-Item -ErrorAction Stop (Join-Path $Dossier "config\odoo.conf") config\odoo.conf; Write-Host "   odoo.conf copié depuis la sauvegarde" }

Write-Host "2/4 Base Odoo $Base (environ 1 minute)..."
docker compose up -d db mailpit | Out-Null
Confirmer-Etape "démarrage de PostgreSQL"
for ($i = 0; $i -lt 30; $i++) {
    docker compose exec -T db pg_isready -q -U odoo
    if ($LASTEXITCODE -eq 0) { break }
    Start-Sleep -Seconds 2
}
docker compose stop odoo n8n | Out-Null
docker compose run --rm --no-deps --entrypoint odoo -v "${Dossier}:/backup:ro" odoo `
    db -c /etc/odoo/odoo.conf load --force --move $Base "/backup/$Base.zip"
Confirmer-Etape "restauration de la base"

Write-Host "3/4 n8n (workflows, identifiants, historique)..."
docker compose run --rm --no-deps --entrypoint sh -v "${Dossier}:/backup:ro" n8n -c `
    "rm -rf /home/node/.n8n/* /home/node/.n8n/.[!.]* ; tar xzf /backup/n8n-data.tgz -C /home/node/.n8n"
Confirmer-Etape "restauration de n8n"

Write-Host "4/4 Démarrage..."
docker compose up -d | Out-Null
Confirmer-Etape "démarrage des conteneurs"
$pret = $false
for ($i = 0; $i -lt 60 -and -not $pret; $i++) {
    Start-Sleep -Seconds 3
    try { $pret = (Invoke-WebRequest -UseBasicParsing -TimeoutSec 5 http://localhost:8069/web/login).StatusCode -eq 200 } catch {}
}
$duree = [int]((Get-Date) - $debut).TotalSeconds
if ($pret) { Write-Host "Terminé en $duree s. Odoo : http://localhost:8069  n8n : http://localhost:5678  e-mails : http://localhost:8025" }
else { Write-Host "Restauration faite en $duree s, mais Odoo ne répond pas encore : attendre une minute, puis voir docker compose logs odoo" }
