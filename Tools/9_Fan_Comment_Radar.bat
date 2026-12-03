@echo off
setlocal
title ACE Tool 9 - Own-Page [HOT <1h!] Fan Comment Radar
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_comment_radar.py" --interactive
echo.
pause
