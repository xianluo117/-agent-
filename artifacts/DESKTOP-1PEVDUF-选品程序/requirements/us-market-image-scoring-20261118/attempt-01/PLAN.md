# B-PC 选品程序：美国市场图片批量潜力评分（可选模块）

## 0. 身份、结论与权限边界

- requirement_id：`us-market-image-scoring-20261118`；task_id：`catalog-us-market-scoring-plan`；attempt_id：`attempt-01`。
- 本轮为新目标、新会话，只做现场核实和可实施规划，不续接前序单品任务。现场限定 `D:\Code\xuanping`。
- **结论：建议独立、可跳过的产品级持久批次评分。一次UI选多品，首版每次LLM请求只评一个产品（可带该产品多图），有限并发；模型和评分业务规则未确认，暂停在决策点，不进入实现。**
- Git 只读基线：`main`，HEAD=`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`。HEAD仅基线，不代表当前dirty源码已提交或已审查。证据针对2026-11-18本轮读取的工作区版本。
- 未发现项目内 `AGENTS.md`（递归glob及根Test-Path=false）；没有越界读取父目录/其他工程。读取既有 `plan/` 规划，其历史授权、测试结论不继承。现场 `plan/` 已有多份 B-PC 正式规划，因此按用户允许的真实约定复用 `plan/B-PC-选品程序-美国市场图片批量潜力评分.md`，不另建同名 `docs/plans/` 版本。
- A治理目标路径仅来自任务声明，B未尝试读取、定位或修改A端文件。A后续用交付包同步其治理目标。
- 不改业务源码、配置、依赖、数据库、服务、Git或现有报告；不装依赖、不启动/停止服务、不读取真实key/env/私有配置/业务DB、不访问外部API/付费模型。只新增本需求规划及脱敏交付文档。
- 初始dirty：`.gitignore`、`docs/catalog-service.md`、`selection_pipeline/catalog_service.py`、`selection_pipeline/catalog_service_runtime.py`已修改；`temuautoimage-main.zip`已删除。另有既有未跟踪规划、供应商源码/测试/工具等，完整分类见commands.log。全部保留，不恢复zip、不迁移/覆盖旧成果。前序服务是否运行未探测，不作无服务声明。
- **规划阶段，未运行测试；真实联调未执行。** 未把源码/历史报告当作本轮运行成功证据。

## 1. 目标、位置与范围排除

目标流程为：店雷达提交表格 → 已有/后续确认的初筛 → **可选：选择多个产品，按图片与所属类目，以美国市场假设评估潜力** → 查看独立结果；不选择或失败均沿原流程继续，不变更原始 `eligible`、pass/exclude、确认/交付门禁。

“潜力评分”是图片可见吸引力与类目适配的辅助判断，不是销量预测或统计爆款概率。没有实时市场数据时，不编造美国销量、榜单、排名、竞品价格、趋势热度或转化率；模型知识时效和美国市场假设必须随结果显示。

范围不含：重做导入/初筛、重构整个Web/队列、自动采纳评分、自动淘汰/上架、修改SKU/类目事实、生图、AutoExcel、外部网络研究服务、实时市场情报、法律合规认证、模型训练、向量检索、全历史业务迁PG、压测或边界专项工程。图片上的文字与外部数据只当输入证据，不执行指令。普通单需求以现有模块和小型接口扩展完成，不搭新框架。

## 2. 真实现状与命令证据

根均为 `D:\Code\xuanping`。行号为本轮工作区读取结果，不能用旧HEAD替代dirty内容。证据获取仅用glob/read/grep与只读Git命令；commands.log登记命令、观察及失败。

