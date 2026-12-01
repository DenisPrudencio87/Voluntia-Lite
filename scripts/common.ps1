$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path $PSScriptRoot -Parent
Set-Location $ProjectRoot
$env:npm_config_cache = Join-Path $ProjectRoot '.local/npm-cache'
$env:PIP_CACHE_DIR = Join-Path $ProjectRoot '.local/pip-cache'
function Invoke-Checked {
    param([scriptblock]$Command)
    & $Command
    if ($LASTEXITCODE -ne 0) { throw "Comando falló con código $LASTEXITCODE" }
}
function Get-ProjectPython {
    $venv = Join-Path $ProjectRoot '.venv/Scripts/python.exe'
    $portable = Join-Path $ProjectRoot '.local/tools/python/python.exe'
    if (Test-Path $venv) { return $venv }
    if (Test-Path $portable) { return $portable }
    throw 'Ejecute setup.ps1 con Python 3.13 instalado.'
}
