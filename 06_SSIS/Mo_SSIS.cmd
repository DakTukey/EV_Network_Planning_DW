@echo off
powershell.exe -NoProfile -File "%~dp0Open-SSIS.ps1"
if errorlevel 1 (
    pause
    exit /b 1
)