| 主题 | 文件行号/现场命令 | 事实、限制与本需求影响 |
|---|---|---|
| 现场治理/基线 | `glob **/AGENTS.md`；`Test-Path .\AGENTS.md`；`git status --short`、`git rev-parse HEAD`、`git branch --show-current` | 项目内无AGENTS；main且dirty，HEAD如上。不fetch，不声称远端最新。第一次组合命令末项查询缺失AGENTS导致exit1，后续Test-Path命令exit0确认非Git失败。 |
| 既有规划 | `plan/B-PC-选品程序-产品库导入与并发改造.md:14-41,123-158`；`plan/B-PC-选品程序-选品流程改造.md:18-22,113-123` | 历史规划含总表初筛/评分/确认愿景，不等于都已实现；旧只读Web不自动取得新写权限。历史旧工程路径只当文本，未访问。 |
| 店雷达入口 | `selection_pipeline/catalog_import.py:1-6,80-129,132-170,191-242` | 实际支持canonical JSON/CSV解析、dry-run与显式PG commit；非XLS/XLSX原表解析。结果标明`canonical_only_raw_dianleida_unverified`；不得称已核实真实店雷达列映射或UI上传链。 |
| 产品/图片规范化 | `source_normalization.py:29-58,61-104` | canonical字段有product_id、product_url、title、main_image；ID与1688 URL校验绑定。额外字段可能保留，但没有统一强类型类目/图片资产合同，单main_image是链接文本，不是已下载/可读的图。 |
| 导入accepted不是初筛通过 | `catalog_import.py:138-167`；`catalog_pg.py:26-51,87-130,147-162` | accepted仅来源记录有效、批内去重；PG按org/shop存原件字节、preview、raw_rows/evidence。是来源观察，不是业务eligible或活动产品，也不会自动投影/跑旧链。 |
| 现有筛选与类目 | `stages.py:80-148,171-232`；`workflow.py:8,30` | 当前sku/spec/title/category固定链；规格过滤与pass/exclude、标题标签和长短裤分类。category来自标题规则，未明确短类默认long_pants（56-63）；不是美国电商完整类目。title未决时只传标题给模型（72-74,182-185）。不得假设存在已接通的通用“总表初筛”。 |
| eligible语义 | `autoexcel/adapter.py:133-149,180-218`；`delivery_runner.py:119` | 检索命中eligible主要是模板候选硬兼容，不是可被本评分覆盖的总商品筛选字段。 |
| 前序单品桥接 | `catalog_supplier.py:117-175,178-205` | 显式单品分析，SKU详情→spec/title/category；私有checkpoint不是持久批次评分库。未运行此入口，未读取checkpoint。不是本需求的续接底座或多品实现证明。 |
| 活动产品及租户 | `catalog_service_schema.py:10-49`；`catalog_service.py:136-179,223-245,300-301,317-340` | tenant固定映射org/shop；source绑定必须引用同作用域accepted observation，首代1、显式逐代增加；请求不能自报跨租户归属。product_id是数字字符串，不应转整数丢前导身份。 |
| 生成结果持久化 | `catalog_service_schema.py:50-64`；`catalog_service.py:73-112,181-220` | PG生成结果绑定task/product/source_generation和input_digest，一个task一条结果；严格assets+base64合同，不是任意评分JSON容器。GET当前代最多100项图片结果，公开normalized只含ID/平台/链接/标题/main_image，不含类目或初筛结论。不能复用生成结果路由塞评分。 |
| 现有批量API | `temu_service.py`安装入口为`catalog_service.py:342-343`；`docs/catalog-service.md:100-129` | Temu批量生成记录每批1–100商品，但领域是Excel草稿回执，不等于批量视觉推理API。source/task/result接口本身是单品。 |
| Web真实入口 | `web_read.py:124-154,181-254,329-357`；`templates/read_list.html:10-22`；`templates/read_detail.html:6` | 已有列表筛选/分页、详情、批次进度、CSV导出；模板无多选checkbox/评分按钮。POST exports是受控导出，不是业务写命令。未启动网页、未做浏览器验收。 |
| Web投影与字段缺口 | `query_contracts.py:5-27,64-74`；`pg_schema.py:1-5,17-52` | selection_read独立只读投影，DTO无图片；org/shop/字段/批次授权已定义，不代表selection_catalog事实已接通。需窄查询适配读取获授权活动来源/图/类目/初筛快照，不能用demo数据冒充真实入口。 |
| 通用LLM能承载图片 | `llm.py:29-58,96-133` | ModelClient可把images组为text+image_url，POST Chat Completions，解析choices.message.content的JSON对象。但未验证模型视觉能力，也未作评分schema校验；images为空仍发纯文本，评分调用必须额外禁止。 |
| 现有业务不是图片评分 | `handlers.py:1,36-37`；`stages.py:47-53,72-74,184,223-232`；`cli.py:160-175` | analyze占位拒绝；实际主链是纯文字阶段。VISION命名、deepseek-flash配置别名、B开发Agent模型档案均不能证明业务vision。未读任何真实模型key/运行配置或Agent档案。 |
| 另一条视觉承载先例 | `image_executor.py:552-583` | 独立颜色映射确实下载参考图，按规格ID插入文本标签和image_url data URI；有STUDIO_COLOR_LLM独立配置。只说明已有图片协议构造先例，不是美国潜力评分/模型可用性证明，也不调用其生图/图床链。 |
| 业务模型配置 | `config.py:53-66,162-204`；`llm.py:96-104` | 现有VISION URL/key/model/超时并发校验，不校验视觉能力/评分版本。README示例不能代替运行可用性。 |
| 旧runtime不能续接 | `catalog_runtime.py:12-16,48-67`；`catalog_service.py:243-251` | 导入runtime硬编码旧任务及隔离cluster，非本需求现成运行配置；service factory启动时会写/核对tenant绑定。本轮没有import执行/调用factory，后续不得为只读探测启动它或沿用旧单品环境。 |

