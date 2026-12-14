$ErrorActionPreference = "Stop"
$target = Join-Path $PSScriptRoot "scripts\windows\VALIDAR_REVISION_FEDE_B2026_INCREMENTAL.ps1"
& $target @args
$exitCode = $LASTEXITCODE
if ($null -eq $exitCode) { $exitCode = 0 }
exit $exitCode
