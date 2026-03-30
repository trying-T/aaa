. "$PSScriptRoot\\common.ps1"

if (-not (Test-Path -LiteralPath $script:PythonExe)) {
    throw "未找到本地 Python 运行环境，请先双击 setup_and_run.bat。"
}

if (-not (Test-Path -LiteralPath (Join-Path $script:ProjectRoot "backend\\webapp\\templates\\index.html"))) {
    throw "未找到前端构建产物，请先双击 setup_and_run.bat。"
}

Migrate-Database
Start-ApplicationServer
