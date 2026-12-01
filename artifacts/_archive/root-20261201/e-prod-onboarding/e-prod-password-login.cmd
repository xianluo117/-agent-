@echo off
setlocal DisableDelayedExpansion
REM Edit only the username if needed. Never put the password in this file.
set "SSH_USER=ED"
"%SystemRoot%\System32\OpenSSH\ssh.exe" -o BatchMode=no -o StrictHostKeyChecking=yes -o PubkeyAuthentication=no -o PreferredAuthentications=password,keyboard-interactive -o ForwardAgent=no -o ClearAllForwardings=yes -o ConnectTimeout=8 -p 22 -l "%SSH_USER%" 100.88.95.5 hostname
set "SSH_EXIT=%ERRORLEVEL%"
echo.
if "%SSH_EXIT%"=="0" (echo SSH login succeeded.) else (echo SSH login failed. Exit code: %SSH_EXIT%.)
pause
exit /b %SSH_EXIT%
