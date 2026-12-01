$s=Get-Service -Name postgresql-x64-18
$s | Select-Object Status,StartType,Name
netstat -ano | Select-String ':5432'
