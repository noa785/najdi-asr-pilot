@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Saudi ASR Pilot Study - Whisper turbo

set PY=python
%PY% --version >nul 2>&1 || set PY=py

if exist "results\whisper.csv" del "results\whisper.csv"

echo Running Whisper large-v3-turbo (faster version of large-v3)...
echo The model downloads once (about 1.6 GB), then transcription starts.
echo.
%PY% run_asr.py whisper --model turbo

echo.
echo ============================================
echo   Done. Send these two files:
echo   results\humain.csv
echo   results\whisper.csv
echo ============================================
start "" "%~dp0results"
pause
