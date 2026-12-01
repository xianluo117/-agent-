$paths=@('C:\Users\ED\AppData\Roaming\postgresql\pgpass.conf','C:\Users\ED\AppData\Roaming\postgresql','.pgpass','D:\Code\temuproductanlay')
foreach($p in $paths){ Write-Output ("PATH="+$p+" EXISTS="+(Test-Path $p)); if(Test-Path $p -PathType Leaf){ Get-Item $p | Select-Object FullName,Length,LastWriteTime } }
Get-ChildItem Env: | Where-Object { $_.Name -match 'PG|TEMU|DATABASE|DB_' } | ForEach-Object { $_.Name+'=<set>' }
Get-CimInstance Win32_Process | Where-Object { $_.Name -match 'node|python|java|dotnet|postgres' } | Select-Object Name,ProcessId,CommandLine
