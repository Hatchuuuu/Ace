@echo off
setlocal
title ACE Tool 6 - Real-Video-Frame 9:16 Cover Maker (0 Tokens)
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_cover_maker.py"
echo.
pause
