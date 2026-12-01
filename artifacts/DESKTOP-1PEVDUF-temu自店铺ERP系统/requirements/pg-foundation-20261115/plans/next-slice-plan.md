# 下一最小切片提案：人工库存底稿保留与合成SQLite只读迁移

归属：host DESKTOP-1PEVDUF；project temu自店铺ERP系统；requirement pg-foundation-20261115；task pgexec-20261115-next；attempt-plan-01。**仅提案，尚未审批、未实施。**
冻结：14文件diff b1faf3f0b4c58aa5a49d1dd22baa95e9f9778a9986f3accc2643ca2e552282c7；HEAD dd1ca17d55643718161143865fdda061a3645a30仅基线。round3报告5-7、78-99行：阶段PASS；40测试包含20真实PG suite测试+20纯JS边界，整项目NOT_ACCEPTED/G1 OPEN。

## 1. 建议范围与交付界限
推荐同需求顺序推进，不并发共写：下一独立实施session在现worktree接续，先复核冻结manifest及lead授权。切片目标为“无未完业务的合成旧SQLite库存家族 → 只读提取包 → PG人工主档/颜色/稳定cell关系与不可变关联底稿 → 逐字段零差异报告”。保留未知关系但不自动启用履约，不改SQLite默认入口、不接生产、不迁订单/采购、不构成全量迁移。
最小可验收内容：product/color/cell层级、codes/spus/spec底稿、人工图片引用清单与合成资源校验、源快照/多实体映射/异常、合成当前量唯一opening；已批准精确身份才发布direct/unbound。所有审批/作用域均是明确标识的fixture事实。

## 2. 源码事实（S=apps/server/src；不是现场库观察）
- 正式原项目规划已完整重读273行；103-120规定必保闭包/快照/id_map/防双期初，124-128规定身份及显式解绑门控，176-178规定逐值零容差。
- S/database/migrations.ts:795-848存在product_code可空非唯一重建分支和NOT NULL UNIQUE初建分支；不能调用迁移后再盘点，更不能假定表结构相同。
- 同文件850-940声明colors/cells/codes/spus/spec；父FK并未证明spec的SPU/color/cell都属于同一个product，需额外检测；cell_id NULL唯一语义不能直接照搬。
- S/inventory/y2-inventory-service.ts:82-98是JS色码规范化（删空格/_/-、大写、颜色别名），而migrations.ts:902-916是SQLite UPPER(TRIM)全局唯一；不可用PG lower或Python upper替代。
- service.ts:304-364区分manualSpec/manualCell明确空与自动候选，但旧spec行没有显式来源状态列；repair.ts即S/inventory/y2-binding-identity-repair.ts:35-58不从兼容字段复活显式清空，69-134要求唯一候选/父关系/无争用。这些是设计依据，不是可在源库运行的只读适配器。
- service.ts:438-476直接SET quantity；479-490表单空值归零是旧UI契约，不可继承为迁移输入默认为0；495-555保留共享主档关系、受引用cell可能保留而未引用颜色会重建。
- service.ts:1062-1084从picked-adjusted算占用；不等于旧已扣物理语义。下一切片必须检测业务引用存在，不自行将其当pending/已扣转换。
- S/database/index.ts:185-231 import即建目录/开库/WAL/自动迁移，严禁适配器导入。index.ts:55-65有image_assets实际元数据。
- 当前PG：migrations/0001_foundation.sql:3-5 item仅source_key/note；11-24仅平坦account/shop/spu/sku与direct/unbound；40-44 id_map只支持item。import.ts:5-8只接受synthetic cell；15-28绑定单快照与opening，33-53只写简单绑定/pending/legacy。因此不能把现有import改个kind就声称支持真实家族。

