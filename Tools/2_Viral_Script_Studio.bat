@echo off
setlocal
title ACE Tool 2 - Second-by-Second Viral Script & Shot Studio
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo ====================================================================
echo   ACE VIRAL SCRIPT & SHOT STUDIO (WORKS WITH NO PAGE CONNECTED!)
echo ====================================================================
set /p "TOPIC=Enter your video topic: "
set /p "EP=Episode code [EP01]: "
if "%EP%"=="" set "EP=EP01"

"%PY%" "skills\ace-social-manager\scripts\ace_script_studio.py" --topic "%TOPIC%" --episode "%EP%"
echo.
pause