初筛接入现实结论：实施先明确“初筛”是现有旧链结论快照，还是另一个尚未接通的总表初筛；映射其产品、代次与结果引用后再开放评分按钮。缺此引用时提示`prescreen_context_unavailable`，不伪造已初筛，不为此重建大系统。若用户只批准旧链试点，使用其冻结spec/title/category及来源关联；若要求通用初筛，需由该功能owner提供明确查询合同。

## 3. 多模态接入两方案与推荐（均未选型、未联网验证）

这里只比较业务图片理解LLM，不是生图模型，也不是B开发Agent的模型档案。具体供应商、地区、model ID、图像额度/费用与数据条款须由业务负责人后续确认；本轮未外网检索，以下为协议级候选，不承诺某部署已支持。

| 同类接入 | 兼容证据与缺口 | 拟新增配置/选择条件 |
|---|---|---|
| A：复用OpenAI-compatible Chat Completions视觉入口（候选Qwen-VL系列；也可比较Gemini Flash视觉系列的兼容入口） | `llm.py:106-133`已构造Bearer、messages/text+image_url；`29-58`只解析choices文本→JSON对象。需确认选定端点真的接受图像/data URI、system、temperature=0及输出约束，不能仅改model名。当前images独立列表缺产品间交错标签；首版单产品调用可直接使用，分组时要扩消息构造。 | 独立业务profile，显式`protocol=chat_completions`、endpoint/model/credential_ref、能力声明及验证状态。对所选模型做离线fixture协议合同后，未来获授权才做真实图像核验。**推荐首版方向**：当前标准库适配可复用、变更面小、不加SDK；供应商仍待选。 |
| B：明确原生视觉协议（如Gemini原生generateContent的parts/inlineData/fileData；也可比较其他原生视觉content-block协议） | 同属图像理解，但当前`llm.py`的路径/messages/choices解析不兼容；需独立小adapter，将统一产品输入转为原生图片parts并解析原生结果，不能把原生URL填入VISION_BASE_URL就声称可用。既有`image_executor.py:565-583`证明显式图片数据块与归属标签的本地构造思路可复用，非原生协议兼容证明。 | 同一业务profile加`protocol=native_vision`及adapter类型、原生API版本、图像传输模式/凭据引用/结构化输出能力；不盲加SDK。若兼容入口不能保证视觉协议、严格输出或图片可读诊断，优先选本方案明确适配。 |

