# REPORT — deployer-readme-cleanup-20261117 / imagegen-deployer-doc / attempt-01

离线测试通过；真实联调未执行

## 执行身份

- 模型标识：provider `newapi-claude`，model `公司-claude-opus-5-5`（C 档案 Claude 主编辑，由 `fallback-C-claude.patch.yml` 加载）。没有降级，也没有交给 GPT 编辑。
- 技能：已加载 readme-crafter-skill，以及 repo-integrity、style-guide、quality-checklist、worked-examples。
- **project-fast-git-sync 不可用**（本机技能目录中找不到），因此按任务给定的白名单规则生成 SYNC-MANIFEST.json。
- 仓库：`main` 分支，HEAD `d1bb65e`（与 origin/main 一致）。**未 commit、未 push、未部署、未做生产迁移。**

## Git diff 摘要

| 文件 | 变化 | 说明 |
| --- | --- | --- |
| `README.md` | 重写，159 行 → 155 行（diffstat +157 / -103） | 面向部署者的中文 README |
| `SERVICE.md` | 修改 1 行 | 第 44 行末尾追加 `docs/TESTING.md` 的链接；原有开发说明保留 |
| `docs/TESTING.md` | 新增（untracked） | 承接从 README 移出的开发和测试内容 |

没有修改任何 `.py`、迁移、合同、fixture 或测试文件。4 个既有 untracked 文件（B-PC 规划 md、web/design-plan.md、web/frontend-checks.md、web/preview-server.cjs）保持原样未动。

### README 新结构

1. 简介和能力边界警告：只能离线运行；模型是 8×8 占位图或 loopback 替身；图床是 fake，URL 不可访问；选品只能是 loopback；不能产出真实商品图。
2. 依赖与版本：直接依赖的版本取自 lock 文件，并与本机已安装版本核对过；还说明了 Python 3.12、PG 18.x，以及选品需要提供的两个 HTTP 接口。
3. 一次性安装：`py -3.12 -m pip install --no-cache-dir -r requirements-service.lock`。**不包含 venv 的创建和激活**，并用 `--help` / `--version` 自检。
4. 配置：8 个环境变量，与代码和示例 JSON 逐一对应。
   - 单独一小节说明选品配置的作用：`url`、`task_token`（注册任务）、`result_token`（回传结果），不要与用户令牌混用，以及离线模式只允许 loopback 的限制。
   - 附 PowerShell 占位示例。
5. 独立 PG 与迁移：用 SQL 建专用角色和库。迁移可以由 API 启动时自动执行（并警告 API 一启动就会写库），也可以用 `psql -1 -v ON_ERROR_STOP=1` 手动执行。worker 不迁移；down SQL 在有任务时拒绝回滚。
6. 启动：API 和中文 Web 是同一个 uvicorn 命令，从 `/` 访问工作台；worker 首次建议用 `--concurrency 1`。明确说明没有 Docker、系统服务或进程守护配置。
7. 首次使用与验证：首页返回 200、未带令牌返回 401；工作台 6 个操作步骤；API 接口表。
8. 停止：Ctrl+C，先停 worker，正在执行的任务会先排空；强制结束可能使任务进入 unknown。
9. 常见错误：14 条，错误码都取自代码。
10. 更多文档链接，以及“没有 LICENSE”的提示。

### 从 README 移出的内容（迁到 docs/TESTING.md，或因不适合部署者而删除）

- 测试命令、测试分类、`test_pg_api` 对 PG 的要求、并发 skip 说明 → docs/TESTING.md。
- 旧 CLI 用法、schema 链接、实现入口链接、维护原则 → docs/TESTING.md。
- 删除了以下验收叙述：“前轮已验……”、“本次文档发布执行……”、“暂不提供产品截图”、验收分层。这些是开发验收报告的语气，不再保留（“真实联调未执行”的边界已由顶部警告覆盖）。
- 删除了 README 中指向 `tests/test_pg_business.py` 和 `tests/test_pg_api.py` 的“业务示例”链接，因为部署者不需要读测试代码。
- 删除了三项目职责表和 mermaid 图。其中的必要信息（选品负责商品，回传接口和合同名，图床是唯一输出）已并入配置一节和警告块；回传信封细节留在 SERVICE.md。

## 根目录 test_*.py 迁移和删除清单

**旧路径 → 新路径：（空）**
**删除：（空）**

