$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Windows.Forms
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$dialog = New-Object System.Windows.Forms.OpenFileDialog
$dialog.Title = "Selecciona el CSV exportado desde la consola Fede B-2026"
$dialog.Filter = "Archivos CSV (*.csv)|*.csv|Todos los archivos (*.*)|*.*"
$dialog.InitialDirectory = Join-Path $repoRoot "reports"
$dialog.Multiselect = $false
$dialog.CheckFileExists = $true
$result = $dialog.ShowDialog()
if ($result -ne [System.Windows.Forms.DialogResult]::OK) {
    Write-Host "Validacion incremental cancelada. No se modifico ningun archivo."
    exit 2
}
$validator = Join-Path $repoRoot "fede_b2026_incremental_review.py"
$output = Join-Path $PSScriptRoot "reports\fede_b2026_incremental_review_status.json"
& py -3 $validator --csv $dialog.FileName --output $output
$exitCode = $LASTEXITCODE
if ($exitCode -eq 0) {
    Write-Host "Revision incremental guardada. El backtest completo y el replay numerico siguen bloqueados."
} else {
    Write-Host "La revision incremental contiene errores. Revisa el JSON generado."
}
exit $exitCode
