Get-Content 'D:\Program Files\PostgreSQL\18\data\pg_hba.conf' | Where-Object { $_ -and $_ -notmatch '^\s*#' }
