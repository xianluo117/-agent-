$log=(Get-ChildItem 'D:\Program Files\PostgreSQL\18\data\log' -File | Sort-Object LastWriteTime -Descending | Select-Object -First 1).FullName
Write-Output ('LOG='+$log)
Get-Content $log | Select-Object -Last 100
