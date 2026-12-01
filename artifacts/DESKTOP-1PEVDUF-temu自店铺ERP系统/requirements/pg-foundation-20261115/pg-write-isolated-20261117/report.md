# Isolated PG write-test attempt

- Worktree: `D:\Code\temuproductanlay-pg-foundation-20261115`
- Node: `v26.13.1`
- Scope: synthetic local dependency/container attempt only
- Production, `D:\TemuData`, C: user data, credentials, `.env`, real services, source/config/lockfile edits, commit, push, merge, deploy: none

## Package/test entrypoints recorded

- Root test: `npm run test -w @temu-analytics/server`
- Server test: `vitest run --no-file-parallelism`
- Root build: shared build, server build, web build
- Root typecheck: shared build, server typecheck, web typecheck
- `better-sqlite3`: `12.11.1`
- Pre-repair `package-lock.json` SHA256: `333D9CC15728BD04CE710CF166F7764D5C0199033761415843803BC3F02706E3`
- Post-repair `package-lock.json` SHA256: same
- Pre/post `apps/server/package.json` SHA256: `0CBB815EA7DC594578556DAFC390B56190DFD1BEF12D57E734E6472D84457966`

## Node26 better-sqlite3 repair

Command:

```powershell
npm.cmd rebuild better-sqlite3 --build-from-source --cache artifacts\\temp-npm-cache-20261117 --no-audit --no-fund
```

Exit code: **1**.

The package lifecycle ran `prebuild-install || node-gyp rebuild --release`. No native binding was produced. The decisive error was:

```text
npm error command failed
npm error command ... prebuild-install || node-gyp rebuild --release
npm error gyp info using node-gyp@12.4.0
npm error gyp info using node@26.13.1 | win32 | x64
npm error gyp ERR! find VS could not use PowerShell to find Visual Studio 2017 or newer
npm error gyp ERR! configure error
npm error gyp ERR! stack Error: Could not find any Visual Studio installation to use
npm error gyp ERR! not ok
```

Native `.node` binding count remained `0`. The temporary workspace npm cache contained two entries during the attempt and was deleted afterward. No minimal `require` check was run because no binding was produced.

## Docker/PostgreSQL fixture

Docker daemon was previously available, but the local image inventory was empty. The authorized image acquisition attempt was:

```powershell
docker pull postgres:16-alpine
```

Exit code: **1**. Exact failure:

```text
error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.`
```

No image was pulled, no container was created, no port was bound, and no synthetic schema/data was written. No PG integration test was run and no real-PG pass is claimed.

Post-attempt cleanup/verification:

- `docker ps -a ...` — exit `0`, no containers
- `docker image ls postgres:16-alpine ...` — exit `0`, no image
- temporary npm cache — deleted and confirmed absent

## Preservation

No source, configuration, dependency declaration, or lockfile changed. Existing worktree modifications remain uncommitted and untouched. No server or PostgreSQL container was started.
