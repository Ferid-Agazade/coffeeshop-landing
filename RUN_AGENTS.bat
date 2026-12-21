@echo off
cd /d "%~dp0"
set PYTHONUTF8=1

:: Check if port 8787 is already LISTENING
netstat -ano | findstr ":8787 " | findstr "LISTENING" >nul
if %errorlevel%==0 (
    :: Port already in use - just open browser, don't start another instance
    start "" http://127.0.0.1:8787
    exit /b 0
)

:: Start web panel with UTF-8 and redirect logs to web_panel.log
start "" pythonw.exe -X utf8 web_panel.py > logs\web_panel.log 2>&1
timeout /t 2 >nul
start "" http://127.0.0.1:8787
:: Auto-kill after 30 minutes if still running
timeout /t 1800 >nul
taskkill /f /im pythonw.exe >nul
