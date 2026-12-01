$roots=@('D:\Code','C:\Users\ED')
foreach($r in $roots){ Get-ChildItem $r -Recurse -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^\.env($|\.)|appsettings.*\.json$|config.*\.(json|yaml|yml|ini)$|package\.json$|docker-compose.*\.ya?ml$' } | Select-Object -First 200 -ExpandProperty FullName }
