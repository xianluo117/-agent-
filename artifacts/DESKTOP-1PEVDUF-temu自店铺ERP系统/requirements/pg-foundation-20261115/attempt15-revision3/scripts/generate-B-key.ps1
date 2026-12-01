# STATIC REVIEW ONLY. Do not execute until separately authorized after independent review.
# Interactive Windows PowerShell 5.1: no transcript, redirection, automation, or key/passphrase logs.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][string]$PrivateDirectory)
$ErrorActionPreference = 'Stop'
$public = 'D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\attempt15-revision3\PUBLICkey.pub'
# R1: pinned to read-only observed, approved B identity; no caller-supplied SID/profile.
$approvedSid = 'S-1-5-21-533151087-2283670699-2648333728-1001'
$approvedName = 'DESKTOP-1PEVDUF\ED'
$approvedMachine = 'DESKTOP-1PEVDUF'
$approvedProfile = 'C:\Users\ED'
$identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
if ($identity.User.Value -cne $approvedSid -or $identity.Name -cne $approvedName -or [Environment]::MachineName -cne $approvedMachine) { throw 'Approved B SID/account/machine mismatch; no mutation permitted' }
$registryProfile = (Get-ItemProperty -LiteralPath ('HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion\ProfileList\' + $approvedSid) -Name ProfileImagePath).ProfileImagePath
foreach ($observedProfile in @($env:USERPROFILE, [Environment]::GetFolderPath('UserProfile'), $registryProfile)) {
    if ([string]::IsNullOrWhiteSpace($observedProfile) -or [System.IO.Path]::GetFullPath($observedProfile) -ine $approvedProfile) { throw 'Approved B profile mismatch; no mutation permitted' }
}
$sid = [System.Security.Principal.SecurityIdentifier]::new($approvedSid)
$profile = $approvedProfile
$sshRoot = Join-Path $profile '.ssh'
$privateRoot = [System.IO.Path]::GetFullPath($PrivateDirectory)
if ([System.IO.Path]::GetDirectoryName($privateRoot) -ine $sshRoot -or [System.IO.Path]::GetFileName($privateRoot) -cnotmatch '^pg-channel-20261116-attempt15-r3-[0-9a-f]{32}$') { throw 'Private directory must be the unique task child of B USERPROFILE\.ssh' }
# Read ancestor metadata only. No creation, owner changes or permission changes on ancestors.
foreach ($ancestor in @($profile, $sshRoot)) {
    $item = Get-Item -LiteralPath $ancestor -Force
    if (-not $item.PSIsContainer -or ($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) { throw 'Profile/.ssh must already be real directories; stop for separate setup review' }
}
$worktree = 'D:\Code\temuproductanlay-pg-foundation-20261115'
if ($privateRoot.StartsWith($worktree + '\', [System.StringComparison]::OrdinalIgnoreCase)) { throw 'Private material must not enter the worktree' }
if ((Test-Path -LiteralPath $privateRoot) -or (Test-Path -LiteralPath $public)) { throw 'Collision; do not overwrite or adopt existing files' }
$principals = @($sid.Value, 'S-1-5-18', 'S-1-5-32-544') # ED, SYSTEM, builtin Administrators
function New-ExactAcl([bool]$Directory) {
    if ($Directory) { $acl = [System.Security.AccessControl.DirectorySecurity]::new() }
    else { $acl = [System.Security.AccessControl.FileSecurity]::new() }
    $acl.SetOwner($sid)
    $acl.SetAccessRuleProtection($true, $false)
    foreach ($id in $principals) {
        $principal = [System.Security.Principal.SecurityIdentifier]::new($id)
        if ($Directory) { $rule = [System.Security.AccessControl.FileSystemAccessRule]::new($principal, 'FullControl', 'ContainerInherit,ObjectInherit', 'None', 'Allow') }
        else { $rule = [System.Security.AccessControl.FileSystemAccessRule]::new($principal, 'FullControl', 'Allow') }
        $acl.AddAccessRule($rule)
    }
    return $acl
}
function Assert-ExactAcl([string]$Path, [bool]$Directory) {
    $item = Get-Item -LiteralPath $Path -Force
    if (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -or ($item.PSIsContainer -ne $Directory)) { throw 'Unexpected type/reparse point' }
    $acl = Get-Acl -LiteralPath $Path
    if ($acl.GetOwner([System.Security.Principal.SecurityIdentifier]).Value -ne $sid.Value -or -not $acl.AreAccessRulesProtected) { throw 'Owner/inheritance mismatch' }
    $rules = @($acl.GetAccessRules($true, $true, [System.Security.Principal.SecurityIdentifier]))
    if ($rules.Count -ne 3) { throw 'Expected exactly ED/SYSTEM/Administrators entries' }
    foreach ($id in $principals) {
        $matches = @($rules | Where-Object { $_.IdentityReference.Value -eq $id })
        if ($matches.Count -ne 1) { throw 'Missing or duplicate principal' }
        $rule = $matches[0]
        $flags = [System.Security.AccessControl.InheritanceFlags]::None
        if ($Directory) { $flags = [System.Security.AccessControl.InheritanceFlags]'ContainerInherit,ObjectInherit' }
        if ($rule.AccessControlType -ne 'Allow' -or $rule.FileSystemRights -ne [System.Security.AccessControl.FileSystemRights]::FullControl -or $rule.IsInherited -or $rule.InheritanceFlags -ne $flags -or $rule.PropagationFlags -ne 'None') { throw 'Exact rights/flags verification failed' }
    }
}
# Caller must prevent concurrent mutation of this unique child by other local processes.
New-Item -ItemType Directory -Path $privateRoot | Out-Null
Set-Acl -LiteralPath $privateRoot -AclObject (New-ExactAcl $true)
Assert-ExactAcl $privateRoot $true
$key = Join-Path $privateRoot 'id_ed25519'
# No -N empty argument: enter and confirm a nonempty passphrase interactively.
# Native console prompt is not recorded by this script. No stdout capture or transcript.
& 'C:\Program Files\OpenSSH\ssh-keygen.exe' -q -t ed25519 -C 'pg-channel-20261116-attempt15-r3-B-only' -f $key
if ($LASTEXITCODE -ne 0) { throw 'Generation failed; preserve state, no automatic retry' }
# Secure only the newly generated private file; preserve required trusted administrative access.
Set-Acl -LiteralPath $key -AclObject (New-ExactAcl $false)
Assert-ExactAcl $key $false
Assert-ExactAcl $privateRoot $true
# Never read the private key. Publish only the explicitly named public half using CreateNew.
$pubItem = Get-Item -LiteralPath ($key + '.pub') -Force
if ($pubItem.PSIsContainer -or ($pubItem.Attributes -band [System.IO.FileAttributes]::ReparsePoint)) { throw 'Public key type mismatch' }
$bytes = [System.IO.File]::ReadAllBytes($key + '.pub')
$out = [System.IO.File]::Open($public, [System.IO.FileMode]::CreateNew)
try { $out.Write($bytes, 0, $bytes.Length) } finally { $out.Dispose() }
Write-Output 'Public half published; exact ED/SYSTEM/Administrators ACL checks passed. No private material logged.'
Write-Output 'STOP: reseal public-only bundle and obtain lead approval before any C operation.'
