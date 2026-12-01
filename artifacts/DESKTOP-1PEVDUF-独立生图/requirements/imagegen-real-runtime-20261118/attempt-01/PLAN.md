# 独立生图真实运行补齐计划（仅核查/待授权实施）

- requirement: `imagegen-real-runtime-20261118`
- task: `imagegen-real-runtime` / attempt: `attempt-01`
- 唯一 writer：B-PC / DESKTOP-1PEVDUF / lead；session_id：`session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f`
- 工作区：`D:\Code\imagegen-standalone`
- reviewed_commit / 本机 HEAD、main、origin/main、查询到的远端 main：`503c8a83291e17f969bbea8b83df89f5440cbf23`
- 当前仅规划：不修改实现、配置、依赖、数据库、服务或 Git。本文所有“新增/修改/测试”均是后续获准后的工作，不是已完成。
- A 主目标位置由用户告知：A 机器 `docs/projects/xuanping/plans/B-PC-独立生图程序-R1桶与图床对接.md`；本轮没有读取，不能替 A 更新该文件。本文件是 B 的核查/建议，供 A 收取后维护主目标。

## 1. 结论和目标边界

现状不是“已有真实模型、只少真实凭据”。PG worker 被硬性限制 offline，模型只有内置 PNG 或 loopback 私有替身协议，PG 图床逻辑是 identity/fake。单改 URL 校验不会接通真实生成。

可复用的真实业务适配器存在于旧 CLI 的 self-hosted 图床路径，不能因 PG 未接线而称整个仓库没有图床实现；但旧 CLI 的 generation 仍是 FakeGeneration，没有已确认真实模型供应商合同。README 的 PG 不能产真实商品图警告属实，其“仓库尚未接任何真实图床”说法范围过宽，后续应区分 CLI 协议实现与 PG 未接入、实现与供应商实测。

后续目标：用户显式配置一种已文档化模型协议、现有 self-hosted 图床及跨机选品地址，正常模式通过 API/Web → 独立 PG → worker → 真实协议模型（含图片内容）→ 图床上传/查询/下载 → PG result/outbox → HTTP 选品；fake 仅留在明确 offline 模式。两服务独立 PG，仅 HTTP；无 Redis、跨库、选品源码依赖或默认输出桶双写。

验收默认不需要真实服务或真实秘密：mock 外部 HTTP，但运行正常模式和真实适配器/worker业务代码。供应商实测、凭据、付费、生产、压测、边界专项不在默认验收范围。

## 2. 已核实的证据与可复用项

