@echo off
setlocal
title ACE Tool 7 - Prime-Time Public Reels Auto-Scheduler
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo [Step 1] Previewing schedule in Target TZ and your Local TZ (Dry-Run)...
"%PY%" "skills\ace-social-manager\scripts\ace_scheduler.py"
echo.
set /p "GO=Type YES to live-schedule via Zernio (or press Enter to keep preview + MBS sheet): "
if /I "%GO%"=="YES" (
    "%PY%" "skills\ace-social-manager\scripts\ace_scheduler.py" --execute
) else (
    if exist "reports\META_BUSINESS_SUITE_QUEUE.txt" start "" notepad "reports\META_BUSINESS_SUITE_QUEUE.txt"
)
echo.
pause