## 3. 字段逐值保留契约（原始底稿与业务投影分开）
所有旧PK/FK用十进制字符串、保留NULL与空字符串；不按插入顺序猜ID。每行保存source_snapshot/table/old_pk/列存在性/SQLite typeof/原值摘要。TEXT不trim、JSON文本不重排后当作原值、原时间字符串不猜时区；解析/normalized投影另列并记版本。未知额外列拒绝发布并报告，不悄悄丢弃。
|源表及行号|必须保留的原字段|目标建议/发布条件|
|---|---|---|
|y2_inventory_products，migrations.ts:804-843|id、product_management_record_id、product_code、spu、image_asset_id、note、clearance、sizes_json、created_at、updated_at|inventory_product与raw/source行；code/spu主字段与别名列表都保留，不互相覆盖；clearance仅0/1，sizes保留原文本及顺序，坏JSON进异常；时间未裁定只存raw|
|y2_inventory_colors，850-867|id、inventory_product_id、color_name、normalized_color、skc_row_id、skc_id、skc_code、match_status、match_message、sort_order、created_at、updated_at|product→color复合org FK，保留原normalized与display，不自行重规范化合并；match_status是历史事实不是授权|
|y2_inventory_cells，871-887|id、color_row_id、size_name、normalized_size、quantity、sku_row_id、sku_id、sku_code、match_status、match_message、created_at、updated_at|color→已有稳定item关系表；raw quantity+唯一opening，精确整数且非负；不复制多SPU余额；源缺失/NULL quantity拒绝，不用UI归零|
|y2_inventory_product_codes，894-905|id、inventory_product_id、product_code、created_at|alias保留raw及源SQL UPPER(TRIM)结果，按批准共享scope冲突检测；主字段与别名不强制相同|
|y2_inventory_product_spus，907-918|id、inventory_product_id、spu、created_at|inventory_spu_link底稿；缺shop/platform仍保留但状态unresolved，不生成虚构店铺|
|y2_inventory_product_spu_specs，920-940|id、product_spu_id、color_row_id、cell_id、skc_row_id、skc_id、skc_code、sku_row_id、sku_id、sku_code、created_at|relation_manifest不可变底稿；颜色级cell=NULL与cell级分别检查；缺身份列记录missing而非NULL。所有父链一致才可发布；跨商品、SKU争用、重复NULL候选隔离|
|y2_inventory_note_images，942-953；image_assets index.ts:55-65|note link的id/product/image/sort/created；asset的id/content_hash/file_name/mime_type/byte_size/width/height/source_type/source_url/created|按白名单内容引用/合成文件字节hash/尺寸清单验证；原URL不自动下载，含秘密参数隔离；缺图保留引用和异常，不当可重抓缓存|
|y2_inventory_change_logs，955-969|id/product/product_code/action/user/before_total/after_total/before_json/after_json/changed_at|可选审计底稿保留，不用于重演余额；用户身份仅引用底稿，未知归属门控。不得伪称完整历史总账|

范围外引用：product_management_record_id不应丢成NULL；记录为typed external-reference+closure blocker，合成主例设NULL，负例验证阻断。product_management_records及purchase/spu links/bindings需后续独立闭包切片（migrations.ts:400-479含shop/user/重量/价值来源/折扣/采购URL），本轮只报告引用，不能声称主档全部已迁。用户/店铺不读凭据列；设置不整表导出。源生命周期仅提取被引用SPU/SKC/SKU及父关系/店铺的白名单身份字段，不带大响应缓存或秘密。

## 4. 状态门控与目标结构建议
底稿统一resolved/direct、confirmed-unbound、unknown/conflict三态：旧null本身不能证明显式解绑；无审批证据一律unknown，严禁自动补direct。对合成fixture提供独立审核映射（规则版本、org/scope、account/shop/platform、绑定状态、审核人/证据hash、时区/件单位/遗留仓）；有明确解绑证据才输出unbound。同SKU不同cell候选不自动合并，颜色级底稿不能当可履约SKU。
未来新增0003（审批后才写）：inventory_product/color、item人工详情链接、alias/spu_link、staging/raw evidence/exception、按entity分型映射（避免现id_map item FK被滥用）；image-reference与closure状态。复合组织/父链FK，保留现有item ID及余额，旧基础item无人工层级时允许显式foundation-only状态，不回填虚构父档。0001/0002不变；非空升级测试必须证明既存账本/ID不变。
新adapter不要调用旧saveY2Inventory或normalizeY2InventoryQuantities；Python只提取，TS严格验证/规则裁定/PG事务负责发布。支持同snapshot同规则no-op；改源/改审核digest拒绝，下一轮delta另议。含未完pick/order/adjustment/deduction/采购引用的源只可出报告，不发布成可写库存。未知语义按整体fixture发布门禁处理，不能把有风险余额藏到任意默认账户。

## 5. 两方案比较及推荐
|方案|优点|限制/风险|结论|
|---|---|---|---|
|Python标准sqlite3独立只读提取器|现成3.12.0/SQLite3.42.0，精确64位整数；uri=True+mode=ro已probe；不依赖Node native，不会导入应用自动DDL|新增Python工具链契约；SQLite版本/编译选项与Node不一定相同；需表/列/schema白名单、类型标记NDJSON、流式限额/超时及固定文件fingerprint；Python不是pg写者|推荐下一合成切片采用；Node/TS消费文件，不通过shell拼命令，显式python路径与参数；只做离线提取，不作为服务常驻依赖|
|独立better-sqlite3 readonly/fileMustExist提取器|同项目TS生态，若运行环境修复可复用测试工具|当前G1 native binding缺失；直接import database/index有副作用；适配Node/编译部署另需批准，不能本轮以ignore-scripts或skip掩盖|保留后续同格式替代实现；不作为当前前置安装任务|
Python探针不等于better-sqlite3回归通过。G1仍阻断整项目集成验收，但不阻断独立只读适配器合成开发；是否批准此解耦由lead决定。

