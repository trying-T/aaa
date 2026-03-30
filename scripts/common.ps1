Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$script:ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSCommandPath)
$script:RuntimeRoot = Join-Path $script:ProjectRoot ".runtime"
$script:CacheRoot = Join-Path $script:ProjectRoot ".cache"
$script:PythonVersion = "3.13.5"
$script:NodeVersion = "22.22.2"
$script:IsArm64 = $env:PROCESSOR_ARCHITECTURE -eq "ARM64" -or $env:PROCESSOR_ARCHITEW6432 -eq "ARM64"
$script:PythonArch = if ($script:IsArm64) { "arm64" } else { "amd64" }
$script:NodeArch = if ($script:IsArm64) { "arm64" } else { "x64" }
$script:PythonUrl = "https://www.python.org/ftp/python/$($script:PythonVersion)/python-$($script:PythonVersion)-embed-$($script:PythonArch).zip"
$script:NodeUrl = "https://nodejs.org/dist/v$($script:NodeVersion)/node-v$($script:NodeVersion)-win-$($script:NodeArch).zip"
$script:GetPipUrl = "https://bootstrap.pypa.io/get-pip.py"
$script:PythonDir = Join-Path $script:RuntimeRoot "python"
$script:NodeDir = Join-Path $script:RuntimeRoot "node"
$script:PythonExe = Join-Path $script:PythonDir "python.exe"
$script:NodeExe = Join-Path $script:NodeDir "node.exe"
$script:NpmCmd = Join-Path $script:NodeDir "npm.cmd"
$script:PipCacheDir = Join-Path $script:CacheRoot "pip"
$script:NpmCacheDir = Join-Path $script:CacheRoot "npm"

function Ensure-Directory {
    param([string]$Path)

    if (-not (Test-Path -LiteralPath $Path)) {
        New-Item -ItemType Directory -Force -Path $Path | Out-Null
    }
}

function Invoke-FileDownload {
    param(
        [string]$Url,
        [string]$Destination
    )

    Ensure-Directory (Split-Path -Parent $Destination)
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

    try {
        Invoke-WebRequest -Uri $Url -OutFile $Destination -UseBasicParsing
        return
    } catch {
        Write-Host "Invoke-WebRequest 下载失败，尝试 WebClient..."
    }

    try {
        $client = New-Object System.Net.WebClient
        $client.DownloadFile($Url, $Destination)
        $client.Dispose()
        return
    } catch {
        Write-Host "WebClient 下载失败，尝试 BITS..."
    }

    Start-BitsTransfer -Source $Url -Destination $Destination
}

function Ensure-PortablePython {
    if (Test-Path -LiteralPath $script:PythonExe) {
        return
    }

    $archivePath = Join-Path $script:CacheRoot "python-embed.zip"
    $getPipPath = Join-Path $script:CacheRoot "get-pip.py"

    Write-Host "== 下载便携版 Python =="
    Invoke-FileDownload -Url $script:PythonUrl -Destination $archivePath

    if (Test-Path -LiteralPath $script:PythonDir) {
        Remove-Item -LiteralPath $script:PythonDir -Recurse -Force
    }
    Ensure-Directory $script:PythonDir
    Expand-Archive -Path $archivePath -DestinationPath $script:PythonDir -Force

    Ensure-Directory (Join-Path $script:PythonDir "Lib")
    Ensure-Directory (Join-Path $script:PythonDir "Lib\\site-packages")

    $pthFile = Get-ChildItem -LiteralPath $script:PythonDir -Filter "python*._pth" | Select-Object -First 1
    if (-not $pthFile) {
        throw "未找到 Python embeddable 的 ._pth 配置文件。"
    }

    $pthContent = Get-Content -LiteralPath $pthFile.FullName
    $pthContent = $pthContent | ForEach-Object {
        if ($_ -match "^\s*#import site\s*$") { "import site" } else { $_ }
    }
    if (-not ($pthContent -contains "Lib\\site-packages")) {
        $pthContent += "Lib\\site-packages"
    }
    Set-Content -LiteralPath $pthFile.FullName -Value $pthContent -Encoding ASCII

    Write-Host "== 安装 pip =="
    Invoke-FileDownload -Url $script:GetPipUrl -Destination $getPipPath
    & $script:PythonExe $getPipPath --no-warn-script-location
}

