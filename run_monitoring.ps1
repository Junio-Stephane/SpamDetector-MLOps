python src/monitoring.py
if ($LASTEXITCODE -eq 0) {
    Start-Process .\reports\monitoring_report.html
}