| 范围 | 文件和行号（本基线） | 核查事实 / 复用判断 |
|---|---|---|
| 基线 | commands.log C01/C02/C03 | main/HEAD/本地及远端 main 均 503c8a8；已知发布提交存在且为 HEAD；不 fetch、不切分支 |
| 当前限制 | README.md:5-12,61-77；worker.py:70-76 | 正常模式在建 PgStore 前被拒；offline 才可启动 |
| 模型替身 | business.py:178-198；adapters.py:61-68；service.py:30-31 | 内置 8×8 PNG；loopback 仅 POST `{key,execution}`，返回精确 `{content_base64}`；无真实模型认证、模型名映射、图像 bytes、URL 下载/异步响应解析；CLI generation 也是 fake |
| Web 准备 | business.py:19-98；web/app.js:30-42；web/index.html:5-17 | 上传 JPG/PNG/WebP→PNG，1..2 色，可选模特图、三槽；只收 seed；prepare 固定 fake host/offline 版本；UI 固定离线文字和 fake profile |
| 冻结输入 | contracts/input.schema.json:120-234,356-423；contracts.py:228-292 | seed-only；model_profile_version 是标签不是已配置供应商；exact 三槽、不同 instruction、同色同代父图；extensions 可承载有明确定义的扩展，不可变万能透传 |
| 执行断点 | business.py:201-267 | ordered_inputs 只有 role/id/hash；未把源图或父图 bytes 送模型；prompt=resolved_template+instruction，silhouette 未进入 execution/调用；图床 URL 硬编码 invalid，processed 原样复制；结果固定 offline=true |
| PG 拒绝图床 | business.py:147-149；api.py:140-158 | 提交 self-hosted 被 PG_SERVICE_OFFLINE_ADAPTER_ONLY 拒绝，schema 本身允许命名 adapter，不是“改 schema 就接好” |
| 图床协议已确认 | self_hosted.py:63-85,118-184 | HTTPS origin + Bearer；multipart POST /api/images/upload，files、sku、ratio_width、ratio_height、min_short_side_px；results[0].success/image；GET /api/images/{id}；校验 id/employee/sku/filename/status/revision |
| 图床 transport/下载 | host_adapter.py:56-94,167-294 | 非 loopback HTTPS 本来允许；禁重定向/自动重试/环境代理；POST 后 GET metadata，按 employee/sku/filename stem/rev 构造 processed 公共 URL，无认证下载 PNG、算 hash、核回执 |
| CLI 接线已存在 | __main__.py:35-51；service.py:150-176,178-241 | stdin token + 六字段配置；self-hosted 仅 image_host；sku=product_key，filename=execution digest.png；原生成图与处理图分开；落盘 intent/remote-id 防重传 |
| PG 生命周期可用 | worker.py:20-67；pg_store.py:82-149；migrations/001_task_queue.up.sql:8-61 | lease/fence、dispatch 后 unknown 不重跑、完成/result/outbox 同事务；按 task 而非逐 effect 持久化；不能说已有 PG reconcile |
| 选品协议已确认 | SERVICE.md:7-20；delivery.py:25-118；本机 artifacts/service-pg-20261117/attempt-01/CONTRACT.md:5-32 | held→注册已有商品→queued；精确 catalog.generation-result/1；task/result 分 token；幂等 outbox push；非 loopback HTTPS 在正常配置解析已允许，但 worker 无法进入正常模式 |
| 历史决策 | B-PC-独立生图-参考图消费与图床交付.md:9-16,25-26；B-PC-独立生图-PG服务与24并发.md:20-36 | 已采用 urllib、现有图床协议/sku映射/processed交付；已采用 FastAPI+psycopg3+PG SQL；R2/COS 属输入；5/24压测取消；不重复选型 |

文件路径默认相对工作区；`business.py` 等短名均在 imagegen_service/。现有本地规划含历史状态，本轮以代码与实际探针为准，不能用历史测试数字充当本轮通过证明。

## 3. 缺失实现和真实合同空白

### 3.1 模型：缺协议资料，不是缺秘密

本轮受控源码及已读本机规划未找到已选供应商、版本化模型 API、脱敏成功/错误样例。`IMAGEGEN_MODEL_URL` 的 loopback 合同不是通用模型合同，不可直接升级为“支持任意 URL”。不向用户索要 key 值，也不扫描现有 env/凭据。

需要模型 owner 提供的非秘密资料：

1. 供应商/API 文档版本或公开链接、确切 model/profile；生成还是编辑/多图接口；submit/query/download 方法及路由；实际请求/返回/错误脱敏样例。
2. 图片输入编码与最大张数/顺序；slot1 的 spec+[model_reference] 和 slot2/3 的 spec+同色原生成 slot1 是否支持；若不支持，不可丢图/改成纯文本冒充。
3. auth METHOD、安全注入引用名称（不是值）；model、prompt、seed、尺寸/比例、输出格式、张数、质量等字段中哪些必需/支持。seed 不支持时不能悄丢，应拒绝或经批准定义“未支持/非确定性”语义。
4. 同步 base64/URL/异步 job 的真实返回结构；request-id、状态、查询、超时及幂等保证；URL TTL、下载域名、下载是否另带认证；错误脱敏规则。
5. 成本与质量规则仅在真实实测前确认；offline 开发不需要真实收费账户。

### 3.2 图床：主体协议不缺，PG 接线和部分语义缺

现有 protocol/transport 能复用，不要求用户重新选一个图床。仍需服务 owner 非秘密确认当前部署版本兼容现有字段；特别是：

