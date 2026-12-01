# 发布报告 — deployer-docs-git-release-20261118 / attempt-01

## 结论

**已提交并普通推送至 origin/main；远端 OID 与本地 HEAD 完全一致。**

- 新 commit / reviewed_commit：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`
- 普通 `git push origin main`：**exit 0**；`ab99a74..6c1d349 main -> main`。
- `git ls-remote origin refs/heads/main`：**exit 0**，返回 `6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，与 HEAD 相等。
- **离线测试通过；真实联调未执行。** 仅指本轮 31+12 项目标单测、系统 Python 单个模板用例与 Web help，以及文档/迁移完整性检查；不是全量测试全绿、真实 PG、供应商或生产上线验收。

## 执行身份、基线与发布证据

| 项目 | 核实值 |
| --- | --- |
| 主机 / 仓库 | `DESKTOP-1PEVDUF` / `D:\Code\xuanping` |
| 执行档案 | B 档 `newapi/gpt-6.1-sol`（用户指定及会话模型上下文；不宣称额外做了供应商路由审计） |
| 分支 | `main`，开始与结束一致 |
| base / 父提交 | `ab99a746082e8aecc49f37f3520c8d42ef85751e` |
| 新提交 | `6c1d349a6bb2eed50127f5ff3e360db007ad6c8e` |
| 提交主题 | `docs: publish deployer guide and organize offline tests` |
| origin fetch URL | `git@github.com:xianluo117/1688xuanpin.git` |
| origin push URL | `git@github.com:xianluo117/1688xuanpin.git` |
| 暂存 tree / 最终 commit tree | `5b08e772b641c44f42835126ce5b80f20836b3af`（提交前后相同） |
| 提交前 rename-aware binary diff SHA-256 | `45ee213e262dc7bf4ff7a8b28499d7c923a4b82deb44438ecf3e2f63c2f9bec3` |
| fetch 与分叉检查 | `git fetch origin` exit 0；提交前 `HEAD...origin/main` 为 `0 0`，均为 base |
| 提交 / 推送 / 远端核验 | commit exit 0；push exit 0；ls-remote exit 0 |
| 最终同步检查 | `HEAD...origin/main` 为 `0 0`；实际 ls-remote OID 等于 HEAD |
| 核验时间 | `2026-11-18T00:56:11.7036533+08:00`（提交、推送、OID 核验完成时间） |

既有 Git 作者/提交者身份已配置，直接沿用；未修改全局或仓库身份配置。未强推、未 reset/clean/stash、未删除文件、未部署或执行数据库迁移。

本会话 `list_agents` 仅 lead，进行中的共享任务为空；现场进程快照未发现活动 Python/Git writer，存在编辑器和 DSH 进程，不将此快照误称为对所有编辑器写入的锁定。用户已指定本代理是该仓唯一 writer；未委派其他编辑，未触碰另仓生图任务。初始 `.git/index.lock` 不存在。

A 端目标计划 `docs/projects/xuanping/plans/B-PC-两程序-README编写与推送.md` 未在本机 `D:\Code` 发现，未伪称已读取其最新内容；按本轮用户明确给出的最新发布范围和验收终点完成发布，未远程读取或修改 A 端计划。

## 既有证据复核与范围归属

已读取并复核：

1. `artifacts/deployer-readme-cleanup-20261117/attempt-01/REPORT.md`
2. `artifacts/deployer-readme-cleanup-20261117/attempt-01/CHECKS.md`
3. `artifacts/deployer-readme-cleanup-20261117/jinja-retest-20261118/SYSTEM-REPORT.md`（用户所述 jinja-retest 的实际完整位置）。

开始时：41 个 rename 已暂存，17 个已跟踪路径有未暂存修改；新增 `docs/development.md` 与 7 个空 `__init__.py` 尚未跟踪。它们均为前轮文档/测试迁移必要交付，全部纳入；原 rename 不撤销、不重建工作树。46 个既有交付文件（41 测试 + README/两份既有 docs/新 development 文档/runner，共 5 项非测试文件）的原始 SHA-256 与旧报告逐项匹配。7 个标记文件验证为 0 字节。初始和最终的无关未跟踪项相同。

本轮没有改写 README、测试断言或业务源码；只是审查、定向复测、白名单暂存并发布既有验收成果。已加载 readme-crafter 技能用于只读完整性复核，并阅读 repo-integrity / quality-checklist；不另做 README 重写或新功能。

## 准确提交范围

**53 项 rename-aware 变更：4 修改 + 8 新增 + 41 rename；258 行新增、122 行删除。**

### 非测试文件（5 项）

