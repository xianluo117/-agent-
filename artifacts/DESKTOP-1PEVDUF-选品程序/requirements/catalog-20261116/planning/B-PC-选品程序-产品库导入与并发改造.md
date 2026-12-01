# B-PC 选品程序：产品库导入与并发改造规划

## 0. 本轮身份、边界与结论

| 项 | 本轮实测/约束 |
|---|---|
| requirement / task / attempt | `catalog-20261116` / `catalog-20261116-plan` / `attempt-01` |
| hostname / cwd | `DESKTOP-1PEVDUF` / `D:\Code\xuanping` |
| session_id | `session-fdec2426-681a-42ce-8436-2d846d2ee7d0`，来自运行环境 `DSH_SESSION_ID`，非人工编造 |
| branch / base_commit | `main` / `d1ba56de982677c89e6f663ddb73643f85cfa91b`；未 fetch，不声称远端最新 |
| 阶段 | 规划、源码只读核查；没有业务实现、测试执行、PG连接、浏览器或真实服务验收 |
| 可修改范围 | 仅当前工作区本任务规划/证据文件；旧 worktree 全程只读 |

目标：店雷达文件进入可追溯总产品库；PostgreSQL保存全部业务事实；Redis仅队列/进度/锁/限流/缓存；既有Web接真实PG；确定性初筛、评分、人工快照确认后才可进入原筛选链；按需LLM只给草稿；适配autoimage主图分析与新版三槽策划；生成标准表格、图片、manifest交给独立AutoExcel Agent+MCP。尺码滑档仅登记，沿用旧规则。

本轮不创建业务分支/worktree，不动数据库/配置/服务，不安装，不commit/push/merge/deploy，不调用付费模型/外部业务服务，不读.env/凭据/运行数据库。当前workspace-write且审批关闭；宿主拒绝的操作不换承载方式、不改策略、不请求提权。完成规划后退出，等待A审核。

技能目录已读：browser-skill仅实际浏览器操作适用；design-taste-frontend仅前端建设适用；diagnose-windows-sandbox-acl仅意外访问拒绝适用。本轮静态规划不匹配，主代理及两名只读子代理均未加载不适用技能。当前暴露工具无店雷达/AutoExcel业务MCP；不伪称已加载或已验证，不安装新技能或改DSH。后续实际浏览器验收必须加载当时适用技能；外部MCP由对应独立Agent核验工具目录/权限。

## 1. 整体依赖图（先依赖，后切片）

```text
A审核本规划 + B重核隔离/并行占用
  └─ S0 保真交接：冻结旧dirty成果 → 白名单迁入新worktree → 双端hash → 新业务session
       ├─ S1a 来源数据字典/CSV-JSON纯解析 dry-run（无外呼，无事实写入）
       ├─ S1b 隔离真实PG资源/角色/live基础闸门（不复用生产/原postgresql服务）
       └─ R0 autoimage参考文件版本/hash冻结、适配契约只读审查
S1a + S1b → S1 最小纵向切片：文件 → CLI dry-run/commit → 隔离PG事实 → 投影 → 既有Web只读
S1 → S2 全部旧26表/实例/消费者迁移 + 逐ID对账/备份恢复/live（未达此门不切生产事实源）
S2 + S1 → S3 真实数据Web/认证/权限/受控导出/导入状态（与S2局部并行，发布等S2）
S2 → S4 PG事务outbox → Redis Streams/恢复/租约/锁/限流（不用Redis存事实）
S1字段字典 + S2仓储契约 → S5 总表硬筛/评分/参考群体版本/待确认池
S5 → S6 人工确认快照 → API/Worker双门禁 → 旧筛选链；无确认禁止后续有成本任务
S5 → S7 按需LLM顾问（默认零调用、仅草稿）；采纳 → 新策略草稿 → S5重算 → S6重新确认
S6 + R0 + S2 + S4接口 → S8 主图分析 → 三槽策划 → 每色slot1→slot2/3 → 质量/资产版本
S8 → S9 标准表格+图片+manifest → 外部AutoExcel Agent+MCP → 回执绑定
S2/S3/S4/S6/S7/S8/S9 → S10 全链真实分层验收/迁移回退/A签认
滑档独立D-size决策 → 后续独立任务；不是S1—S10前置，不改变本轮旧业务规则
```

S1仅在新隔离PG建立新目录事实，并不宣称全旧链已经迁PG。S2未完成前，旧业务继续原事实源；新目录试点与旧生产隔离、无双写，不自动调旧链/模型/生图/交付。S4未就绪可用同契约受控本地worker，不减少PG事实/门禁；先完成PG事实与outbox契约再接Redis。S3首版可先只读，后续显式引入导入/策略/确认命令面，不能把旧只读授权扩成写权限。

## 2. 真实现状与证据（附件不是现场事实）

以下简写根仅用于表格阅读：W=`D:\Code\xuanping-worktrees\selection-refactor-20261115`，M=`D:\Code\xuanping`，R=`D:\Code\xuanping-worktrees\selection-refactor-20261115\backup\temuautoimage-main\temuautoimage-main`。源码行号是本轮读取版本，不是未来版本承诺。

### 2.1 Git与并行占用

- `git worktree list --porcelain`实测两处：M/main与W/refactor/selection-refactor-20261115，HEAD均为`d1ba56de982677c89e6f663ddb73643f85cfa91b`。
- M开始时tracked staged/unstaged diff均空；未跟踪为两份旧选品规划和`plan/billion-context-task/`。后者非本任务，不读其内容、不覆盖、不归入迁入包。
- W实测仅tracked `.gitignore`增加`.test-tmp/`一行；staged为空；`git ls-files --others --exclude-standard | Measure-Object -Line`为**487**。包含PG/Web源码、测试、migrations、tools、报告、backup与.taste-skill；**不是487份均可迁入的业务源码**。`git diff --stat`只有1行绝不等于前序成果只有1行。
- W旧业务tracked源码未改；额外只读逐文件SHA256比较主目录30个既有Python源，输出`Compared=30 Same=30 Different=0`。主项目没有W新增的PG/Web切片。新worktree仅从旧HEAD创建绝不包含这些未跟踪成果。
- `.git`及worktrees元数据可见范围未发现`*.lock`。可见python进程ID为4492、9184、11200、24068；未读取命令行/环境/打开文件，不能证明其任务归属或可终止。未探测端口、未停进程；负责人在S0重核旧演示服务和并行任务租约。旧报告记18766演示监听不代表本轮实时端口事实。
- 本轮本地无后台job；只读子代理c57a3cc5-464b-41c6-84a9-d4fed1bfb34f核autoimage/来源，e19c0807-9765-4f80-86ce-1887d0a852db核PG/Web。跨会话任务注册不可见，不能声称全机无并行任务。

### 2.2 业务与基础设施

