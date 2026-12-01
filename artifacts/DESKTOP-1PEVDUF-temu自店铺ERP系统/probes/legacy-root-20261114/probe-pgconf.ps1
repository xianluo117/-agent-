$c='D:\Program Files\PostgreSQL\18\data\postgresql.conf'
Select-String -Path $c -Pattern '^\s*(port|listen_addresses|log_connections|log_line_prefix|logging_collector|log_directory|data_directory)\s*=' | ForEach-Object { $_.Line }
