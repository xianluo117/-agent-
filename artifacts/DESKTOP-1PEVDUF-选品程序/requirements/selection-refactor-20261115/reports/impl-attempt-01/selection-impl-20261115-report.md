# selection-impl-20261115 / attempt-01 实施交付

requirement_id: `selection-refactor-20261115`

## 结论与边界

本轮已实际实现首批 PG 查询适配基础、只读网页及受控 CSV 导出纵向链路；不是仅规划。交付级别是**合成数据可验收的第一切片**，不是生产上线、PG 全量迁移或旧入口退役。未配置/连接测试 PG，因此绝不将 SQLite 或 SQL 编译测试表述为 PG 集成通过。

- 工作区：`D:\Code\xuanping-worktrees\selection-refactor-20261115`
- 分支：`refactor/selection-refactor-20261115`
- HEAD/base：`d1ba56de982677c89e6f663ddb73643f85cfa91b`
- 初始两份 plan 未跟踪；已完整读取，旧选型待定由用户本轮确认覆盖。
- 所有修改在本 worktree；Git 共享元数据只读，无提交、推送、合并、主仓库修改。
- 未读生产 DB、未启动/改动 PG 服务、未调用外部业务接口；未运行现有 CLI 做现场查询/初始化。旧单元测试中 mock CLI 和临时 SQLite 测试不等于调用生产入口。
- 旧源码入口、SQLite writer、尺码规则、滑档及飞书保鲜逻辑均未修改。未实施未批准滑档。
- 技能及 AGENTS 检查见步骤记录。无实际浏览器操作；HTTP 测试不冒充浏览器实际用户验收。没有沙箱扩大权限或 add-dir。

## 实际改动 / diff 摘要

| 文件组 | 内容 |
|---|---|
| `selection_pipeline/query_contracts.py` | 版本1 Principal、商品/分页/批次 DTO、ReadRepository Protocol；默认空权限；显式字段白名单 |
| `selection_pipeline/pg_schema.py`, `pg_read.py` | SQLAlchemy Core + psycopg3；五张专用投影表；精确组织/店铺二元组与批次成员授权；只读 repeatable-read 快照、参数绑定、有限连接池及超时 |
| `alembic.ini`, `migrations/**` | `0001_read_projection` 迁移；离线 SQL；显式 URL 与 online opt-in，无环境自动读入/请求触发 DDL |
| `selection_pipeline/web_read.py`, `templates/read_*.html` | FastAPI + Jinja2 无 HTMX；列表、详情、筛选、分页、批次进度 HTML/API；默认拒绝认证；禁止隐藏字段筛选推断 |
| 导出（同 web 文件） | 独立 CSV，不调用 autoexcel；CSRF/Origin、独立导出权、审计 fail-closed、行/字节/数量/TTL/频率/并发上限、公式注入防护、每次下载重新鉴权 |
| `selection_pipeline/read_demo.py`, `tools/read_web_demo.py` | 合成数据与标准库 HTTP→ASGI 验收桥，仅 127.0.0.1；不是生产服务器 |
| `test_pg_read.py`, `test_web_read.py`, `test_read_http.py` | PG 方言/mock/离线迁移、ASGI 安全、真实 loopback HTTP 测试 |
| `tools/run_isolated_tests.py` | 项目临时目录、环境清理、尽力型 Python I/O 守卫；阻断普通 psycopg 连接；不宣称 OS 沙箱 |
| `requirements-read-web.txt`, `reports/dependencies-installed.txt` | 获准组件版本范围与本次实际安装版本记录；仅安装本项目 .venv |
| `.gitignore` | 仅增加 `.test-tmp/` |

注意：`git diff --stat` 对未跟踪新增源码不显示，不能将其“1行修改”误认为本任务全部代码量。新增文件保持未跟踪，不代为 git add/commit。

## 查询/权限/数据口径

- 认证是服务端注入的同步端口；无配置时所有业务路由拒绝，客户端角色头不作为身份。
- 字段许可默认空；原始 source/rules/checkpoint/receipt 与 DSN 从不进入网页 DTO。
- 查询授权精确到 org/shop 成对作用域 AND 批次；隐藏字段不能通过搜索/筛选/排序或进度反推。
- 商品列表/详情为最新摘要；批次进度按冻结成员代次，商品数和阶段任务数分开，unknown/blocked 不算成功。
- 同一查询的 count/page 共用快照；导出单独快照，不承诺跨 HTTP 请求快照一致。导出忽略分页，使用相同过滤和稳定排序。
- 共享相同 ID 的多个授权租户：v1 详情/批次接口缺少租户参数时保守拒绝歧义，不随机选行。
- 导出默认最大1000行、1MB、16个进程内产物、120秒 TTL、每用户10秒间隔；审计记录完整租户/商品/代次元组及文件 hash。具体生产配额和保留策略待批准。
- 产物/配额为进程内，重启失效；生产需批准并注入持久审计及有界超时认证/审计回调，当前无生产认证设施。

## 实际命令与测试结果

所有命令工作目录为本 worktree，Python 为 `.\.venv\Scripts\python.exe`（Python 3.12）。