- 已证实 URL 只有 processed。catalog 当前每 job 保留原图与处理图两资产，不能把 processed URL 填给 original 并假称指向原图。需确认图床是否已有原图访问路由/字段、原图保留和访问语义；本仓库没有这部分确证。
- pending/processing 当前只暴露 ImageNotReady；旧 CLI 可显式 GET 恢复，PG 无恢复入口。若真实服务异步是常态，需按既有 GET 合同加有界只读轮询或显式恢复；绝不因 pending 重传 POST。
- ratio/min_short_side_px 的取值、处理输出格式/像素边界、原图/处理图 URL 可达性是配置/合同事项，不是 token 值。
- 本机历史已确认 sku=product_key，不重开 SKU 业务映射；employee 是授权服务端配置，不能由浏览器任意指定。

### 3.3 输出合同和体积

`MAX_RESULT_BYTES=1MiB`、HTTP 2MiB 是已确认选品合同，不是仅测试参数。三 job 的 original+processed 共六份内容（两色十二份），真实尺寸 PNG 可能远超；标准库 inspect_png 还只接受 ≤16MiB、≤四百万像素、非交错8-bit RGB/RGBA PNG（contracts.py:108起）。不能默默截断、压成8×8、让 original hash 指向已变换图，或只放 URL 偷换 v1。

## 4. 待决策清单（非秘密；不是重复选型）

| ID / owner | 同类方案 A | 同类方案 B | 建议与依赖 |
|---|---|---|---|
| D1 模型供应商合同；用户/模型owner，A记录 | 对接用户已有供应商的原生图像编辑/多图生成 HTTP API：能准确表达其参数/响应，供应商耦合明确 | 对接用户已有 OpenAI-compatible images/edit 类网关：可复用熟悉格式，但兼容标签不证明多图、seed、返回结构/幂等一致 | 优先用户已使用并能提供文档的合同；当前两者都未获本仓库证实，不擅选、不编 endpoint。不新增“万能模型 JSON”透传。具体 provider adapter 的 wire 映射依 D1；框架/bytes接线可先开发 |
| D2 original URL；图床owner+A/选品owner | 保留现有双 role 合同，复用图床文档化的 original+processed 访问能力；若有则最小、无需新上传后端 | 若服务只公开 processed：协商新版本/明确修订的 catalog 合同，只发布 processed，原图保留生图 result base64；消费者展示/下载语义须共同改 | 优先核实 A 是否存在；无文档不能猜 /original 路由。B 不得在 v1 中偷偷少图。不要以双次处理上传冒充原图，除非另有经证实无损 identity 合同且下载比对成功 |
| D3 图片限额；A+选品owner/用户 | 联合提升/版本化 HTTP与decoded限额，按真实供应商可支持的尺寸制定固定有界 profile，保留全部原图/处理图 | 保持 v1 1MiB/2MiB，只接明确能符合预算的输出尺寸/格式；超限完整拒绝，不宣称适配任意供应商默认高清输出 | 推荐 A 作为真实商品图长期路径；B 可用于不改对端合同的首个 normal mock 链及明确受限真实配置。不得未经协调改 delivery 常量/选品限制 |
| D4 非loopback HTTP；部署owner/用户 | 正常模式远端 HTTPS（可使用用户 TLS 反代），维持 Bearer、证书校验、origin/path校验；最小且已有 catalog 框架支持 | 必须明文 LAN HTTP 时，显式服务端逐origin allowlist/开发开关，只允许用户配置地址，不接受任意浏览器 URL；风险是 token/图片明文 | 推荐 A，HTTP通信泛指协议边界不自动等于允许明文。若用户确需 http://另一台机器，须选择 B 并记录风险；不能只去掉 scheme 校验。offline 仍只本机桩 |
| D5 PNG/模型参数；用户+模型owner | 最小采用供应商原生且符合既有严格 PNG 的输出；尺寸/格式/model等固定在版本化 profile；seed按文档支持 | 用现有 Pillow 显式规范化 JPEG/WebP/PNG；保留供应商原始 hash/MIME 与规范化 generated hash/变换标识；新增用户可调字段需版本化schema/UI | 优先 A（若 D1 支持），否则 B；不新增依赖、不伪称 bytes 原封不动。不能把供应商浮点参数直接塞进现有整数-only canonical域 |

D1、D2、D3 的最终合同文本由相应 owner 决定。缺真实凭据/网络不阻塞实现；缺文档的具体协议分支不应靠猜测填写。若部分决策暂缺，已确定的模块化接线、验证与mock测试仍可推进，但未确定部分必须清楚标未完成。

