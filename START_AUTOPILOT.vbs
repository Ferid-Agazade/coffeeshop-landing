' Пульт Агентов 8787 — тихий автозапуск без чёрных окон консоли
' Проверяет и запускает FreeLLMAPI.exe, smart_shield_proxy.py (8089), web_panel.py (8787)
' и открывает http://127.0.0.1:8787 в браузере по умолчанию.

Option Explicit

Dim WshShell, fso, root, python_path, panel_path, proxy_path, candidate, i

root = "C:\Users\Fuad\Desktop\Coffeeshop landing"

Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

' Найти python
python_path = WshShell.ExpandEnvironmentStrings("%ProgramFiles%\Python312\python.exe")
If Not fso.FileExists(python_path) Then
    python_path = "python.exe"
End If

panel_path = root & "\web_panel.py"
proxy_path = root & "\scripts\smart_shield_proxy.py"

' 1. Попробовать запустить FreeLLMAPI.exe (если есть на диске)
Dim fllmapi_candidates(4)
fllmapi_candidates(0) = root & "\FreeLLMAPI.exe"
fllmapi_candidates(1) = WshShell.ExpandEnvironmentStrings("%ProgramFiles%\FreeLLMAPI\FreeLLMAPI.exe")
fllmapi_candidates(2) = WshShell.ExpandEnvironmentStrings("%ProgramFiles(x86)%\FreeLLMAPI\FreeLLMAPI.exe")
fllmapi_candidates(3) = WshShell.ExpandEnvironmentStrings("%LOCALAPPDATA%\Programs\FreeLLMAPI\FreeLLMAPI.exe")
fllmapi_candidates(4) = WshShell.ExpandEnvironmentStrings("%USERPROFILE%\Desktop\FreeLLMAPI.exe")

For i = 0 To UBound(fllmapi_candidates)
    candidate = fllmapi_candidates(i)
    If fso.FileExists(candidate) Then
        WshShell.Run """" & candidate & """", 0, False
        Exit For
    End If
Next

' 2. Запустить smart_shield_proxy.py (порт 8089)
If fso.FileExists(proxy_path) Then
    WshShell.Run """" & python_path & """ """ & proxy_path & """", 0, False
End If

WScript.Sleep 4000

' 3. Запустить web_panel.py (порт 8787)
If fso.FileExists(panel_path) Then
    WshShell.Run """" & python_path & """ """ & panel_path & """", 0, False
End If

WScript.Sleep 3000

' 4. Открыть браузер на http://127.0.0.1:8787
WshShell.Run "http://127.0.0.1:8787", 1, False
