@echo off
setlocal
title ACE - 1-Click Skill & Environment Installer
cd /d "%~dp0"

set "NO_PAUSE=0"
if /I "%~1"=="--no-pause" set "NO_PAUSE=1"

echo ====================================================================
echo   ACE (Automation Chief Executive) - 1-Click Installer
echo ====================================================================
echo.

where python >nul 2>&1
if errorlevel 1 (
    echo [FIX THIS] Python is not installed yet!
    echo            Download Python 3.11+ from https://www.python.org/downloads/
    echo            IMPORTANT: Check the box "Add Python to PATH" during install!
    echo.
    if "%NO_PAUSE%"=="0" pause
    exit /b 1
)

echo [1/3] Setting up local Python environment (.venv)...
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
)
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" -m pip install --upgrade pip -q
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt -q
    echo       [OK] Python packages installed in .venv!
) else (
    echo       [WARN] Could not create .venv; installing to user Python instead...
    python -m pip install --user -r requirements.txt -q
)

echo.
echo [2/3] Installing 'ace-social-manager' AI Skill (triggers on "run automation")...
set "SKILL_DST=%USERPROFILE%\.agents\skills\ace-social-manager"
if not exist "%USERPROFILE%\.agents\skills" mkdir "%USERPROFILE%\.agents\skills"
xcopy /E /I /Y /Q "%~dp0skills\ace-social-manager" "%SKILL_DST%" >nul
> "%SKILL_DST%\ace_workspace.txt" echo %~dp0
echo       [OK] Installed to: %SKILL_DST%

rem Also sync into Claude Code, Cursor, or Codex skill folders if present on this PC
for %%D in (".claude\skills" ".cursor\skills" ".codex\skills") do (
    if exist "%USERPROFILE%\%%~D" (
        xcopy /E /I /Y /Q "%~dp0skills\ace-social-manager" "%USERPROFILE%\%%~D\ace-social-manager" >nul
        > "%USERPROFILE%\%%~D\ace-social-manager\ace_workspace.txt" echo %~dp0
        echo       [OK] Also synced to: %USERPROFILE%\%%~D\ace-social-manager
    )
)
echo       [OK] Linked workspace: %~dp0

echo.
echo [3/3] Running ACE Setup Doctor...
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" "skills\ace-social-manager\scripts\ace_doctor.py" --offline
) else (
    python "skills\ace-social-manager\scripts\ace_doctor.py" --offline
)

echo.
echo ====================================================================
echo   INSTALL COMPLETE!
echo   You are the Boss. ACE is your Chief Executive.
echo   Open any new AI chat and type:  run automation
echo ====================================================================
if "%NO_PAUSE%"=="0" pause
