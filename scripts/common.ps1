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
    [Net.ServicePointManager]::SecurityProtocol = `
        ([Net.SecurityProtocolType]::Tls12 -bor [Net.SecurityProtocolType]::Tls13)

    try {
        Invoke-WebRequest -Uri $Url -OutFile $Destination -UseBasicParsing
        return
    } catch {
        Write-Host "Invoke-WebRequest failed, trying WebClient..."
    }

    try {
        $client = New-Object System.Net.WebClient
        $client.DownloadFile($Url, $Destination)
        $client.Dispose()
        return
    } catch {
        Write-Host "WebClient failed, trying BITS..."
    }

    $curlExe = Get-Command curl.exe -ErrorAction SilentlyContinue
    if ($curlExe) {
        Write-Host "Trying curl.exe..."
        & $curlExe.Source -L --retry 3 --retry-delay 2 -o $Destination $Url
        if (Test-Path -LiteralPath $Destination) {
            return
        }
    }

    Start-BitsTransfer -Source $Url -Destination $Destination
}

function Ensure-PortablePython {
    if (Test-Path -LiteralPath $script:PythonExe) {
        return
    }

    $archivePath = Join-Path $script:CacheRoot "python-embed.zip"
    $getPipPath = Join-Path $script:CacheRoot "get-pip.py"

    Write-Host "== Download portable Python =="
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
        throw "Could not find Python embeddable ._pth file."
    }

    $pthContent = Get-Content -LiteralPath $pthFile.FullName
    $pthContent = $pthContent | ForEach-Object {
        if ($_ -match "^\s*#import site\s*$") { "import site" } else { $_ }
    }
    if (-not ($pthContent -contains "Lib\\site-packages")) {
        $pthContent += "Lib\\site-packages"
    }
    Set-Content -LiteralPath $pthFile.FullName -Value $pthContent -Encoding ASCII

    Write-Host "== Install pip =="
    Invoke-FileDownload -Url $script:GetPipUrl -Destination $getPipPath
    & $script:PythonExe $getPipPath --no-warn-script-location
}

function Ensure-PortableNode {
    if (Test-Path -LiteralPath $script:NodeExe) {
        return
    }

    $archivePath = Join-Path $script:CacheRoot "node.zip"
    $extractPath = Join-Path $script:CacheRoot "node-extract"

    Write-Host "== Download portable Node.js =="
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
        throw "Could not find extracted Node.js directory."
    }

    Move-Item -LiteralPath $nodeFolder.FullName -Destination $script:NodeDir
    Remove-Item -LiteralPath $extractPath -Recurse -Force
}

function Install-PythonDependencies {
    Ensure-Directory $script:PipCacheDir
    $env:PIP_CACHE_DIR = $script:PipCacheDir

    Write-Host "== Install Python dependencies =="
    & $script:PythonExe -m pip install --disable-pip-version-check --no-warn-script-location -r (Join-Path $script:ProjectRoot "requirements.txt")
    if ($LASTEXITCODE -ne 0) {
        throw "Python dependency install failed."
    }
}

function Install-FrontendDependencies {
    Ensure-Directory $script:NpmCacheDir
    $env:npm_config_cache = $script:NpmCacheDir

    Write-Host "== Install frontend dependencies =="
    Push-Location (Join-Path $script:ProjectRoot "frontend")
    try {
        & $script:NpmCmd install
        if ($LASTEXITCODE -ne 0) {
            throw "Frontend dependency install failed."
        }
    } finally {
        Pop-Location
    }
}

function Install-ReactWidgetsDependencies {
    Ensure-Directory $script:NpmCacheDir
    $env:npm_config_cache = $script:NpmCacheDir

    Write-Host "== Install react-widgets dependencies =="
    Push-Location (Join-Path $script:ProjectRoot "react-widgets")
    try {
        & $script:NpmCmd install
        if ($LASTEXITCODE -ne 0) {
            throw "React-widgets dependency install failed."
        }
    } finally {
        Pop-Location
    }
}

function Build-Frontend {
    Ensure-Directory $script:NpmCacheDir
    $env:npm_config_cache = $script:NpmCacheDir

    Write-Host "== Build frontend =="
    Push-Location (Join-Path $script:ProjectRoot "frontend")
    try {
        & $script:NpmCmd run build
        if ($LASTEXITCODE -ne 0) {
            throw "Frontend build failed."
        }
    } finally {
        Pop-Location
    }
}

function Sync-FrontendToDjango {
    $templateDir = Join-Path $script:ProjectRoot "backend\\webapp\\templates"
    $staticDir = Join-Path $script:ProjectRoot "backend\\webapp\\static"
    $distDir = Join-Path $script:ProjectRoot "frontend\\dist"

    if (-not (Test-Path -LiteralPath $distDir)) {
        throw "Frontend build output not found. Expected frontend\\dist."
    }

    Write-Host "== Sync frontend output to Django =="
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
    Write-Host "== Run database migrations =="
    $backendRoot = Join-Path $script:ProjectRoot "backend"
    Push-Location $backendRoot
    try {
        & $script:PythonExe "manage.py" migrate --noinput
        if ($LASTEXITCODE -ne 0) {
            throw "Database migration failed."
        }
    } finally {
        Pop-Location
    }
}

function Start-ApplicationServer {
    $backendRoot = Join-Path $script:ProjectRoot "backend"
    Push-Location $backendRoot
    try {
        Start-Process "http://127.0.0.1:8000"
        & $script:PythonExe "manage.py" runserver 127.0.0.1:8000
        if ($LASTEXITCODE -ne 0) {
            throw "Application server failed to start."
        }
    } finally {
        Pop-Location
    }
}
