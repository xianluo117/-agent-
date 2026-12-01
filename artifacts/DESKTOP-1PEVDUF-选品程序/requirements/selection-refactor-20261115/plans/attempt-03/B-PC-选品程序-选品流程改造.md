# B-PC 选品程序：选品流程改造规划

## 1. 任务、边界与核实结论

- task：`selection-plan-20261115`；当前 attempt：`attempt-03`；requirement_id：`selection-refactor-20261115`。本版在 attempt-02 报告上更新；本版确认项优先于历史全量飞书镜像目标。
- 用户已要求开始执行，但明确本会话因空间键变化只做规划和交接；业务实施必须进入**独立 worktree + 新 session**，禁止直接在 main 开发。本轮不创建 worktree、不切分支。
- 配套独立实施简报：`plan/B-PC-选品程序-选品流程改造-实施简报-attempt-03.md`。
- 用户指定现场：`B-PC / DESKTOP-1PEVDUF / 选品程序`；本轮核实工作目录：`D:\Code\xuanping`。设备标识来自用户任务，不冒充主机命令核验结果。
- base_commit：`d1ba56de982677c89e6f663ddb73643f85cfa91b`。
- 当前分支 `main`，本地 `origin/main` 引用同提交；没有 fetch，不能据此判断服务器最新状态。仅一个现有 worktree：`D:/Code/xuanping`。
- attempt-03 开始时 HEAD 未变，staged/unstaged tracked diff 均空，唯一未跟踪文件为本目标旧报告；旧报告 SHA256 为 `A3E9C514FFDC22A29CEA69C0D7C9B1EDCF62013B2BB0FCC1107B7D5329CA0BA4`，与 attempt-02 交付一致，未发现他人覆盖。本轮只更新这份报告并新增实施简报。
- 不改业务源码、配置、数据库或服务；不安装、不切分支、不建 worktree、不提交推送、不调用生产接口、不读取秘密及运行数据库/历史业务证据。
- 目录依据：`README.md:63-85` 将 `plan/` 定义为规划材料目录；项目内 glob 未发现 `AGENTS.md`。历史规划存在旧授权/旧进展，只作历史资料，不作为本轮执行授权。
- 技能检查：当前 `browser-skill` 适用于实际浏览器操作，本轮不启动或测试网页；`diagnose-windows-sandbox-acl` 仅意外权限拒绝适用，本轮未出现。因此主 Agent 与本轮子 Agent 均未加载不适用技能。后续真实浏览器验收须先加载当时适用技能。
- 并行任务核实：attempt-03 开始时上一轮两名子 Agent 均 inactive，无后台 job；Git 仅一个 worktree、未见 `.git/*.lock`。可见进程检查未返回条目，**可见性不足以证明整机没有其他任务**，未读取命令行/外部任务秘密。实施 session 必须重核占用。
- attempt-02 两项只读分析已纳入本报告；attempt-03 两项新增子分析已全部返回并结束：网页/技术选型 `47796b6a-c9ed-4779-96ea-b35be62acc4d`、旧入口连续性/交接 `0b8e458a-e84d-43aa-aae7-ea8f2f789d3f`，均未写文件、测试、外呼或读取秘密。本轮证据不冒充实际网页/数据库验收。

### 已确认与尚未确认

已确认方向：PostgreSQL 替代全部持久业务 SQLite；通用能力/领域/类目规则/应用编排分层；牛仔裤为首个类目而非系统唯一类目；属性、分类、标签、筛选可组合；增加滑档并贯通 1688 → autoexcel；最终业务尺码范围 S/M/L/XL/2XL；统一尺码、颜色、SKU 证据与最终 body 离线验证；模板硬匹配、语义选择、属性适配分离；本地来源导入与飞书规则读取解耦；**PostgreSQL 保存完整业务数据和历史证据，网页供其他用户查询使用，飞书改为可选摘要通知/精简协作，不再以全量镜像为目标。** 第一版网页仅只读商品列表、详情、筛选、批次进度与受控导出；普通用户通过受认证应用访问，不直接连接数据库。**旧查看入口保留直至新网页实际验收通过**。这些方向无需再次确认。

**尚未确认：滑档触发、是否取交集、过滤顺序、断档、整色越界、重复别名、是否必须五档齐全。第 5 节均为建议，未实施，不是已批准规则。** “范围 S～2XL”不自动等于“每色必须齐全五档”。滑档是业务标签映射，不能声称供应商尺寸被实测验证。

## 2. 源码现状证据与差距

以下行号针对本轮 base_commit；源码事实优先于过时说明。

