@echo off
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0Projects\publish_project_catalogue.ps1" %*
if errorlevel 1 (
    echo Project catalogue update failed. Check the error above.
    pause
    exit /b 1
)
pause
