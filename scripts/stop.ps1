. "$PSScriptRoot/common.ps1"
if (!(Test-Path '.runtime/server.json')) { Write-Host 'No hay servidor registrado.'; return }
$Record = Get-Content .runtime/server.json -Raw | ConvertFrom-Json
$Server = Get-Process -Id $Record.pid -ErrorAction SilentlyContinue
if ($Server) {
    $ExpectedTime = [datetime]::Parse($Record.started).ToUniversalTime()
    $ExpectedExecutable = Get-ProjectPython
    if ($Record.executable) { $ExpectedExecutable = $Record.executable }
    if ([math]::Abs(($Server.StartTime.ToUniversalTime()-$ExpectedTime).TotalSeconds) -gt 0.01 -or $Server.Path -ne $ExpectedExecutable -or $Record.backend -ne (Join-Path $ProjectRoot 'backend')) { throw 'El PID no coincide con el servidor propio. No se detuvo ningún proceso.' }
    Stop-Process -Id $Server.Id
}
Remove-Item -LiteralPath .runtime/server.json
Write-Host 'Servidor propio detenido. PostgreSQL conserva sus datos.'
