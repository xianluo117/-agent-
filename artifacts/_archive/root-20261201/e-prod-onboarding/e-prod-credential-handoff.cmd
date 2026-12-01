@echo off
setlocal DisableDelayedExpansion
rem Enter credentials at the prompts. Do not put a password in this script.
"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe" -NoLogo -NoProfile -Command "$ErrorActionPreference='Stop'; $dir=Join-Path $env:USERPROFILE '.ssh'; if (-not (Test-Path -LiteralPath $dir -PathType Container)) { throw 'The local .ssh directory does not exist.' }; $path=Join-Path $dir 'e-prod-credential-handoff.tmp'; if (Test-Path -LiteralPath $path) { throw 'A credential handoff file already exists. It was not overwritten.' }; $user=Read-Host 'E SSH username [ED]'; if ([string]::IsNullOrWhiteSpace($user)) { $user='ED' }; if ($user -notmatch '^[A-Za-z0-9_.@\\-]{1,128}$') { throw 'Unsupported SSH username format.' }; $pwd=Read-Host 'E SSH password (hidden)' -AsSecureString; try { if ($pwd.Length -eq 0) { throw 'Password cannot be empty.' }; $record=[pscustomobject]@{HostName='100.88.95.5'; Port=22; UserName=$user; ExpiresUtc=[DateTime]::UtcNow.AddHours(2).ToString('o'); EncryptedPassword=(ConvertFrom-SecureString -SecureString $pwd)}; $record | Export-Clixml -LiteralPath $path -NoClobber; Write-Host 'Encrypted credential saved for this Windows user. Tell the assistant it is ready. Valid for 2 hours.' } finally { $pwd.Dispose() }"
set "HANDOFF_EXIT=%ERRORLEVEL%"
echo.
pause
exit /b %HANDOFF_EXIT%
