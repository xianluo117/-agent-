# Node / better-sqlite3 binding diagnosis

- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Scope: read-only runtime and installed-package inspection
- Full tests: not run
- Production, `D:\TemuData`, C: user data, credentials, `.env`, external network, installation, download, source/config/package-lock modification: none

## Runtime entrypoints

Command:

```powershell
where.exe node
where.exe npm
Get-Command node,node.exe,npm,npm.cmd,nvm,fnm,volta
node --version
npm.cmd --version
```

Output:

```text
C:\Program Files\nodejs\node.exe
C:\Program Files\nodejs\npm
C:\Program Files\nodejs\npm.cmd
v26.13.1
11.20.0
```

`Get-Command` found:

```text
node.exe  C:\Program Files\nodejs\node.exe  Application  26.13.1.0
npm.ps1   C:\Program Files\nodejs\npm.ps1  ExternalScript
npm.cmd   C:\Program Files\nodejs\npm.cmd Application
```

PATH Node-related entry:

```text
C:\Program Files\nodejs\
```

No `nvm`, `fnm`, or `volta` command was found.

Alternate executable check:

```powershell
where.exe node22
where.exe node24
where.exe node26
Get-Command node22,node24,node26,node-v22,node-v24,node-v26,nvm,fnm,volta
```

`node22`, `node24`, and `node26` lookup returned no files; no alternate runtime manager was found. The only discovered Node runtime is `v26.13.1`.

## better-sqlite3 package/bindings

Read-only inspection of `node_modules\\better-sqlite3\\package.json` reported:

```text
version: 12.11.1
```

Recursive native binding inspection:

```powershell
Get-ChildItem node_modules\better-sqlite3 -Recurse -File -Filter '*.node'
```

Result: **no `.node` files found**. No compiled/binding directory containing a native module was present.

The previously observed binding lookup for Node `v26.13.1` therefore remains unresolved. No rebuild, install, download, or full test execution was attempted in this diagnosis.

## Determination

- Node 26 is present and usable: **yes**.
- Existing Node 22/24 runtime: **no**.
- Existing Node 26-compatible `better-sqlite3` binding: **no**.
- Reproducible full-test command using an already-compatible runtime/binding: **none available**.
- Current blocker: the installed `better-sqlite3` package has no native binding for the only installed Node runtime (`v26.13.1`).

A future environment with a compatible prebuilt binding could use the already-defined command:

```powershell
npm.cmd run test
```

but it was intentionally not run from this diagnosis because no compatible existing runtime/binding was found.

## Preservation

Existing modified/untracked worktree changes remain untouched and uncommitted. No source, configuration, lockfile, ACL, or global installation was changed.
