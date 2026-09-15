@echo off
setlocal
if not exist "%~dp0TimeSheet.exe" (
    echo TimeSheet.exe is missing from this folder. Contact support.
    pause
    exit /b 1
)
echo Save your work and quit any running TimeSheet app before upgrading.
echo The app will offer to install itself and create local shortcuts.
echo No Python installation is needed.
pause
start "" "%~dp0TimeSheet.exe"
