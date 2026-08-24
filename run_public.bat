@echo off
title MommyCare AI Assistant
echo Starting MommyCare AI Assistant...
start "MommyCare Server" python app.py
timeout /t 3 /nobreak >nul
echo Starting Public Link...
.\cloudflared.exe tunnel --url http://127.0.0.1:5000
pause
