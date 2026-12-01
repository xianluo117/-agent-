# B-PC 选品程序：选品流程改造规划

## 1. 任务、边界与核实结论

- task：`selection-plan-20261115`；attempt：`attempt-02`；requirement_id：`selection-refactor-20261115`。
- 用户指定现场：`B-PC / DESKTOP-1PEVDUF / 选品程序`；本轮核实工作目录：`D:\Code\xuanping`。设备标识来自用户任务，不冒充主机命令核验结果。
- base_commit：`d1ba56de982677c89e6f663ddb73643f85cfa91b`。
- 当前分支 `main`，本地 `origin/main` 引用同提交；没有 fetch，不能据此判断服务器最新状态。仅一个现有 worktree：`D:/Code/xuanping`。
- 开始与写报告前 `git status --short --branch` 均为 `## main...origin/main`，无修改；staged/unstaged diff 均空。目标报告此前不存在。
- 本轮只新增本报告，不改业务源码、配置、数据库；不安装、不切分支、不建 worktree、不提交推送、不调用生产接口、不读取秘密及运行数据库/历史业务证据。
- 目录依据：`README.md:63-85` 将 `plan/` 定义为规划材料目录；项目内 glob 未发现 `AGENTS.md`。历史规划存在旧授权/旧进展，只作历史资料，不作为本轮执行授权。
- 技能检查：当前唯一技能 `diagnose-windows-sandbox-acl` 仅在意外 Windows 文件权限拒绝时适用，本轮未出现该情形，因此主 Agent 与两名子 Agent 均未加载不适用技能，也未修复 ACL。
- 并行任务核实：开始时 harness 无子 Agent、无后台 job；Git 仅一个 worktree、未见 `.git/*.lock`。可见进程检查未返回 python/node/git/pwsh 条目，**可见性不足以证明整机没有其他任务**，未读取进程命令行或外部任务数据。后续获授权实施前必须再与任务负责人确认占用。
- 本轮两个只读子分析均已返回：存储/导入/迁移（`f9edcb06-ecf3-40fd-a37e-65edf7dce6c0`），尺码/模板/最终 body（`0e6fd052-23d9-46f3-927f-c93dcdeef07a`）；均未写文件、执行测试或访问业务服务。

### 已确认与尚未确认

已确认方向：PostgreSQL 替代全部持久业务 SQLite；通用能力/领域/类目规则/应用编排分层；牛仔裤为首个类目而非系统唯一类目；属性、分类、标签、筛选可组合；增加滑档并贯通 1688 → autoexcel；最终业务尺码范围 S/M/L/XL/2XL；统一尺码、颜色、SKU 证据与最终 body 离线验证；模板硬匹配、语义选择、属性适配分离；本地来源导入与飞书规则读取解耦；数据库为事实源、飞书为镜像。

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
- **适配 adapters**：PostgreSQL、迁移期 SQLite、LocalJSON、FeishuSource/FeishuRules/FeishuMirror、1688、autoexcel、模型/图床。CLI 只处理参数、依赖注入与安全输出。

属性结构建议：`attribute_key/value/state/evidence_refs/scope/confidence/extractor_version`；state 区分 known/unknown/conflict/default。category 与 tags 独立。筛选表达式支持 all/any/not 与商品级/原始 SKU 级/保留 SKU 级的明确量词，unknown 不偷偷按 false 或 pass；每次输出保留和排除 SKU、原因、证据引用与策略 hash。

独立复用验收：核心纯函数可不加载环境文件、不连接 DB、不实例化飞书/模型而 import 和执行；输入/输出契约版本化；规则配置由实例注入；相同输入和策略产生稳定输出且不变更输入。

### 本地导入、规则与镜像

- 来源选择与规则选择正交：LocalJSON/FeishuSource × LocalVersionedRules/数据库规则版本/显式 FeishuRules 更新操作。
- 建议后续 CLI 增加显式 `--rules-file` 或 `--rules-version`（目前不存在，不能直接执行）。缺规则 fail-closed，不自动联网或使用不明旧规则。
- 飞书规则可继续作为编辑入口，但须经独立拉取、校验、发布为数据库不可变 RuleSet；导入只绑定已发布 rule_set_id/hash。中文列到领域 Rule 的映射在 Feishu adapter 内完成。
- 来源、规则原文、规范化规则、normalizer_version、policy_version/hash、代次一并冻结；规则更新只影响新代次，旧证据不覆盖。
- PostgreSQL 是事实源，飞书是投影/镜像；保留人工字段所有权，不双向覆盖事实。若未来允许飞书人工审批回流，应另做显式命令/审核事件而非读取镜像自动改事实。