- 修改 `README.md`：既有七段部署指引；注明配置、迁移授权、实际入口与真实验收边界。
- 修改 `docs/catalog-service.md`：Python 启动说明、测试限定模块名及 development 链接。
- 修改 `migrations/README.md`：测试模块路径更新。
- **新增 `docs/development.md`**：测试布局、离线入口、开发说明与历史验收边界，已入仓，不遗漏造成断链。
- 修改 `tools/run_isolated_tests.py`：仅 discovery 根设为 tests、top_level_dir 指回仓库；保留原 audit/环境保护。

### 7 个新增空包标记

`tests/__init__.py`、`tests/catalog/__init__.py`、`tests/delivery/__init__.py`、`tests/harness/__init__.py`、`tests/pg/__init__.py`、`tests/selection/__init__.py`、`tests/web/__init__.py`。

### 41 个根测试迁入六组

下列每个 basename 原先位于仓库根目录，现位于对应目录；未删除测试。28 个仅移动，13 个仅调整 import、仓库根路径或模块说明；未删改断言或添加 skip。

| 目标目录 | 完整 basename 列表 |
| --- | --- |
| `tests/catalog/`（7） | `test_catalog_assets.py`、`test_catalog_import.py`、`test_catalog_pg.py`、`test_catalog_runtime.py`、`test_catalog_storage.py`、`test_catalog_storage_bridge.py`、`test_temu_service.py` |
| `tests/delivery/`（7） | `test_autoexcel.py`、`test_continuous_delivery.py`、`test_delivery_manifest.py`、`test_delivery_runner.py`、`test_image_delivery.py`、`test_image_executor.py`、`test_image_smoke.py` |
| `tests/harness/`（6） | `test_catalog_pg_live_harness.py`、`test_password_file_preflight.py`、`test_pg_live_gate.py`、`test_service_pg_live_harness.py`、`test_task_pg_cluster.py`、`test_task_tmp_acl_plan.py` |
| `tests/pg/`（6） | `test_migration_audit.py`、`test_number_snapshot.py`、`test_pg_backup_receipt.py`、`test_pg_delivery_receipt.py`、`test_pg_product_number.py`、`test_pg_read.py` |
| `tests/selection/`（10） | `test_backup.py`、`test_batch_stop.py`、`test_candidate.py`、`test_feishu_incremental.py`、`test_guarded_resume.py`、`test_product_number.py`、`test_reassess.py`、`test_recovery.py`、`test_size_mapping.py`、`test_text_business_rules.py` |
| `tests/web/`（5） | `test_frontend_redesign.py`、`test_read_bridge.py`、`test_read_form.py`、`test_read_http.py`、`test_web_read.py` |

提交前实际审阅了文档完整 diff、13 份测试内容修改、runner diff、新 development 文档、rename 源/目标及暂存统计。逐文件执行 53 次 `git add -- <明确文件路径>`，不使用 `git add .` 或目录广域暂存；原已暂存源路径删除/rename 保留。提交前再核 base、branch、tree，无变动才 commit。

## 安全、链接与包完整性

- `git diff --check HEAD`（暂存前）与 `git diff --cached --check`（暂存后）均 **exit 0**。LF/CRLF 提示是检出转换警告，不是空白错误或新语义变更。
- 四份相关 Markdown 的 **23 个本地链接/显式锚点**均存在，目标为已跟踪或本次白名单交付文件，无 ignored 目标；`docs/development.md` 已纳入。
- 根目录 0 个 `test_*.py`；六组共 41 个测试；7 个空包标记完整。AST 语法及跨测试限定 import 对应路径检查通过，无残留 `from test_*` / `import test_*`。
- 53 个暂存目标 blob 进行了私钥、GitHub/OpenAI token、AWS access key 等高置信模式扫描，未命中；对增量 credential 赋值/URL 另列 8 个候选人工审阅，均为 `REPLACE_ME`、空配置或 `$env:CATALOG_READ_TOKEN` 引用。配置 JSON 的 32 字符 token 名是明确占位，不是真实凭据。
- 暂存文件名白名单及类型检查通过，无 plan、报告、环境、db、cache、venv 或凭据文件。秘密扫描是本次发布范围检查，不是全仓历史审计保证。
- README 来源运行定位、安装清单、显式配置及授权迁移边界沿用既有验收证据；没有重新执行安装或真实迁移来验证示例，不声称本轮所有部署命令均实际执行。

## 本轮实际定向测试

`S` 为已有 `D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe`。均从仓库根运行。

