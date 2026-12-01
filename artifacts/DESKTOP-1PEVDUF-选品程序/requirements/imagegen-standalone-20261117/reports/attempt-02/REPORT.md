# 独立生图程序：新会话实施交接

requirement_id/task_id=`imagegen-standalone-20261117`；attempt_id=`attempt-02`；截止 `2026-11-17 15:00 Asia/Shanghai`。

## Goal / Completed / Overall / Next
- **Goal**：独立图片程序与选品并行，冻结输入/结果契约，支持模型、R1对象存储、图床三个边界；先交付fake离线纵向链。
- **Completed**：复读已有attempt-01/evidence.json（唯一已落盘前轮产物）；复核host/session/cwd/HEAD及推荐路径不存在；完成本实施交接。沿用前轮定点源码证据，不重复全量发现。
- **Overall**：发现与实施计划就绪；代码、离线E2E、真实集成均未实施/未运行。独立程序决策已确认，不再询问。
- **Next**：A立即启动新会话，cwd及可写根均为 **`D:\Code\imagegen-standalone`**，按第6节实施；参考会话到此结束。

## 1. 实际运行环境及工作区归属

- 实测时间 `2026-11-17T12:02:51.2167979+08:00`；host `DESKTOP-1PEVDUF`，Route B-PC。
- session `session-619c2e2a-b6c6-4964-9bb7-741fe5548c37`；cwd `D:\Code\xuanping`；HEAD `4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`。HEAD不代表未提交文件内容，前轮逐文件指纹见attempt-01/evidence.json。
- 精确新工作区 **`D:\Code\imagegen-standalone`**：本轮Test-Path=False，没有现存目录/内容可声明其owner；未创建，当前文件沙箱可写根不包括该兄弟目录。新会话先复核不存在；若已出现，核查归属/内容，未经归属确认不得覆盖或接管。
- 新会话登记自身session为imagegen owner，独占新根源码、依赖、fixtures、测试、运行状态及产物。不是选品worktree，不用junction、共享venv或选品业务数据库。
- catalog owner继续独占 `D:\Code\xuanping-worktrees\catalog-20261117`。本任务不进入/修改/中断该工作区。选品端导出与回收由catalog owner另行实现；双方只读接收彼此原子发布的不可变包。

## 2. 已验证可复用协议与缺口

M=`D:\Code\xuanping`；R=`D:\Code\xuanping-worktrees\selection-refactor-20261115\backup\temuautoimage-main\temuautoimage-main`（主规划明确链接的只读参考）。以下是前轮实际读取证据，不是真实服务验收。

| 边界 | 源码证据 | 判断 |
|---|---|---|
| 冻结与幂等 | M/selection_pipeline/image_delivery.py:75-99,126-239,324-367 | 冻结商品/规格/规则/提示词，每色三槽；提交前planned→unknown，上传单独状态。现ID未覆盖完整策略/输入digest，无跨程序wire manifest/cancel协议。 |
| 模型 | M/selection_pipeline/image_executor.py:230-380 | legacy `/images/edits`、Gemini `/models/{model}:generateContent`，request id、唯一图片、回执与只读续取。可按协议重写小适配器，不直接import选品store/config。 |
| 图床 | M/.../image_executor.py:382-550；R/product_studio/publication/self_hosted.py:31-106 | 登录、multipart `/api/images/upload`、GET `/api/images/{id}`、带revision处理图URL；主实现有按employee/sku/filename对账。拼URL不证明可访问/内容合格。 |
| 对象存储 | R/product_studio/publication/r2.py:8-62 | 已存在**明确名为R2**的boto3/S3 put_object适配器，SigV4/path-style/region auto；这是参考R2实现，不证明用户R1就是R2。主selection_pipeline搜索范围未发现bucket/R1/R2实现。 |
| 发布编排 | R/product_studio/publication/uploads.py:39-48,79-170 | 参考是R2或self-hosted二选一，不是存桶+图床独立三阶段；超时retry与数据库耦合不能照搬。 |
| 新三槽 | R/product_studio/shot_planning/protocol.py:11-21,58-83；inputs.py:36-76 | `text-only-layout-v2`：slot1当前颜色规格图；slot2/3有序输入“当前色规格图→本色同代slot1成果”；slot1仅模特参考；商品主图只做策划。 |
| 兼容差异 | M/.../image_executor.py:259-276；delivery_manifest.py:18-43,228-266,282-293 | 旧执行器slot2/3只有slot1，不符合新策略。现交付清单读SQLite且排除retry，不是携带资产hash/发布回执的结果线协议。历史策略不得静默转换。 |

