@echo off
setlocal
title ACE Tool 11 - Weekly Executive CEO Report Card & Monetization ETA
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_weekly_ceo.py"
if exist "reports\WEEKLY_CEO_REPORT.txt" start "" notepad "reports\WEEKLY_CEO_REPORT.txt"
echo.
pause
