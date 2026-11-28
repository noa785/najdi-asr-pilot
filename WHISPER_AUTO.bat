@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Saudi ASR Pilot Study - Whisper auto language

set PY=python
%PY% --version >nul 2>&1 || set PY=py

echo Running Whisper turbo on the Arabic-English clips, language detected automatically...
echo.
%PY% run_asr.py whisper --model turbo --lang auto --only C_ --out whisper_auto.csv

echo.
echo ============================================
echo   Done. Send this file:
echo   results\whisper_auto.csv
echo ============================================
start "" "%~dp0results"
pause