| 本轮证据 | 结论与限制 |
|---|---|
| M/plan/B-PC-选品程序-选品流程改造.md:45-60；W/reports/pg-validation-26-table-scope.md | 26种显式旧业务表，不等于26个DB文件；实例/行数/运行路径尚未盘点，不能仅替换Storage |
| W/selection_pipeline/pg_schema.py:1-56 | `selection_read`仅products、generations、batches、batch_memberships、generation_tasks五张查询投影，不能称完整事实库 |
| W/selection_pipeline/pg_product_number.py、pg_delivery_receipt.py、pg_backup_receipt.py；W/migrations/versions/0001_read_projection.py—0004_backup_receipts.py | 三种旧业务表有PG adapter及迁移代码；未接旧主链/未真实迁移，其他23种缺实现；物理表名与旧名可能不同，必须建映射 |
| W/requirements-read-web.txt:1-6；W/reports/selection-impl-20261115-report.md:12,22-30 | 已有SQLAlchemy Core、psycopg3、Alembic、FastAPI/Jinja2实现；范围SQLAlchemy>=2.0,<2.1；psycopg[binary]>=3.2,<4；alembic>=1.13,<2；fastapi>=0.115,<1；Jinja2>=3.1.6,<4。历史报告称当时用户确认覆盖旧待选，本轮不据旧规划误称“没有Web”或另搭脚手架 |
| W/selection_pipeline/query_contracts.py:8-74；W/selection_pipeline/web_read.py；W/selection_pipeline/pg_read.py | Principal/ReadRepository已实现默认拒绝、字段/组织店铺/批次授权；PG读投影接口存在。没有来源→事实→投影填充链；生产身份/TLS/持久审计未验收 |
| W/reports/selection-impl-20261115-report.md:35-44 | 合成导出默认1000行、1MB、16份内存产物、120秒TTL、每用户10秒；内存审计/配额重启失效，不是生产部署规格 |
| W/tools/run_task_pg_cluster.py:14-22 | 当前入口直接打印BLOCKED并返回2，无bootstrap副作用；不能拿它当可恢复初始化器直接再跑 |
| W/reports/selection-pg-private-bootstrap-20261116-report.md:7,19-27 | 历史`PSSecurityException: running scripts is disabled`在脚本加载阶段发生，尚未执行Set-Acl；不得inline/icacls/ExecutionPolicy Bypass重试；历史ACL未收紧，不等于本轮拒绝 |
| W/reports/pg-bootstrap-source-diagnosis.md:9-11；W/reports/selection-pg-live-20261116-report.md | 历史initdb含`could not create restricted token: error code 87`、`could not re-execute with restricted token: error code 3`及不受支持`--pwfile=-`路径；尚无live成功，未证明pwfile修复后87/3行为 |
| W/selection_pipeline中检索dianleida、pending_confirmation、confirmation、redis、Redis、advis | 仅图片本地write-confirmations和pg_advisory命中，未发现目录导入、Redis Streams、总表人工确认或顾问入口；此结论限该源码范围，不推断全机 |
| W/selection_pipeline/stages.py、rules.py、size_mapping.py | 旧主链原档S/M/L/XL/2XL裁剪，不滑档/不取交集/不补码；size_mapping独立工具不构成接入许可 |

### 2.3 来源、参考工程与测试事实

- R真实存在；其根及上层无独立`.git`，参考路径`git ls-files`无输出。`git -C R rev-parse HEAD`落到宿主xuanping，**不得将d1ba56d冒充autoimage版本**。采用文件内容hash冻结，参考Git版本记“不可取得”。关键契约与hash见第8节及本任务审查记录。
- 本轮对`D:\code\店雷达数据下载\dianleida.py`及`D:\code\店雷达数据下载\plan\协议查询与导出执行方案.md`的Test-Path均false，glob指定根报系统找不到指定文件（os error 2），不是权限拒绝。未全盘搜索/猜测其他项目位置。用户/A需提供准确路径、可读导出样例及字段字典；附件中的字段先列为待核，不当真实字段口径。未知来源不阻塞合成契约，但阻塞真实店雷达验收。
- W/reports/frontend-redesign-20261116-report.md:86-103最新历史报告声称50 tests / 3.637s；完整518 tests / 98.855s / OK / exit0。**仅报告级证据**：在可见reports文本日志中未找到对应50/518原始测试尾，不能声称已核对应日志。可逐行核验的原始尾为W/reports/pg-private-tests-full.txt:1150-1153：`Ran 510 tests in 97.540s`、`OK`，对应private报告称exit0。历史runner含旧模块导入重复用例，不是相同数量的独立业务场景；本轮没有重新跑测试。
- W/reports/frontend-redesign-20261116-report.md:112-140为合成loopback浏览器筛选、分页、详情、进度、CSV、viewer/移动端证据；不是PG真实数据、真实身份或A网络验收。
- 离线PG方言、Core合成SQLite合同、Alembic离线SQL与真实PG验证严格分栏；历史所有PG live闸门仍未通过。不能用测试数量、截图或SQL编译代替live。

## 3. S0保真迁入、隔离与任务登记

### 3.1 负责人和工作区建议

A：规划审核、业务/底层选型确认、真实应用验收、原生scp取证；B-集成人：S0保真、文件所有权、依赖集成与报告；B-数据：PG/导入/对账；B-Web：查询/策略/门禁UI；B-任务：outbox/Redis；B-图像：autoimage契约；独立审查者：不参与对应实现、只读审查；环境负责人：获准通道提供隔离PG/Redis与必要私有目录。角色不是已分配的真实人员，派发时登记session与责任人。

建议下一阶段worktree `D:\Code\xuanping-worktrees\catalog-20261116-handoff-a01`、branch `plan/catalog-20261116-handoff-a01`，只做S0；其后S1业务worktree `D:\Code\xuanping-worktrees\catalog-20261116-s01-a01`、branch `feat/catalog-20261116-s01-a01`。**本轮均未创建**，父目录当前不在本session可写授权内；新业务session必须声明新cwd/可写范围。任何branch/worktree改变均开启新业务session，旧只读autoimage session不续接。

### 3.2 不依赖隐式提交的保真步骤（后续执行，本轮不搬文件）

1. 负责人先确认旧worktree所有者/并行任务暂停相关写入；记录主/旧HEAD、完整status（含untracked）、staged/unstaged diff、来源路径、时间及文件所有权。无锁仅是必要非充分条件。未获稳定窗口则只冻结副本、不称最终基线。
2. 冻结**显式允许清单**：旧tracked基线；`.gitignore`补丁；`selection_pipeline`新增PG/Web/模板；`migrations/**`、`alembic.ini`、`requirements-read-web.txt`、相关`test_*.py`、`tools`源码；保留原路径及原始字节/换行。参考autoimage仅选中必需参考文件+hash另存只读材料，不把整个backup作为应用代码。规划与历史报告按单独文档清单取用，不执行其中旧脚本。
3. 本轮`plan/catalog-20261116-source-inventory.json`记录95份白名单源码/模板/测试/迁移文件SHA256与字节数，是起点证据，不是完整迁移包/全仓快照。实施时扩充确认清单、为tracked补丁另存SHA256；旧成果与本规划都纳入交接清单。两次扫描hash稳定才交接。S0退出还须将冻结时全部487项（如数量变化重核）untracked逐路径裁定为迁入/仅证据/排除及原因/待裁定，待裁定必须为0；保留tracked/untracked原分类及目标映射，不为补全清单读取被排除的秘密或业务DB。
4. 禁止`git add .`、隐式commit/stash、reset/clean、覆盖、丢弃、合并旧dirty成果。排除`.env`、凭据、DB/WAL/SHM、生产回执、.venv、.test-tmp、缓存、下载和无关plan目录；不把secret读取后再过滤。现有业务证据仅以后经单独授权的数据迁移任务处理。
5. 从明确base创建目标隔离worktree仅建立底座；随后**显式**传输获准补丁与未跟踪白名单原字节。每目标路径先核不存在/与批准预期一致；冲突即停，不覆盖用户文件。每文件双端SHA256、文件数、字节数，补丁前后hash、Git status分类一致，新增/删除/模式/大小写/换行差异单列；新worktree形成的dirty状态必须如实登记。
6. 执行迁入后的离线回归与独立差异审查，证明PG/Web切片、旧规则、unknown/receipt未丢。报告base_commit + source_manifest_sha256（两者都必要），绝不只报HEAD。
7. 无提交授权时，后续任务各自从同base创建后重复应用该冻结白名单/批准补丁，登记父manifest；不能假装分支包含dirty祖先。将来若用户明确批准前序成果提交，取得真实commit与树hash后才能改为该提交派生；本轮不请求/代做提交。并行任务不得共享同一可写worktree，集成人单写公共契约/迁移链，按已审补丁串行整合并重核hash。

