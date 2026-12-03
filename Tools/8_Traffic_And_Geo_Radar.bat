@echo off
setlocal
title ACE Tool 8 - Live Traffic, Goal Bars & Geo Country Radar
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_traffic_radar.py"
if exist "reports\TRAFFIC_REPORT.txt" start "" notepad "reports\TRAFFIC_REPORT.txt"
echo.
pause
