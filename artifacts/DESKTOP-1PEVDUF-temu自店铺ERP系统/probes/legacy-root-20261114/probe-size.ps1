$root='D:\Program Files\PostgreSQL\18\data'
Get-ChildItem $root -Force | ForEach-Object { $sum=(Get-ChildItem $_.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum; [pscustomobject]@{Name=$_.Name;Bytes=[int64]$sum} } | Sort-Object Bytes -Descending | Select-Object -First 15