function Ensure-PortableNode {
    if (Test-Path -LiteralPath $script:NodeExe) {
        return
    }

    $archivePath = Join-Path $script:CacheRoot "node.zip"
    $extractPath = Join-Path $script:CacheRoot "node-extract"

    Write-Host "== 下载便携版 Node.js =="
    Invoke-FileDownload -Url $script:NodeUrl -Destination $archivePath

    if (Test-Path -LiteralPath $extractPath) {
        Remove-Item -LiteralPath $extractPath -Recurse -Force
    }
    if (Test-Path -LiteralPath $script:NodeDir) {
        Remove-Item -LiteralPath $script:NodeDir -Recurse -Force
    }

    Ensure-Directory $extractPath
    Expand-Archive -Path $archivePath -DestinationPath $extractPath -Force
    $nodeFolder = Get-ChildItem -LiteralPath $extractPath -Directory | Select-Object -First 1
    if (-not $nodeFolder) {
        throw "未找到 Node.js 解压目录。"
    }
    Move-Item -LiteralPath $nodeFolder.FullName -Destination $script:NodeDir
    Remove-Item -LiteralPath $extractPath -Recurse -Force
}

function Install-PythonDependencies {
    Ensure-Directory $script:PipCacheDir
    $env:PIP_CACHE_DIR = $script:PipCacheDir

    Write-Host "== 安装 Python 依赖 =="
    & $script:PythonExe -m pip install --disable-pip-version-check --no-warn-script-location -r (Join-Path $script:ProjectRoot "requirements.txt")
}

function Install-FrontendDependencies {
    Ensure-Directory $script:NpmCacheDir
    $env:npm_config_cache = $script:NpmCacheDir

    Write-Host "== 安装前端依赖 =="
    Push-Location (Join-Path $script:ProjectRoot "frontend")
    try {
        & $script:NpmCmd install
    } finally {
        Pop-Location
    }
}

function Build-Frontend {
    Ensure-Directory $script:NpmCacheDir
    $env:npm_config_cache = $script:NpmCacheDir

    Write-Host "== 构建前端页面 =="
    Push-Location (Join-Path $script:ProjectRoot "frontend")
    try {
        & $script:NpmCmd run build
    } finally {
        Pop-Location
    }
}

function Sync-FrontendToDjango {
    $templateDir = Join-Path $script:ProjectRoot "backend\\webapp\\templates"
    $staticDir = Join-Path $script:ProjectRoot "backend\\webapp\\static"
    $distDir = Join-Path $script:ProjectRoot "frontend\\dist"

    Write-Host "== 同步前端产物到 Django =="
    if (Test-Path -LiteralPath $templateDir) {
        Remove-Item -LiteralPath $templateDir -Recurse -Force
    }
    if (Test-Path -LiteralPath $staticDir) {
        Remove-Item -LiteralPath $staticDir -Recurse -Force
    }

    Ensure-Directory $templateDir
    Ensure-Directory $staticDir

    Copy-Item (Join-Path $distDir "index.html") (Join-Path $templateDir "index.html")
    Get-ChildItem -LiteralPath $distDir | Where-Object { $_.Name -ne "index.html" } | ForEach-Object {
        Copy-Item $_.FullName (Join-Path $staticDir $_.Name) -Recurse
    }
}

function Migrate-Database {
    Write-Host "== 初始化数据库 =="
    Push-Location $script:ProjectRoot
    try {
        & $script:PythonExe "backend\\manage.py" migrate --noinput
    } finally {
        Pop-Location
    }
}

function Start-ApplicationServer {
    Push-Location $script:ProjectRoot
    try {
        Start-Process "http://127.0.0.1:8000"
        & $script:PythonExe "backend\\manage.py" runserver 127.0.0.1:8000
    } finally {
        Pop-Location
    }
}