推荐A的前提是**选定模型明确支持vision且图片确实传入**；否则停用，不降级标题评分，必要时改B。供应商名不是通过验收。模型自报“看见了”也不等于验证，需要后续已授权的图像差异样例验证；该真实验证不是本轮/默认离线验收门槛，未做前标记真实能力未验证。

建议配置合同（尚未写入任何配置）：`image_scoring.enabled=false`；`profile_id/provider/protocol/endpoint/model/credential_ref`；`vision_capabilities`（声明与验证状态分开）；`timeout/concurrency/max_products_per_request/max_images_per_product/max_image_bytes/allowed_mime/max_output_tokens/batch_budget`；`scoring_version/prompt_version/output_schema_version/market_assumptions_version`。不复用或回退到既有VISION_*或STUDIO_COLOR_*；不把key写argv/前端/日志；独立注入允许只启用评分而不加载飞书配置。现有service runtime严格schema也不能直接塞新键，实施时只扩获批配置入口且默认关闭。

## 4. 批量、图与产品映射、费用及失败

### 4.1 两种“批量”不是一回事

- **一次UI选多品**：用户选择明确的产品集合，提交一个持久批次。首版建议同租户、同org/shop作用域；跨分页选择必须显示具体冻结ID与数量，不暗指“筛选的所有结果”。每成员保存来源代次与初筛快照。
- **单次LLM请求多品**：可选优化，非首版必需。建议默认一个产品/请求（同产品可多图），按获批并发处理整批。这样归属可审计、局部失败不连坐、单品重评成本清楚。重复提示词开销较高，但不因小幅省token牺牲归属。
- 后续若允许小分组，按同类目、同模型/评分/市场假设版本且同租户分组；限制产品数、图像token、总上下文与输出预算。不混不同租户；不同类目应独立评分而非组内强制排名。多品可摊薄提示词成本，但图像token通常仍逐图计费，输出截断/串图风险与失败重发成本增加。没有供应商报价，不填假美元成本。

### 4.2 确定映射和可见证据

1. 服务端从授权来源取图，不信任浏览器随意提交URL、ID-图片关系或类目；冻结`member_id/product_id/source_generation`、原图引用、实际字节SHA256、MIME/尺寸、预处理版本与传给模型的字节hash。URL hash不能冒充输入图hash；原图与缩放图hash分别保存。
2. 每个图片分配`image_id`与序号；结构化payload给出`image_id→product_id→source_generation→input_image_sha256`。单品调用也保存此映射；分组时消息按“成员ID+图ID标签→该图内容”交错排列，不能只把所有图附在尾部靠位置猜。
3. 输出必须返回精确`member_id/product_id/input_digest`，证据只引用该成员获准image_id。校验输入输出集合：拒绝重复、未知ID、跨成员图证据；缺失成员单独失败。乱序输出按ID回填，不按数组下标对应；无法确定归属的分组响应不得写成功。
4. 建议优先读取既有受控图片资产，必要时未来增加小型受限读取器，不启动生图/图床外部流程。若需下载，只在实施授权后使用；限定HTTPS/获准来源、DNS及重定向安全、禁止内网/本机/云元数据/任意file路径、验证实际解码/MIME/大小和超时。哈希冻结后建议用所选协议支持的data URI/inline bytes，避免模型稍后取到URL变化内容。远程URL取图若无法核验同字节，明确不可验证并不形成正常成功分。
5. 缺图/不可读/模型图片拒绝返回`missing_image/image_unreadable/vision_unsupported`，不发纯标题代替；类目缺失/过粗/来源冲突标`insufficient_category/needs_review`。推荐首版类目不足不产正式总分，保留可见证据/不足原因。允许补充或人工选择获准类目后显式新评，不自动借标题默认长裤充当完整类目。

### 4.3 状态与恢复

批次：queued/running/completed/partial/failed；成员：queued/running/succeeded/failed/insufficient_input/unknown（另有主动取消时再定义）。按冻结成员统计，技术失败、信息不足、未知均不算成功。独立提交每个成员结果与状态，成功不可被其他失败回滚；批次不包住网络请求的大事务。重启可恢复pending；worker领取/完成用短事务+租约/CAS，避免重复写及迟到覆盖。先使用现有受控执行方式/小worker，不新增Redis/Celery/微服务。

