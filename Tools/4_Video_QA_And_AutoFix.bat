@echo off
setlocal
title ACE Tool 4 - Pre-Upload Video QA & Auto-Fix Gate (0 Tokens)
cd /d "%~dp0.."

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

echo ====================================================================
echo   ACE PRE-UPLOAD VIDEO QA & RETENTION GATE (FFMPEG + 0 AI TOKENS)
echo ====================================================================
"%PY%" "skills\ace-social-manager\scripts\ace_video_qa.py"
echo.
set /p "FIX=Type YES to run --auto-fix (trims dead 0-2s silence & normalizes loudness): "
if /I "%FIX%"=="YES" (
    "%PY%" "skills\ace-social-manager\scripts\ace_video_qa.py" --auto-fix
)
echo.
pause
