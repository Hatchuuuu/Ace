@echo off
setlocal
title ACE Tool 1 - Viral Idea Lab & 7-Day Content Calendar
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo ====================================================================
echo   ACE VIRAL IDEA LAB (0 AI TOKENS - WORKS WITH NO PAGE CONNECTED!)
echo ====================================================================
echo   1. Generate 7-Day Content Calendar + 10-Min Warmup Checklist
echo   2. Score My Own Video Idea (0-100 Viral Scorecard)
echo   3. Browse Profitable Beginner Niche Blueprints
echo.
set /p "CH=Pick 1, 2, or 3 [1]: "
if "%CH%"=="" set "CH=1"

if "%CH%"=="2" (
    set /p "IDEA=Type your video idea: "
    "%PY%" "skills\ace-social-manager\scripts\ace_idea_lab.py" --score "%IDEA%"
) else if "%CH%"=="3" (
    "%PY%" "skills\ace-social-manager\scripts\ace_idea_lab.py" --niches
) else (
    "%PY%" "skills\ace-social-manager\scripts\ace_idea_lab.py" --calendar
    if exist "reports\CONTENT_PLAN.txt" start "" notepad "reports\CONTENT_PLAN.txt"
)
echo.
pause

