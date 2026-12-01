# REPORT — readme-c-rewrite-20261118 / catalog-readme-c / attempt-01

## Identity
- Model/session: 公司-claude-opus-5-5, running in DeepSeek Harness as Team Lead "lead". **C main author, independent**: no teammates were spawned, no GPT involvement, no model switch.
- Route: B-PC / DESKTOP-1PEVDUF / 选品程序.
- Workspace: isolated worktree `D:\Code\xuanping-readme-worktrees\c-readme-20261118`, detached HEAD 6c1d349a6bb2eed50127f5ff3e360db007ad6c8e. The main repo `D:\Code\xuanping` was read-only (no writes, no git write operations).

## Deliverable
- README absolute path: `D:\Code\xuanping-readme-worktrees\c-readme-20261118\README.md`
- Final SHA256: `8253a711fc601d452a2115c273e8065e3af3cc129cf19e0ca577830e4a9c3425` (11414 bytes, 208 lines, LF)
- Status: draft only. **Not merged back into the original repo.** A will later dispatch C to merge it serially.

## Rewrite highlights (structure rebuilt, not old headings renamed)
1. The opening is organised by user goals: a "你能用它做什么" table with three goals → entry point → what each needs, plus a data-flow diagram covering 店雷达 → canonical JSON/CSV → preview → PG → HTTP to the image-generation program and autoexcel. The old pipeline is drawn separately.
2. A section on how the three programs work together: a responsibility table, plus the explicit statements that they do not share a database, do not import each other's code, and talk only over HTTP. PG stores metadata only, and Temu records are drafts.
3. A standalone input-boundary section: only canonical JSON/CSV is accepted, the raw 店雷达 column mapping is unverified, and `backup-source` is not an import.
4. "第一次使用" is the shortest path: clone → zero-dependency offline dry-run with success criteria → API install / config / migration / start / verify / stop. It states plainly that **the API has no browser page**, and adds a table explaining 404, 401/403 and connection refused.
5. Commit import is described honestly. `catalog_import --mode commit` currently connects only to the isolated task database hard-coded in `catalog_runtime.py`, so the README does not give a runnable commit command (the old README did not mention this limitation).
6. The old SQLite pipeline sits in its own section: external-access risks, the minimum command chain, and the recovery entry points.
7. Removed from the README: the version table, the full `.env` key list, the R2/COS credential variable names, the test commands, historical acceptance notes, and long disclaimers. All of these move to deep links.
8. Image scoring gets one sentence only, saying it is still in development and not yet committed.

## Fact sources (compared against worktree HEAD)
`selection_pipeline/cli.py` (parser 59–112), `catalog_import.py` (constants, argparse, line 226 open_repository), `catalog_runtime.py` (hard-coded DATABASE/OWNER), `catalog_service_runtime.py` (62–75), `catalog_service.py` (routes), `temu_service.py` (draft), `source_normalization.py` / `feishu.py` (raw table fields), `migrations/env.py`, `migrations/versions/0005_catalog_service.py`, `tools/read_web_demo.py`, `docs/catalog-service.md`, `docs/development.md`, `requirements-*.txt`, `.env.example`. The main repo's dirty work was used only to decide what must be excluded.

## Command and link checks
See CHECKS.md and commands.log for details:
- The offline dry-run was actually run: exit 0, with output matching what the README says to expect. The invalid-file case exits 2 with the message the README describes.
- `--help` for the 4 entry points matches the README.
- All 11 relative links are tracked in HEAD, and both anchors exist. No dirty-only targets.
- Forbidden-word scan passed. The single "一键部署" hit is a negated sentence.
- The clone directory matches the later `Set-Location`.

## Unverified items
- Not run: service start, PG migration, the real authenticated GET, `flow-*`/Feishu/models/storage, `pip install`, the clone, and the 8766 Web demo.
- The HTTP status-code meanings and the near-silent startup output are inferred from source code.
- No unittest or `run_isolated_tests` was run in this pass.

**Test status as actually checked:** the offline dry-run and `--help` checks passed. No offline test suite was run. Real integration was not run.

## Final diff scope
- `git diff --stat`: `README.md | 264 +++---` (+126 −138). This is the only tracked change.
- New, untracked: `artifacts/readme-c-rewrite-20261118/attempt-01/` (PLAN.md, REPORT.md, CHECKS.md, commands.log, SYNC-MANIFEST.json).
- No commit, push, merge or delete. No code, dependency or test changes. No secrets written.

## Notes for the merge
- The main repo is currently dirty. If the image-scoring work is committed later, the README sentence about image scoring will need updating. The merge must not overwrite the other writer's work.
- README line endings are LF; git warns it will convert them to CRLF.