## 5. 推荐最小架构和文件写范围（后续唯一 writer 仍为 B）

### 5.1 模式与配置

新增 `imagegen_service/runtime_config.py`：纯解析、不可变 runtime/profile/host 配置。以下是拟议配置设计，不是现有变量或已获批准的供应商合同：

- `IMAGEGEN_OFFLINE=1` 显式选择 legacy fake/local stub；正常为未置1且显式配置已实现 provider adapter。正常配置不全则给稳定缺配置错误，不回退 fake。
- 正常配置包含具体 adapter 名、HTTPS endpoint（模型可含文档要求的 path）、model/profile version、允许参数/输出格式/尺寸、timeout/响应上限、下载 origin 集合；认证单独安全环境/secret 引用注入，绝不入 manifest、API result、浏览器、argv/日志。
- 图床按 tenant/profile 配置既有六字段和独立 token 引用。API 与 worker 使用同一 profile/version；prepare 选择/冻结允许版本，不允许任意 endpoint/token 从浏览器穿透。
- 默认 HTTPS；支持用户自有非loopback域名/IP+合法TLS，不硬编码供应商白名单。不接受 userinfo/fragment、控制字符、无效端口；catalog根origin不带path/query；模型path按实际合同；下载只接受明确配置域且不转发模型 Authorization 给公共/CDN URL。
- 不取消正常 token→tenant、task/result token 隔离、fence/lease、幂等、摘要/PNG/体积校验；不增加自动登录或系统级代理配置。
- 区分“测试离线执行”与“IMAGEGEN_OFFLINE业务模式”：正常模式可用注入 transport/mock HTTP 完全隔离网络，不能为测试打开 fake 分支。

### 5.2 业务真实接线

拟新增 `model_adapter.py`（选择/已选provider专用实现可拆同名前缀文件）、`service_host.py`（PG适配 facade）。复用 self_hosted.SelfHostedProtocol、UrllibTransport、公有 URL 规则与纯校验，**不实例化旧 SQLite Service 作 PG 后端**。

`business.execute_task` 通过显式 runtime/effects 注入，worker 默认创建真实 effects，测试只在 transport 层替换网络：

1. prepare/submit 冻结 profile/host adapter 和 target version；normal 拒绝 fake，offline 接受既有 fixture。新任务与已冻结 legacy 任务不能因环境变化静默换 provider。使用已定义 extensions 元数据或单独明确版本化字段绑定非秘密profile摘要；不得悄修改旧CLI execution摘要规则。
2. 每 job 按既有 refs 顺序解析/核验内容。slot1=spec(+可选模特)，slot2/3=同spec+同色同代slot1的 **generated** bytes，不是 processed；不跨色，不把主图额外加入。
3. 执行快照包括实际 prompt、instruction/silhouette 的文档化映射、model/profile版本与有效参数摘要、有序输入 id/hash、真实父hash。传给 provider 的是匹配这些 hash 的图像bytes/文档化编码，不是只传 hash。新服务执行摘要规则须说明版本，保留旧CLI不变。
4. 正常 provider submit 的 request 字段、认证、同步/异步处理按 D1 精确实现；请求一次，不自动重复收费/切备用。base64或URL按已确认返回解析；若URL，受控单独下载，检查状态/上限/MIME/真实解码/hash。异步只按已证实查询接口进行有界只读 GET；不臆造所有供应商都能query/cancel。
5. 图床 upload实际生成bytes→核身份metadata→拿revision→下载processed实际bytes→核PNG/尺寸/hash；保留不同的 generated/processed资产及receipt。D2确定 original URL 后再构建精确回传，两角色不得借用错误URL。无正常fake URL/identity默认回退。
6. 每个外部操作前检查 can_continue；派发后的异常/超时/pending截止沿用 task unknown，不自动跑整个任务。任务已 dispatch 的 PG 持久保护已足够最小“无自动重发”路径；它不是逐job恢复。基线只有最终完整结果持久化，部分成功receipt可能随进程丢失：本轮最小实现应诚实保留此限制，不宣称已有断点续做。
7. 最小路径不新增迁移、不把CLI文件intent目录偷偷当PG权威状态。若后续要PG已知ID恢复，再单独批准 effect journal/progress 迁移与owner/fence约束；不能拿CLI recover代码直接套用。异步provider若必须跨进程长轮询才可工作，则此依赖须在D1后重新估算，不能宣称最小路径已经支持。
8. 完整成功结果才 PgStore.complete 原子写 result/outbox。deliver_pending失败仅重放同payload；不回到模型。offline标记按实际模式产生；normal输出描述为“适配器执行成功”，不能仅凭 HTTP mock 置全局“真实供应商已测”标记。

