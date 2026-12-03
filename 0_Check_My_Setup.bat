@echo off
setlocal
title ACE - Setup Doctor (Health Check)
cd /d "%~dp0"

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_doctor.py"
echo.
pause
