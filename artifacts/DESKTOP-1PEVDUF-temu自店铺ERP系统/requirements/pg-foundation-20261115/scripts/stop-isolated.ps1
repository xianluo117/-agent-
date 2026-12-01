$ErrorActionPreference='Stop'
$bin='D:\Program Files\PostgreSQL\18\bin'
$data='D:\Code\temuproductanlay-pg-foundation-20261115\data\temp\pgexec-20261115-attempt-02'
# Fixed, task-owned path only. Never use service commands or another PGDATA.
& "$bin\pg_ctl.exe" -D $data -m fast -w stop
if($LASTEXITCODE -ne 0){throw 'Task instance stop failed'}
if(Get-NetTCPConnection -LocalPort 55439 -State Listen -ErrorAction SilentlyContinue){throw 'Port still listening'}
