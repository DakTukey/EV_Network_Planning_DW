@echo off
powershell.exe -NoProfile -File "%~dp0Open-EVPlanning.ps1"
if errorlevel 1 pause
