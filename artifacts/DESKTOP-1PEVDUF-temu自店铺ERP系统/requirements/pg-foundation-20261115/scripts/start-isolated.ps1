$ErrorActionPreference='Stop'
$root='D:\Code\temuproductanlay-pg-foundation-20261115'
$bin='D:\Program Files\PostgreSQL\18\bin'
$data="$root\data\temp\pgexec-20261115-attempt-02"
$logs="$root\artifacts\requirements\pg-foundation-20261115\logs"
$port=55439
if(Test-Path $data){throw 'Refuse existing data directory'}
if(Get-NetTCPConnection -LocalPort $port -ErrorAction SilentlyContinue){throw 'Port occupied'}
"host=$env:COMPUTERNAME project=temu自店铺ERP系统 requirement=pg-foundation-20261115 port=$port preflight=free data=$data" | Out-File -Encoding utf8 "$logs\instance.txt"
& "$bin\initdb.exe" -D $data -U foundation_test --auth=trust --encoding=UTF8 --locale=C 2>&1 | Out-File -Encoding utf8 "$logs\initdb.txt"
if($LASTEXITCODE -ne 0){throw 'initdb failed'}
& "$bin\pg_ctl.exe" -D $data -l "$logs\postgres.log" -o "-h 127.0.0.1 -p $port" -w start 2>&1 | Out-File -Encoding utf8 "$logs\start.txt"
if($LASTEXITCODE -ne 0){throw 'start failed'}