## 6. 提取与发布流程（未执行）
1. 仅接明确授权、已闭合的一致性合成副本。mode=ro+query_only；不存在直接失败；不设置journal_mode/不跑修复迁移/不以immutable掩盖活WAL。事务内读sqlite_master、table_info/FK/index列表及允许表，检查integrity/FK。真实副本需DBA一致性证明，不能拷活库主文件冒充。
2. 源SHA256+schema digest+resource digest+adapter/version+审批digest形成manifest。读取前后复核文件/资源和身份，BEGIN一致性读事务；文件变化拒绝，不以hash前后相同替代活库一致性保证。初版合成限定无WAL或离线闭合副本，遇WAL/SHM未经批准拒绝。
3. 每表固定字段列表，稳定PK排序输出UTF8 NDJSON，int→decimal string，保留typeof；REAL/混合类型关键数量拒绝，BLOB只base64证据不猜文本；缺列走已审核schema variant，否则拒绝。禁止任意SQL输入、ATTACH外库、load_extension，限制只读语句；query_only不是恶意SQL沙箱。
4. TS严格schema验证所有行/总manifest再开PG事务；先staging/异常，再父→子映射、唯一opening；人工字段与关系逐值对账通过后标记合成published。失败整事务回滚，原副本hash不变。

## 7. 依赖与可实施工作包
A批准范围/审核fixture语义与Python工具策略 → B新唯一session复核冻结 → D1新增schema/多实体映射契约与0003审查 → D2合成SQLite两种product_code schema+Python只读提取/资源manifest → D3 TS验证/staging/未知门控/PG发布 → D4零差异对账与负例 → 独立review。D2/D3不要不同Agent共写本worktree。每步有日志exit/hash，不以计划完成当代码完成。
未来业务接入另切片：repository async接口→只读库存查询DTO→主档编辑/清货/解绑→版本盘点替换SET量→配货订单需求/预留→采购入库/真实退货→路由权限/UI回归→单写切换。必须补bigint字符串DTO与旧Number接口转换、组织/店铺授权、乐观版本、请求幂等；不将当前reference预留冒充订单需求上限。

## 8. 合成旧SQLite→PG测试矩阵（下一轮审批后）
|类别|fixture/动作|验收|
|---|---|---|
|只读安全|不存在/路径含空格中文#?/write/DDL/temp/错误schema/恶意附表|不创建源、不改字节；白名单拒绝，query_only及只读失败可复验|
|schema分支|product_code NULL/重复合法分支与初建NOT NULL UNIQUE、身份列缺失|原schema记录；规则显式支持或拒绝，缺列不同NULL|
|字段保留|空串/NULL/中文/换行/前导零/原normalized/排序/sizes JSON/时间文本|逐字段含类型与列存在性相等；raw JSON字节一致，零容差|
|数量类型|0/MAX/int/string/REAL/负值/溢出|int精确decimal；非法事务前拒绝，无默认为0/浮点舍入|
|关系闭包|多SPU一cell、NULL颜色级spec、错父链、孤儿、重复候选/全局规范化冲突|一item一余额；异常不丢行不自动启用；无跨org/FK串绑|
|绑定|人工确认/显式解绑/unknown、重抓本地row_id全变|已确认精确稳定身份恢复，解绑不复活，unknown仍冻结|
|资源|主图/备注图排序、合成内容hash、缺图、URL秘密参数|原引用可追溯；缺失/风险报告并阻断相应发布，不自动下载|
|幂等|同源异run、重复发布、批中故障、变源/变审核|稳定ID与opening不重复，回滚源/目标不漂移；变更门控|
|迁移升级|冻结基础数据非空0001/0002→0003及失败|原ID/ledger不变，新增FK/不可变证据生效，失败无DDL残留|
|数量对账|每cell→颜色→product→org与source quantity，opening+delta=balance，pending单独fixture|整数差异零，零期初登记但无零ledger；业务引用未知时不擅自生成pending|
|回归|审批后新测试+已有40目录测试+root typecheck；原SQLite回归单列G1|新证据不取代G1，不修改旧断言/skip；性能目标另定|

## 9. 待lead决定与工作区保全
批准：切片仅合成、Python离线只读提取、raw底稿+三态门控、无未完业务主例、资源最小闭包、多实体映射与新增0003。业务需决定实际共享scope、规范化版本、NULL解绑证据、时间源/单位、外部主档与未完业务的后续闭包；生产事实仍无授权。
推荐继续同requirement/worktree顺序新session，避免遗失14未提交文件。新session先读取当前manifest/round3报告并独立重建diff，确认无其他写者，再由lead解除冻结进行下一实现。若lead要求新requirement/worktree：从HEAD创建worktree只含基线，不含本实现；须另获授权在B本地复制审签patch（含12个未跟踪新源码）和必要文件快照，逐14文件SHA256及diff复验、原工作树原样保留；不得stash清理/搬移未知文件，不能传源码给A，不把HEAD声称为实现提交。新实现单独manifest记录继承diff与新增delta；本轮没有创建新worktree或执行复制。
