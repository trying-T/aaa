@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

set "PS_EXE=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"

echo [INFO] Installing project runtime dependencies...
"%PS_EXE%" -NoProfile -ExecutionPolicy Bypass -File ".\scripts\install_project.ps1"
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Install failed. Exit code: %EXIT_CODE%
)

echo.
pause
endlocal
