@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\scripts\install_project.ps1"
pause
