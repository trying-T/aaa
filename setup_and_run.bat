@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File ".\scripts\setup_and_run.ps1"
pause