| 主题 | 证据 | 核实结论/风险 |
|---|---|---|
| 文档与当前规则不一致 | README:45；rules.py:8-9,349-395；stages.py:95-110 | README 仍称不限定 S～2XL，代码已按原档裁剪 S/M/L/XL/2XL，仍不滑档。不能按 README 描述误判现状。 |
| 当前筛选链 | stages.py:80-138 | 建真实 SKU 关联，记录原始不支持码；计算温厚过滤→原档范围过滤→保留颜色集合一致性，原始混售仍审原范围，禁止通过裁 SKU 掩盖混售。 |
| 颜色和重复码 | rules.py:68-134 | 按真实 color option ID 分组；116 行 `sorted(set(...))` 会掩盖同色多源同档冲突，且使用字典序。123 行交集只用于差异说明，**不是按交集保留 SKU**。 |
| 当前范围删除 | rules.py:349-395 | 越界字母码逐 SKU 删除，记录 size_decisions/removed_colors；整色被裁空可消失。该行为是否沿用于滑档必须确认。 |
| 独立滑档工具 | size_mapping.py:14-83；test_size_mapping.py:10-79 | 仅纯函数审计，默认 preserve；显式 shift_min_to_s、完整颜色集合一致、拒绝同色别名多对一、不补断档。包内未见生产调用；没有最终 S～2XL 裁剪或五档要求。 |
| 规范化分叉 | rules.py:53-65；size_mapping.py:14-28；autoexcel/adapter.py:154-177 | 备注/NFKC/1XL 等接受范围不同；须统一规范码与排序，不能只复制一份函数再分叉。 |
| 固定阶段/类目 | workflow.py:8-30；storage.py:103-109；stages.py；rules.py:12-15 | 四阶段 sku/spec/title/category 固定在调度和 CHECK 中，标题标签及裤长逻辑较固定。新增可组合能力既涉及接口也涉及存储阶段契约。 |
| 模板硬约束 | autoexcel/adapter.py:180-218 | 校验 enabled、ID、有效契约及 fingerprint，同一个 size profile 完整容纳，不跨组拼码。语义模式中类目只要求非空，类目适配交给选择器，不等同硬类目相等。 |
| manifest 依赖旧证据 | delivery_manifest.py:189-276 | sizes 来自冻结 spec 的 normalized_sizes，列表顺序严格一致；校验每色三图、槽依赖、冻结代次。没有消费新滑档映射的端到端证据。 |
| 价格/属性 | delivery_manifest.py:107-185,323-346 | 保留 SKU 报价身份必须齐全、有效 CNY，取保留报价最大值；弹性只适配允许值恰为四类的模板字段，“无弹”默认不是供应商事实。 |
| 最终请求体 | autoexcel/delivery.py:390-454 | `product_group_body` 输出 `{'products': [...]}`；校验 sizes 等于候选 requested_sizes，再做模板同档别名转换。此转换不是滑档。最终 body 无 SKU 审计字段，须用回执证据绑定。 |
| 请求冻结/未知结果 | autoexcel/delivery.py:31-107；README:282-291 | 操作 ID、scope、body 与幂等键冻结；不同 body 不可复用旧操作；unknown 不等于可重发。 |
| 本地文件仍依赖飞书 | cli.py:287-296,336-343 | main 自动 load_env；即使 --file，也先 Feishu.keywords()/prepare_rules，再读本地 JSON。文件导入不是离线导入。 |
| 规则数据源泄漏 | rules.py:417-454；storage.py:228-269 | 纯规则准备仍依赖飞书中文列结构；入库已冻结 source/rules，应保留并强化版本与 hash。 |

### 持久业务 SQLite 的完整迁移范围

不能只替换 `Storage`。以下按显式表名核对，不计 SQLite 内部表，也不把同名独立数据库误当同一份：

1. `storage.py:57-139,734-740`：batches、tasks、backup_receipts、flow_products、flow_runs、flow_tasks、flow_events、flow_outbox、flow_routes、flow_table_creations、flow_remote_routes。
2. `candidate.py:29-47`：candidate_tables、candidate_routes（与主存储耦合）。
3. `image_delivery.py:102-120`：image_snapshots、image_products、image_tasks。
4. `image_executor.py:133-155`：executor_receipts。
5. `autoexcel/delivery.py:31-54`：autoexcel_delivery_receipts。
6. `continuous_delivery.py:138-168,261-262`：continuous_products、continuous_batches、continuous_groups、continuous_events、continuous_selection_cache、continuous_selection_intents；intents 可另存独立文件，迁移需保留实例/scope。
7. `delivery_runner.py:77-86`：delivery_runner_colors。
8. `product_number.py:34-69`：product_numbers（source_key/number 唯一、编号重试稳定，不能丢失后重新编号）。

以上为 26 种显式业务表名；实际文件实例数量、行数、数据版本本轮未读取，待授权清点。所谓 cache 中含付费调用意图、历史选择证据及重试预算，不能一概丢弃重算。

读库消费者也必须改造：`batch_preflight.py:25`、`delivery_manifest.py:20-24`、`image_delivery.py:78`、`delivery_runner.py:623`、`continuous_delivery.py:607-608,800,809`，以及 candidate/reassess/runner/guarded_resume 对 `storage.db` 的直接访问。历史备份/归档 SQLite 可保留只读；生产持久业务不得残留隐藏 SQLite 写路径。

## 3. 目标结构与可复用契约

推荐模块化单体、逐步抽取，不在本轮引入微服务或更换整套调度引擎。下列是拟议模块，不是已存在实现：

- **通用能力 common**：ID 关联校验、不可变证据封装、规范化框架、排序/哈希、三态结果、错误与原因码、时钟/幂等接口。只容纳真正通用能力，不塞入牛仔裤词表或飞书列名。
- **领域 domain**：商品身份/来源版本、SKU 变体与颜色身份、服装尺码秩序与派生映射、报价、属性证据、分类/标签、筛选决策。原始事实与派生决策分开，禁止 domain import CLI、SQL、飞书、autoexcel HTTP。
- **类目 policies**：JeansPolicy 是首个组合实例，提供材质/裤长/腰型/裤型等提取器、分类器、标签器、筛选谓词组合；另加一个非牛仔裤合成类目测试复用性，避免全局 `if jeans`。
- **应用 application**：import/run/reassess/recover/sync/freeze/deliver 用例；声明阶段依赖、版本、事务边界、执行范围和重试权限，保留跨商品异步、单商品依赖顺序。
- **端口 ports**：SourceProvider、RuleProvider、SelectionRepository、TaskQueue、Outbox、ReceiptStore、NumberAllocator、TemplateCatalog、SemanticSelector、AttributeAdapter、RemoteSink、Clock/UnitOfWork。
- **适配 adapters**：PostgreSQL、迁移期 SQLite、LocalJSON、可选 FeishuSource/FeishuRules、FeishuSummaryNotifier、过渡期 LegacyViewProjector、1688、autoexcel、模型/图床；新增独立 WebQuery/Export 只读适配。CLI 只处理参数、依赖注入与安全输出。普通网页用户不获得 DB 凭据或数据库网络访问权限。

属性结构建议：`attribute_key/value/state/evidence_refs/scope/confidence/extractor_version`；state 区分 known/unknown/conflict/default。category 与 tags 独立。筛选表达式支持 all/any/not 与商品级/原始 SKU 级/保留 SKU 级的明确量词，unknown 不偷偷按 false 或 pass；每次输出保留和排除 SKU、原因、证据引用与策略 hash。