原因：仓库根目录现在没有 `test_*.py`（已用 Get-ChildItem 检查，包括被 ignore 的文件），`git log --all` 中也从未出现过根目录的测试文件。11 个测试模块原本就都在 `tests/`，import 方式（tests 目录作为顶层，`from imagegen_service ...`）在 discover 下工作正常，不需要修改。所以这一项没有任何操作；我没有为了凑工作量去移动文件，也没有删除任何测试。

## 测试结果

| 项目 | 改动前 | 改动后 |
| --- | --- | --- |
| 发现数量（discover -s tests） | 81 / 加载错误 0 | 81 / 加载错误 0 |
| 离线回归（10 个模块） | 运行 75，失败 0，skip 2（既有） | 运行 75，失败 0，skip 2（既有） |

- **未执行**：
  - `test_pg_api.py`（6 个用例，需要专用测试 PG 127.0.0.1:25437，并会建库）；
  - 两个历史 runner；
  - 真实模型、图床和选品联调；
  - 浏览器验收；
  - 5/24 并发；
  - 实际启动 API 和 worker（API 一启动就会对 DSN 执行迁移）。
- **既有 skip**：`test_pg_concurrency` 中 2 个（用户取消）。`test_contracts` 中的 symlink 条件 skip 这次没有触发。
- **既有失败**：无。
- **新增 skip**：无。
- 详细结果见 CHECKS.md，完整命令记录见 commands.log。

## 过程中的问题（如实记录）

- 第一次跑基线时用了 `python -m unittest tests.test_xxx` 的写法，结果出现 1 个 import 错误。原因是 `tests/` 不是包，属于我的调用方式错误，不是仓库本身的失败；改用 `discover -s tests` 后全部通过。
- 辅助脚本 `run_offline.ps1` 被 PowerShell 执行策略拦截。我没有申请提权，而是改用 scriptblock 内联执行。它最初带的 `-t .` 参数导致 discover 失败，已删除该参数。
- 用内联 `python -c` 验证选品配置时，PowerShell 把 JSON 里的双引号吃掉了，造成一次误报。改用 `$env:` 加临时脚本，按 README 的示例写法复验后通过。这说明 README 用 `$env:` 赋值的示例是可行的。
- 系统级 `py -3.12` 没有安装依赖，运行 `--help` 会报 `psycopg` 缺失，这是预期行为（README 第 2 步就是安装依赖）。我**没有往系统解释器安装任何包**；命令入口的验证都在仓库已有的 `.venv` 中完成（该解释器版本相同，依赖版本与 lock 文件一致）。

## 辅助文件（只在 artifacts 中，目录已被 git-ignore，不在同步白名单内）

- `count_discovery.py`：统计 discover 数量。
- `run_offline.ps1`：逐模块跑离线回归。
- `doc_checks.py`：检查链接、环境变量一致性和禁用内容。
- `baseline-run.txt` / `after-run.txt`：两次回归的输出。
- `PLAN.md`

## 文件哈希（SHA-256）

| 文件 | 字节 | sha256 |
| --- | --- | --- |
| README.md | 13252 | 9734d20d1c91cf4d2423426de3d0b8579761fbd9fbb623322da94de81f70af8b |
| SERVICE.md | 5731 | f1da732ef326a749fa1ab5d5b9ea904a6413cd8768d947d9c4c350df6d4948a5 |
| docs/TESTING.md | 3927 | 32e1389da82f0818125d45a871891c57c87a18127c15457e91e8528ae9b8a554 |

4 个同步文件的哈希记录在 SYNC-MANIFEST.json 中。

## 自审结论与遗留风险

- README 中所有命令、变量、错误码和路由都和代码逐一核对过。没有声称替身可以用于生产，也没有编造 Docker、systemd 或启动器。
- **风险 1**：README 写的 PG 18.x 是“已验证版本”，没有测试过更低版本，是否兼容未知。
- **风险 2**：手动迁移的 `psql` 命令没有实际执行过（本机 PATH 里没有 psql，而且任务禁止迁移任何库）。命令写法取自迁移文件头部的注释和 SERVICE.md。
- **风险 3**：首次使用的 6 个步骤来自前端代码和原 README，本次没有做浏览器点击验证。
- **风险 4**：仓库 `core.autocrlf=true`，新写入的文件是 LF，Git 提示提交时会转换成 CRLF，这不影响内容。
- `docs/TESTING.md` 是新文件，未提交；提交时需要和 README 一起 `git add`，否则 README 里的链接会失效。