1. `py -3 -m venv .venv`：exit 0。
2. `.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir -r requirements-read-web.txt`：exit 0。仅依赖仓库下载，无业务外呼。
3. `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_size_mapping test_text_business_rules`：27通过，exit 0。
4. 旧回归首轮：`tools/run_isolated_tests.py test_recovery test_feishu_incremental test_batch_stop test_guarded_resume test_reassess test_candidate test_product_number test_backup test_autoexcel test_delivery_manifest test_delivery_runner test_continuous_delivery`：321 tests，31 errors，exit 1。原因包括缺 pypinyin/Pillow、守卫未解码临时 SQLite file URI 引发后续 KeyError。没有改旧业务代码来掩盖问题。
5. `.\.venv\Scripts\python.exe -m pip install --disable-pip-version-check --no-cache-dir Pillow pypinyin`：exit 0（已有业务依赖，不是新业务选型）。修复守卫 URI 校验，仍仅允许 `.test-tmp`。
6. 首次全量：`.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`：431 tests，2 errors，exit 1；仅 test_image_smoke 创建临时 `.env` fixture 被守卫误拦。原日志 `reports/tests-full.txt` 保留。修复为只允许项目 `.test-tmp` 内 fixture，不开放真实 `.env`。
7. `tools/run_isolated_tests.py test_image_smoke`：9通过，exit 0。
8. `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_pg_read test_web_read test_read_http`：31通过，exit 0，见 `reports/tests-read-slice.txt`。其中14项 PG 编译/mock/离线迁移，15项 Web ASGI，2项真实 loopback HTTP。PG 14项无 live DB、无 SQLite fallback。
9. 最终全量复测：结果见 `reports/tests-final.txt`（下方最终结果补记）。
10. `pip check`：No broken requirements found，exit 0；`git diff --check`：exit 0。

说明：早期子 Agent 使用系统 Python 缺依赖导致 import failure/skip，后均使用项目 .venv 复测通过；SQLAlchemy 的 Windows platform 探测子进程被自建测试守卫拒绝后，改为提供架构提示，未解除子进程守卫。这些是自建测试守卫拦截，不是绕过 DSH ACL。日志中 PowerShell 将 unittest stderr 包装为 NativeCommandError 文本；是否失败以命令退出码和 unittest 结尾为准。

## 独立审查及修复

只读审查 Agent：`e356301b-f2a7-4ec4-b4ab-68efada2d53b`，已收齐初审及最终 delta 审查。

- 下载等待全局锁 → 非阻塞获取，忙时429；补并发测试。
- 空结果/审计时间遗漏 → 回调返回后检查耗时；明确回调需自己实现超时，Python 不能强制取消运行中回调。
- 审计商品ID缺租户 → 改完整 org/shop/id/generation 元组。
- 字段筛选/排序泄露 → 按字段许可拒绝；状态进度要求 status 许可。
- 隔离守卫表述过强 → 清理继承环境、阻断普通 PG connect，准确声明尽力型；只允许临时合成 SQLite/.env，修复 bytes 路径解码。
- 最终审查认为无阻碍“首批PG基础/合成切片”交付的问题；不等于生产安全签认。

## A 验收启动命令（合成数据，不连接PG）

```powershell
# 在指定worktree执行；依赖已安装至本项目.venv
.\.venv\Scripts\python.exe -B tools/read_web_demo.py --port 8765
```

启动输出一次性合成 cookie。匿名打开 `http://127.0.0.1:8765/products` 应拒绝；将该次输出的 `selection_demo=<token>` 作为 Cookie 发送即可验收，例如：

```powershell
curl.exe -H "Cookie: selection_demo=<本次输出token>" "http://127.0.0.1:8765/products?page_size=2"
curl.exe -H "Cookie: selection_demo=<本次输出token>" "http://127.0.0.1:8765/products/1"
curl.exe -H "Cookie: selection_demo=<本次输出token>" "http://127.0.0.1:8765/batches/demo-batch/progress"
```

浏览器验收可在开发工具中设置该本机临时 cookie 后刷新；列表有过滤/分页/详情/批次/导出表单。合成 cookie 只为验收，不是生产认证方案，不写入报告或持久配置。退出 Ctrl+C，产物与凭证失效。该 stdlib 桥不支持生产并发、TLS或完整ASGI生命周期，不得暴露公网/其他网卡。

全套可重复验收：

```powershell
.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py
```

PG离线迁移查看见 `migrations/README.md`，不要执行在线升级。本轮不提供带凭据的生产启动或迁移命令。

## 未验证/下一闸门

1. **无授权测试PG**：DDL真实执行、psycopg网络/类型行为、角色SELECT-only拒写、锁/并发/故障/性能均未验证。需独立测试实例授权，不准启动/改现有服务。
2. 本轮5张查询投影表不等于26种业务持久表迁移；writer、历史证据/回执/outbox、租约CAS、投影填充/增量保鲜、迁移/回退对账待后续实现。当前旧系统仍原样工作，没有切换事实源。
3. 生产身份设施、TLS/ASGI服务器、持久导出审计、字段矩阵/配额业务签认尚未选定，按要求停止该部署部分；没有安装 Uvicorn/新认证产品。
4. PG全链真实 HTTP、目标用户/网络浏览器验收、容量SLO、真实旧入口保鲜和故障回退未完成。合成通过不能触发旧入口退役。
5. 无依赖漏洞库审计或跨Python版本矩阵；实际版本记录不是可重现 hash-lock。
6. 隔离测试守卫不是通用恶意代码沙箱；仍允许loopback供HTTP/asyncio，native/其他驱动不由Python audit全面覆盖。只用于已审查合成测试，不能据此推导生产访问授权。
7. 滑档D1–D9继续待确认，未实施。

## 最终结果补记

最终全量 `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`：**431 tests / 94.278s / OK / exit 0**，无 skips。日志 `reports/tests-final.txt`。计数包含旧测试模块导入产生的重复用例，不应表述为431个独立业务场景。31项新增切片测试包含其中；PG仅离线/mock，仍未验证真实PG。

最终 HEAD/branch 未变，无 staged 变更；tracked 修改仅 `.gitignore`；全部新增源码/迁移/测试/报告及原两份 plan 未跟踪。精确逐文件状态见 `reports/git-status-final.txt`；未进行 git add/commit。
