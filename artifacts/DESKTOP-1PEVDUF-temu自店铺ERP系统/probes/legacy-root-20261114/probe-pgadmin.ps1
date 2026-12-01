$roots=@('C:\Users\ED\AppData\Roaming\pgAdmin','C:\Users\ED\AppData\Local\pgAdmin','C:\Users\ED\AppData\Roaming\postgresql')
foreach($r in $roots){ if(Test-Path $r){ Write-Output ('ROOT='+$r); Get-ChildItem $r -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 80 -ExpandProperty FullName } }