### 3.3 唯一任务绑定（拟议，实际session创建后才填真实ID）

下表每个后续独立目标拥有独立requirement/task/attempt/branch/worktree/session；统一前缀仅供阅读，不能复用已有业务session。各行attempt均`attempt-01`；重试则递增attempt并新session，不冒用旧ID。worktree均在`D:\Code\xuanping-worktrees\`下，表中列末级目录。

| 阶段/owner | requirement_id | task_id | branch | worktree末级 | session |
|---|---|---|---|---|---|
| S0/B集成 | catalog-20261116-handoff | catalog-20261116-handoff-plan | plan/catalog-20261116-handoff-a01 | catalog-20261116-handoff-a01 | 待创建 |
| S1/B数据 | catalog-20261116-import | catalog-20261116-import-slice | feat/catalog-20261116-s01-a01 | catalog-20261116-s01-a01 | 待创建 |
| S2/B数据 | catalog-20261116-pg | catalog-20261116-pg-migrate | feat/catalog-20261116-s02-a01 | catalog-20261116-s02-a01 | 待创建 |
| S3/BWeb | catalog-20261116-web | catalog-20261116-web-live | feat/catalog-20261116-s03-a01 | catalog-20261116-s03-a01 | 待创建 |
| S4/B任务 | catalog-20261116-queue | catalog-20261116-queue-recovery | feat/catalog-20261116-s04-a01 | catalog-20261116-s04-a01 | 待创建 |
| S5/B规则 | catalog-20261116-score | catalog-20261116-score-rules | feat/catalog-20261116-s05-a01 | catalog-20261116-s05-a01 | 待创建 |
| S6/BWeb+任务 | catalog-20261116-confirm | catalog-20261116-confirm-gate | feat/catalog-20261116-s06-a01 | catalog-20261116-s06-a01 | 待创建 |
| S7/B顾问 | catalog-20261116-advisor | catalog-20261116-advisor-optin | feat/catalog-20261116-s07-a01 | catalog-20261116-s07-a01 | 待创建 |
| R0/B图像只读 | catalog-20261116-image-contract | catalog-20261116-image-freeze | plan/catalog-20261116-r00-a01 | catalog-20261116-r00-a01 | 待创建 |
| S8/B图像 | catalog-20261116-image | catalog-20261116-image-adapt | feat/catalog-20261116-s08-a01 | catalog-20261116-s08-a01 | 待创建 |
| S9/B交接 | catalog-20261116-handoff-assets | catalog-20261116-manifest | feat/catalog-20261116-s09-a01 | catalog-20261116-s09-a01 | 待创建 |
| S10/B验收+A | catalog-20261116-accept | catalog-20261116-e2e | test/catalog-20261116-s10-a01 | catalog-20261116-s10-a01 | 待创建 |

若S1a、S1b或S2各表簇被独立派发，必须在父任务登记簿先拆出新的唯一六元组/owner和互不冲突范围，未登记不能并行编码。外部AutoExcel Agent是S9的独立外部子任务，也必须登记唯一六元组/会话，不能借用本项目业务session。滑档只待决策，尚不派发实现任务。

### 3.4 与既有重构目标的范围映射

旧规划第3节目标继续保留，不因本轮总产品库规划而取消；不扩大S1。common/domain/policies/application/ports/adapters分层在S2仓储及S5规则抽取中渐进实现，独立验收核心可无env/DB/飞书/模型导入、确定性与不改输入，并以非牛仔裤合成类目证明复用。LocalJSON/店雷达来源与已发布RuleSet正交在S1来源端口、S2规则事实、S5策略版本中覆盖：导入不隐式拉飞书规则，缺规则fail-closed，绑定rule_set_id/hash与normalizer/policy版本。模板HardMatcher→SemanticSelector→AttributeAdapter三段在S9交接前覆盖：语义只能选硬匹配候选，不越硬条件/裁码，no_match/unknown阻断交付不淘汰基础候选；属性默认值不倒灌事实，body仅消费冻结决策。S10仅在这些继承项对应验收也通过后称本范围全链完成；滑档仍单独延期等业务确认。若任一继承项另行拆任务，必须新增唯一六元组并登记验收依赖，不能静默移除。

## 4. 首个最小纵向切片 S1（可直接拆解执行）

### 4.1 范围、前置与非目标

前置：A审核规划；S0保真迁入通过；准确来源样例/字段口径或明确标注合成来源；隔离PG环境可用且无宿主策略阻止；沿用既有栈的版本确认。B-数据为单写者，Web负责人只在已释放范围接线，独立审查者审查事务/证据/权限。

范围：**一个来源文件 → CLI dry-run → 显式commit → PG目录事实及批次/错误隔离 → 五表只读投影 → 既有Web列表/详情/批次状态**。先JSON/CSV标准库实现，不增加解析依赖；XLS/XLSX在选型与真实格式确认后补适配，未支持格式拒绝并说明，不伪称三格式已完成。首切片不接MCP下载/Redis/LLM/真实图片服务，不迁生产，不自动触发旧筛选链；所有新商品保持未确认状态。

拟议CLI契约（**尚不存在**，名称可审查后定）：

```text
catalog import --source dianleida_1688 --file <受控文件> --mode dry-run --mapping-version <v> --scope <org/shop>
catalog import --source dianleida_1688 --file <同一文件> --mode commit --preview <preview-id> --expected-file-sha256 <hash>
```

独立CLI入口不import旧cli.main、不自动load_env、不实例化Feishu或旧Storage，不从普通文件/argv接密码。PG连接由安全依赖注入/凭据引用；日志不打印DSN、原始行和请求体。dry-run默认只读、无PG事实写入/无外呼，可输出本任务隔离预览报告，不分配业务编号、不创建后续任务。

### 4.2 数据契约与事务

- 拟议实体：source_files（原文件原字节存储引用、SHA256、长度、媒体类型、受控路径、来源/取得时间）；import_batches（租户/来源、文件hash、mapping/parser版本、操作者、计数/状态）；raw_rows（批次、sheet/行号或JSON pointer、原始值/原字节引用、row hash）；products/source_snapshots/product_generations；SKU/evidence关联；row_rejections；projection_outbox。实际命名由统一迁移owner定，不与旧表静默冲突。
- 原始XLS/JSON/CSV不可覆盖。PG保存来源、原文/字节证据引用、hash与关联；二进制原件可受控内容寻址文件存储但不能仅留易变绝对路径，存储布局待选。若拆文件+PG，先持久化/校验不可变原件，再事务引用，孤儿清理延迟且有引用检查。原件损坏/不可用阻断commit或后续读取，不虚报已归档。
- `source_type=dianleida_1688`，身份建议`(tenant, source_type, source_product_id)`，不按标题/URL猜同商品；SKU只按真实source SKU/option关联，文件没有SKU明细时标missing，不造SKU。
- 保留两类hash：file_sha256针对原字节；canonical_content_hash针对有版本的规范化业务字段；raw行hash不等于产品hash。统一编码/Unicode、Decimal、币种、百分比、时间窗/时区、空值/0、集合排序与URL规范化规则后hash；不把不稳定抓取时间加入产品内容hash。口径未明隔离，不猜测“10”是10%还是0.1。
- 幂等层：上传/重试操作key；批次唯一键建议`(tenant, source_type, file_sha256, parser_version, mapping_version, normalizer_version)`；同商品连续重复且当前内容相同，可复用当前代次并追加来源观察/批次关联；内容snapshot可按hash去重，但激活/采集generation epoch单调递增：A→B→A必须创建新epoch，不复活旧A确认。迟到来源按来源时间/序号策略隔离复核，不以到达顺序覆盖当前激活版本；来源无可靠序号时禁止猜测新旧。相同文件不同租户不串用。相同文件不同mapping版本是显式再解析批次，历史原件仍复用；失败重试恢复未完成批次，不改写已接受原行。约束+事务实现，不靠先查后插。
- dry-run预览绑定文件hash、mapping/normalizer版本、行范围、去重/错误统计及必要DB水位；commit重新验证文件与依赖。并发中库内身份/代次变化需重新校验/报告差异，不能照搬旧预览写入；若将来有人依据预览确认商品，必须进入S6确认而不是导入commit授权。
- 状态：row accepted/rejected；partial批次同时存在两者；全部错误批次rejected；全部成功批次accepted。另有processing/failed技术状态和可恢复检查点，不能把技术失败算业务拒绝；多SKU原行允许字段级错误，但实体完整性不足不生成假完整商品。输出各计数及原因码，必须满足输入行=accepted+rejected（逻辑跳过/空白单列口径）；幂等复用不算新建代次。
- 小文件单事务提交目录事实+批次终态+投影outbox；大文件先分块staging和检查点，最终原子发布批次/成员集，避免Web看到半批数据。投影填充幂等并记录事实水位/错误，源事实不由Web投影反向覆盖。断电后按批次恢复，不能从Redis重建事实。

### 4.3 实施顺序与验收清单

1. 冻结真实/合成最小fixture与字段字典、原件hash；确认CSV/JSON实际形态和scope，完成纯解析测试。未知列保留、必要列缺失拒绝、无公式执行/宏执行/外链下载，限制文件/行/字段大小、路径穿越、ZIP炸弹与CSV公式注入。
2. 迁移owner添加目录最小schema/唯一约束/审计、导入CLI和幂等仓储；原业务入口保持不变。对0001—0004既有迁移链先审查，不让新slice随意upgrade head或downgrade他人schema。
3. 隔离真实PG执行schema迁移/权限断言，数据写入后用新连接读回；展示批次accepted/rejected/partial和错误行授权摘要；用既有ReadRepository接投影，验证列表、详情、总数、batch水位一致。
4. 最小测试矩阵：同一文件dry-run两次零事实写；commit两次批次/代次不重复；同商品改一字段新代次且旧证据不变；坏行隔离不吞原始值；事务中断恢复；两进程同时导入；跨租户同ID；哈希不匹配/路径失效阻断；旧Web权限、CSV防公式、viewer/越权；入库后无自动SKU查询/模型/生图/交付；旧规则回归不变。
5. 验收必须分开记录：合成离线解析/合同、真实PG迁移/权限/并发/rollback、合成浏览器、新来源样例真实数据浏览器。未取得来源则真实店雷达项记未测，不用合成冒充；未取得PG则commit的live项未通过，不将S1标完成。
6. 独立审查→发现编号→原owner最小修复→针对性+隔离全量回归→复审→A在真实PG试点Web核对文件/商品ID/批次计数/hash与CSV。A签认只针对该slice，不等于全链完成。

## 5. PostgreSQL全业务迁移 S2 与真实Web S3

### 5.1 迁移范围与分组

旧26种业务表必须逐种登记source DB实例/文件scope、reader/writer、语义、目标schema/表、迁移owner与测试状态：

| 表簇 | 表名 | 保留重点 |
|---|---|---|
| 主调度/流程 | batches, tasks, backup_receipts, flow_products, flow_runs, flow_tasks, flow_events, flow_outbox, flow_routes, flow_table_creations, flow_remote_routes | 成功不可变、任务顺序、冻结规则、检查点、代次、建表unknown与精确outbox ack |
| 候选 | candidate_tables, candidate_routes | 路由、候选软失效/历史，不丢人工字段 |
| 图片 | image_snapshots, image_products, image_tasks, executor_receipts | 来源代次≠资产代次、槽依赖、文件hash、unknown/重试 |
| 交付 | autoexcel_delivery_receipts, delivery_runner_colors | 冻结body原字节/幂等键、颜色映射、外部操作回执 |
| 持续流程 | continuous_products, continuous_batches, continuous_groups, continuous_events, continuous_selection_cache, continuous_selection_intents | 实例scope、付费intent/预算、历史选择证据，不能当普通cache丢弃 |
| 编号 | product_numbers | 全局/作用域唯一、重试稳定、历史编号不可重分 |

这26种加新目录/规则/评分/确认/顾问/资产/交接事实才是完整目标，五查询投影不计入旧26种。三已有PG adapter也必须补实例数据导入导出、主链注入、live并发，不当作已迁完。现有pg_delivery_receipt.py:117-127的finish刻意保持legacy无条件更新，pg_backup_receipt.py:83-93也无CAS且missing finish为no-op；仅delivery的unknown对账有逐字段CAS。兼容旧合同不等于完成多Worker状态机/租约/fencing，新增并发合同须显式版本化审查，不静默改变历史receipt语义。

盘点顺序：先静态入口/配置键及SQLite消费者清单，再在获准数据迁移session中读取明确实例清单/只读元数据和逐ID快照；本轮不扫描业务DB。直接读写者至少覆盖storage/candidate、product_number、autoexcel/delivery、batch_preflight、delivery_manifest、image_delivery、image_executor、image_smoke、delivery_runner、continuous_delivery、reassess、runner、guarded_resume、handlers；handlers.py:203-205、image_smoke.py:85-89/140及batch_preflight.py:75-104借用底层.db，不一定另建connect，旧scope报告并非穷尽清单；不能残留`storage.db`/sqlite3.connect绕过Repository。历史只读归档可以保留，生产业务writer不得隐藏回SQLite。

建议迁移簇：编号/回执既有三切片live → 主流程/事件/outbox/路由 → 候选与连续交付 → 图片/执行/交付绑定 → 消费者全切。每簇独立离线合同/真实PG并发/导入对账，集成人统一迁移链与公共事务端口。

### 5.2 事务、权限、live与切换闸门

- SQLAlchemy Core同步短事务，`FOR UPDATE SKIP LOCKED`领取、产品行锁/固定锁序、generation CAS、owner/lease/fencing；外部调用在事务外。晚到worker不能写新代次；序列化/死锁重试只限无外部副作用事务。
- 原始文本/JSON/请求body字节与hash保留，JSONB仅查询副本；ID先TEXT，时间TIMESTAMPTZ/UTC。迁移nullable CAS、INSERT OR IGNORE、PRAGMA/user_version、JSON提取、rowid顺序与成功不可变触发器，不能机械替换问号SQL。
- 分角色：迁移owner仅离线DDL；事实writer无DDL；worker最小表/函数写权限；projector仅读事实/写selection_read；Web reader仅SELECT授权投影；导出/确认审计writer独立。数据库role不等于终端用户身份；租户过滤在repository强制，若新增RLS列为独立安全设计/压测，不宣称当前具备。
- 测试资源建议独立任务根/PG data/log/private tmp、loopback独占端口（可建议55432但必须再核占用），独立DB/角色，PG16或18兼容门禁与具体补丁来源重新核验；不占5432、不动`postgresql-x64-18`或生产。可自主规划非紧急隔离资源与最小权限，但实际只能在新session获准路径/宿主允许通道执行。历史策略阻断仍未解除，环境负责人先提供合规私有目录或已启动隔离PG；不重跑恒BLOCKED入口充数。
- 真实PG验收：在线迁移版本链/约束/SQLSTATE、双进程同ID竞争/唯一约束、锁等待/fencing、成功不可变、事务rollback/重复提交、读角色拒写、租户越权、repeatable-read快照、断连与进程崩溃恢复；备份恢复到另一隔离DB后逐ID/hash对账。旧live runner仅pin 0001_read_projection，不能拿它验证0002+业务表，必须新增按迁移owner授权范围的测试runner且拒绝碰他人版本。
- 事实切换前：明确所有writer停止窗口/水位，含WAL一致性备份及文件清单；逐表逐ID比行数、PK/FK、编号、代次、规则、原始字节/hash、request IDs、unknown/intent/预算、outbox精确ID/订阅义务、文件存在/hash，差异为零或逐项获签。先恢复演练，再单事实源切换，旧SQLite封存只读；不做无期限双写。

S3复用FastAPI/Jinja2/ReadRepository，先完成projector且公开水位/延迟/失败；列表、详情、分页/筛选、批次冻结成员代次与当前代分栏、导入状态/隔离行均来自PG。真实认证、TLS、会话/CSRF/CORS、字段/租户/批次隔离、受控CSV和持久审计缺一不对真实用户开放；普通用户不拿DSN/不直连PG。查询、计数、详情、导出范围一致，下载重鉴权/撤权生效；导出限额/TTL待定，公式/控制字符中和。保留旧查看入口与保鲜能力直到A实际验收新Web，飞书只渐进收敛为可选摘要，不擅自终止未对账旧投影义务。

## 6. Redis任务层 S4（非事实，可丢可重建）

- PG同事务写业务变更+outbox（event_id、aggregate/tenant、generation、payload版本/hash、订阅/目标、created_at）；relay租约读取未发布事件→XADD→记录发布尝试。Redis发送成功但PG标记前崩溃允许重复，不承诺跨系统exactly-once。
- PG task/inbox按`(consumer,event_id)`/业务幂等键去重，校验当前代次及确认授权。业务提交后才XACK；崩溃在提交后ack前重投只返回已有结果；提交前崩溃重试。保留PG可恢复job事实，不仅靠Redis已发布标记；Redis全丢或stream裁剪后从PG未完成job重建。
- Streams consumer group、pending超时重领/XAUTOCLAIM、心跳/lease、最大尝试及dead-letter索引；死信/失败原因与人工恢复操作落PG。unknown不自动当失败重发；外部提交先intent→提交/响应/对账，超时进入unknown。
- 分布式锁Redis SET NX PX + token/比较删除/续租仅优化，PG唯一约束/CAS/fencing才保正确性。锁过期旧worker结果必须拒绝；同商品/批次固定锁序；同颜色slot依赖不能靠全局锁猜测。
- 限流按店雷达账号/租户/任务种类配额，具体值待真实协议；Redis不可用时默认暂停有成本/外部派发，查询可降级PG有界读。进度与cache有TTL，真实状态PG读回；不可把Redis进度100%当成功事实。
- 验收：重复/乱序、claim后崩溃、DB commit后未ack、relay重复、Redis清空/重启、PG断连、锁过期/旧fence、超预算、死信恢复、取消/撤回竞态、队列积压和背压。压测记录数据量/并发/吞吐/p95/错误与资源；门限由A签认，不空口称高并发。首期不引入Kafka/RabbitMQ/微服务集群。

## 7. 确定性总表筛选 S5、确认 S6、顾问 S7

### 7.1 策略/评分不可变契约

- 人工结构化配置类目包含/排除、批发价上下限、MOQ上限、30天订单/销售额、复购率、SKU数、实际来源店铺/服务字段、数据有效期；逐字段缺失策略exclude/needs_data/keep。空不等于0；不存在的指标显示待补齐。先签字段单位、CNY/其他币种换算来源、统计窗口、百分比与上下界包含，再比较。硬条件失败不可由高分救回。
- 策略可保存/复制/版本化；预览通过/排除/待补齐数与样本后显式执行产生不可变run。商业分、内容适配、风险/人工覆盖分栏，不重写原始来源。人工例外记录原判定、操作者/时间/理由，不删历史。
- 默认权重已确认：市场需求30、利润25、供应商20、采购测款友好15、业务适配10，和必须100。不是销售预测模型。具体指标/公式仍待签认；候选方案为同类目同价格带参考群体内对数变换+固定分位映射，冻结分位点/异常值处理/群体快照，或固定业务阈值分段函数。不得在每次页面过滤/新批次后偷偷换参考群体。
- 保存原值、归一值、分项得分/贡献、缺失/扣分理由、source_snapshot/generation、policy/weight/formula/cohort版本、run_id、result_hash。利润必须有预计售价及采购/物流/平台/退货等成本与来源时间/假设，缺关键成本profit=pending，不因采购价低给满分。需求订单/销售额相关性防重复计分。
- 展示已得加权分`earned = Σ(w_i*s_i/100)`（s_i为已定义0—100维度分）、已覆盖权重`covered = Σ(w_i for evaluable_i)`与coverage=covered/100；不可评估维度不伪记0分业务事实。若展示`100*earned/covered`须标“可用维度归一分，非完整分”，covered=0时null。默认仅相同covered维度掩码/参考群体比较，不因低覆盖归一抬排名。细分指标缺失怎样判维度可评估另待签认。
- 新品/成熟/上架时间未知分池，导入时间不是上架时间。价格带边界、最小群体样本N、小样本隔离或父类回退、时效、通过阈值/覆盖率门限均在第11节待确认，未签不能发布相应生产策略。固定fixture+版本重复计算必须字节/数值语义一致，Decimal与舍入规则锁版本。

### 7.2 人工确认快照是必经门禁

- 所有初筛/评分结果进入`pending_confirmation`，不因高分、定时任务、规则通过、LLM建议自动创建SKU查询/深度分析/生图/交付。
- 确认对象为明确集合，不是动态查询文本或当前页：绑定tenant/actor/time、selected product IDs+各generation/source_snapshot、filter_run、policy/weight/formula/cohort版本、结果集合hash/数量、权限范围、operation idempotency key。支持单选或明确全批/筛选快照批量；全选显示完整范围与数量，超量可服务端物化集合，但不把分页当全部。
- API命令创建后续任务时与PG确认记录/版本关联；Worker领取、派发前再次校验确认未撤回、scope一致、当前商品/策略/集合仍匹配。不接收客户端传`confirmed=true`，UI禁用不是安全门。新商品加入集合/商品数据变化/策略权重结果或参考群体版本变化时，受影响新run重新pending；历史确认保留但不授权新代次；确认/job/fence还须绑定单调activation_epoch与run，A→B→A也不能令旧确认自动复效，失效/撤销是不可逆历史事件。并发推进current head使用CAS与明确来源新鲜度/人工接受规则。可以批次失效或逐成员失效，首版推荐逐成员+集合hash变化新确认，必须显示影响范围。
- 竞争条件：确认/撤回/派发在PG锁定同一confirmation/member/job行，以状态CAS+唯一任务键实现；派发事务原子校验并写`dispatched_at`和授权版本/fence，定义该时刻为“派发前撤回”的截止点，不能用Redis XACK当界限。撤回先赢则禁止派发；派发先赢则提示已派发，停止/取消另立显式命令，不声称撤回外部调用。worker在实际外部intent前检查代次/授权fence，过期或状态变化阻断未开始部分；已开始结果仍审计/隔离，不抹除事实。派发事务后即使尚未HTTP发送也不声称可用“撤回”原子取消：返回已派发，显式取消命令使尚未开始成员停止；intent及预算预占在同PG事务再验授权/fence，外呼在事务外，不承诺HTTP发送瞬间与撤回绝对原子。
- 重复确认相同请求返回同confirmation，不重复任务；同幂等键不同payload拒绝。角色permission分开：策略编辑/确认/派发/恢复，不让viewer、LLM或队列账户有人工确认权。
- 测试必须包括：高分未确认直接API/Worker、伪造确认、旧版本/陈旧代次、A→B→A不复活旧确认、乱序旧文件/current-head CAS、集合增删/跨页全选、跨租户、重复点击/并发确认、撤回与派发竞争、排队后数据变更、撤权、旧worker迟到。证明没有外部调用和后续任务，而不仅仅HTTP返回错误。

### 7.3 LLM顾问当前目标内实现，但默认零调用

只在人工点击“获取优化建议”或主动提问的独立受权POST执行；导入/打开页面/评分/确认/worker不得隐式调用。未配置、超时、异常均可跳过，不影响确定性筛选/人工确认。UI先显示本次范围、字段/统计样本与费用/配额提示（数值待选型）；默认不发全库/原文秘密，密钥仅凭据引用/环境配置且不进文档日志表格。

顾问调用也独立采用PG intent：受权人工请求的幂等键+payload hash，绑定scope/model/prompt/input snapshot版本，同key异payload拒绝；预算原子预占与intent同事务，调用在事务外，保存provider request ID并结算。并发双击/HTTP或网关重试返回同一intent，不重复计费调用；提交后超时/崩溃标unknown先对账，禁SDK自动重试可能已提交请求，无法查证时人工明确授权新attempt并显示重复费用风险。增加双进程/重复点击/同key异payload/提交后超时测试。

保存prompt、脱敏数据snapshot引用、model/prompt版本、请求/响应、建议、不确定性、采纳/忽略与操作者。输出只作草稿：依据/建议项/预期影响/限制；未重算不能编造通过数量或收益。采纳→新策略草稿→确定性重算→差异预览→人工确认，不直接修改生效策略/商业分/放行状态。模型无确认permission，也不负责数值过滤/加权、不由标题推断销量利润可靠性。可另栏提取风格/用途/人群或风险/解释，但不能倒灌商品事实或商业总分。

验收：模型mock调用计数默认0、主动请求才1、未配置/失败可跳过、越权/CSRF/范围越界拒绝、建议写入仅草稿、采纳后重算重新确认、工具/模型输出注入不能改权限或调用业务接口。真实顾问服务选择未定，不调用付费服务做本轮验证。

## 8. autoimage适配 R0/S8（不整体复制参考工程）

### 8.1 已核源码与实质差异

- R/product_studio/main_images/storage.py:18-51、service.py:36-58：`main_images`仅None回退main_image，显式空数组不回退；URL稳定去重，下载后内容SHA256去重。任一候选下载失败不静默跳过。
- R/product_studio/main_images/protocol.py:10-145：完整覆盖候选ID，严格bool、view枚举、0—100整数；合格`complete && clear && same_style`，最多4张，完整度优先、补视角、再清晰度，没有额外quality硬阈值；reason/features仅证据。
- R/product_studio/shot_planning/protocol.py:11-100与service.py:44为真实worker协议，不采用旧agents/shot_plan_parser.py壳：`text-only-layout-v2`要求受限非空≤80字符silhouette + 恰好1/2/3各一条互异非空instruction，禁止槽image_ids/view。
- R/product_studio/shot_planning/inputs.py:36-76、app/generation_worker.py:65-120：slot1仅当前颜色规格图；slot2/3按“当前颜色规格图→本颜色当前代次slot1成果”顺序，slot1仅模特形象参考，不继承服装细节/动作/构图；商品主图只用于策划，不发新版生图请求。最终prompt冻结resolved模板、对应instruction、受限版型及真实输入角色约束，规格图唯一服装颜色/外观依据。
- W/selection_pipeline/image_executor.py:259-276现有slot1使用全部original_images，slot2/3仅使用slot1结果，**与新版契约不同，不能直接复用即宣称接入完成**。适配必须显式strategy版本，不静默混入旧main_images.inputs.prepare追加主图模式；历史快照按历史策略恢复。
- 参考主图分析有原始响应与unknown防护；策划普通异常/校验失败可能重请最多3次，不能推广“同级防重保证”。主图识别Responses `/responses`、策划Chat `/chat/completions`分别验证兼容性。
- 更重要：R/product_studio/app/scheduler.py:130-146与generation_fallback.py:50-61中主接口GenerationUnknown在启用备用时可自动切备用、备用最多3次；不能整体移植。必须保留W/selection_pipeline/image_delivery.py:324-349提交前先落unknown、image_executor.py:246-254仅planned能POST及:338-359恢复只续取不POST的较严保护，授权retry另建不可变派生、保留原unknown。
- 参考策划辅助规格图是商品级首张reference（R/product_studio/shot_planning/service.py:27），真正生图规格图按variant/当前completed_generation取，不能把策划辅助图当每色依据。W/selection_pipeline/image_delivery.py:191-192旧身份只含key/generation/color_option_id/slot/prompt_version，缺策划与规格图版本；W/selection_pipeline/delivery_manifest.py:18-43,228-255未验新策略/角色/input digest且排除retry派生，需显式选择原任务或获授权派生，不能盲收全部retry或漏掉有效成果。

### 8.2 目标端口与状态机

在现有image_delivery/image_executor边界新增可替换MainImageAnalyzer/ShotPlanner/GenerationInputBuilder端口与不可变snapshot，复用协议/选择纯函数的思想，不复制参考SQLite表/调度器/1688牛顿回退耦合。先冻结参考逐文件hash与契约审查，再实施。

绑定product/source/采集generation、color option ID、真实SKU外键、asset_id/asset_generation/slot、analysis_task_id、plan_id、delivery_batch；颜色不能按名字/主图位置猜配，迟到结果不跨代。保存主图URL顺序/文件/hash、原始响应/解析/选择/协议、模板original/resolved/宏种子、策略/模型非秘密配置标识、完整最终prompt SHA256、input_snapshot_hash与实际图片角色顺序。参考template_version只含templates+main_task+protocol.VERSION+strategy，不能冒充完整prompt hash。

分析/策划/生图各自intent→submitted→returned→validated/succeeded或failed/unknown/review，持久化provider/request/result/attempt ID与预算。提交后超时先对账，不能盲重发；无法查询服务结果则人工恢复/明确授权新尝试，保留重复费用风险。输入digest不是输出ID；输出文件SHA256另记。每资产代次复用不可变输入，复用前检查文件存在/hash；模板/策略/图片/业务上下文变更建新版本。

无主图absent/零合格不创建新版策划，可走显式批准普通模板+规格图策略，但记录降级原因/策略而非AI成功；降级是否自动采用列待确认，未批准默认复核。缺当前色规格图阻断该色；slot2/3缺本色有效当前代slot1阻断，不借别色。模板锁定约束/受限版型/槽指令设可确定检查（结构、重复、禁止字段、角色、版本/hash）；语义冲突未必能自动判定，进入隔离/人工复核，不宣称完全自动裁决。

远端图片外呼前安全闸门：仅http(s)且获准来源；拒绝loopback/私网/link-local/云metadata，解析IP及每次重定向逐跳校验并防DNS重绑，不转发凭据；连接/总时限、字节/像素/解压预算、实测媒体格式、安全隔离解码与有界并发。安全拒绝不得通过降级绕过；不直接继承参考下载器的安全假设。具体允许域与预算经安全负责人确认后才外呼。

测试：None/空数组、URL/内容重复、坏图/下载失败、漏ID/重复ID/非法布尔或评分、零合格、重复instruction、跨色串图/缺图/旧代次/hash错、模板/策略变化、unknown/重复任务/重试预算；断言最终prompt和实际输入一致、新版无商品主图、slot2/3顺序正确，历史策略独立回归。真实验收分别做主图分析、策划以及至少单商品多颜色三槽；保存脱敏请求/响应/图片/hash，未做不得以离线替代。

## 9. 外部AutoExcel交接 S9 与滑档边界

仅在图片齐全且质量门禁通过后生成标准表格、图片和manifest；质量包括尺寸/格式、透明背景（模板需要时）、主体完整性、无损坏、颜色/槽依赖及人工语义复核，具体尺寸/阈值按模板契约确认。缺图/hash不符/质量失败/unknown阻断交付资料发布，不能把生图并入普通Excel导出省略。

manifest拟议version、delivery_batch、tenant/product/source/generation、candidate/confirmation_snapshot、image_asset_version/slot、template ID/fingerprint、表格路径/格式/字段版本/行数/hash、每图片相对路径/MIME/尺寸/字节/hash、证据引用、完整包digest。限制受控根内相对路径、拒绝..与符号链接逃逸，原子发布ready标记；生成包后不覆盖，变更建新版本。可先规范CSV+JSON manifest，若外部要求XLSX需单独选型，不虚构外部MCP支持格式。

独立AutoExcel Agent经其MCP读取并验证表格/图片/manifest与template schema，回传外部operation/request IDs、manifest hash、产品/素材/交付代次、成功/失败/unknown证据；xuanping只落外部回执事实、幂等对账，不新增直连AutoExcel业务请求。现有autoexcel目录保留历史兼容，不据其存在扩建新直连。回执迟到/重复/包hash不符隔离，不绑定新代次；外部unknown先对账不重发。协议需双方契约测试与真实交接分别验收，本轮未探测外部MCP。

滑档独立待决：触发条件、颜色交集、过滤先后、断档、整色越界、别名重复、是否五档齐全及是否最终严格S/M/L/XL/2XL。**本轮“开始”不批准任何推荐策略**。确认前保持旧主链原档范围规则，不滑档、不取交集、不补码；商品商业初筛、主图合格判断和尺码策略分开版本管理。

## 10. 分阶段交付、独立审查、修复与回滚

| 阶段 | 核心交付/入口条件 | 退出验收 | 回滚/止损 |
|---|---|---|---|
| S0 | 稳定来源manifest/迁入包、任务登记 | 双端逐文件hash/dirty审查/原规则回归 | 丢弃仅本任务新隔离副本需核归属；不碰旧成果，不git clean |
| S1 | 第4节目录最小纵向链 | 真PG幂等/坏行/跨租户/Web，A核代表样本 | 关闭试点入口，保留证据与PG快照，不回写旧库 |
| S2 | 全26种+新增事实与消费者迁移 | 逐ID/hash/权限/并发/备份恢复/切换批准 | 切换前恢复隔离备份；切后有PG新写不能直接回旧SQLite |
| S3 | 真实PG投影、身份TLS、只读与命令面隔权 | A真实账号/网络浏览器/导出/撤权 | 回仍由PG供数兼容入口，标水位；不恢复SQLite writer |
| S4 | outbox/Redis恢复与限流 | 故障注入/重投/锁过期/Redis清空 | 停relay/worker，PG保job，受控本地worker按同契约恢复 |
| S5 | 策略/公式/群体快照/解释覆盖率 | 边界、空0/币种%、硬失败、缺利润、新品、小样本、复现差异 | 冻结当前策略，新版本回退引用；不改历史结果 |
| S6 | 人工快照确认与双门禁 | 直API/Worker绕过、陈旧确认、重复/撤回竞态均拒绝 | 暂停未派发任务/撤回未派发成员，已外呼显式对账 |
| S7 | 按需顾问入口/草稿/采纳重算 | 默认0调用、异常可跳过、无放行权 | 禁用顾问不影响筛选/确认，保留历史建议 |
| R0/S8 | 参考冻结/三任务intent与三槽资产 | 离线契约+真实多颜色三槽、质量/hash | 停新生成，unknown对账，不用旧策略重写新冻结输入 |
| S9 | 不可变标准包+外部Agent回执 | 缺图阻断、包/hash/代次一致、真实MCP交接 | 下架未交付ready包，已交付不抹事实，外部撤销另命令 |
| S10 | 全链分层报告/迁移恢复/独立差异审查 | A实际应用签认及所有必需项通过 | 按副作用水位前向修复或显式增量反迁，禁止数据丢失式回退 |

PG切换后如需存储回退：先停所有writer/外部派发，备份PG与资产增量，完整导出新编号/receipt/unknown/intent/outbox/人工确认/规则版本，按已演练逆向映射恢复目标，逐ID/hash/约束/代次校验并由负责人签认后才切；无法保真则保持只读/暂停外呼并前向修复，不恢复陈旧SQLite假装回滚。Alembic downgrade删表不是数据恢复，不能在未获归属确认的schema上执行。

每阶段由非实现者独立审查Git tracked+untracked白名单/迁移SQL/事务门禁/外部副作用；报告发现ID、严重性、路径行号、复现与修复owner。未验收：复现→定位→最小修复→针对性回归→全量隔离回归→独立复审→同环境实际复验；新底层选型/业务策略/生产写入需停相关实现等确认，不能借自动修复扩权。失败/未测/阻断/风险接受逐项记录，不用“测试通过”覆盖未知。A实际验收失败则闭环继续，不自行merge/deploy。

## 11. 待确认决策表与底层同类比较

PG事实源+Redis非事实层、沿用既有Web优先、默认权重和必经人工确认已确认，不重复询问是否要这些方向。以下仅阻塞相关实现，不阻塞只读契约/离线合成设计。版本维护/安全情况本轮未联网核验，锁版本在后续完成。

| ID / 决策人 | 推荐与至少两个同类方案取舍 | 阻塞范围 |
|---|---|---|
| T1 / A+技术负责人：既有DB依赖版本续用 | 推荐SQLAlchemy Core（显式SQL/事务适合状态机；需手工锁设计）；Django ORM（管理生态强但引入框架重）；Peewee（轻但复杂PG/多schema治理自建多）。驱动推荐现有psycopg3（同步/异步可渐进）；psycopg2成熟但新演进弱；asyncpg高效但迫使全异步接口改造。迁移推荐Alembic（已有0001—0004）；Yoyo轻量SQL-first但metadata协同弱；Flyway跨语言治理强但新增工具链。既有代码先保真，新增/变更底层依赖待明确版本批准 | 新依赖/升级及新迁移实现，不推翻历史已存在代码 |
| T2 / A+Web负责人：沿用Web/部署身份 | 推荐FastAPI/Jinja2现有栈；同类后端Django权限管理强但迁移重、Flask轻但契约校验需自配；模板Django Templates适合Django耦合、Mako灵活但模板执行面更大。先普通表单，不加HTMX；若需要HTMX（局部交互轻）须比较Unpoly（导航完整学习成本）、Turbo（生态强但偏Hotwire）。生产ASGI/认证若新增选型另审，不把demo bridge当生产 | 生产身份/TLS/部署，既有只读UI不重做 |
| T3 / A+数据负责人：XLS/XLSX解析 | 推荐按真实后缀/文件头选择轻解析：旧二进制XLS用xlrd（面窄，不能读xlsx），xlsx用openpyxl（成熟/可流式，只适xlsx）；同类pandas（多格式便利但重、类型推断可能损原值）、python-calamine（跨格式快但新本地依赖/部署兼容需验证）。标准库CSV/JSON先行；禁止用改扩展名冒充解析。不引入解析库直到样例与版本确认 | XLS/XLSX支持，不阻塞CSV/JSON离线 |
| T4 / A+任务负责人：Redis客户端/封装 | 推荐redis-py+原生Streams（透明、易保PG事务边界，恢复需自建）；同类客户端coredis异步强但同步代码整合成本；valkey-py API相近但需核兼容与维护。队列框架若需要另比RQ（简单但恢复语义需审）、Celery（成熟重且broker/调度额外）、Dramatiq（轻但仍须业务幂等）；首期推荐不加队列框架。Redis已确认不是再选Kafka/RabbitMQ | 新客户端/队列依赖，先定契约 |
| T5 / A+模型负责人：顾问接入 | 推荐复用项目受控模型端口的薄HTTP adapter（最小依赖/显式计费与日志）；同类官方SDK（类型/重试方便但需禁自动重试副作用）、LiteLLM（多供应商路由强但额外服务/复杂面）、LangChain（编排强但本场景过重）。具体provider/model/API兼容、价格/预算/地域与数据边界明确后再实现相关服务调用 | 真实顾问调用，不阻塞确定性链 |
| T6 / A+资产负责人：原件/图片存储 | 推荐首期受控内容寻址文件目录+PG不可变元数据（简单但备份耦合）；同类S3兼容对象存储（版本/规模好但新增服务/权限）、PG bytea/大对象（事务统一但容量/备份压力）。如选S3再比较MinIO与云S3等同类产品并审批，不默默部署 | 原件/资产持久布局与真实导入 |
| B1 / A+业务负责人：字段/公式/样本 | 确认真实店雷达路径/样例、单位/币种/窗口/百分比/边界/有效期；价格带、N、小样本处理、公式/舍入、缺维度定义、覆盖率/通过门限、成本估计来源和新品界限。推荐无依据字段待补齐，低覆盖不参与完整分排名，不擅填数值默认 | 真实解析/生产评分，不阻塞fixture契约 |
| B2 / A+业务/安全：确认与授权 | 确认可编辑/确认/恢复角色、租户来源、批量上限/持久审计保留、旧策略变更影响范围；派发截止点按第7节，派发后取消另流程 | 对真实用户开放写命令 |
| B3 / A+图像负责人：策略和质量 | 确认text-only-layout-v2适配、无主图/零合格降级是否自动或人工、模板锁定规则/语义复核、真实服务配置与预算、尺寸/质量阈值 | 真实分析/策划/生图；不阻塞契约 |
| B4 / A+外部Agent负责人：交接格式 | 标准CSV+JSON manifest建议；若XLSX写表推荐openpyxl（读写共库但需审公式/样式），同类XlsxWriter（写入/格式强不能读）、pandas导出（便利但重/类型推断）。确认外部MCP实际schema/路径/回执/包签名需求，无证据不宣称兼容 | 标准包真实外部交接 |
| O1 / 环境+A：隔离资源/目标性能 | 新session可写根、合规私有tmp/安全凭据通道、隔离PG/Redis归属/loopback端口/版本、测试数据范围；SLO、并发/文件上限、RPO/RTO、停写窗口/备份保留/导出配额由负责人签认 | live测试/切换/部署，绝不改宿主全局权限 |
| D-size / A+业务：滑档 | 第9节八项逐项确认，当前全部保持旧规则；旧规划推荐不是批准 | 仅未来滑档实现 |

新增身份产品、生产服务器、对象存储服务、规则DSL或其他底层组件如果本表未充分比较，须在对应task补“推荐+至少两个同类方案的优劣”并等确认，不能以此表笼统授权所有依赖。

## 12. 证据、分层验收与本轮交付

### 12.1 实际检查命令及关键输出

以下为本轮确实执行的只读核查（本任务报告写入另列），不是建议命令冒充实测：

```powershell
hostname
Get-Location
Get-ChildItem Env:DSH_* # 实际按SESSION/WORK/SANDBOX/PROJECT白名单，仅显示DSH_SESSION_ID
# DESKTOP-1PEVDUF / D:\Code\xuanping / session-fdec2426-681a-42ce-8436-2d846d2ee7d0
git status --short --branch
git rev-parse HEAD
git worktree list --porcelain
git log -3 --format='%h %s'
git diff --name-status
git diff --cached --name-status
git -c core.quotepath=false -C D:\Code\xuanping-worktrees\selection-refactor-20261115 status --short --branch
git -C D:\Code\xuanping-worktrees\selection-refactor-20261115 diff --stat
git -C D:\Code\xuanping-worktrees\selection-refactor-20261115 diff --cached --stat
git -C D:\Code\xuanping-worktrees\selection-refactor-20261115 diff -- .gitignore
git -C D:\Code\xuanping-worktrees\selection-refactor-20261115 ls-files --others --exclude-standard | Measure-Object -Line
# 旧worktree tracked .gitignore +1行，staged空，487 untracked
Get-ChildItem -LiteralPath D:\Code\xuanping\.git -Filter *.lock -File
Get-ChildItem -LiteralPath D:\Code\xuanping\.git\worktrees -Recurse -Filter *.lock -File -ErrorAction SilentlyContinue
Get-Process | Where-Object { $_.ProcessName -match 'python|node|postgres|redis|harness' } | Select-Object Id,ProcessName,StartTime
```

使用glob定位项目内AGENTS/plan/reports/tools/migrations（未发现AGENTS），grep检索源码与报告，read按行读取；未用shell读取文本。对来源Test-Path和参考git/hash核查由只读子代理完成。首次工具请求参数校验失败未执行命令；部分后续只读工具及本任务文档编辑误带sandbox_permissions=workspace-write参数，违反本session“不设置该字段”的要求，不能声称所有工具参数合规。可见工具均成功且未出现需批准重试/扩大到danger-full-access；实际写入限本任务plan文档/清单，不把参数错误当宿主策略失败。后续工具不再设置该字段。源清单生成仅Get-FileHash、写本任务新JSON，不复制源码/DB/秘密。

### 12.2 验收分层状态

| 验证层 | 本轮 | 历史/未来证据义务 |
|---|---|---|
| 静态源码/Git/hash | 已核查，报告及源清单交付 | 后续每次分支/工作区/文件变更重核 |
| 离线/合成测试 | 本轮未跑 | 历史报告自述518/exit0、50；仅510/97.540s有可核原始日志尾，后续在保真隔离worktree重跑，不称本轮通过 |
| 真实PG迁移/权限/并发/恢复 | 未连接、未测 | 必须隔离live，不用mock/SQLite替代 |
| 真实店雷达/模型/图片/外部MCP调用 | 未调用 | 来源路径待提供；服务调用待批准配置和单独真实证据 |
| 浏览器 | 本轮未启动 | 历史为合成；真实PG/身份/网络与A验收待完成 |
| 生产切换/部署/提交 | 未执行、未授权 | 单独处理，不随本规划完成触发 |

### 12.3 交付与拉取边界

- 主规划：`D:\Code\xuanping\plan\B-PC-选品程序-产品库导入与并发改造.md`。
- 源码只读指纹证据：`D:\Code\xuanping\plan\catalog-20261116-source-inventory.json`，95项；生成时SHA256=`5B3D0B5105EA33B45336B245202E4C06F44257DD1BD249ED94DEDEFD6323D58C`。这不是业务源码交付包，也不替代参考autoimage独立hash。
- 独立审查/参考hash与结尾复核：本任务另附`D:\Code\xuanping\plan\catalog-20261116-review.md`（审查完成后生成）；最终规划source_sha256在会话回报提供，不在自身正文制造自引用hash。
- A仅原生scp拉取以上规划/报告/清单并校验SHA256，不同步源码/env/db/凭据/旧backup；无自动上传。实际scp由A执行，本轮不连接A。

**本轮完成标准仅为：证据核查+可执行规划+独立审查+哈希交接；不是总产品库功能完成。后续实施等待A审核及对应决策/新session，规划完成即退出。**