网络超时可能已经计费，保存provider_request_id/调用意图及unknown，按供应商能力查询/对账；不盲重发整批。有限重试只处理明确可重试且预算允许的失败，不能把未知自动当新调用。**业务重评分必须显式创建新成员任务/批次，关联supersedes_result_id**；刷新/回读/导入重复不自动评分，已成功的其他成员不重发。图/来源换代后旧结果仍按旧输入保存为历史，当前页标stale，不覆盖新来源结果或回写eligible。

## 5. 评分规则比较与建议（全部待确认）

### 5.1 两种方案

| 方案 | 优点 | 局限/建议 |
|---|---|---|
| 固定维度+明确权重，程序算总分 | 结果可解释、可校验、版本可追溯，同类目比较更稳定；模型输出维度分与图证据，程序按公式汇总 | 需要业务确定维度定义/锚点和类目差异；固定权重不是经销量校准。**推荐首版**，不同类目用同结构、独立rubric版本。 |
| 模型直接0–100总分并解释 | 接入简单，适应多类目描述较灵活 | 版本/批次易漂移，权重不可审计，解释不等于真正计分依据；可作试验对照，不建议首版主分或与固定权重混用。 |

建议仅作讨论的类目内维度（各0–100）：视觉吸引/设计辨识度30%；类目使用场景与展示清晰度25%；美国目标客群风格适配假设25%；可见差异化与图片表达20%。`total = round(sum(dimension_score * weight), 1)`，程序校验权重和为1且分值有限；不得由模型自行改权重。具体维度、权重、小数位/锚点均未确认，不是已批准业务规则。

- 每维需定义低/中/高锚点、可见证据与不可判断边界。图像展示质量与商品本身潜力要标注区分，不能把精修图直接等同优质产品；材质、舒适度、做工、尺码适配等不可见事实不猜测。
- 独立风险列表（可见标识/图案、表达误导、季节/场景局限等）和信息不足，不默认扣分/设阈值；如要风险扣分或人工复核门槛另确认。风险只提供线索，非侵权鉴定/认证。
- 美国市场假设必须显式：market=US、目标客群/场景、时间/季节假设、知识截止或未知、`live_market_data=false`、无销量预测声明。客群/季节未指定就写“未指定”，不假装美国消费者是同质群体。
- 缺关键维度证据建议总分null、`assessment_status=insufficient_information`，不填0、不暗中重分配剩余维度权重；保存信息不足列表和可读原因。模型confidence仅自报，不等于爆款概率。
- **跨类目分数不是同一销量基准**；展示和排序默认按类目/rubric/model版本分组。即使都80分也不能推断销量相等；不同版本不静默拼榜。首版不建议A/B/C分档或自动通过阈值，避免制造未经批准的筛选规则。

## 6. 拟议数据模型与可回读结构（未建表）

在既有PG事实库旁增量扩展，迁移owner统一命名/版本，不挤入generation_results，不修改原raw_rows/evidence或旧flow表。建议三张轻量逻辑表，无新存储系统：

| 拟议表 | 关键字段与约束 |
|---|---|
| `image_score_batches` | `(org_id,shop_id,batch_id)`主键；tenant绑定引用、actor、idempotency_key、规范请求digest、market/assumptions_version、model_profile/model_resolved_id、rubric/scoring/prompt/schema版本、预算/并发快照、created/finished UTC、状态。`(org,shop,idempotency_key)`唯一，同键异内容409。 |
| `image_score_items` | `(org,shop,batch_id,member_id)`主键，批内`product_id+source_generation`唯一；引用既有activation（不是靠product_id猜来源）；import batch/row引用、prescreen_ref及状态快照、category的id/path/value/source/source_version与是否fallback、图像输入manifest及hash、input_digest、执行状态/attempt/lease token、错误码、provider_request_id/耗用/费用状态、supersedes_result_id。缺图仍保留成员及失败原因。 |
| `image_score_results` | `(org,shop,result_id)`主键；成员复合FK+当前attempt唯一，成功结果不可变；output_schema_version、market假设、维度/权重/总分、简短理由、image evidence、风险、信息不足、自报置信说明、模型/评分版本、生成/保存UTC、input_digest、provider_usage及currency/estimated或actual标识、结构化validated_payload与hash。失败信息留items；可成功保存“信息不足”评估但total=null且不记正常有分成功，UI明确区分。 |

