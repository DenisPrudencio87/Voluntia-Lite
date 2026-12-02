param([switch]$DockerDatabase)
. "$PSScriptRoot/common.ps1"
New-Item -ItemType Directory -Force .local,.runtime | Out-Null
if (!(Test-Path '.venv/Scripts/python.exe')) {
    $LauncherAvailable = $false
    if (Get-Command py -ErrorAction SilentlyContinue) {
        & py -3.13 -c "import sys; assert sys.version_info[:2] == (3, 13)" 2>$null
        $LauncherAvailable = $LASTEXITCODE -eq 0
    }
    if ($LauncherAvailable) { Invoke-Checked { py -3.13 -m venv .venv } }
    elseif (!(Test-Path '.local/tools/python/python.exe')) { throw 'Instale Python 3.13 y compruebe py -3.13 --version.' }
    else { Write-Host 'Launcher 3.13 no accesible en este contexto. Se utiliza el runtime portátil local existente.' }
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