### 5.3 文件/负责人/依赖/完成证据

全部代码写入由 B 本轮 lead 后续经授权串行实施；A 只维护 A 主规划/协调合同，不在 B 源码并行写。当前不创建分支或修改下列文件。

| 顺序 | 拟写范围 | 负责人 / 依赖 | 完成证据 |
|---|---|---|---|
| S0 | artifacts同目标后续授权轮的合同/计划；不复制秘密 | A协调D1..D5；B复核当前HEAD与差异 | 脱敏模型wire样例、host original语义、选品限额记录；现有已确认协议不重新选 |
| S1 | 新 runtime_config.py、tests/test_runtime_config.py；examples/service-config.example.json | B；可先做模式/校验，具体provider profile依D1 | 纯配置测试：normal允许自有HTTPS，缺真实配置拒绝且不fake；offline保持本机；认证不泄漏 |
| S2 | 新 model_adapter.py及具体provider文件、tests/test_model_adapter.py | B；D1，格式依D5 | HTTP mock校验真正参考图bytes/模型/参数/响应下载；无万能合同，无模型调用函数替身 |
| S3 | 新 service_host.py、tests/test_service_host.py；必要时仅抽取 host_adapter.py纯校验共用代码 | B；复用现有self_hosted.py，D2 | multipart exact bytes、身份metadata、processed下载与分离hash；原图URL有依据；旧CLI测试不退化 |
| S4 | business.py、worker.py、api.py、tests/test_pg_business.py及新test_real_runtime.py | B；S1-S3 | prepare不硬编码fake；正常worker实际调用provider与host；三槽/参数/父图内容实证；safe API错误可辨认 |
| S5 | delivery.py（如有必要仅配置/限额的合同化改动）、tests/test_real_delivery.py | B；D3/D4，A协调选品实现（若合同变更） | HTTPS跨机配置+真实HTTP序列mock；精确信封/ACK/outbox重放；原图/processed不混淆 |
| S6 | web/index.html、web/app.js；tests/test_real_runtime.py或新增轻量Web静态检查 | B；S4，D5。实施时按需实际加载前端skill | 可选/已配置profile及参数真实映射；mode来自非秘密能力/结果；无固定8×8/fake标签冒充正常，无token持久化 |
| S7 | README.md、SERVICE.md、docs/TESTING.md；必要时HANDOFF/STATUS只更正范围 | B；S1-S6。实施README修改前实际加载readme-crafter-skill | 正常配置/启动/离线fake分开，已实现合同vsmock验证vs真实供应商实测分别写明 |

默认不改 requirements*.lock、迁移、pg_store.py、旧CLI service.py/consumer.py/contracts旧包版本；若D1/D3/D5真的要求合同或持久化改动，先报告新增scope和两端依赖，不“顺手重构”。模型参数扩展如需 contracts/input.schema.json 与result/consumer一致更新，必须列为明确版本化子步骤，不静默放开additionalProperties。

## 6. 分支、基线与回滚点（尚未执行）

- 现基线 `main@503c8a83291e17f969bbea8b83df89f5440cbf23`。已有4项untracked见REPORT，保留不纳入实施提交。
- 获准后先复核 main/远端与他人diff，再建议专用分支 `feat/imagegen-real-runtime-20261118`；本轮不运行 checkout/switch/branch/commit/push/tag。
- R0=已发布503c8a8；后续经授权可分 R1配置/协议、R2worker接线、R3Web文档/测试三个逻辑审查点。当前R1/R2/R3不是已有commit，不编造sha。
- 未部署时的回退：经人工授权撤销本分支明确diff或切回已审基线，保留用户untracked和证据，不reset --hard/clean。实施本身不启动现有服务或迁移DB。
- 若未来另行部署：先停止派发并核实已dispatch任务，已收费/上传的unknown不可通过降级重跑；保留PG result/outbox/历史。无schema变更无需down；有新增迁移则另给非破坏性回滚，不删任务绕保护。