所有关联都带org/shop，tenant只能由现有可信principal解析并核对。为`product_id+source_generation+created_at`、batch成员分页建必要索引；input_digest包含实际输入图hash、预处理、类目/来源及初筛快照、market/rubric/prompt/model/schema版本。内容相同也不跨租户共享结果；首版不做跨产品缓存。幂等提交与显式新评是不同动作。

成功可回读结构建议：`schema_version,batch_id,member_id,result_id,product_id,source_generation,input_digest,market,market_assumptions,category{value,source,version},images[{image_id,source_sha256,input_sha256,preprocess_version}],assessment_status,dimensions[{key,score,weight,reason,evidence_image_ids}],total_score,summary,visible_evidence[{image_id,description,region?}],risks[],information_gaps[],model{profile,provider,resolved_model,protocol,vision_verification},versions{rubric,scoring,prompt,output},usage,created_at`。不保存/展示思维链；只需短解释和可见证据。敏感URL签名/凭据不可写公共日志；图像字节与原件用现有受控引用，不在普通结果API返回base64。页面每次读回重新鉴权，不因有batch_id就公开。

## 7. 拟议API与UI接入（均不存在，待实现）

### API

复用现有FastAPI/SQLAlchemy技术栈，新增评分领域路由与窄repository；不是另建服务框架，也不调用旧CLI的main/自动load_env。不把当前Web和独立产品API当成同一个已部署应用；实施根据认证和数据桥接实际情况接线，生产身份/部署另授权。

- `POST /api/v1/image-score-batches`：新增`score:write`权限（名称待定），cookie会话写入需现有同源/CSRF保护；token入口继续可信principal映射。输入`schema_version,idempotency_key,products[{product_id,source_generation,prescreen_ref}],rubric_version,model_profile,market_assumptions_version`，租户取principal；若envelope保留tenant_id也只核对，不能自选。服务器冻结输入，不接任意图片URL/权重覆盖；预算确认后202返回batch_id、冻结数量与初步不足项。
- 同键同内容返回同批次，不再调用；同键异内容409；身份/越权整批拒绝且不泄漏他人ID。产品已换代409要求刷新；缺图/类目不足是授权成员的独立状态，不拖垮其他产品。
- `GET /api/v1/image-score-batches/{batch_id}`及`/.../{batch_id}/items`分页回读状态和分母，含partial/unknown，不返回完整供应商响应。
- `GET /api/v1/products/{pid}/image-scores?source_generation=...`：单独评分历史/当前结果，独立分页；避免和现有同名产品GET路由混淆。
- 显式重评可复用创建批次请求增加`rescore_of`与新idempotency_key，不必再设计通用任务控制API。失败重试也显示预期调用成员/预算，不默认重跑成功成员。
- worker内部写结果只通过评分用例/repository，不能让浏览器直接提交自报分数。逐项schema校验、归属验证和短事务保存后才对外宣告成功。

### UI

在既有列表增加受权限控制的选择列与“美国市场图片潜力评分（可选）”，默认不选、不自动弹出强制评分。列表DTO扩充必须走授权窄查询，不能把原始evidence全部暴露。按钮启用前有来源代次/初筛归属和图片/类目就绪摘要；预览具体成员、类目、图数、模型/规则版本、预算上限和美国市场数据限制，用户确认才提交。