独立复用验收：核心纯函数可不加载环境文件、不连接 DB、不实例化飞书/模型而 import 和执行；输入/输出契约版本化；规则配置由实例注入；相同输入和策略产生稳定输出且不变更输入。

### 本地导入、规则与可选摘要协作

- 来源选择与规则选择正交：LocalJSON/FeishuSource × LocalVersionedRules/数据库规则版本/显式 FeishuRules 更新操作。
- 建议后续 CLI 增加显式 `--rules-file` 或 `--rules-version`（目前不存在，不能直接执行）。缺规则 fail-closed，不自动联网或使用不明旧规则。
- 飞书规则可继续作为编辑入口，但须经独立拉取、校验、发布为数据库不可变 RuleSet；导入只绑定已发布 rule_set_id/hash。中文列到领域 Rule 的映射在 Feishu adapter 内完成。
- 来源、规则原文、规范化规则、normalizer_version、policy_version/hash、代次一并冻结；规则更新只影响新代次，旧证据不覆盖。
- PostgreSQL 保存完整业务事实、规则/来源版本、SKU证据、历史与回执；完整保存不等于向普通用户完整暴露。网页通过独立只读查询投影提供授权字段。二进制图片/Excel原文件是否存PG大对象或受控对象存储属于待选物理布局；不能借此删减数据库中的业务证据、内容hash及完整关联。
- 飞书长期只承担**可选摘要通知/精简协作**，关闭通知不阻塞选品、网页或导出；不再扩建全量镜像。飞书规则编辑/拉取若保留，也必须显式选择，不构成本地导入依赖。协作人工字段不自动覆盖事实，首版网页不提供审批/编辑。
- 旧飞书总库、历史和候选分表如仍是实际查看入口，作为临时兼容投影保留并保鲜，直到网页实际验收通过和负责人签认退役；这不改变长期去全量镜像目标。旧入口实际使用范围本轮未访问验证。详见第6节连续性闸门。

### 模板三段解耦

1. HardMatcher：店铺作用域、enabled、契约/指纹、所需最终尺码同组完整容纳；输出可解释拒绝原因。
2. SemanticSelector：只能在合格候选中选择，不能发明 ID、越过硬条件或为适配模板裁码；no_match/unknown 单独阻断交付，不淘汰基础候选。
3. AttributeAdapter：将商品事实和显式默认值投影到选定模板字段，校验枚举/必填/冲突，不倒灌为商品事实；模板“面料”若实为弹性，只在该契约明确允许时映射。

最终 body builder 只消费冻结决策和有效模板证据，不联网重新筛选、重新算滑档；同档模板别名与业务滑档分别留痕。

## 4. PostgreSQL、网页与新增框架建议（均未选定）

PostgreSQL和网页方向已确认；**具体 SQLAlchemy Core、psycopg、Alembic 及网页技术栈尚未选定**，不得据本报告推荐直接安装或搭建。建议维持 Python 模块化单体，同域网页/API；栈决策只阻塞对应实现，不阻塞契约、合成样例和兼容验收设计。以下比较基于项目适配性，本轮未联网核对最新版本或安全公告，锁版本时须另行验证维护状态和兼容矩阵。

| 推荐组件 | 同类方案一 | 同类方案二 | 取舍 |
|---|---|---|---|
| SQLAlchemy Core（同步短事务，显式 SQL） | Django ORM：生态完整但引入应用框架/模型管理成本大 | Peewee：轻量但复杂 PG 锁、迁移与多 schema 管理较弱 | 本项目大量原子状态机与显式 SQL，Core 便于逐步抽 repository；不默认使用隐式 lazy load/长生命周期 ORM session。 |
| Alembic（版本化迁移，人工审查） | Yoyo：SQL 迁移轻量，但元数据协同较弱 | Flyway：跨语言 SQL 管理成熟，但另增运行工具链 | 配合 SQLAlchemy，显式脚本负责触发器/索引/回填；自动生成不能替代审查或恢复演练。 |
| psycopg 3（驱动，不是框架） | psycopg2：成熟但新实现同步/异步演进较受限 | asyncpg：高效异步但迫使当前同步存储接口大改 | 先保同步短事务，可通过受限线程执行避免阻塞事件循环；不同任务不共享 session/事务。 |

| 网页组件推荐 | 同类方案一 | 同类方案二 | 取舍 |
|---|---|---|---|
| FastAPI（网页/API后端推荐） | Django：内置权限/管理完善，但当前无写管理需求，引入整套模型体系较重 | Flask：轻量灵活，但请求校验/API契约需自行组合 | 适合已有Python服务和独立查询DTO，提供明确请求/响应契约；认证授权仍需显式设计，不是自动具备。 |
| Jinja2（服务端模板推荐） | Django Templates：与Django搭配自然，独立引入不经济 | Mako：灵活但本期无需模板中的复杂Python能力 | 服务端页面足够承载列表/详情，自动转义、同域部署，避免首期SPA状态管理。 |
| 可选 HTMX（渐进交互推荐，非首期必需） | Unpoly：片段导航完整，但增加团队学习成本 | Turbo：导航/frame能力强，生态偏Hotwire | 只用于筛选/分页/进度局部更新；先普通GET表单也可交付，未经选择不引入。 |

推荐组合是 FastAPI + Jinja2，HTMX按交互需要另选；不是已批准栈。ASGI服务器/反向代理优先复用获准基础设施；如需新增组件，实施前再补同类双比较并提交选择，不默默扩依赖。身份优先复用已有OIDC/SSO（若存在），否则比较受控应用账号；认证实现、可用身份设施与网络暴露范围列入集中决策，不能假设现成服务存在。

### 首版只读网页/导出契约

