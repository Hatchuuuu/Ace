@echo off
setlocal
title ACE Tool 10 - Self-Learning Brain Memory & Insights Report
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_brain.py" report --save
if exist "reports\ACE_BRAIN_REPORT.txt" start "" notepad "reports\ACE_BRAIN_REPORT.txt"
echo.
pause
