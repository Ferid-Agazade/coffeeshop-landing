$action = New-ScheduledTaskAction -Execute "python" -Argument "`"C:\Users\Fuad\Desktop\Coffeeshop landing\scripts\daily_video_autopilot.py`""
$trigger = New-ScheduledTaskTrigger -Daily -At 10:00AM
Register-ScheduledTask -TaskName "EmberBloom_Daily_Reels" -Action $action -Trigger $trigger -Force
Write-Host "Ежедневная автоотправка роликов в 10:00 успешно настроена!" -ForegroundColor Green