- 拟议 GET `/api/v1/products`、`/products/{id}`、`/batches/{id}/progress`，及同域列表/详情页面；接口目前不存在。商品筛选建议ID/标题、类目、状态、标签、批次、更新时间，排序字段白名单+稳定游标，不允许任意SQL/字段名。
- 新增 ReadRepository 与授权查询DTO，**不得包装现有CLI**：`cli.py:287-315` 自动读环境并构造Storage，`storage.py:49-87` 构造执行DDL；网页查询不得隐式初始化、迁移、恢复或触发远端调用。
- 普通用户只通过HTTPS应用会话访问；服务端逐对象/字段授权，列表、详情、计数、历史与导出使用相同作用域。建议viewer/exporter/auditor角色分离（具体范围待定），导出权限不自动随查看授予。浏览器无DSN、服务密钥、数据库端口权限。
- 查询服务账号仅SELECT获批视图/表；业务worker、迁移管理员、导出审计写账号分离。日志不含原始证据/秘密。原始source/rules/checkpoint/receipt默认不外露，仅显示可授权的证据摘要。PG完整保存和网页字段最小化不冲突。
- API需绑定参数、分页/页大小/查询复杂度限制、短事务、连接池/statement_timeout/并发限制；同步Core用同步endpoint或有界线程，不能堵塞异步事件循环。TLS、同源、严格CORS、模板转义/CSP、Secure/HttpOnly/SameSite会话，受控导出请求校验CSRF；服务端验证身份，不信任客户端自报角色/用户头。
- 批次进度明确定义“该批次冻结成员/代次”与“当前商品最新代次”两个视图，默认建议批次视图；产品数与阶段任务数分开，unknown/blocked/failed不合并成成功，投影/通知延迟不算选品未完成。`storage.py:625-647` 当前统计混合历史任务和当前pending，不能原样当新网页进度。具体分母口径待签认。
- **受控导出是PG授权查询快照，不是autoexcel制表/平台导出**。`autoexcel/delivery.py:466-484` 的create_export含远端预检与POST，禁止网页调用该路径。首版建议有界CSV（格式待定），超限拒绝并提示缩小范围，不先引入大规模异步队列。
- 导出固化请求者、授权范围、规范化筛选/排序、字段白名单、快照/代次、时间/数量/hash。建议POST创建导出审计与短期产物（只写审计隔离区，不改商品），下载每次重新鉴权和检查归属/当前授权，私有不可猜ID、短有效期、到期清理。限行数/字节/时长/频率/并发；CSV防`= + - @`及前导控制字符公式注入，不能只靠加引号。禁止完整证据dump、任意本地路径、远端URL代理和外部图片抓取。
- 首版明确不包含导入、编辑、审批、规则修改、重评、重试、同步、图片执行、上架/autoexcel业务写入按钮；导出审计不是开放业务写能力。

纯规则先用标准库 dataclass/Protocol 与 unittest，不为组合规则额外引入 DSL 框架。保留 asyncio 调度；当前不推荐 Celery/Temporal/Dramatiq 中任一个作为本期新增依赖。若多机长任务调度另立需求，再评估 Temporal（历史恢复强、运维重）、Celery（分布式成熟、业务幂等仍自建）、Dramatiq（轻量、业务恢复仍自建）。本期多 worker 的安全首先由数据库租约/状态机保证。

### 必须保留/补齐的数据库语义

- 原有 WAL/FK/BEGIN IMMEDIATE、OS 锁见 storage.py:19-55；不能翻译成跨网络调用的全局 PostgreSQL 大事务。
- `flow_enqueue:228-269` 新代次、规则冻结、旧任务 stale、事件/outbox；`flow_claim:290-320` 原子领取；`flow_finish:393-471` 结果/下一阶段/摘要/事件/outbox 原子提交，旧代完成不覆盖新代摘要；成功不可变触发器 `129-131` 必须保留。
- PG 领取采用短事务 `FOR UPDATE ... SKIP LOCKED` + `UPDATE ... RETURNING`；并发同商品导入锁产品行并统一锁序；增加 owner/lease_expires/fencing_token 或独立租约表。晚到 worker 完成需 fencing+generation CAS，不能把所有 running 无条件恢复为 pending。
- 序列顺序不能依赖 SQLite rowid，迁移保留原队列顺序/order_key。`?`、INSERT OR IGNORE、PRAGMA/user_version、sqlite_master、json_extract、nullable CAS 分别改为绑定参数、限定冲突键的 ON CONFLICT、schema revision、PG 元数据、JSONB、IS NOT DISTINCT FROM 等。
- ID 先保持现有 TEXT，避免无必要换 UUID；时间字段明确 UTC/TIMESTAMPTZ。业务 JSON 可 JSONB 查询，但冻结 body/原始证据保留原字节文本及 hash，不能重序列化改变幂等请求。
- 独立库/文件的隔离语义迁为 schema/角色/作用域权限，不能简单合并到全权限连接；编号、receipt(scope,operation_id)、unknown、intent、重试预算必须原样保留。
- 同步快照 `storage.py:690-730` 在 PG 应用 REPEATABLE READ 短只读事务或单查询，保证多表同一快照；网络调用在事务外。
- 飞书当前是至少一次交付+读回去重，不是跨系统 exactly-once。`mark_synced:795-811` 只 ack 本次精确 outbox IDs；新事件不能被吞。`feishu.py:523-655,668-704` 保留业务键/路由/读回校验、人工字段和未知创建对账。
- 初期保留单 sync leader，后续按目标/商品串行租约防止旧快照晚到覆盖新代。精确 ack 本身不等于远端版本保护。死锁/序列化重试仅适用于无外部副作用事务；POST 不能自动重放。

## 5. 滑档与范围：推荐决策包（全部待确认）

### 5.1 推荐算法和顺序

推荐流程：不可变 1688 原始关联/完整性核验 → 原始不支持尺码及混售整款规则 → 温厚等显式 SKU 过滤 → 完整保留集合的统一尺码规范化与重复身份校验 → 各真实颜色集合一致性检查 → 显式滑档策略 → 最终 S～2XL 范围过滤 → 每色非空、一致性与可选五档校验 → 冻结派生证据 → 模板/属性 → manifest → 最终 body。

关键点：不能先按当前原档 S～2XL 裁剪再滑档，否则 3XL 起步商品已经被删光。不能每色分别按最小尺码滑档来伪造颜色一致。不能先剪 SKU 来掩盖原始混售或不支持码。

统一秩：…2XS=-2、XS=-1、S=0、M=1、L=2、XL=3、2XL=4、3XL=5…；按秩排序而非字典序。最终允许域 T={0,1,2,3,4}。