### 模板三段解耦

1. HardMatcher：店铺作用域、enabled、契约/指纹、所需最终尺码同组完整容纳；输出可解释拒绝原因。
2. SemanticSelector：只能在合格候选中选择，不能发明 ID、越过硬条件或为适配模板裁码；no_match/unknown 单独阻断交付，不淘汰基础候选。
3. AttributeAdapter：将商品事实和显式默认值投影到选定模板字段，校验枚举/必填/冲突，不倒灌为商品事实；模板“面料”若实为弹性，只在该契约明确允许时映射。

最终 body builder 只消费冻结决策和有效模板证据，不联网重新筛选、重新算滑档；同档模板别名与业务滑档分别留痕。

## 4. PostgreSQL 与新增框架建议

以下均是待后续授权采纳/安装的建议，本轮无依赖变更。

| 推荐组件 | 同类方案一 | 同类方案二 | 取舍 |
|---|---|---|---|
| SQLAlchemy Core（同步短事务，显式 SQL） | Django ORM：生态完整但引入应用框架/模型管理成本大 | Peewee：轻量但复杂 PG 锁、迁移与多 schema 管理较弱 | 本项目大量原子状态机与显式 SQL，Core 便于逐步抽 repository；不默认使用隐式 lazy load/长生命周期 ORM session。 |
| Alembic（版本化迁移，人工审查） | Yoyo：SQL 迁移轻量，但元数据协同较弱 | Flyway：跨语言 SQL 管理成熟，但另增运行工具链 | 配合 SQLAlchemy，显式脚本负责触发器/索引/回填；自动生成不能替代审查或恢复演练。 |
| psycopg 3（驱动，不是框架） | psycopg2：成熟但新实现同步/异步演进较受限 | asyncpg：高效异步但迫使当前同步存储接口大改 | 先保同步短事务，可通过受限线程执行避免阻塞事件循环；不同任务不共享 session/事务。 |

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

| 阶段 | 依赖 | 范围与交付 | 验收门槛 |
|---|---|---|---|
| P0 决策/基线 | 本报告确认 | 确认 D1-D9、PG运行/迁移窗口、并行占用；冻结契约和合成样例 | 规则决策表签认；现有失败与环境差异可重现 |
| P1 契约与纯核心抽取 | P0 的接口范围，可不等数据迁移 | domain/common/ports；rules、size_mapping、stages、identity；保留旧入口兼容 | 独立 import、零 I/O 纯规则；旧行为特征测试不变；第二类目可组合 |
| P2 来源/规则解耦 | P1规则契约 | cli/rules/feishu source adapter；规则发布和快照 | 文件+本地规则不实例化飞书、不读环境秘密；缺规则失败 |
| P3 PG schema与repository | P1存储契约 | 26种表、迁移脚本、全持久业务stores、所有直连读者 | SQLite/PG合成契约对照；约束、领取、快照、租约、编号、回执测试 |
| P4 滑档链路 | P1+D1-D9确认 | rules/size_mapping/stages、reassess、证据版本 | 顺序/颜色/冲突/断档/范围/五档矩阵；原数据不变 |
| P5 模板与交付集成 | P4；可并行准备模板接口 | adapter/manifest/image_delivery/delivery_runner/autoexcel.delivery | 硬筛/语义/属性互相隔离；最终body断言；冻结hash一致；不得重发unknown |
| P6 全量离线及并发故障 | P2-P5 | tests、合成数据fixture、依赖锁定与开发说明 | 全量离线回归、两个worker竞争、事务中断、晚到worker、ack失败、陈旧快照 |
| P7 迁移演练 | P3/P6+单独数据访问授权 | 仅授权副本导入、对照报告、反向演练 | 对账全部通过，无外部副作用；确认RPO/RTO与回退条件 |
| P8 切换与受控验收 | P7+停写/上线授权 | 停所有写者→备份迁移→只读/禁外呼检查→单worker小批 | 人工确认后才允许真实接口；通过再扩并发；审计记录齐全 |

数据库迁移和滑档规则分别版本化，尽量分别上线/验证，避免同时变更后无法定位差异。P1/P3 先保持业务行为不变；P4 才引入确认的新策略。历史成功任务不覆盖，新规则通过新代次重评并保留旧证据，不能套新映射到旧冻结付费操作上。

### 分支/worktree 建议（本轮均未执行）

