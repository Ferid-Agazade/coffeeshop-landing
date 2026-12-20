@echo off
chcp 65001 >nul
cd /d "C:\Users\Fuad\Desktop\Coffeeshop landing"

powershell -NoProfile -Command "if (-not (Get-NetTCPConnection -LocalPort 8787 -ErrorAction SilentlyContinue)) { Start-Process -FilePath 'python' -ArgumentList 'master_panel.py' -WorkingDirectory 'C:\Users\Fuad\Desktop\Coffeeshop landing' -WindowStyle Hidden }"
timeout /t 2 /nobreak >nul

if exist "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" (
    start "" "%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe" --app=http://127.0.0.1:8787
) else if exist "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" (
    start "" "%ProgramFiles%\Microsoft\Edge\Application\msedge.exe" --app=http://127.0.0.1:8787
) else if exist "%ProgramFiles%\Google\Chrome\Application\chrome.exe" (
    start "" "%ProgramFiles%\Google\Chrome\Application\chrome.exe" --app=http://127.0.0.1:8787
) else (
    start "" "http://127.0.0.1:8787"
)