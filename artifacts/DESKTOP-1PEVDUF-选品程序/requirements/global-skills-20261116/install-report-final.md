# Global Skills Installation Final Report

- Task: `b-global-skills-20261116`
- Completion attempt: `06` (continued from attempts 04/05)
- Host: `DESKTOP-1PEVDUF`
- User: `ED`
- DSH home: `C:\Users\ED\.dsh`
- DSH version: `0.2.2-rc.1`
- Target: global user Web profile
- Project launch directory: `D:\Code\xuanping`

No credentials, API keys, session identifiers, or authentication material are included.

## Matching skills and documentation

The available runtime catalog contained `browser-skill`, `design-taste-frontend`, and `diagnose-windows-sandbox-acl`. No `dsh-doc` skill was available, so it was not possible to load that name. The already-installed `design-taste-frontend` skill was loaded during the preceding continuation, but it is unrelated to DSH package management.

Installed DSH documentation was inspected instead:

- `C:\Users\ED\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh\node_modules\@deepseek-ai\dsh-plugin-manager\README.md`
- `C:\Users\ED\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh\node_modules\@deepseek-ai\dsh-skill-filesystem\README.md`
- `C:\Users\ED\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh\node_modules\@deepseek-ai\dsh-official-bundles\README.md`

## Product identification: built-in manager versus requested product

The built-in DSH plugin manager is **not** the requested DSH Skills Manager product.

The exact requested product was independently identified from published package metadata and its repository:

- Product: **DSH Skills Manager**
- npm package: `@michengai/dsh-skills-manager`
- Repository: `https://github.com/MichengAI/dsh-skills-manager`
- Published version installed: `1.4.10`
- Package description identifies it as a local Agent Skills manager for DSH.
- Package manifest declares a DSH bundle patch and Web client platform:
  - `dsh.manifestVersion: 1`
  - `dsh.bundle.patch: ./cordis.patch.yml`
  - `dsh.client.platform: web`
- Compatibility declared by the package:
  - DSH: `>=0.2.0-rc.1 <0.3.0-0`
  - Node: `^22.19.0 || >=24.0.0`
  - Required DSH peers are all in the same compatible `0.2.x` range.
- Current Node: `v26.13.1`; current DSH `0.2.2-rc.1`; compatibility check passed without an exemption or upgrade.
- The package README explicitly states that it is community-maintained, not a DeepSeek AI official product. It is nevertheless the exact published product named DSH Skills Manager, rather than the built-in `plugin_manager`.
- npm package integrity metadata:
  - SHA-512 integrity: `sha512-COJUwotrXquKMV48oPEVLTUGSqU8k3tv5DZ2glMc7mpv++Lv6cAMNaYw6t2oetwTs3gqKoo6ZkDmQsYeudiT4Q==`
  - SHA-1 shasum: `626262a8bed6dc3f07ad775ba8f17f99a1002cb2`
- Repository `master` revision observed while checking metadata: `5005b884e9a89fff5123e39c9e81f5a64ed6549b`.

## Installation evidence

The package was installed once using the supported DSH CLI mechanism; it was not blindly reinstalled:

```powershell
$env:Path = 'C:\Users\ED\AppData\Roaming\npm;' + $env:Path
C:\Users\ED\AppData\Roaming\npm\dsh.cmd plugin --profile web add '@michengai/dsh-skills-manager@1.4.10' '--registry=https://registry.npmjs.org/'
```

First attempt correction:

- The first supported command failed before package work because the DSH subprocess could not find `pnpm` (`'pnpm' is not recognized`).
- No package change resulted from that failed attempt.
- The command was retried with the already-installed `C:\Users\ED\AppData\Roaming\npm\pnpm.cmd` directory added to PATH.
- The retry completed successfully with pnpm `10.12.4`, resolving and adding `@michengai/dsh-skills-manager 1.4.10`.
- pnpm printed peer warnings because the profile's package manifest does not explicitly list the host's installation-owned peer packages; DSH loads those packages from its installation bundle. The package's declared DSH compatibility check passed and no `--force`, compatibility bypass, or DSH upgrade was used.

Installed files:

- Profile manifest: `C:\Users\ED\.dsh\profiles\web\package.json`
- Installed package: `C:\Users\ED\.dsh\profiles\web\node_modules\@michengai\dsh-skills-manager`
- Installed package manifest version: `1.4.10`
- Installed bundle patch: `C:\Users\ED\.dsh\profiles\web\node_modules\@michengai\dsh-skills-manager\cordis.patch.yml`
- Bundle patch inserts:

```yaml
- id: skills-manager
  name: '@michengai/dsh-skills-manager'
```

## Effective Web composition verification

The profile dependency was read back as:

```text
@michengai/dsh-skills-manager: 1.4.10
```

A clean, non-pipelined effective composition check was run:

```powershell
$env:Path = 'C:\Users\ED\AppData\Roaming\npm;' + $env:Path
C:\Users\ED\AppData\Roaming\npm\dsh.cmd --profile web --dump-config 1>dump-final.out 2>dump-final.err
```

Result: exit code `0`.

The emitted effective composition contains:

```text
# == @michengai/dsh-skills-manager
- id: skills-manager
  name: '@michengai/dsh-skills-manager'
```

The composition also contains the built-in DSH manager rows from the Web profile. Those are separate from the `skills-manager` row above.

The earlier apparent exit code `1` was a command/reporting artifact, not an installation failure: the earlier commands piped output through `Select-String` and mixed stderr diagnostics with the pipeline. A clean stdout/stderr capture returned exit `0`. The stderr diagnostics that may appear are pre-existing `dsh-purge-community` patch warnings for absent entries (`redteam-store`, `redteam-ui`, `redteam-mode`, `redteam-mode-store`, `redteam-mode-ui`); they do not name or reject `@michengai/dsh-skills-manager`, and the clean command still completed with exit `0`.

No existing Web server was restarted.

## taste-skill installation and fresh-process discovery

Source:

```text
https://github.com/Leonxlnx/taste-skill
```

Exact source commit:

```text
f6b76575f949707b4e3c37cd86cb44b0b98643e8
```

Source checkout:

```text
C:\Users\ED\.dsh\artifacts\global-skills-20261116\taste-skill-source
```

The repository README was inspected. It identifies the skill as `design-taste-frontend` and documents `npx skills add ... --skill "design-taste-frontend"` for generic agent-skills tooling. DSH's filesystem provider documentation was used instead for the DSH global installation location.

Installed global DSH skill:

```text
C:\Users\ED\.dsh\skills\taste-skill\SKILL.md
```

The original `SKILL.md`, assets, scripts, and references were preserved. `create_skill` was not used and third-party contents were not rewritten.

Fresh-process verification used DSH's installed `@deepseek-ai/dsh-skill-filesystem` provider directly in a new Node process, with `dshHome=C:\Users\ED\.dsh`, `watch=false`, and cwd `D:\Code\xuanping`. Result:

```json
{
  "found": true,
  "name": "design-taste-frontend",
  "path": "C:\\Users\\ED\\.dsh\\skills\\taste-skill\\SKILL.md",
  "source": "user-dsh",
  "provider": "filesystem",
  "complete": true
}
```

The loaded body began with the expected `# tasteskill 2.5` content. This establishes fresh-process discovery and load, not merely file existence.

A separate attempt to use `dsh headless` for the same check could not reach the model because the current headless environment lacks the configured `NEWAPI_API_KEY`. No credential was requested, printed, or changed. The direct provider test above is the successful fresh-process acceptance check.

Taste skill `SKILL.md` SHA256:

```text
DFD1190ACB78995C35294BC8BDD36AA14CE54AEE9B0707CE9D6D12524209721F
```

## Backups and rollback

Backups created before changes:

- `C:\Users\ED\.dsh\artifacts\global-skills-20261116\backup\cordis.patch.yml.before`
- `C:\Users\ED\.dsh\artifacts\global-skills-20261116\backup\web-before-skills-manager\package.json`
- `C:\Users\ED\.dsh\artifacts\global-skills-20261116\backup\web-before-skills-manager\pnpm-lock.yaml`
- `C:\Users\ED\.dsh\artifacts\global-skills-20261116\backup\web-before-skills-manager\pnpm-workspace.yaml`

Rollback:

1. Stop or refresh the Web process using the profile.
2. Restore the backed-up Web `package.json`, `pnpm-lock.yaml`, and `pnpm-workspace.yaml`.
3. Remove `C:\Users\ED\.dsh\profiles\web\node_modules\@michengai\dsh-skills-manager` using the supported profile package operation if the profile is running, or reinstall from the restored lockfile.
4. Restore `cordis.patch.yml` from `cordis.patch.yml.before`, or remove only the previously added built-in `tool-plugin-manager` override if that change is also being rolled back.
5. Remove `C:\Users\ED\.dsh\skills\taste-skill`; restore a conflict backup first if one exists.

## Scope and runtime boundary

- `D:\Code\xuanping` project code, Git state, database, and services were not changed.
- No DSH upgrade was performed.
- No existing user Web server was restarted.
- The Web profile now has the actual `@michengai/dsh-skills-manager@1.4.10` dependency and its effective `skills-manager` bundle row.
- Runtime UI rendering in an already-running Web browser was not claimed. A new Web process or supported profile refresh is required for a process that was already running before installation to load the new bundle.
- The fresh provider test confirms taste-skill discovery/load independently. An already-open Web client may cache its skill catalog until a new session, preset change, plugin-manager event, or connection reset.

This final report intentionally does **not** contain its own SHA256. Compute the digest only after this final write.

Report path:
`C:\Users\ED\.dsh\artifacts\global-skills-20261116\install-report-final.md`
