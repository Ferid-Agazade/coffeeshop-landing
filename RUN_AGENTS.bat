@echo off
cd /d "%~dp0"
set PYTHONUTF8=1
netstat -ano | findstr ":8787 " | findstr "LISTENING" >nul
if %errorlevel%==0 (
    start "" http://127.0.0.1:8787
    exit /b 0
)
start "" pythonw.exe -X utf8 web_panel.py
timeout /t 2 >nul
start "" http://127.0.0.1:8787
