$log='D:\Program Files\PostgreSQL\18\data\log'
Get-ChildItem $log -File -ErrorAction SilentlyContinue | Sort-Object LastWriteTime -Descending | Select-Object -First 5 | ForEach-Object {
  Write-Output ('LOG='+$_.FullName)
  Select-String -Path $_.FullName -Pattern 'database|connection|FATAL|user=' -SimpleMatch -ErrorAction SilentlyContinue | Select-Object -Last 20 | ForEach-Object { $_.Line }
}