## 7. 默认离线验收通过标准（实施后执行，不是本轮已跑）

不跑全量discover以免触发历史本机PG建库；不启动API lifespan（会migrate）、现有worker服务、临时PG、真实供应商或选品。无PG默认集成可用受控 FakeStore 测worker编排，但只算编排测试，不声称PG事务/双PG闭环已测。必要的DB回归另行获准在专属临时库进行，不将无DB默认验收等同无PG实现。

### 必须通过的主链

1. `IMAGEGEN_OFFLINE` 不为1；配置自有非loopback HTTPS模型、self-hosted图床、catalog origin，使用纯合成token；默认阻断实际socket外连。transport mock匹配其HTTP地址，不降低生产origin校验。
2. 真实prepare→submit/held→activate注册→worker.run_claim→business.execute_task→选定模型adapter→真实图床protocol/transport代码→complete/outbox→deliver_pending→ACK；可以mock数据库接口，不可mock _model、execute_task、publish、register_task/deliver_result为成功，也不可用FakeGeneration/FakeImageHost替代正常效果。核心模块实际函数调用必须可断言。
3. 单色三槽、双色六槽，依次断言实际wire图片内容、顺序、父图hash、prompt/instruction/silhouette映射、model/profile/参数；输出使用明显大于8×8且非identity处理样例（尺寸仅测试，不是供应商实测）。禁止仅断言metadata hash存在。
4. 验证供应商文档化响应分支：base64或URL下载，异步若采用则submit一次+文档化查询；独立认证/公共下载不带token；错误内容不写日志。仅支持一种真实合同也必须明确名称与能力，不宣称所有供应商。
5. 图床实际multipart、GET metadata、下载processed；下载hash与角色及URL匹配。原图/处理图不同样例不可被代码复制成同一asset。D2未解决则原图URL对应部分明确不通过，不假绿。
6. 精确catalog版本、所有required roles、每asset hash/base64、总限额及payload摘要；catalog失败重放字节/对象相同，不增加模型/上传次数；401/tenant鉴权/幂等保持现有语义。
7. worker normal不拒启动、配置缺失启动前报安全错误、不得fake回退；offline旧用例仍可运行、非本机真实外部请求仍禁止。对超时unknown和取消仅做关键路径回归，不扩展为故障/边界专项。
8. Web参数进入同一业务链；结果由真实返回数据渲染，显示正确runtime、normal/mock供应商实测状态、尺寸/下载；不能只换文案。浏览器操作不作为默认本轮必须实测，可用API与静态/脚本功能检查说明未测浏览器。

拟实施后的命令入口（文件尚未存在，不在本轮运行）：`.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_runtime_config.py -v`，同式跑 test_model_adapter.py、test_service_host.py、test_real_runtime.py、test_real_delivery.py。现有无DB核心模块按docs/TESTING.md逐个选择回归；不跑test_pg_api.py/历史runner或已取消的并发测试。测试必须在合成环境内并禁外网，不能继承机器现有真实配置触发调用。

交付措辞必须分别列出：协议实现并接入worker、正常链HTTP mock验收、真实供应商实测（本轮和默认验收均未做）、真实环境跨机/双PG联调（本轮未做）。mock通过不等于视觉质量、计费、公共URL现实可达、跨机部署或总体主目标已完成。

## 8. 向 A 交付

本轮只产出本目录 PLAN.md、REPORT.md、commands.log 和 SYNC-MANIFEST.json。manifest仅列前三份绝对source_path+sha256+reviewed_commit，不含源码、env/db/浏览器profile。A后续scp并复核hash，再把结论/决策写入其主目标；B不能冒称已直接同步A文件或A已收悉。下一步等待实施授权与非秘密合同/决策，不以真实凭据缺失为借口搁置可实现部分。

本轮检查的是后端合同与接线，不实施README/前端重写；已检查技能目录，无须安装/加载不适用skill或修改共享DSH设置。
