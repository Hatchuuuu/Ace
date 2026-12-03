@echo off
setlocal
title ACE Tool 3 - Viral Winner Deconstructor & A/B Hook Lab
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo ====================================================================
echo   ACE VIRAL DECONSTRUCTOR & A/B HOOK-COVER LAB
echo ====================================================================
echo   1. Deconstruct a Viral Video -> 3 Original Spin-Offs
echo   2. Generate 3 A/B Hook + Cover Variants for My Topic
echo   3. Audit Live Underperformers -> 1-Line Cover Swap Advisor (Mode 3)
echo.
set /p "CH=Pick 1, 2, or 3 [1]: "
if "%CH%"=="" set "CH=1"

if "%CH%"=="2" (
    set /p "TOPIC=Enter your video topic: "
    "%PY%" "skills\ace-social-manager\scripts\ace_ab_lab.py" --topic "%TOPIC%"
    if exist "reports\AB_HOOK_COVER_VARIANTS.txt" start "" notepad "reports\AB_HOOK_COVER_VARIANTS.txt"
) else if "%CH%"=="3" (
    "%PY%" "skills\ace-social-manager\scripts\ace_ab_lab.py" --audit-live
) else (
    set /p "SAMPLE=Paste the viral title, hook, or line you spotted: "
    "%PY%" "skills\ace-social-manager\scripts\ace_deconstructor.py" --input "%SAMPLE%" --save-to-brain
    if exist "reports\DECONSTRUCTED_SPINOFFS.txt" start "" notepad "reports\DECONSTRUCTED_SPINOFFS.txt"
)
echo.
pause
