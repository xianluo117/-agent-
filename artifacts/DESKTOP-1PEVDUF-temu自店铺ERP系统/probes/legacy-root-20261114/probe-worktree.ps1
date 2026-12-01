Get-Process psql -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
Set-Location 'D:\Code\temuproductanlay'
Write-Output ('GIT='+ (git rev-parse --show-toplevel 2>$null))
git status --short
$files=git ls-files
Write-Output ('FILES='+$files.Count)
$files | Select-Object -First 80