对完整一致的源秩集合 R：明确启用 shift_min_to_s 时 `d=max(min(R),0)`，否则 d=0；`f(r)=r-d`。只保留 `0<=f(r)<=4` 对应的真实源 SKU，映射是一一对应平移，不按元素位置压缩、不补码。小码 XS 不自动上移。原始 source_size、canonical_source_size、derived_business_size、template_label 分四字段记录。

### 5.2 待确认表与实例

| 决策 | 推荐 | 例子/备选影响 |
|---|---|---|
| D1 触发 | 类目策略显式启用，允许商品级审计例外；不因“大码/oversize”标题自动触发 | L/XL/2XL/3XL/4XL 启用后→S/M/L/XL/2XL；未启用仍按原档处理。是否所有牛仔裤默认启用需确认。 |
| D2 取交集 | 默认不取交集，不一致阻断自动放行；若批准交集则单独有损策略，在 offset 前执行并列出删 SKU | 蓝 L..4XL、红 XL..5XL：默认阻断；若交集 XL..4XL，则共同平移成 S/M/L/XL，可能触发五档不足。禁止各色分别变成五档。 |
| D3 先后顺序 | 温厚后、原档范围裁剪前滑档；原始混售/禁码仍先审 | 两色 3XL..7XL→五档；先原档范围裁剪会全删。加绒删除造成颜色集合不齐时须按 D2 决策，不暗补。 |
| D4 断档 | 保留档位差，不压缩、不补码 | 3XL/6XL→S/XL，不是 S/M；L/2XL→S/L。可保留不完整集合还是阻断，取决于 D7。 |
| D5 整色越界 | 任一原保留色最终为空默认阻断，不静默删整色；有损删色需另批 | 蓝仅 XS、红仅 S 的 preserve 方案：在色集合检查已失败；即使未来允许独立范围评估，也不能让蓝色无声消失。两色都仅 XS 则最终全空阻断。当前代码会记录并删空色，行为变更须确认。 |
| D6 重复别名/身份 | 同色同分支不同销售 SKU 归一后撞码，先阻断；完全相同 SKU 重复输入可验证后幂等去重；禁止按价格随便选一个 | 同色 XXL+2XL 不能 set 去重吞掉冲突；跨色 XXL vs 2XL 可同档比较。1XL/01XL 等额外别名接受清单另确认，推荐先拒绝歧义拼写。 |
| D7 五档完整性 | 建议首期不强制五档，要求各色同一非空最终集合；若业务必须五档则 strict_full_five=true | 3XL/6XL→S/XL，非严格策略可通过尺码层，严格五档策略拒绝；模板硬兼容仍单独校验。 |
| D8 越界部分 SKU | 映射后删除超 T 的 SKU，保留逐项原因/价格联动 | L..6XL 平移后 S..4XL，仅保源 L..4XL；源5XL/6XL删除。S/M/L/XL/2XL/6XL 不滑动，删6XL。XS/S/M/L/XL/2XL 不升档，删XS。 |
| D9 状态归属 | 不确定/别名冲突用 review/blocked；明确不支持类型保持业务 exclude；模板 no_match 只阻断交付 | 确认该映射是否改变旧“色集合不一致整款 exclude”的分类，旧代仍保留原状态。 |

以上示例是规则讨论，不声称尺码与实际腰围/裤长等价。滑档后如有实测 sizeTable，只移动标签关联，不捏造或改数值；缺实测证据不能填造尺寸。

### 5.3 全链证据契约

每次派生保存：product_key、source/generation、原规格 dimension/option/sku IDs、真实 color ID（不按显示色名合并）、原值/规范值/秩、策略及 hash、触发依据、offset、交集是否使用、温厚/范围/冲突决定、保留与删除 SKU、源/目标尺码有序集合、映射版本、属性证据、模板 ID/profile/fingerprint、最终 body hash 和 operation/idempotency key。

图片冻结、报价、编号、manifest、模板要求、最终 body 必须共同引用同一代次/同一派生快照。源色映射到同标准色出现冲突要阻断，不能静默合色。最终 body 契约仍按 autoexcel 接受字段发送；详细 SKU 映射在本地事实库和 receipt evidence 中绑定，不擅加 API 字段。

## 6. 分阶段任务、依赖与文件范围

用户已要求启动实施流程；本会话执行到文档交接为止。**所有编码从独立worktree的新session开始**。技术栈和滑档未决不阻塞契约先行工作；PG/网页上线不必等待滑档细则，先展示明确标记的旧策略事实，不能假装已完成新滑档。

