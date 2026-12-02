param([ValidateSet('local','functional')][string]$Environment = 'local')
. "$PSScriptRoot/common.ps1"
$RecordFile = if ($Environment -eq 'functional') { '.runtime/server-functional.json' } else { '.runtime/server.json' }
if (!(Test-Path $RecordFile)) { Write-Host 'No hay servidor registrado.'; return }
$Record = Get-Content $RecordFile -Raw | ConvertFrom-Json
$Server = Get-Process -Id $Record.pid -ErrorAction SilentlyContinue
if ($Server) {
    $ExpectedTime = [datetime]::Parse($Record.started).ToUniversalTime()
    $ExpectedExecutable = Get-ProjectPython
    if ($Record.executable) { $ExpectedExecutable = $Record.executable }
    if ([math]::Abs(($Server.StartTime.ToUniversalTime()-$ExpectedTime).TotalSeconds) -gt 0.01 -or $Server.Path -ne $ExpectedExecutable -or $Record.backend -ne (Join-Path $ProjectRoot 'backend')) { throw 'El PID no coincide con el servidor propio. No se detuvo ningún proceso.' }
    Stop-Process -Id $Server.Id
}
Remove-Item -LiteralPath $RecordFile
Write-Host 'Servidor propio detenido. PostgreSQL conserva sus datos.'
