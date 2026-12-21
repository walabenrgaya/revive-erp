# Sauvegarde complète de ReVive : base Odoo (avec ses fichiers), n8n (workflows,
# identifiants, historique des exécutions) et les deux fichiers de configuration.
#
# Depuis le dossier revive-erp :
#   powershell -ExecutionPolicy Bypass -File scripts\sauvegarde.ps1
#
# Le dossier créé contient des mots de passe et des clés API : le garder sur la clé USB,
# ne jamais le mettre dans Git ni l'envoyer dans le groupe.
param(
    [string]$Base = "db_projet",
    [string]$Destination = ""
)
# Les erreurs de Docker sont vérifiées par leur code de retour (Confirmer-Etape)
$ErrorActionPreference = "Continue"
$depot = Split-Path $PSScriptRoot -Parent
Set-Location $depot
if (-not $Destination) { $Destination = Join-Path (Split-Path $depot -Parent) "sauvegardes" }

function Confirmer-Etape([string]$message) {
    if ($LASTEXITCODE -ne 0) { throw "Échec : $message (code $LASTEXITCODE)" }
}

$debut = Get-Date
$dossier = Join-Path $Destination ("revive-" + (Get-Date -Format "yyyy-MM-dd_HHmm"))
New-Item -ItemType Directory -Force (Join-Path $dossier "config") | Out-Null
$dossier = (Resolve-Path $dossier).Path
Write-Host "Sauvegarde dans $dossier"

Write-Host "1/3 Base Odoo $Base, avec le filestore (environ 1 minute)..."
docker compose up -d db | Out-Null
docker compose run --rm --no-deps --entrypoint odoo -v "${dossier}:/backup" odoo `
    db -c /etc/odoo/odoo.conf dump $Base "/backup/$Base.zip"
Confirmer-Etape "sauvegarde de la base"

Write-Host "2/3 n8n : arrêt de quelques secondes pour une copie propre..."
docker compose stop n8n | Out-Null
try {
    docker compose run --rm --no-deps --entrypoint sh -v "${dossier}:/backup" n8n -c `
        "tar czf /backup/n8n-data.tgz -C /home/node/.n8n . && n8n export:workflow --backup --output=/backup/workflows/ > /dev/null"
    Confirmer-Etape "sauvegarde de n8n"
} finally {
    docker compose start n8n | Out-Null
}

Write-Host "3/3 Configuration (.env et config\odoo.conf)..."
Copy-Item -ErrorAction Stop .env (Join-Path $dossier "config\.env")
Copy-Item -ErrorAction Stop config\odoo.conf (Join-Path $dossier "config\odoo.conf")

$commit = ""
if (Get-Command git -ErrorAction SilentlyContinue) { $commit = (git rev-parse --short HEAD) }
@"
Sauvegarde ReVive du $(Get-Date -Format "dd/MM/yyyy HH:mm") (code : commit $commit)

$Base.zip        base Odoo et ses fichiers (photos, QR codes, pièces jointes)
n8n-data.tgz     n8n complet : workflows, identifiants, historique des exécutions
workflows\       les workflows en JSON, lisibles
config\          .env et odoo.conf : mots de passe et clés, ne pas partager

Restaurer, depuis le dossier revive-erp :
  powershell -ExecutionPolicy Bypass -File scripts\restauration.ps1 -Dossier "$dossier"
"@ | Set-Content -Encoding UTF8 (Join-Path $dossier "LISEZMOI.txt")

$taille = (Get-ChildItem $dossier -Recurse -File | Measure-Object Length -Sum).Sum / 1MB
$duree = [int]((Get-Date) - $debut).TotalSeconds
Write-Host ("Terminé en {0} s : {1:N0} Mo dans {2}" -f $duree, $taille, $dossier)
Write-Host "Copier ce dossier sur la clé USB."
