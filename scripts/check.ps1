. "$PSScriptRoot/common.ps1"
$ProjectPython = Get-ProjectPython
Invoke-Checked { & $ProjectPython scripts/run_test.py }
Invoke-Checked { npm.cmd --prefix frontend test -- --watch=false }
Invoke-Checked { npm.cmd --prefix frontend run build }
Write-Host 'Verificación finalizada.'
