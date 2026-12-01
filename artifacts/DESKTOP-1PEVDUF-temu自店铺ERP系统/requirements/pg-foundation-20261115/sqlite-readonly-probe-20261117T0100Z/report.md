# SQLite runtime/binding compatibility probe

- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Scope: local runtime executables and already-installed `better-sqlite3` binding paths only
- SQLite target accessed: **no**
- Production, credentials, `D:\TemuData` contents, C: data, source files, ACLs, profiles, services, installation, rebuild, download, copy, and modification: **none**

## Exact commands and outputs

### Runtime enumeration

Command:

```powershell
where.exe node
where.exe npm
where.exe py
Get-Command node,node.exe,npm,npm.cmd,py,py.exe
node --version
npm.cmd --version
py -0p
```

Output:

```text
C:\Program Files\nodejs\node.exe
C:\Program Files\nodejs\npm
C:\Program Files\nodejs\npm.cmd
C:\Windows\py.exe
v26.13.1
11.20.0
 -V:3.12 *        C:\Users\ED\AppData\Local\Programs\Python\Python312\python.exe
```

`Get-Command` identified:

```text
node.exe  C:\Program Files\nodejs\node.exe  Application  26.13.1.0
npm.ps1   C:\Program Files\nodejs\npm.ps1   ExternalScript
npm.cmd   C:\Program Files\nodejs\npm.cmd  Application  0.0.0.0
py.exe    C:\Windows\py.exe                Application  3.12.150.1013
```

The only Node runtime found is Node `v26.13.1`. The Python launcher exposes only Python `3.12`. No Node 22 or Node 24 runtime was found.

### Alternate runtime check

Command:

```powershell
where.exe node22
where.exe node24
where.exe node-v22
where.exe node-v24
Get-Command node22,node24,node-v22,node-v24,nvm,fnm,volta -ErrorAction SilentlyContinue
```

Output:

```text
INFO: Could not find files for the given pattern(s).
INFO: Could not find files for the given pattern(s).
INFO: Could not find files for the given pattern(s).
INFO: Could not find files for the given pattern(s).
```

Exit status: `1` because no alternate executable or runtime manager was found.

### Installed binding inspection

Command:

```powershell
Get-Item node_modules\better-sqlite3
Get-ChildItem node_modules\better-sqlite3 -Directory -Recurse
Get-ChildItem node_modules\better-sqlite3 -File -Recurse -Filter '*.node'
(Get-Content node_modules\better-sqlite3\package.json -Raw | ConvertFrom-Json).version
```

Relevant output:

```text
Package directory:
D:\Code\temuproductanlay-pg-foundation-20261115\node_modules\better-sqlite3
Package version:
12.11.1
Native .node files: none found
Binding/build/compiled directories with native files: none found
```

The installed package is `better-sqlite3` `12.11.1`, but it has no native binding file. The prior in-process probe therefore failed before database open with `Could not locate the bindings file`, including the attempted Node `v26.13.1` path `node-v147-win32-x64`.

## Determination

No compatible existing runtime/binding combination is available:

1. Only Node `v26.13.1` is installed; no Node 22/24 executable or manager is available.
2. `better-sqlite3` is declared and installed, but no `.node` native binding exists.
3. Installing, rebuilding, downloading, copying, or changing runtime state is prohibited by this task and was not attempted.
4. The SQLite file was not opened or modified in this probe.

**Blocker:** missing prebuilt/native `better-sqlite3` binding for the only available Node runtime, with no existing Node 22/24 runtime to test.
