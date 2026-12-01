& 'D:\Program Files\PostgreSQL\18\bin\psql.exe' -U postgres -d postgres -c 'SELECT version();'
& 'D:\Program Files\PostgreSQL\18\bin\psql.exe' -U postgres -d postgres -c 'SELECT datname FROM pg_database WHERE datistemplate=false;'
