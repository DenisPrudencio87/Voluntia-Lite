param([int]$Port = 8000, [switch]$Build)
. "$PSScriptRoot/common.ps1"
if ($Port -lt 1024 -or $Port -gt 65535) { throw 'Puerto permitido: 1024 a 65535' }
$ProjectPython = Get-ProjectPython
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { throw "Puerto $Port ocupado. Use -Port 8001; no se detendrá el proceso existente." }
if ($Build) { Invoke-Checked { npm.cmd --prefix frontend run build } }
if (!(Test-Path frontend/dist/frontend/browser/index.html)) { throw 'Compile primero: npm.cmd --prefix frontend run build' }
New-Item -ItemType Directory -Force .runtime | Out-Null
if (Test-Path '.runtime/server.json') { throw 'Existe registro de servidor. Ejecute stop.ps1 antes de iniciar otro.' }
$env:PUBLIC_BASE_URL = "http://localhost:$Port"
$BackendPath = Join-Path $ProjectRoot 'backend'
$Server = Start-Process -FilePath $ProjectPython -ArgumentList @('-m','uvicorn','app.main:app','--app-dir',('"'+$BackendPath+'"'),'--host','127.0.0.1','--port',"$Port",'--no-proxy-headers') -WorkingDirectory $ProjectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput '.runtime/server.out.log' -RedirectStandardError '.runtime/server.err.log'
@{pid=$Server.Id;started=$Server.StartTime.ToUniversalTime().ToString('o');backend=$BackendPath;executable=$ProjectPython;port=$Port} | ConvertTo-Json | Set-Content .runtime/server.json
Write-Host "Voluntia-Lite: http://localhost:$Port | Swagger: http://localhost:$Port/docs"