**R1固定保留：** `storage.logical_name="R1"`、`storage.provider="unconfirmed"`。实际厂商、协议、endpoint、region、bucket、访问方式没有证据；真实模式fail closed。不得自动改名R2、套用region auto或宣称S3兼容。

## 3. 冻结task/asset manifest v1.0.0

新仓库建立 `contracts/input.schema.json`、`result.schema.json`、`cancel.schema.json`和正反例。协议族 `imagegen.input/1.0.0`、`imagegen.result/1.0.0`、`imagegen.cancel/1.0.0`。拒绝未知版本/额外字段（extensions除外）、重复JSON键、非法数字；版本升级不改历史包。

**input必填：**
- envelope：schema_version、request_id、tenant_id、selection_snapshot_id、selection_snapshot_sha256、delivery_batch_id、created_at、input_digest。
- product：product_key、source_platform、source_product_id、source_generation、confirmation_snapshot_id；colors含稳定color_option_id、source_sku_ids、标准色与尺码证据，不按颜色名猜身份。
- plan：strategy_version、analysis/plan证据digest、template_version；每槽original/resolved模板、互异instruction、受限silhouette；非秘密model_profile_version及参数/预算。
- assets[]：asset_id、asset_generation、role、relative_path、sha256、bytes、mime、width、height。仅包根内普通文件，拒绝绝对路径、..及符号链接/reparse逃逸；URL不是内容版本。
- jobs[]：logical_job_id、color_option_id、slot(1/2/3)、depends_on、ordered_input_refs、prompt_template_digest；每色恰好三槽，禁止跨色跨代依赖。
- destinations：storage{logical_name:R1,provider:unconfirmed,target_config_version}、image_host{adapter,target_config_version}、required_destinations；不得包含密钥/口令/秘密摘要。

**两层冻结：**请求包冻结slot1依赖身份；slot1产生后，slot2/3在POST前另存不可变execution_input：实际有序输入及父图SHA256、最终完整prompt SHA256、实际模型参数、execution_input_digest。不能预先伪造父图hash或覆盖原manifest。

**result必填：**schema_version、result_id、request_id、input_digest、tenant_id、selection_snapshot_id/digest、source_generation、result_revision、status、jobs[]。每job回显logical_job_id、execution_input_digest、attempt_id、strategy_version、color_option_id/slot、父结果ID/hash；分别保存generation/storage/image_host状态及provider request_id、object_key/version/checksum、host remote_id/revision/public_url、target_config_version。生成原图和图床处理图分别保存asset ID/path/MIME/尺寸/字节/SHA256。errors只用脱敏结构化code/phase/retryability。

**摘要和接收规则：**
- RFC8785 JCS UTF-8（无BOM），去除自身digest字段后SHA256；大整数/ID用字符串；数组保留顺序；文件另hash。实现必须锁定依赖或用标准向量验证canonicalizer，不能只声称sort_keys就是JCS。
- `(tenant_id,request_id)`同digest返回原任务，不同digest冲突；job幂等绑定代次/色ID/slot/strategy/execution_input_digest。
- 临时独占目录写完校验后原子发布READY（含manifest digest），消费者只读。hash不等于来源认证，本地目录需身份ACL；未来HTTP另加TLS/鉴权/租户授权。
- 回收逐项核对请求、快照、代次、策略、目标、唯一完整三槽、字节/hash及质量。迟到/跨色/未知/未授权retry隔离；只有全部required_destinations完成且资产验证通过才succeeded；partial/unknown/review/cancelled不得发布为成功。

## 4. CLI worker优先及三类adapter

独立CLI+worker首片：无端口/部署/TLS负担，易做离线重放与崩溃测试；代价是文件包/领取/状态轮询需明确。HTTP适合后续多调用端，但需鉴权、服务运维与异步job API；不作为本次首片前置条件。

计划命令：`validate-input`、`submit`、`worker --once`、`status`、`cancel`、`reconcile`、`export-result`。先单worker，自有SQLite状态/receipts及独占产物目录，禁止连接选品库。后续HTTP只包装同一application service（POST job→202，GET status/result，POST cancel/reconcile）。