| 阶段 | 依赖 | 范围与交付 | 验收门槛/是否受未决阻塞 |
|---|---|---|---|
| P0 交接与隔离 | 本轮两文档交付 | 负责人新建隔离worktree/新session；重核HEAD/占用/文件所有权；核验未跟踪文档副本 | 不在main编码；不携带.env/业务DB；不等栈/滑档 |
| P1a 契约先行（最高优先） | P0 | 26表及实例角色静态清单、Query DTO、数据分类/权限矩阵、批次口径样例、旧入口覆盖表、outbox/unknown迁移不变量 | 纯合成输入和明确版本；不等栈/滑档；不改旧业务行为 |
| P1b 核心抽取 | P1a | common/domain/ports；规则与身份、存储接口、来源/规则独立端口 | 独立import零I/O、旧特征测试、第二类目；不启用未批滑档 |
| P2 来源/规则解耦 | P1b规则契约 | cli/rules/feishu adapters；绑定已发布规则版本 | 文件+本地规则不实例化飞书、不隐式联网，缺规则失败 |
| P3 PG实现 | P1b+DB栈选择 | 全业务stores及直连消费者、版本化schema、查询repository、迁移校验工具 | 合成双后端契约、领取/租约/快照/编号/回执测试；不等滑档 |
| C1 旧入口兼容 | P1a；实现依赖P3 | PG→旧总库/历史/候选临时投影、软失效、人工列、水位/告警；目标化义务台账 | PG切换后旧入口仍可访问且保鲜；不依赖新通知上线 |
| W1 网页只读查询 | P1a+网页栈/认证选择；真实查询依赖P3 | 列表/详情/筛选/分页/批次进度；合成页面可与P3并行 | 字段/对象授权、只读账号、无业务外呼、明确代次；不等滑档 |
| W2 受控导出 | W1授权查询契约+导出参数选择 | PG快照导出、白名单、配额、审计、鉴权下载/到期 | 不调用autoexcel；防公式注入/越权；不改业务事实 |
| P4 滑档链路 | P1b+D1-D9确认 | rules/size_mapping/stages、reassess、证据版本 | 顺序/颜色/冲突/断档/范围/五档矩阵；单独发布 |
| P5 模板/交付集成 | P4；接口解耦可先做 | adapter/manifest/image_delivery/delivery_runner/autoexcel.delivery | 硬筛/语义/属性分离、最终body、同代hash、不重发unknown |
| P6a 技术迁移/Web回归 | P2/P3/C1/W1/W2 | 旧业务全量离线、PG并发故障、安全授权/导出/性能测试 | 技术迁移门槛不要求未确认P4完成；保留旧规则 |
| P6b 新业务回归 | P4/P5 | 新滑档至最终body合成端到端 | 独立确认新策略，不能用网页通过替代 |
| P7 数据迁移演练 | P3/C1/P6a+数据访问授权 | 授权副本导入/全事实对账、回退/旧入口恢复演练 | 无外部副作用、RPO/RTO满足；单独批准停写 |
| P8 PG切换 | P7+停写/服务变更授权 | 全writer停写、备份、导入校验、PG唯一writer、旧入口持续兼容 | 不是网页验收，也不是旧入口退役许可 |
| W3 网页实际验收 | W1/W2/P6a/P8、目标环境及用户访问授权 | 实际账号/网络/代表性数据查找、详情、筛选、进度、导出、安全性能及故障回旧入口 | 记录版本/数据水位/样例/测试结果/验收人签认；失败保留旧入口 |
| C2 旧镜像收敛 | W3正式通过+退役负责人签认 | 旧入口标注停止更新/网页链接，按期只读归档；关闭兼容全量镜像新义务 | 存量pending/unknown逐ID处置有据；不删除历史或伪造synced |
| N1 可选飞书摘要 | P1a事件契约+通知参数选择 | 摘要受众/事件/频率/链接；独立幂等订阅 | 默认可关闭，失败不阻塞选品/网页；不重播全历史，不是W3前置 |

数据库迁移和滑档规则分别版本化，尽量分别上线/验证，避免同时变更后无法定位差异。P1/P3 先保持业务行为不变；P4 才引入确认的新策略。历史成功任务不覆盖，新规则通过新代次重评并保留旧证据，不能套新映射到旧冻结付费操作上。

### 旧查看入口连续性与outbox收敛闸门

1. 实施前盘点实际使用的总库、历史表、长裤/短裤候选分表及运维CLI、用户/权限/人工列/筛选依赖。本轮只核实源码入口，不声称已访问旧线上页面。普通用户继续使用已授权旧UI，不以让用户直接读DB/CLI替代。
2. PG切换前旧库保持唯一权威；PG切换后只允许PG业务writer，SQLite封存只读。旧UI必须由PG兼容投影保鲜，或由已验收的兼容查询实现承接，不能用冻结SQLite冒充实时入口。`candidate.py:161-167` 的候选软失效必须保留，不能只更新总库而让候选仍误显示有效。
3. 入口显示事实源、投影水位/截止时间、延迟/失败与适用范围；超过签认阈值标过期并告警。阈值待定，不能隐式退读旧事实库掩盖故障。网页代码完成/离线测试通过/截图演示都不等于W3实际验收。实际验收前保留旧入口及其保鲜能力；验收后另经负责人签认退役与保留期。
4. 现有`storage.py:117-123` outbox无sink/订阅版本/逐目标ack；`feishu.py:642-655` 总库与可选候选共享产品ack。`storage.py:701-723` 按当前商品快照覆盖多个旧代pending ID，不代表每代内容逐一送达。新网页直接查询PG，不依赖飞书ack完整性。
5. 建议新增目标化义务台账（schema待设计）：保留原outbox ID/状态、sink/订阅版本、冻结payload/hash/水位、covered IDs、对账结果、批准人/原因/时间。存量精确ID分类为：仍需兼容投影→读回后ack；已确认成功→原样保留；可证明未发送且验收后不再需要→批准retired/superseded，不伪造synced；可能已发但未确认→持久待对账隔离。分类集合需互斥且完备，不只比数量。
6. pending不证明未调用：旧record写入未必有显式unknown字段，无法证明未发必须保守待核查。flow_table_creations、candidate_tables的空table_id意图、路由、图片/执行器/autoexcel回执、continuous intents/预算均保留。unknown不因退役UI而标成功/失败或重发；有责任人与批准风险的隔离台账可长期保留，不要求伪造“清零”才能退役。
7. 兼容投影采用单sender/按目标商品串行租约和代次检查，切换停旧sender、防旧快照晚到；通知新订阅独立幂等键，不重播全历史。通知失败不阻塞PG事实可见性。网页故障回退到仍由PG供数的旧入口，不自动重新启动SQLite writer。

### 分支/worktree与新session强制交接（本轮均未执行）

由负责人在获准工作区另开实施session，先复核空间键/仓库绝对路径、base commit、dirty、worktrees、任务占用与可写范围，再建立独立worktree和新分支；不能在当前main目录开发或借用生产库。分支建议 `refactor/selection-refactor-20261115`，子任务 `...-core`、`...-postgres`、`...-web-read`、`...-compat`、`...-size-delivery`。路径示例 `D:\Code\xuanping-worktrees\selection-refactor-20261115` **仅建议，未创建**；若不在新session授权范围，先配置正确workspace，不绕过权限。

当前规划文件未跟踪，`git worktree add`不会自动带过去。交接须由负责人显式复制两份已验hash的文档或通过批准的文档提交传递，再核hash；本轮不提交、不自动搬文件，不复制.env、业务DB或产物。新session启动提示应包含task/requirement、两份文档路径与hash、基线、已确认与未决、文件责任人、允许I/O和测试范围、验收与回交格式；不能仅说“继续上次任务”。

