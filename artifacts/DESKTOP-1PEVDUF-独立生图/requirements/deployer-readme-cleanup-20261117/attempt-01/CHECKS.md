# CHECKS — deployer-readme-cleanup-20261117 / attempt-01

离线测试通过；真实联调未执行

## 1. 测试发现数量（unittest discover -s tests）

| 时点 | 模块 | 用例 | 加载错误 |
| --- | --- | --- | --- |
| 改动前 | 11 | 81 | 0 |
| 改动后 | 11 | 81 | 0 |

根目录 `test_*.py` 改动前后都是 0 个，Git 历史中也从未出现过。没有迁移、没有删除、没有新增 skip。

## 2. 离线回归（10 个模块，排除 test_pg_api）

| 模块 | 改动前 | 改动后 |
| --- | --- | --- |
| test_contracts | 9 OK | 9 OK |
| test_handoff | 12 OK | 12 OK |
| test_host_transport | 8 OK | 8 OK |
| test_host_wiring | 7 OK | 7 OK |
| test_output_assets | 7 OK | 7 OK |
| test_pg_business | 1 OK | 1 OK |
| test_pg_concurrency | 2 OK (skipped=2) | 2 OK (skipped=2) |
| test_review_regressions | 10 OK | 10 OK |
| test_self_hosted | 7 OK | 7 OK |
| test_service | 12 OK | 12 OK |
| 合计 | 75 运行（73 通过 + 2 既有 skip），0 失败 | 同左 |

## 3. 未执行的测试（不是失败）

- `tests/test_pg_api.py`（6 个用例）：需要 `127.0.0.1:25437` 上的专用测试 PG，且会建库并保留数据。本机未为本任务准备该实例，因此没有运行。
- `tests/run_core_regression.py`、`tests/run_service_core.py`：历史验收 runner，依赖固定 PG 端口，并会写入旧的 artifacts 目录，因此没有运行。
- 真实模型、真实图床和真实选品联调；浏览器点击验收；5/24 并发和压力测试；按 README 实际启动 API 和 worker（会对 DSN 执行迁移，因此禁止对任何库执行）。

## 4. 既有 skip 与失败

- `test_pg_concurrency.py`：2 个用例显式 skip（"Cancelled by user: do not run concurrency/pressure acceptance"），改动前就已存在。
- `test_contracts.py:79` 有条件 skip（操作系统拒绝创建 symlink 时触发）。本机两次运行中它都未被触发：test_contracts 运行 9 个、0 个 skip。
- 改动前没有失败。用 dotted 模块名运行时出现过 `No module named test_pg_api`，这是调用方式的问题（`tests/` 不是包），按仓库约定的 `discover -s tests` 运行则通过。

## 5. 文档检查

| 检查 | 结果 |
| --- | --- |
| README / SERVICE / docs/TESTING 本地链接 | 全部能解析。`docs/TESTING.md` 是新增文件，未提交（本任务不允许 commit） |
| 环境变量一致性（README / 代码 environ.get / 示例 JSON） | 三处完全一致，共 8 个变量 |
| README 中 venv / virtualenv / Activate | 0 |
| README 中绝对路径（C:\ D:\） | 0 |
| README 中 artifacts / reports 链接 | 0 |
| README 中内部测试数字 | 0 |
| README 中 Docker / systemd / launcher | 1 处，即明确说明“本仓库没有提供 Docker、系统服务或进程守护配置” |
| README 章节顺序 | 依赖版本 → 一次性安装 → 配置 → 独立 PG 与迁移 → 启动 API / worker / 中文 Web → 首次使用与验证 → 停止 → 常见错误 |
| `git diff --check` | 干净 |

## 6. 命令与配置入口（真实执行）

| 命令 | 结果 |
| --- | --- |
| `-m imagegen_service.worker --help` | exit 0，参数与 README 一致 |
| `-m uvicorn --version` / `--help` | uvicorn 0.34.2，帮助中有 `--factory` |
| `-m imagegen_service --help`、`validate-input fixtures\two-colors` | exit 0；`{"valid": true}` |
| worker 未设置 DSN | `IMAGEGEN_DATABASE_URL is required`，exit 2 |
| create_app 配置缺失或非法 | `IMAGEGEN_DATABASE_URL_REQUIRED` / `IMAGEGEN_TOKENS_JSON_REQUIRED` / `IMAGEGEN_TOKENS_JSON_INVALID` |
| worker 未设置 OFFLINE | `EXPLICIT_OFFLINE_MODE_REQUIRED_REAL_MODEL_UNCONFIGURED` |
| README 中的 PowerShell 配置示例 | JSON 能正确解析；loopback 选品通过；非 loopback（含 https）返回 `CATALOG_CONFIG_UNAVAILABLE` |

上表中的错误码都与 README“常见错误”表一致。