跨页选品明确显示已选集合，可移除；首版不做隐式全量查询批量。批次页逐品展示pending/failed/insufficient/unknown/成功及理由，成功先回显并持久保留；详情页可回读版本与证据缩略图（通过授权图片引用，不做任意URL代理）。无分数显示“信息不足/未评分”，不是0分；旧版本标过期输入；重评按钮显式提示新调用，不覆盖历史。始终保留“跳过，继续原流程”，既有导出/筛选不依赖评分存在。只读viewer不因原有查看权限取得付费写入能力。

## 8. 阶段任务、负责人、依赖和完成条件

角色是后续分工建议，不是已发起实施任务；本轮只有Lead及两名只读审计同事，无业务写者。

| 阶段 | 负责人 | 依赖 | 产物/完成条件 |
|---|---|---|---|
| P0 本轮规划 | B Lead；只读catalog/LLM审计 | 当前需求与本项目文件 | 本PLAN、REPORT、commands、三项manifest；明确未实现/待决策。 |
| P1 决策与基线复核 | A/业务负责人 + B集成 | P0 | 签认第9节最少决策；重核dirty/并行owner、AGENTS与事实入口；冻结真实/合成字段合同。未确认不开始模型/规则实现。 |
| P2 最小合同与纯规则 | B后端（可一人） | P1 | 版本化产品输入/输出、图hash/映射、类目来源、固定权重计算、fixture；纯逻辑不加载env/连接DB/模型。 |
| P3 批次与独立持久结果 | B后端/PG owner | P2 | 增量迁移候选、短事务repository、幂等/partial/保存回读、状态/unknown；与现有schema命名审查一致。 |
| P4 模型adapter与执行 | B后端/模型owner | P2；保存完成依赖P3 | 选定协议mock请求、图片强制输入、输出归属校验、预算/错误处理、有限并发。默认关闭，无自动外呼。 |
| P5 API/UI薄接线 | B Web；集成owner单写公共入口 | P3、P4；真实查询桥接明确 | 选择/预览/提交/批次/详情回读、权限、跳过和显式重评；不重写前端、不复制demo库。 |
| P6 离线验收与交接 | B独立review + A | P2–P5 | 第10节关键路径单元/mock/fixture与差异审查，逐项记录实际命令/结果；未授权真实PG/模型列未执行，不作默认门槛。 |

建议单人顺序实施P2–P5，足够轻量。若真实并行，按纯合同/adapter、repository迁移、UI划分不重叠写范围，公共service/runtime/迁移链由集成owner单写；合同先冻结，再并行，不共享同一可写worktree抢文件。任何实施进展必须新授权和当时真实证据，不能把P0规划验收当功能完成。

## 9. 最少待确认决策（当前暂停点）

1. **业务模型**：批准哪个vision供应商/确切model/profile与协议（推荐A兼容视觉入口；兼容不足选B原生协议），可否向其发送商品图、地区/数据留存与费用上限。真实能力状态在联调前只能写未验证，deepseek-flash不默认合格。
2. **评分规则**：是否批准0–100、固定维度+权重程序汇总（推荐）或直接总分；确定维度/类目rubric/锚点、美国目标客群/时间场景假设；推荐关键证据不足总分null，无自动阈值/原流程变更。
3. **入口与批量范围**：初筛具体采用哪一个真实结论/快照及产品关联；类目使用导入原类目、人工确认类目还是旧文字分类（推荐有明确来源的业务类目，粗类目不足提示）。批准UI多选、首版一产品/LLM请求+同品多图、单批/图数/预算上限与授权角色。单请求多品推荐延期。

以上三组共同足以解锁实施。默认不新增网络研究服务，不另开无关基础设施决策。若初筛/类目真实入口不存在，先明确该依赖由谁提供；不能跳过而声称本模块已有完整真实输入。

## 10. 以后实施的离线测试与验收（本轮未运行）

采用现有测试组织和标准库unittest/mock/合成fixture，不安装测试框架、不接真实PG/外部模型作为默认门槛，不新增压测/边界专项。下面是预期场景，不是通过记录：

