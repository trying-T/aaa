. "$PSScriptRoot\\common.ps1"

Ensure-Directory $script:RuntimeRoot
Ensure-Directory $script:CacheRoot

Ensure-PortablePython
Ensure-PortableNode
Install-PythonDependencies
Install-FrontendDependencies
Install-ReactWidgetsDependencies
Build-Frontend
Sync-FrontendToDjango
Migrate-Database

Write-Host ""
Write-Host "Environment setup complete. You can now double-click run_app.bat to start."
