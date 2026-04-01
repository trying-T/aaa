. "$PSScriptRoot\\common.ps1"

if (-not (Test-Path -LiteralPath $script:PythonExe)) {
    throw "Local Python runtime was not found. Please run setup_and_run.bat first."
}

$templatePath = Join-Path $script:ProjectRoot "backend\\webapp\\templates\\index.html"
if (-not (Test-Path -LiteralPath $templatePath)) {
    throw "Frontend build output was not found. Please run setup_and_run.bat first."
}

Migrate-Database
Start-ApplicationServer