后续从重新核实的共同基线建立集成分支 `refactor/selection-refactor-20261115`，子分支建议 `...-core`、`...-postgres`、`...-size-delivery`、`...-import-rules`。每个任务使用独立 worktree 和独立合成测试库；路径由负责人批准，不复用当前主工作区及生产数据库路径。

先合入契约，再并行实现。`storage.py/cli.py` 归存储与导入负责人协调，`rules.py/stages.py/size_mapping.py` 归纯规则负责人，`manifest/autoexcel` 归交付负责人；公共 DTO 和同文件变更由集成人统一合并，不能自动覆盖他人未提交内容。开始/合并前再次检查 HEAD、dirty files、worktrees、任务占用；如报告目标或受管文件有其他任务变化，停止覆盖并协调。

## 7. 测试核实、真实命令与补测计划

### 本轮实际结果

- README:92 写 Python 3.13.14，但当前 `python` 命令不可用；检查后 `py -0p` 定位 Python312，`py -3 -B --version` 为 **Python 3.12.0**。没有安装或修改 PATH。
- 当前没有发现 requirements/pyproject 依赖清单；README 提到 Pillow，源码还有条件性依赖（例如 product_number 的 pypinyin 路径），不能把未安装环境描述成已完成全量验收。
- 首次加载 `test_size_mapping` + `test_text_business_rules` 共 27 项：10 项通过，17 项 ERROR，exit 1。错误发生在 Windows asyncio 自管道 socketpair 的 loopback connect，被本轮严格审计守卫拒绝；未执行到这些异步用例业务断言。不是生产接口失败，也不是已证实业务回归。未绕过沙箱或放开外网。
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

这些测试可能创建临时 DB/文件，须明确允许后在隔离环境运行；注入 fake transport/LLM，禁生产 endpoint/凭据。异步环境守卫需区分 Python 本地事件循环自通信与外部服务，不能把本轮 17 项初始化错误误报为业务通过。PG 新测试文件/命令尚不存在，待实现后提供，不能写成已验证命令。不要通过执行 CLI status/init/check-config 来做本轮“零写入检查”：main 会 load_env，Storage 构造会建库/迁移。

### 新增验收矩阵

1. 合成1688响应→关联/筛选→派生映射→冻结→模板→manifest→`product_group_body`，断言最终 `body['products'][i]['product']['sizes']` 顺序、范围、模板别名、sizeTable rows，颜色/每色三图/报价与同一保留SKU一致。
2. D1-D9 全部边界；同色别名冲突与跨色同档别名；同名不同 color ID；标准色碰撞；不同顺序输入稳定；不补码、不压缩断档、无原始数据变更。
3. 硬筛不通过时语义选择器不能放行；语义选择器越界ID失败；属性缺失/明确冲突/默认来源分离；牛仔裤与第二类目用同一组合接口。
4. body 绑定新策略/代次/模板指纹；陈旧冻结或不同body复用operation失败；unknown只对账不POST；既有成功回执/编号不变。
5. PG双worker同领取、同商品并发导入、旧代晚完成、租约过期/抢占、成功不可变、事务中断回滚、精准outbox ack、远端成功但本地ack失败、旧快照晚到不覆盖。
6. 保留现有 test_recovery 的允许名单/不可变与回滚、test_feishu_incremental 的路由/未知创建/人工字段，以及 image/delivery 的未知付费操作恢复测试，不能用新快照全部重置替代。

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

## 9. 提交用户确认的最终清单

1. 确认第5节 D1-D9，尤其：所有牛仔裤是否默认启用滑档；默认不取交集；先温厚后滑档再最终范围；断档不压缩；整色裁空阻断；重复别名冲突阻断；五档是否必须齐全。
2. 确认 SQLAlchemy Core + psycopg3 + Alembic；PG 部署版本/位置/备份运维责任、schema角色隔离、单worker起步还是多机租约首发。
3. 确认本地规则文件/数据库已发布版本作为导入参数、飞书独立规则发布入口与人工字段所有权。
4. 确认旧代重评范围、历史冻结请求/unknown不可重写、迁移停写窗口与RPO/RTO、增量回退能力要求。
5. 确认后续隔离依赖准备与全量临时数据库测试授权；本轮只有10项同步纯规则通过，不足以进入生产切换。
6. 实施前再确认并行任务占用及各文件责任人，另行批准创建分支/worktree；本报告不授权任何线上变更。

**本轮完成的是现状核实与规划，不是选品改造实现或上线验收。报告SHA256以落盘后工具计算结果在交付回复中提供，避免将自引用哈希写入文件。**
