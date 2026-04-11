@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul

set "PS_EXE=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"

if not exist ".runtime\python\python.exe" goto need_setup
if not exist "backend\webapp\templates\index.html" goto need_setup

echo [INFO] Starting project...
"%PS_EXE%" -NoProfile -ExecutionPolicy Bypass -File ".\scripts\start_app.ps1"
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Project start failed. Exit code: %EXIT_CODE%
    echo [HINT] If this is the first run or frontend assets are missing, use setup_and_run.bat
)
goto end

:need_setup
echo [INFO] Runtime or frontend build output is missing. Running full setup first...
"%PS_EXE%" -NoProfile -ExecutionPolicy Bypass -File ".\scripts\setup_and_run.ps1"
set "EXIT_CODE=%ERRORLEVEL%"
if not "%EXIT_CODE%"=="0" (
    echo.
    echo [ERROR] Setup or start failed. Exit code: %EXIT_CODE%
)

:end
echo.
pause
endlocal