先合入契约，再并行实现。`storage.py/cli.py` 归存储与导入负责人协调，`rules.py/stages.py/size_mapping.py` 归纯规则负责人，`manifest/autoexcel` 归交付负责人；公共 DTO 和同文件变更由集成人统一合并，不能自动覆盖他人未提交内容。开始/合并前再次检查 HEAD、dirty files、worktrees、任务占用；如报告目标或受管文件有其他任务变化，停止覆盖并协调。

## 7. 测试核实、真实命令与补测计划

### attempt-02历史实际结果（attempt-03未重跑）

attempt-03仅重新核实Git、文档哈希与源码契约，未运行测试/浏览器、未连接PG。以下结果保留为上轮基线，不能表述成本轮新验收。

- README:92 写 Python 3.13.14，但当前 `python` 命令不可用；检查后 `py -0p` 定位 Python312，`py -3 -B --version` 为 **Python 3.12.0**。没有安装或修改 PATH。
- 当前没有发现 requirements/pyproject 依赖清单；README 提到 Pillow，源码还有条件性依赖（例如 product_number 的 pypinyin 路径），不能把未安装环境描述成已完成全量验收。
- 首次加载 `test_size_mapping` + `test_text_business_rules` 共 27 项：10 项通过，17 项 ERROR，exit 1。错误发生在 Windows asyncio 自管道 socketpair 的 loopback connect，被attempt-02严格审计守卫拒绝；未执行到这些异步用例业务断言。不是生产接口失败，也不是已证实业务回归。未绕过沙箱或放开外网。
- 随后缩小为 6 项 size_mapping + 4 项同步 SizeTests，共 **10 项通过，0.024s，exit 0**。没有连接数据库、网络或加载 .env。两次后台 job 均已收集：`pwsh-87e8f2c58ce9421e`、`pwsh-6d16474ce7c641ff`。
- 全量、临时数据库、Pillow相关及 PostgreSQL 测试本轮均未运行。静态搜索可见 334 个 `def test_` 声明，不等于执行或通过数量。

### 实际成功运行的 PowerShell 命令

工作目录为项目根目录；以下以 stdin 执行，不创建测试脚本/pycache。首次失败尝试仅把 suite 名单改成 `['test_size_mapping', 'test_text_business_rules']`，其余守卫一致。

```powershell
@'
import sys, unittest
from unittest.mock import patch

def guard(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo', 'sqlite3.connect', 'subprocess.Popen'):
        raise RuntimeError('planning audit blocked external or database access: ' + event)
    if event == 'open' and args and isinstance(args[0], (str, bytes)):
        name = str(args[0]).replace('\\', '/').split('/')[-1].lower()
        if name == '.env' or name.startswith('.env.'):
            raise RuntimeError('planning audit blocked environment file read')
sys.addaudithook(guard)
with patch('selection_pipeline.config.load_env', side_effect=AssertionError('no environment file')):
    suite = unittest.defaultTestLoader.loadTestsFromNames(['test_size_mapping', 'test_text_business_rules.SizeTests'])
    result = unittest.TextTestRunner(verbosity=2).run(suite)
sys.exit(not result.wasSuccessful())
'@ | py -3 -B -
```

### 已存在、后续授权隔离测试时可执行的真实命令（本轮未执行）

```powershell
py -3 -B -m unittest discover -s . -p "test_*.py" -v
py -3 -B -m unittest -v test_size_mapping test_text_business_rules
py -3 -B -m unittest -v test_recovery test_feishu_incremental test_batch_stop test_guarded_resume test_reassess
py -3 -B -m unittest -v test_candidate test_product_number test_backup
py -3 -B -m unittest -v test_autoexcel test_image_delivery test_image_executor test_image_smoke test_delivery_manifest test_delivery_runner test_continuous_delivery
```

这些测试可能创建临时 DB/文件，须明确允许后在隔离环境运行；注入 fake transport/LLM，禁生产 endpoint/凭据。异步环境守卫需区分 Python 本地事件循环自通信与外部服务，不能把attempt-02的17项初始化错误误报为业务通过。PG 新测试文件/命令尚不存在，待实现后提供，不能写成已验证命令。不要通过执行 CLI status/init/check-config 来做本轮“零写入检查”：main 会 load_env，Storage 构造会建库/迁移。

### 新增验收矩阵

1. 合成1688响应→关联/筛选→派生映射→冻结→模板→manifest→`product_group_body`，断言最终 `body['products'][i]['product']['sizes']` 顺序、范围、模板别名、sizeTable rows，颜色/每色三图/报价与同一保留SKU一致。
2. D1-D9 全部边界；同色别名冲突与跨色同档别名；同名不同 color ID；标准色碰撞；不同顺序输入稳定；不补码、不压缩断档、无原始数据变更。
3. 硬筛不通过时语义选择器不能放行；语义选择器越界ID失败；属性缺失/明确冲突/默认来源分离；牛仔裤与第二类目用同一组合接口。
4. body 绑定新策略/代次/模板指纹；陈旧冻结或不同body复用operation失败；unknown只对账不POST；既有成功回执/编号不变。
5. PG双worker同领取、同商品并发导入、旧代晚完成、租约过期/抢占、成功不可变、事务中断回滚、精准outbox ack、远端成功但本地ack失败、旧快照晚到不覆盖。
6. 保留现有 test_recovery 的允许名单/不可变与回滚、test_feishu_incremental 的路由/未知创建/人工字段，以及 image/delivery 的未知付费操作恢复测试，不能用新快照全部重置替代。

### 网页新增验收矩阵（尚未实现/执行）