- **ModelGenerationAdapter**：submit/query/cancel能力显式声明。付费外呼前持久化intent/unknown；超时或回执不明**绝不自动再POST，也不自动换模型**；已存receipt只GET/下载恢复。无query能力需人工核对或显式授权派生attempt，保留原unknown与重复费用风险。
- **ObjectStorageAdapter**：put_verified/stat/resolve；key含tenant/request/job/execution_digest/output_sha256，不按SKU/颜色覆盖。响应丢失先checksum对账；ETag不当SHA256，必要时下载验证；单次not_found不证明从未成功。R1未确认只允FakeStorage。
- **ImageHostPublisher**：publish/query/reconcile；当前已证实是multipart文件上传，不假设支持桶URL拉取。独立回执，上传失败不触发生图。桶与图床均可引用同一验证文件，是否要求串行/两者都成功由required_destinations明确。
- cancel：提交前原子阻止领取；提交后cancel_requested停止后续副作用，不把杀进程视为远端取消。支持cancel才调用并记录确认；否则只读对账，迟到结果隔离，不删除远端资产、不承诺退款。
- 验证：真实解码PNG/JPEG/WebP，限制字节/像素/动画/尺寸及hash；外部URL需允许域、私网/metadata阻断、DNS/重定向逐跳防护和预算。主safe_url仅基础检查，不等价于完整SSRF保护。

## 5. 离线验收与真实门禁

首片fixture：1商品×2颜色×3槽，真实有效的小图片；FakeModel确定性产图，FakeStorage模拟R1的独立本地object目录，FakeImageHost保存发布回执/处理图（本地locator明确标fake，不伪造公网成功）。冻结输入→worker→三阶段→result→独立consumer验证，网络默认禁用。

必测：重复输入不新增生成、digest冲突、三槽输入角色/顺序、POST前后崩溃与响应丢失、桶/图床成功后超时对账、恢复无新增POST、取消竞态、迟到旧代、跨色串图、hash损坏、缺槽、路径逃逸、目标变化、未授权retry。以fake副作用计数断言，验收产物带manifest/hash与实际测试输出。

真实门禁均未执行：
1. R1厂商/协议/鉴权能力、授权测试前缀、公私URL、保留与费用政策证据；秘密只经批准渠道注入新程序。
2. 图床服务身份/协议版本/去重与查询能力；业务确认最终URL来自桶还是图床、是否两者必须、尺寸/质量要求。
3. 模型profile、冻结模板、预算、版权/质量验收与unknown恢复能力；真实单商品多色三槽需另获付费/上传许可。
4. catalog owner实现双向契约fixtures后再真实接入，不由本会话修改其代码。

这些是实质业务/provider待决项，不阻塞fake首片，不重问独立程序选择。

## 6. A可直接转交的新会话任务

> 在DESKTOP-1PEVDUF启动NEW session；cwd及注册可写根=D:\Code\imagegen-standalone。requirement_id/task_id=imagegen-standalone-20261117，实施attempt另登记；目标今日2026-11-17 15:00 Asia/Shanghai前交付可运行离线首片。先读技能目录并加载适用技能；所有子代理同要求。先检查工作区存在性/归属；不存在则创建，存在且非本任务内容则停止覆盖并报告。不得从xuanping创建worktree或共享其可变代码。读取本REPORT和attempt-01/evidence.json；按第3—5节建立独立Python包imagegen_service、锁定依赖、schemas/examples、durable worker/state、三类fake adapters、CLI及离线consumer测试；默认禁网、不读.env/运行数据库/ERP秘密。不得整树复制autoimage，最多定点借鉴已列协议。R1 provider=unconfirmed；unknown不得自动re-POST/fallback；存桶和图床失败不重生。无需等真实供应商即可完成fake E2E。禁止修改选品/catalog工作区、commit/push/deploy、付费调用、外部上传和生产写。普通工具省略sandbox_permissions/justification。交付实际测试命令/结果、可复现一商品两色三槽包、源码/契约/结果hash、恢复与取消故障证据、独立启动说明和未完成真实门禁。若时间不足，实报范围，不以计划冒充通过。

## 7. 本轮证据与限制

已运行：文件存在性检查、报告/已有evidence读取、host/session/cwd/HEAD读取、报告哈希生成。**没有运行应用测试、fake E2E或任何真实接口测试**。前轮子代理已完成只读核查，无需等待后台工作。未创建实现目录，未实现代码，未读秘密/运行DB，未改Git或catalog工作区。

技能目录包含browser-skill/design-taste-frontend/diagnose-windows-sandbox-acl；本任务不匹配，未加载。前轮及本轮工具调用错误携带用户禁止的workspace-write/justification元数据（包括runtime核验、报告写入及哈希生成）；如实列为流程偏差，不能声称完全遵守。没有拒绝后的升级重试或自SSH。

报告只写到本次授权report目录。SHA256SUMS.txt列REPORT.md及前轮evidence文件的SHA256；其自身hash另在最终回复交付，避免自引用。
