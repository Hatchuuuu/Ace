@echo off
setlocal
title ACE - Complete-Beginner Setup Wizard
cd /d "%~dp0"

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\setup_ace.py"
echo.
pause
