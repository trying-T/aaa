. "$PSScriptRoot\\common.ps1"

Ensure-Directory $script:RuntimeRoot
Ensure-Directory $script:CacheRoot

Ensure-PortablePython
Ensure-PortableNode
Install-PythonDependencies
Install-FrontendDependencies
Build-Frontend
Sync-FrontendToDjango
Migrate-Database

Write-Host ""
Write-Host "环境安装完成。之后可以直接双击 run_app.bat 启动系统。"
