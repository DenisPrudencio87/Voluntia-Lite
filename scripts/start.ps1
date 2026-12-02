param([int]$Port = 8000, [switch]$Build, [ValidateSet('local','functional')][string]$Environment = 'local')
. "$PSScriptRoot/common.ps1"
if ($Environment -eq 'functional' -and !$PSBoundParameters.ContainsKey('Port')) { $Port = 8517 }
if ($Port -lt 1024 -or $Port -gt 65535) { throw 'Puerto permitido: 1024 a 65535' }
$ProjectPython = Get-ProjectPython
if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { throw "Puerto $Port ocupado. Use -Port 8001; no se detendrá el proceso existente." }
if ($Build) { Invoke-Checked { npm.cmd --prefix frontend run build } }
if (!(Test-Path frontend/dist/frontend/browser/index.html)) { throw 'Compile primero: npm.cmd --prefix frontend run build' }
New-Item -ItemType Directory -Force .runtime | Out-Null
$RecordFile = if ($Environment -eq 'functional') { '.runtime/server-functional.json' } else { '.runtime/server.json' }
if (Test-Path $RecordFile) { throw "Existe registro de servidor $Environment. Ejecute stop.ps1 -Environment $Environment antes de iniciar otro." }
$env:PUBLIC_BASE_URL = "http://localhost:$Port"
$BackendPath = Join-Path $ProjectRoot 'backend'
$Arguments = if ($Environment -eq 'functional') { @(('"'+(Join-Path $ProjectRoot 'scripts/functional.py')+'"'),'--port',"$Port") } else { @('-m','uvicorn','app.main:app','--app-dir',('"'+$BackendPath+'"'),'--host','127.0.0.1','--port',"$Port",'--no-proxy-headers') }
$Server = Start-Process -FilePath $ProjectPython -ArgumentList $Arguments -WorkingDirectory $ProjectRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput ".runtime/server-$Environment.out.log" -RedirectStandardError ".runtime/server-$Environment.err.log"
@{pid=$Server.Id;started=$Server.StartTime.ToUniversalTime().ToString('o');backend=$BackendPath;executable=$ProjectPython;port=$Port;environment=$Environment} | ConvertTo-Json | Set-Content $RecordFile
Write-Host "Voluntia-Lite: http://localhost:$Port | Swagger: http://localhost:$Port/docs"
