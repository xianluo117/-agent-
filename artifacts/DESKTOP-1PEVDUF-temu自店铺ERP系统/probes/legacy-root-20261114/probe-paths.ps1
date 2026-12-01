$root='D:\Program Files\PostgreSQL\18'
Write-Output ('ROOT='+ (Test-Path $root))
Get-ChildItem -Force $root | ForEach-Object { $_.FullName }
Get-ChildItem -Force "$root\data" -ErrorAction SilentlyContinue | Select-Object -First 20 -ExpandProperty FullName
