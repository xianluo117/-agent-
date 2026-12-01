# REVIEW ONLY: run on B after permission-setting approval is available.
# Never copy this private directory, use A credentials, or contact C.
$ErrorActionPreference = 'Stop'
$bundle = Split-Path $PSScriptRoot -Parent
$public = Join-Path $bundle 'PUBLICkey.pub'
if (Test-Path -LiteralPath $public) { throw 'Public destination collision; refusing overwrite' }
$privateRoot = Join-Path (Get-Location) ('.b-channel-private-' + [guid]::NewGuid().ToString('N'))
if (Test-Path -LiteralPath $privateRoot) { throw 'Private directory collision' }
New-Item -ItemType Directory -Path $privateRoot | Out-Null
$sid = [System.Security.Principal.WindowsIdentity]::GetCurrent().User
$acl = [System.Security.AccessControl.DirectorySecurity]::new()
$acl.SetOwner($sid)
$acl.SetAccessRuleProtection($true, $false)
$acl.AddAccessRule([System.Security.AccessControl.FileSystemAccessRule]::new($sid, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow'))
Set-Acl -LiteralPath $privateRoot -AclObject $acl
$actual = Get-Acl -LiteralPath $privateRoot
if (-not $actual.AreAccessRulesProtected -or $actual.Access.Count -ne 1 -or $actual.Access[0].IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value -ne $sid.Value) { throw 'Private directory ACL verification failed' }
$key = Join-Path $privateRoot 'id_ed25519'
& ssh-keygen -q -t ed25519 -N '' -C 'pg-channel-20261116-attempt15-B-only' -f $key
if ($LASTEXITCODE -ne 0) { throw 'Key generation failed; preserve directory for inspection' }
$actual = Get-Acl -LiteralPath $key
if ($actual.Access.Count -ne 1 -or $actual.Access[0].IdentityReference.Translate([System.Security.Principal.SecurityIdentifier]).Value -ne $sid.Value -or $actual.Access[0].AccessControlType -ne 'Allow') { throw 'Private file ACL verification failed; do not publish key' }
# Only the PUBLIC half is copied. FileMode.CreateNew rejects a concurrent collision.
$bytes = [System.IO.File]::ReadAllBytes($key + '.pub')
$out = [System.IO.File]::Open($public, [System.IO.FileMode]::CreateNew)
try { $out.Write($bytes, 0, $bytes.Length) } finally { $out.Dispose() }
& ssh-keygen -lf $public -E sha256
if ($LASTEXITCODE -ne 0) { throw 'Public fingerprint failed' }
# Path and permissions are not private key material; never Get-Content the key.
Write-Output ('Private key stays B only: ' + $key)
Write-Output ('Verified ACL: owner-only ' + $sid.Value)
Write-Output 'Regenerate evidence and mirror hashes, then obtain lead review; do not connect to C.'