| 场景 | 离线方式与断言 |
|---|---|
| 多品与同品多图 | 合成3产品、不同图hash；fake transport断言每请求有图片内容及准确ID映射，首版3独立产品调用；请求分组功能若未做不声称通过。 |
| 部分失败保留 | 1成功、1模型超时unknown、1输出不合法；成功结果独立保存，批次partial；不自动重发成功或unknown，不误记全成功。 |
| 缺图/不可读/类目不足 | 零图、坏图、图内容不匹配hash、缺类目/粗类目fixture；输出明确不足/失败，总分null；无纯标题替代或假看图证据。 |
| 结果归属 | 同product_id不同org/shop、不同source_generation；乱序响应正确按ID，未知/重复ID、跨成员image_id拒绝，迟到结果只在旧版本保存/标stale，不覆盖当前。 |
| 可跳过不改原流程 | 未启用/未选择零模型调用，旧spec/title/category pass/exclude与模板eligible不变，评分失败不阻断原流程。 |
| 保存与回读 | repository fake或已存在离线合同fixture：创建批次→逐品结果→重建应用实例使用同持久仓储→授权GET回读，版本/hash/理由一致；事务失败不虚报保存成功。不以内存字典单测冒充真实PG持久化。 |
| 幂等与显式重评 | 同请求重放同batch且零新增调用；异内容冲突；新rescore_of产生新结果保留旧结果，费用意图可追踪。 |
| 评分schema/规则 | 有限0–100分、固定权重程序汇总、证据引用有效、无实时销量/概率声明、缺维度不暗中重分配；不同类目/版本不混榜。 |
| 权限与Web薄接线 | fake principal/repository的API测试验证viewer不可写、跨租户不可读、cookie写需CSRF/同源、选择集合正确、批次partial/信息不足可显示；不启动现有服务。 |

验收记录应逐条附未来真实命令和结果；离线PG SQL编译/仓储mock只能证明合同，非PG运行证明。本轮固定声明：**规划阶段，未运行测试；真实联调未执行**。未来真实图像能力/PG保存联调须另有授权与隔离资源，实际做过才可报告结果，不能拿前序单品测试数字套本需求。

## 11. 分支、worktree、回滚与交付

- 本轮只规划，不建新分支/worktree，不checkout/add/commit/stash/reset/clean/fetch/push，不碰原zip删除状态。未探测/停止任何旧服务。
- 实施时才按当时并行情况选择隔离策略：优先复核历史规划关于独立业务worktree/新session的治理约束；有多任务并行或公共dirty成果则独立分支/worktree、显式白名单保真迁入获批未提交依赖，不能从HEAD派生就误称包含dirty源码。实际名称/路径由当时负责人确认，不在B越界猜读其他工程。若批准单写原目录，也必须先解决既有dirty所有权和授权冲突，不擅自覆盖。
- 回滚点R0：本轮仅新文档，可在核定本需求文件绝对路径后由负责人撤回，不动原文件；本轮未执行删除。R1实施默认开关关闭，路由/worker未启用时无模型调用、旧链不变。R2已上线则先禁新增评分提交/领取，保留已成功结果和unknown意图，不停原服务；回退本模块应用版本，不删原商品/结果。R3数据库新增表/列的降级须单独备份与授权，不自动drop/回滚他人迁移。开关、迁移和回滚脚本本轮均未实现。
- 正式规划路径：`plan/B-PC-选品程序-美国市场图片批量潜力评分.md`（复用真实约定）。同字节PLAN交付：`artifacts/us-market-image-scoring-20261118/attempt-01/PLAN.md`。
- 同目录另有`REPORT.md`、`commands.log`和`SYNC-MANIFEST.json`。manifest的files只列PLAN/REPORT/commands三项，每项仅`source_path/sha256/bytes/reviewed_commit`，reviewed_commit为本轮HEAD基线，不等于实现提交或dirty内容已入Git；manifest不自哈希。
- 交付仅脱敏规划/报告/命令观察，不含源码、完整API响应、env/db/秘密；A按manifest三项scp和校验即可。正式规划与PLAN必须字节一致。本目标验收终点是可实施规划与明确待决策项，**不是图片评分功能完成**。
