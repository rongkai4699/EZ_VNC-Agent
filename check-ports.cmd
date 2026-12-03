@echo off
powershell.exe -NoProfile -Command "Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -in 5901,18080,18081 } | ForEach-Object { $owner = Get-Process -Id $_.OwningProcess; [pscustomobject]@{Port=$_.LocalPort; PID=$owner.Id; Process=$owner.ProcessName; Path=$owner.Path} } | Format-List"
pause
