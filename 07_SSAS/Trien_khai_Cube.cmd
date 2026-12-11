@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Start-EVPlanningCube.ps1"
if errorlevel 1 (
  echo Deployment did not complete.
  pause
  exit /b 1
)
pause
