# CHECKS — readme-c-rewrite-20261118 / attempt-01

Baseline: worktree HEAD 6c1d349a6bb2eed50127f5ff3e360db007ad6c8e. The main-repo dirty work (another writer) was used as context only. **The README's default path depends only on committed HEAD content.**

## Executed checks

| # | Command / check | Exit | Result |
| --- | --- | --- | --- |
| R1 | `py -3.12 -X utf8 -B -m selection_pipeline.catalog_import import --file <tmp>.json --org demo-org --shop demo-shop --mode dry-run` | 0 | `mode=dry-run, input_count=1, accepted_count=1, rejected_count=0, status=accepted`, consistent with README §2 |
| R2 | same command with `--file README.md` | 2 | `catalog command failed: invalid input, scope, mapping or file`, consistent with README §2 and the FAQ |
| R3 | `--help` for `selection_pipeline`, `catalog_service_runtime`, `read_web_demo.py`, `catalog_import` | 0* | Subcommands and options match the README (`--config-env` required, `--port`, `{import,batch,product,init-task-schema}`) |
| C1 | Every README relative link is `git ls-files`-tracked; anchors `#image-contract` and `#temu-contract` exist | 0 | 11/11 tracked; 2/2 anchors OK. No dirty-only link targets |
| C2 | Forbidden-word scan (absolute paths, docker, systemd, venv, production ready, default accounts, unittest, run_isolated_tests, phase/date codes, `/image-scoring`, 0007, result_limits, Jinja2, Pillow) | 0 | All 0, except `一键部署`=1, which is the negated "没有……一键部署". Allowed |
| C3 | clone `1688xuanpin.git` ↔ `Set-Location 1688xuanpin` | 0 | Match |
| C4 | Files referenced by commands are tracked in HEAD (requirements-catalog-service, requirements-read-web, alembic.ini, catalog_import, catalog_service_runtime, read_web_demo, 0006, `__main__`) | 0 | All True |
| C5 | Source string hits: `--config-env` required, `default=8765`, `host='127.0.0.1'`, `Catalog startup failed`, `0006_temu_records`, 4 MiB, 10000 rows, `.selection_pipeline/state.sqlite3`, `check-config`, `/api/v1/products/{` | 0 | All True. `publication_status` is not in catalog_service.py; it is in temu_service.py:79/89/98 (`draft`), so the README statement holds |

*The `--help` output was cut with `Select-Object -First`, so PowerShell shows `$LASTEXITCODE=-1`. That comes from the closed pipe, not from the command; the full help was printed.

## Manual comparisons (source → README)
- `migrations/env.py`: `Config.attributes['url']` is required, and online runs require `allow_online is True`. This backs "不要直接运行 alembic upgrade head".
- `0005_catalog_service.py:103` fails with `owner-managed catalog baseline mismatch`. This backs "基线缺失时迁移失败".
- `catalog_import.py:226` → `catalog_runtime.open_repository`: commit is hard-bound to `DATABASE='catalog_import_gap_20261117_a06'` and `OWNER`, with a different config structure (`version/url/scopes/system_identifier`). The README therefore says commit "还不是通用的入库入口" and lists the 4 required parameters without giving a runnable commit command.
- `cli.py:61,81,83-87,111`: `--db` default, check-config, `flow-import --file|--feishu --limit`, `flow-sync --watch` with Ctrl+C.
- `source_normalization.py` / `feishu.py:274`: `--feishu` reads the raw table fields 商品ID / 标题 / 链接 / 主图.
- `catalog_service_runtime.py:62-75`: required `--config-env`, default 8765, 127.0.0.1, `log_level='warning'`, and exit 2 on failure.
- `read_web_demo.py:201-220`: `--port`, the `selection_demo` cookie, and `/products`.
- `.env.example`: holds only AUTOEXCEL_* / IMAGEHOST_*. The README only links to it and does not list the keys.

## Dirty-only items (kept out of the default path)
- `result_limits` (catalog_service_runtime/catalog_service changes): not in the README.
- `/products` and `/image-scoring` (image_scoring_api.py), migration 0007, DPAPI, worker: the README only says image scoring is "仍在开发中，还没有进入本仓的已提交版本" and does not name these entries.
- `catalog_supplier` / `docs/catalog-real-supplier.md`: not linked.
- Jinja2/Pillow additions to requirements-catalog-service.txt: the README makes no claims about the contents of the dependency lists.

## Not verified
- No service start, PG migration, real HTTP GET, `flow-*`, Feishu, model or storage call was run. The status-code table and the startup "几乎没有输出" are inferred from source (`log_level='warning'`, route code) and were not observed at runtime.
- `pip install` was not run, so whether the requirements files install on a clean environment is unverified.
- Whether `git clone git@github.com:xianluo117/1688xuanpin.git` is reachable was not checked (no network access).
- Runtime behaviour of `read_web_demo.py` on port 8766 was not run; only `--help` was checked.