- 授权普通用户在目标部署/网络实际完成商品查找、筛选/分页、详情证据摘要、批次进度、受控导出；核对同代PG事实与旧入口覆盖，无误导性“已滑档”标签。
- 跨店铺/批次/对象ID越权、计数泄露、字段权限、权限撤销后下载、XSS/SQL注入/CSRF/CSV公式注入、错误日志泄密、限流/超限、下载到期全部测试。
- PG只读角色不能DDL/DML业务表；请求处理不触发采集/模型/飞书/autoexcel；导出审计写仅限隔离表。进度分母、unknown、通知延迟互不混淆。
- 代表性数据规模/并发、列表和详情P95、导出上限、投影水位延迟、恢复时间用签认的SLO实测，当前不编造阈值或通过结果。
- 旧入口在PG切换及网页故障场景仍可用、保鲜或显式过期；候选软失效正确；outbox pending覆盖/退役/隔离集合完备、unknown不重发。
- W3验收记录必须包含应用/迁移版本、环境、样本和水位、账号角色、实际结果/缺陷、回退演练及验收人；缺一不可用代码合并替代。网页/PG新测试命令尚不存在，实施后须提供真实命令，不能用现有unittest冒充覆盖网页。

## 8. 迁移校验、切换与回退

### 迁移前

后续经授权清点所有库实例/表/角色/版本、WAL状态、文件回执与业务产物引用，标出每个 writer/reader；确定 PostgreSQL 版本、部署方式、TLS/角色、备份权限与磁盘容量。凭据通过安全配置传递，不进入报告/测试fixture/日志。设定可接受停写窗口及 RPO/RTO；本轮不读取配置值、不连接任何库。

初次建议停写迁移，避免双写。停止分析、同步、图片、交付、编号分配等全部 writer 并确认租约/进程退出；对 unknown/in-flight 外部动作先留存意图并对账，不强行标失败。使用一致性备份方式处理 SQLite+WAL，不能运行中只复制主文件。

### 导入与对账

按依赖顺序导入到隔离 PG，保留 product/source/run/task/event IDs、generation、顺序、checkpoint远端ID、原body字节和hash、scope/幂等键、intent/unknown、重试预算、outbox状态、路由、编号、冻结图片/产物引用和人工字段。

逐表/逐实例校验：行数、主键集合、FK孤儿、unique/CHECK、状态分布、代次与当前引用、原始文本hash/JSON语义hash、任务顺序、未确认outbox精确集合、远端task ID、receipt操作与请求体、稳定编号；二进制/文件产物引用存在性及hash在授权范围验证。聚合数量一致只是必要条件，不替代逐ID/关键证据对账。迁移顺带清洗/重算业务规则禁止混入。

演练失败保持旧系统事实源；通过后 PG 只读检查与禁外呼 dry-run，再由人工批准单worker+单sync小批。外部验收需独立授权；离线通过不等于真实autoexcel/飞书/Temu发布验证通过。

### 回退分界

- **PG尚无新增业务写入/外部副作用**：停PG写者，可回到验证过的冻结SQLite及原配置版本，保留迁移审计，不销毁PG证据。
- **PG已有新写或外部操作**：禁止直接切回旧SQLite快照。先停写，导出增量（含receipt/outbox/路由/编号/unknown），经反向迁移和一致性校验才能回退；维持原幂等键/远端ID，不重发提交或重分配编号。
- 若无法证明无损反向同步，采用向前修复并保持外部写入关闭；不能以“回退”为由丢失新事实。业务策略回退同样通过新代次/版本，不覆盖成功历史。

## 9. 集中必要决策（不重复确认PostgreSQL和网页方向）

| 编号 | 未决参数与建议 | 决策责任/最迟闸门 | 未决期间可推进 |
|---|---|---|---|
| T1 | 推荐SQLAlchemy Core + psycopg3 + Alembic；第4节各有两个同类比较，尚未选定 | 技术负责人+用户，P3依赖安装/实现前 | P1a/b契约、旧特征测试设计 |
| T2 | 推荐FastAPI + Jinja2，HTMX可选或普通GET表单；确认团队维护能力及版本 | 技术负责人+用户，W1框架脚手架前 | Query DTO、合成页面/验收规格，不建多个框架脚手架 |
| A1 | 身份设施(OIDC/SSO是否已有)、viewer/exporter/auditor、组织/店铺/批次范围、敏感字段与历史权限、进度分母 | 业务/安全负责人，真实API实现前 | 权限矩阵草案、拒绝默认、进度双口径合成样例 |
| E1 | 导出格式（建议有界CSV）、列白名单、行/字节/时长/频率/并发、有效期/审计保留 | 数据负责人，W2前 | 快照/防注入/下载授权契约；未批不开放导出 |
| O1 | 旧入口清单/保鲜范围、水位过期阈值、网页SLO/代表数据量、验收人和退役窗口 | 业务验收负责人+运维，C1/P7前 | 静态覆盖矩阵、验收剧本；保留旧入口不先关闭 |
| M1 | PG部署版本/位置、schema角色、TLS/备份、停写窗口/RPO/RTO、worker规模、二进制原件物理存放 | 运维/数据负责人，P3部署/P7前 | 全数据逻辑契约、迁移不变量，不读生产秘密 |
| N1 | 飞书可选摘要受众/事件/频率/协作字段、规则编辑是否保留、旧outbox退役授权与unknown对账责任 | 业务/迁移负责人，启用通知或C2前 | 本地规则解耦、目标台账；通知可不启用，不妨碍网页 |
| D1-D9 | 第5节滑档触发/交集/顺序/断档/整色/别名/五档/越界/状态，仍只推荐未确认 | 业务负责人，P4实现前 | PG/Web与旧规则兼容先行；不自动启用滑档 |
| H1 | 新session空间键/路径、独立worktree及文件责任人、允许的合成测试/安装范围 | 实施负责人，P0启动前 | 本轮仅交接文档；不得在main开发 |

“开始执行”落实为立即组织P0/P1a先行包，不把所有决策集中成全局阻塞；涉及安装/DB/服务/生产外呼仍按新session授权边界单独控制。PG完整事实源、网页只读首版、飞书非全量、保留旧入口至网页实际验收，这些均已确认，不再次提问。

**本轮完成的是规划更新与实施交接，不是编码、PG迁移或网页上线验收。两份文档SHA256以落盘后工具计算结果在交付回复提供，避免自引用哈希。**
