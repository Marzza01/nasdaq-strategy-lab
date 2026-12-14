$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$dialog = New-Object System.Windows.Forms.OpenFileDialog
$dialog.Title = "Selecciona el CSV exportado desde la revision manual Fede B-2026"
$dialog.Filter = "Archivos CSV (*.csv)|*.csv|Todos los archivos (*.*)|*.*"
$dialog.InitialDirectory = Join-Path $repoRoot "reports"
$dialog.Multiselect = $false
$dialog.CheckFileExists = $true
$result = $dialog.ShowDialog()
if ($result -ne [System.Windows.Forms.DialogResult]::OK) {
    Write-Host "Validacion cancelada. No se modifico ningun archivo."
    exit 2
}
$validator = Join-Path $repoRoot "fede_b2026_review_validation.py"
& py -3 $validator $dialog.FileName
$exitCode = $LASTEXITCODE
if ($exitCode -eq 0) {
    Write-Host "La adjudicacion pasa las puertas de evidencia y reglas; esto no demuestra rentabilidad."
} elseif ($exitCode -eq 1) {
    Write-Host "La adjudicacion no esta completa o contiene errores. Revisa el informe anterior."
} else {
    Write-Host "No se pudo ejecutar el validador. Comprueba Python y la ruta del archivo."
}
exit $exitCode
