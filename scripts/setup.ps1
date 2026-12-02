param([switch]$DockerDatabase)
. "$PSScriptRoot/common.ps1"
New-Item -ItemType Directory -Force .local,.runtime | Out-Null
if (!(Test-Path '.venv/Scripts/python.exe') -and !(Test-Path '.local/tools/python/python.exe')) {
    Invoke-Checked { py -3.13 -m venv .venv }
}
$ProjectPython = Get-ProjectPython
Invoke-Checked { & $ProjectPython -c "import sys; assert sys.version_info[:2]==(3,13), 'Se requiere Python 3.13'" }
Invoke-Checked { & $ProjectPython -m pip install -r backend/requirements-dev.txt }
if (!(Test-Path .env)) { Invoke-Checked { & $ProjectPython scripts/configure_local.py } }
Invoke-Checked { & $ProjectPython scripts/configure_identity_keys.py }
if ($DockerDatabase) { Invoke-Checked { docker --config .local/docker compose --profile test up -d db test-db --wait } }
Invoke-Checked { npm.cmd --prefix frontend ci }
Invoke-Checked { & $ProjectPython -m alembic -c backend/alembic.ini upgrade head }
Invoke-Checked { npm.cmd --prefix frontend run build }
Write-Host 'Instalación lista. Base nueva: ejecute el seed una sola vez; luego start.ps1.'
