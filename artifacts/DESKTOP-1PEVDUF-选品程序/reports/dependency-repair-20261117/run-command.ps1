param(
    [Parameter(Mandatory=$true)][string]$Label,
    [Parameter(Mandatory=$true)][string]$Executable,
    [Parameter(ValueFromRemainingArguments=$true)][string[]]$CommandArgs
)
$ErrorActionPreference = 'Stop'
$report = $PSScriptRoot
$root = (Resolve-Path (Join-Path $report '..\..')).Path
Set-Location -LiteralPath $root
$display = '& ' + ($Executable | ConvertTo-Json -Compress) + ' ' + (($CommandArgs | ForEach-Object { $_ | ConvertTo-Json -Compress }) -join ' ')
$display | Set-Content -Encoding utf8 (Join-Path $report "$Label.command.txt")
"$(Get-Date -Format o) cwd=$root $display" | Add-Content -Encoding utf8 (Join-Path $report 'commands-executed.txt')
$started = Get-Date
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONNOUSERSITE = '1'
Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
Remove-Item Env:PYTHONHOME -ErrorAction SilentlyContinue
$argumentLine = ($CommandArgs | ForEach-Object { '"' + $_.Replace('"', '\"') + '"' }) -join ' '
$process = Start-Process -FilePath $Executable -ArgumentList $argumentLine -NoNewWindow -Wait -PassThru -RedirectStandardOutput (Join-Path $report "$Label.stdout.txt") -RedirectStandardError (Join-Path $report "$Label.stderr.txt")
$code = $process.ExitCode
$code | Set-Content -Encoding ascii (Join-Path $report "$Label.exit-code.txt")
"started=$($started.ToString('o'))`nfinished=$((Get-Date).ToString('o'))" | Set-Content -Encoding ascii (Join-Path $report "$Label.timing.txt")
Write-Output "$Label exit=$code"
exit $code
