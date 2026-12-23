@echo off
title StudyAI - Personalized Learning Platform
cd /d "%~dp0"

set "PY_EXE="
if exist "%USERPROFILE%\anaconda3\python.exe" set "PY_EXE=%USERPROFILE%\anaconda3\python.exe"
if not defined PY_EXE (
    where python >nul 2>nul && set "PY_EXE=python"
)
if not defined PY_EXE (
    echo [ERROR] Python 3 was not found. Please install Python 3.10+ and try again.
    pause
    exit /b 1
)

echo Starting StudyAI with: %PY_EXE%
start "" "http://127.0.0.1:8080"
"%PY_EXE%" server.py
pause
