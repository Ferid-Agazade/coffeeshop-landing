Set WshShell = CreateObject("WScript.Shell")
desktop = WshShell.SpecialFolders("Desktop")
startup = WshShell.SpecialFolders("Startup")
set shortcut = WshShell.CreateShortcut(desc "\Пульт Агентов 8787.lnk")
shortcut.TargetPath = "C:\Users\Fuad\Desktop\Coffeeshop landing\START_AUTOPILOT.vbs"
shortcut.WorkingDirectory = "C:\Users\Fuad\Desktop\Coffeeshop landing"
shortcut.Description = "Пульт агентов — веб-пульт 127.0.0.1:8787"
shortcut.Save
set shortcut = WshShell.CreateShortcut(startup "\Пульт Агентов 8787.lnk")
shortcut.TargetPath = "C:\Users\Fuad\Desktop\Coffeeshop landing\START_AUTOPILOT.vbs"
shortcut.WorkingDirectory = "C:\Users\Fuad\Desktop\Coffeeshop landing"
shortcut.Description = "Пульт агентов — автозапуск при включении ПК"
shortcut.Save
WScript.Echo "Ярлыки созданы"
