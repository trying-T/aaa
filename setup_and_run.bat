@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

set "PS_EXE=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"

echo [INFO] Installing runtime dependencies and starting project...
"%PS_EXE%" -NoProfile -ExecutionPolicy Bypass -File ".\scripts\setup_and_run.ps1"
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Setup or start failed. Exit code: %EXIT_CODE%
)

echo.
pause
endlocal
