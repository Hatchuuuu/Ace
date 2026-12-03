@echo off
setlocal
title ACE Tool 5 - Multi-Platform Caption Engine (0 Tokens)
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

"%PY%" "skills\ace-social-manager\scripts\ace_caption_engine.py"
echo.
pause