| 实际命令 | exit | 实际范围/结果 |
| --- | --- | --- |
| `S -B -m unittest tests.harness.test_service_pg_live_harness tests.catalog.test_temu_service -v` | **0** | **31/31，OK，无 skip**；harness 安全拒绝/模拟调度、Temu 离线合同，不是真 PG 启动 |
| `S -B -m unittest tests.catalog.test_catalog_import -v` | **0** | **12/12，OK，无 skip**；离线导入规范化/边界与无副作用合同 |
| `py -3 -B tools/read_web_demo.py --help` | **0** | 实际脚本正常输出帮助，无监听器启动 |
| `py -3 -B -m unittest -v tests.web.test_web_read.WebReadTests.test_html_escapes_and_security_headers` | **0** | **1/1，OK**；内存 repository/ASGI 渲染列表、详情、进度 HTML，检查转义和安全头 |
| `py -3 -B -`（内联静态完整性检查） | **0** | 46 文件既有哈希、7 空标记、23 本地链接、AST import、41 迁移布局 |
| `py -3 -B -`（内联暂存范围/秘密/tree/hash 检查） | **0** | 53 暂存项准确、无多余 tracked 修改，记录 tree/diff hash |

PowerShell 将 unittest 的正常 stderr 格式化为 NativeCommandError 记录，但解释器实际退出码均为 0，unittest summary 均为 OK；不是以格式化记录替代实际退出码。本轮测试输出/摘要及逐路径 add、提交推送记录见 `commands.log`。早期 Tee-Object 曾将 UTF-16 追加到 UTF-8，日志已据真实工具输出规范化为可读 UTF-8，未因此重跑测试或改写测试结果。

### 旧失败保留，不外推通过

旧 service venv 仍按前轮证据缺 Jinja2，未安装、未改环境、未在该 venv 重跑 Web 路径；系统 `py -3` 两条指定路径通过不覆盖旧 venv 失败。前轮广域回归的 service 31 errors / 系统 50 errors、旧 skips 及迁移前后逐例 changed=0 的证据保留，本轮没有重跑全量对照，也不称全量全绿。

### 未执行

真实 PostgreSQL/迁移、生产服务部署或监听、真实数据库读写、浏览器验收、1688/模型/飞书/桶/图床/Temu 供应商、生图跨服务投递、付费调用、压测/容量与故障矩阵均未执行。前轮隔离 PG 与 autoexcel HTTP 历史证据仅复用为历史背景，不算本轮真实通过。

## 排除项与最终状态

**Tracked 工作树与 index 均无剩余差异；不是整个目录完全 clean。** 剩余 8 个未跟踪文件均为原有 `plan/` 内容，已排除且未删除：

```text
plan/B-PC-选品-PG服务与生图结果入库.md
plan/B-PC-选品程序-产品库导入与并发改造.md
plan/billion-context-task/npm-cache/_cacache/content-v2/sha512/e0/0e/cec54e273242563038f981adb4c14d3af97e817461b469a202e944ed3b0d93daf5ab8a8500e58c7eb100e6db31f94344fc571c731ca5a525031f8e22d55b
plan/billion-context-task/npm-cache/_cacache/index-v5/e8/56/c995d32238ea731746417b82bdca0e4c32042826c2654f83db68d39335a8
plan/billion-context-task/npm-cache/_logs/2026-11-16T12_56_38_902Z-debug-0.log
plan/billion-context-task/npm-cache/_update-notifier-last-checked
plan/catalog-20261116-review.md
plan/catalog-20261116-source-inventory.json
```

Ignored 摘要：`.service-pg-20261117-*` 隔离目录及 service venv、`.temu-pg-20261117-*` 验收目录、`.test-tmp/`、`.venv/`、`artifacts/`、`reports/`、根/selection_pipeline/autoexcel/tools/migrations 的 `__pycache__/`；环境/凭据/db/cache/venv 及报告均未强制加入索引。没有清理或复制其内容。

## A 端取证交接

本目录交付：`REPORT.md`、`commands.log`、`SYNC-MANIFEST.json`。manifest 顶层 `reviewed_commit` 为最终提交，仅有 **REPORT.md 与 commands.log 两项**绝对 `source_path` / `sha256`；不含源码文件、env、db、凭据或 manifest 自身。

A 仅按这两项路径 scp 两个报告/日志文件并核对 SHA-256；**不 scp 源码目录、env 或数据库**。本代理未执行 scp，未声称 A 已接收。Git 发布终点已完成，无需 A 拷贝源码再次提交。

简单执行顺序：现场与旧证据核实 → 定向离线测试/完整性和秘密检查 → 逐路径白名单暂存/审阅/tree/hash → commit → 普通 push → ls-remote OID 核对 → 双文件报告清单。后续环境补依赖、真实联调、CI 和生产部署均是独立获授权任务，不在本轮继续实现。
