@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Saudi ASR Pilot Study

echo ============================================
echo   Saudi ASR Pilot Study: HUMAIN vs Whisper
echo ============================================
echo.

set PY=python
%PY% --version >nul 2>&1 || set PY=py
%PY% --version >nul 2>&1 || (
  echo Python is not installed. Install it from python.org, tick "Add to PATH", then run this file again.
  pause
  exit /b
)

echo [1/4] Installing libraries (first time only, may take a few minutes)...
%PY% -m pip install --quiet --upgrade humain-voice openai-whisper numpy
if errorlevel 1 (
  echo Install failed. Take a photo of this window and send it.
  pause
  exit /b
)

echo.
echo [2/4] HUMAIN Voice account details
echo Copy your API key from console.voice.humain.com/dashboard
echo.
set API_PATH=/socket.io
set API_URL=https://api.voice.humain.com
set /p API_KEY=Paste your API key, then press Enter:
cls

echo [3/4] Sending the clips to HUMAIN Voice...
%PY% run_asr.py humain
set API_KEY=

echo.
echo [4/4] Running Whisper on this computer (the slow part, leave the window open)...
%PY% run_asr.py whisper

echo.
echo ============================================
echo   Done. Send these two files:
echo   results\humain.csv
echo   results\whisper.csv
echo ============================================
start "" "%~dp0results"
pause
