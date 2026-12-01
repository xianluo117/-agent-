$p='D:\Program Files\PostgreSQL\18\bin\psql.exe'
& $p -U postgres -d postgres -c 'select datname from pg_database;' 
Write-Output ('EXIT='+$LASTEXITCODE)
