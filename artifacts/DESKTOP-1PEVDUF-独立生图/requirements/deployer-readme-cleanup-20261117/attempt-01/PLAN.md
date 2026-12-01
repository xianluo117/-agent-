# PLAN — deployer-readme-cleanup-20261117 / imagegen-deployer-doc / attempt-01

- 时间：2026-11-17；仓库 D:\Code\imagegen-standalone；分支 main == origin/main，HEAD d1bb65e。
- 运行模型：provider `newapi-claude`，model `公司-claude-opus-5-5`（display C-claude），经 `fallback-C-claude.patch.yml` 加载；非降级，可继续。
- 技能：已实际加载 readme-crafter-skill 及 references/repo-integrity.md、style-guide.md、quality-checklist.md。`project-fast-git-sync` 在本机技能目录中未找到，按任务给定白名单 manifest 规则执行并在报告中说明。

## 现场核实
- Git 工作区：仅 4 个既有 untracked（B-PC PG 规划 md、web/design-plan.md、web/frontend-checks.md、web/preview-server.cjs），均为已有成果，不动。
- 根目录 `test_*.py`：**0 个**（含 ignored 文件；Git 全历史中也无根目录 test_*.py）。11 个测试模块已全部在 `tests/`。因此无可迁移/删除测试文件，不为制造工作而移动。
- 测试框架：unittest（venv 无 pytest，无 pytest/CI 配置）。`tests/` 无 `__init__.py`，模块间以顶层名 import（test_pg_concurrency → test_pg_api），发现方式为 `-m unittest discover -s tests`。
- 依赖：requirements-service.lock（fastapi 0.115.12、uvicorn 0.34.2、psycopg[binary] 3.2.9、httpx 0.28.1、Pillow 13.0.0）；本地 venv 实际版本一致；Python 3.12.0。
- 真实能力：worker/模型强制 `IMAGEGEN_OFFLINE=1`；模型为 8×8 PNG 替身或 loopback HTTP 替身；图床只接受 fake adapter，URL 为 `assets.example.invalid`；选品 URL 离线模式只允许 loopback http，非离线要求 https（但 worker 无法非离线运行）。
- 无 Docker / systemd / 启动脚本 / LICENSE / CI。

## 基线（改动前）
- 发现：`unittest discover -s tests` 11 模块 / 81 用例 / 0 加载错误。
- 离线回归（除 test_pg_api，需本地测试 PG 25437 且建库）：10 模块 75 用例，OK，其中 skipped=2（test_pg_concurrency 用户取消的既有 skip）。

## 实施
1. 重写 README.md：面向部署者，顺序为 简介/能力边界 → 依赖版本 → 一次性安装（不写 venv 创建/激活）→ 配置示例 → 独立 PG 与迁移 → 启动 API / worker / 中文 Web → 首次使用与验证 → 停止 → 常见错误 → 更多文档。去除内部测试数字、历史验收叙述、绝对路径与 ignored artifacts 链接。
2. 新建 docs/TESTING.md：承载开发者离线回归、测试分类、PG 测试前提、历史 runner 说明（从 README 移出）。
3. 更新 SERVICE.md 中对 README 章节的引用（如需要）；不改业务代码。
4. 测试迁移：无根目录 test_*.py → 迁移清单为空；不删除任何测试。
5. 验证：迁移后发现数量对比、同一离线回归、README/docs 本地链接、`--help` 命令入口、配置变量名与代码一致、README 禁词扫描（venv/绝对路径/artifacts）。
6. 产出 REPORT.md、CHECKS.md、commands.log、SYNC-MANIFEST.json（仅 4 份 md/log）。

## 禁止项
不 commit/push/部署/生产迁移；不 force/reset/clean/stash；不启动 API/worker 连库；不调用付费模型；不压测；不改其他项目；不清理 .venv/.imagegen-state/pip-* 等未知目录。
