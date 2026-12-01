# B-PC：temu 自店铺 ERP 系统 PostgreSQL 重设计与库存迁移规划（attempt-02 round3 修订）

- 任务：`pgplan-20261115`；尝试：`attempt-02`；轮次：`round3`；执行者：B-PC；评审人：A（R2–R5 已通过规划内容评审；R1 已由 B 修复，待 A 路径核验；生产与迁移尚未验收）。
- 文件名曾因 PowerShell 默认管道编码传输损坏，并非用户提供非法名称；本轮按 A 提供的 UTF-8 Base64 解码并重命名，最终路径：`docs/plans/B-PC-temu自店铺ERP系统-PostgreSQL重设计与库存迁移规划.md`。
- 项目：`D:\Code\temuproductanlay`。
- 性质：只读调查后的设计提案，不是已执行迁移，也不代表上线批准。
- 目标：保留人工库存设置、实存、人工覆盖与业务关联；可重新抓取的平台商品不整体搬迁，但其关联身份必须先保存。禁止用“商品可以重抓”推导“关联和未完订单可以删除”。

## 1. 调查边界、事实与未知

### 1.1 本次实际执行

仅检查代码、配置源码、测试源码、文件存在性及 Git；只新增本计划。不运行服务、测试、构建、数据库入口或迁移，不连接生产，不导出数据，不读取凭据内容，不修改业务代码、配置或数据库，不提交、不部署、不创建分支/worktree；未使用子代理或 goal。

技能目录已阅读：会话仅提供 `diagnose-windows-sandbox-acl`，本次未遇到意外沙箱拒绝，不匹配，因此不加载。发现仓库 `.roo/skills/antdrobust-modal/SKILL.md` 与 `third party/ziniao-webdriver-doc/SKILL.md`，本任务不涉及 Modal 或浏览器操作，不加载。根目录及仓库递归未发现 AGENTS.md；`D:\AGENTS.md`、`D:\Code\AGENTS.md` 也不存在。现有 `docs/` 可用，新建 `docs/plans/` 中唯一文档。

首次祖先文件检查命令因不存在的文件产生退出码 1；随后逐一 `Test-Path` 确认不存在，不是 Git 失败或权限拒绝。一次搜索误指向不存在的 `src/settings` 返回退出码 2，随后改为搜索整个 `apps/server/src` 定位真实设置实现；未绕过任何访问限制。

### 1.2 Git 基线

调查前：分支 `main`，HEAD `dd1ca17d55643718161143865fdda061a3645a30`；`git status --porcelain=v1 --untracked-files=all` 无输出，已跟踪与暂存差异均为空。`git worktree list --porcelain` 仅显示 `D:/Code/temuproductanlay`、同一 HEAD、`refs/heads/main`。本任务不替 A 选择或创建实施分支。

### 1.3 本地数据库存在性证据

- `config.ts:11-16,30-34,65-70`（下文未写前缀的配置文件均在 `apps/server/src/`）：加载 `apps/server/.env`；默认数据库为 `data/database/temu-analytics.sqlite`，测试环境为 `data/test/database/temu-analytics.sqlite`，`DATA_DIR` 相对 serverRoot 解析。
- 文件级观察：上述两个绝对路径均不存在；`apps/server/.env` 不存在。整个项目 `**/*.{sqlite,sqlite3,db}` 搜索未发现文件（包含隐藏/忽略文件）。当前进程只检查变量是否设置：`DATA_DIR_Set=False`、`NODE_ENV_Test=False`、`VITEST_True=False`，未输出任何环境变量值。
- `.gitignore:15-28` 忽略运行时数据目录；仓库缺库合理，但不证明其他路径、其他进程或服务器没有库。未探测网络或外部数据目录。
- `database/index.ts:185-203,205-231` 在导入时建目录、打开 SQLite、设置 WAL 并自动迁移；因此绝不以 import 应用入口核验库。`package.json:18` 当前驱动是 `better-sqlite3`。

**结论分级：** 已观察的是文件不存在与源码；以下“现有表”均指代码声明/使用的真实表名，不是已查询的运行库结构。现场 schema 版本、真实记录数量、库存总量、异常绑定数、服务器路径、PostgreSQL 是否存在、版本/容量/备份能力全部未知。没有观察到任何业务行，不能宣称库存为空或结构已与源码一致。

后续需另获授权，由 DBA 对一致性副本使用独立 SQLite 只读连接（mode=ro，禁止自动迁移/创建库），核验 sqlite_master、table_info、foreign_key_list、index_list、foreign_key_check 与版本。若涉及 WAL，须采用一致性备份，不可仅复制主文件或对活库随意使用 immutable。本次不执行备份、查询或导出。

## 2. 现有模型与行为证据

统一前缀：`S = apps/server/src/`；所有行号对应上述 HEAD。本节列关键列和键，不冒充完整现场 DDL。

| 范围 | 代码声明的表、列、键与证据 |
|---|---|
| 人工库存主档 | `y2_inventory_products`：整数自增 `id`；`product_management_record_id`、`product_code`、`spu`、`image_asset_id`、`note`、`clearance`、`sizes_json`、创建/更新时间。管理主档与图片外键删除 SET NULL。`S/database/migrations.ts:795-848` 有分支：旧表重建允许 product_code 空且不唯一，而后面的 CREATE 定义 NOT NULL/UNIQUE；不能假定所有运行库相同。 |
| 颜色与库存格 | `y2_inventory_colors`：`id,inventory_product_id,color_name,normalized_color,skc_row_id,skc_id,skc_code,match_status,match_message,sort_order`；唯一 `(inventory_product_id,normalized_color)`。`y2_inventory_cells`：`id,color_row_id,size_name,normalized_size,quantity,sku_row_id,sku_id,sku_code,match_status,match_message`；唯一 `(color_row_id,normalized_size)`，quantity 非负整数；生命周期行删除 SET NULL。证据 `migrations.ts:850-892`。 |
| 多货号、多 SPU | `y2_inventory_product_codes(id,inventory_product_id,product_code)` 与 `y2_inventory_product_spus(id,inventory_product_id,spu)`：父内唯一，另外各有全局 `UPPER(TRIM(...))` 唯一索引。现有库存没有明确 shop 列。证据 `migrations.ts:894-918`。不能擅自把全局库存拆成各店副本。 |
| 显式规格绑定 | `y2_inventory_product_spu_specs`：`id,product_spu_id,color_row_id,cell_id,skc_row_id,skc_id,skc_code,sku_row_id,sku_id,sku_code`；唯一 `(product_spu_id,color_row_id,cell_id)`；只对 SPU 关联、颜色、cell 声明 FK，生命周期 row_id 没有该处 FK；cell 可空，NULL 唯一语义需专项处理。证据 `migrations.ts:920-940`。 |
| 人工图片与审计 | `y2_inventory_note_images(id,inventory_product_id,image_asset_id,sort_order)`，唯一 `(inventory_product_id,image_asset_id)`；`y2_inventory_change_logs` 有 action、操作者、前后总量、before_json/after_json；库存产品 id 未声明 FK。证据 `migrations.ts:942-969`；`:1076-1079` 清理七天前变更日志，不是完整永久总账。 |
| 设置与覆盖 | `system_settings(key PK,value_json,updated_at)` 在 `database/index.ts:156-160`；`user_settings(owner_id,key,value_json,updated_at)` 复合 PK 在 `migrations.ts:170-176`。`product-management/product-management-service.ts:77-79,100-160,170-219` 实际键为 product_management_pricing、product_management_columns、product_management_page_size；价格设置包含每公斤运费、操作费、利润率/阈值。system_settings 同时被凭据模块使用，禁止整表无筛选搬迁。 |
| 手工商品及业务链接 | `product_management_records`：店铺、创建者、货号、内部编号、序列号、备注、weight_kg、goods_value、goods_value_source、source_type；purchase_links 保存 URL/排序；spu_links 保存 spu、备注、初始/当前核价、`activity_discount_override`（空或 0<值<=1）、roas、order_count；bindings 保存 SPU link 与 SKC/SKU ID/code，至少一种非空。证据 `migrations.ts:400-479`。这些不等同于可抛弃的抓取商品。 |
| 平台商品缓存 | `temu_lifecycle_spu_current` 唯一 `(shop_profile_id,spu)`；SKC 唯一 `(spu_row_id,skc_id,skc_code)`；SKU 唯一 `(skc_row_id,sku_id,sku_code)`，都有整数本地 id；另有 declaring 三层表。证据 `migrations.ts:285-375`。本地 row_id 不稳定，平台 ID/code 才是恢复身份的材料，也需验证作用域和唯一性。 |
| 配货与占用 | `zhihou_stock_pick_batches(id,created_by_user_id,note)`；items 保存 target_key、目标 SKU/色/码、inventory_cell_id、来源色/码、picked_quantity、matched_quantity、adjusted_quantity；后两者各限制在 0..picked；库存 FK RESTRICT。`migrations.ts:675-707`。可用量按 quantity 减 SUM(picked-adjusted) 计算，见 `inventory/y2-inventory-service.ts:1062-1084`，不是独立余额表。 |
| 尺码人工选择 | `zhihou_size_conversion_options`：target_key、target_size、inventory_cell_id、source_size、创建者及时间；唯一 `(target_key,inventory_cell_id)`，见 `migrations.ts:751-765`。`inventory/inventory-size-rule.ts:1-16`：规范化尺码，同码、相邻标准码或清货规则；不能把选择身份当作尺码校验。 |
| 订单与分配 | `zhihou_new_orders` 唯一 `(sync_batch_id,order_no)`；items 唯一 `(sync_batch_id,external_item_key)`、quantity>=0；`zhihou_stock_order_snapshots` order_no 全局唯一、is_active、last_seen_sync_batch_id；item_snapshots external_item_key 全局唯一、target_key、required_quantity；allocations 唯一 `(pick_item_id,order_item_snapshot_id)` 且 quantity>0。证据 `migrations.ts:623-674,709-749`。缺少强账户/店铺作用域，迁移需排歧。 |
| 扣减与撤销 | `zhihou_inventory_adjustment_logs` 的 pick_item_id 唯一，保存 quantity/before/after/user（`migrations.ts:767-781`）；另有 `zhihou_sync_snapshot(id=1,version,payload_json)`、`zhihou_stock_deduction_state(pick_item_id PK,inventory_cell_id,deducted_quantity,voided)` 与 `zhihou_stock_deduction_ledger`（operation=legacy/regular/snapshot/reversal、snapshot_version 等），为避免清理影响不引用活业务行。证据 `database/zhihou-sync-snapshot-migration.ts:3-49`。因此不能说“现系统完全没有流水”，但这不是涵盖所有人工改量的总账。 |
| 采购关联与未完入库 | `alibaba1688_sku_bindings` 保存人工/更正来源、确认状态、管理主档/SPU link/平台 binding、供应商品 item/sku/spec、catalog/link 等引用；binding_revisions 保存确认/解绑/替换审计；preparation_sources 保存需求、订单号集合与绑定快照。证据 `database/alibaba1688-migrations.ts:150-279`。采购订单表族见同文件 `:281-378`；`erp-purchase-ownership-migration.ts:3-29` 明确历史 ERP 归属不推断，新增 ownership_source、erp_store_name、binding_shop_profile_id。入库 batches/rows 使用 TEXT PK，payload_json，order_bindings PK `(account,order_id)`、row_id 唯一，见 `zhihou-inbound-migration.ts:5-25`。未完业务不能归为缓存。 |

### 2.1 代码行为及风险

- `inventory/y2-inventory-service.ts:419-476` 清货和绝对数量修改有 SQLite 事务及变更日志，但直接 SET quantity，不是统一增量总账；`:495-555` 支持多个主档 SPU 共用库存，有配货/调整引用时保留格子，否则可能删颜色重建。不能以旧 cell ID 跨重新抓取或重建长期绑定。
- `inventory/y2-binding-identity-repair.ts:35-59,69-145` 已实现删除前捕获平台身份、唯一候选修复、保留显式清空、跨 cell SKU 争用检测、事务内比较旧引用更新。新系统应继承这些安全原则，而非简单按货号重连。
- `zhihou-erp/stock-deduction-repository.ts:15-40,48-108` 以实际旧日志优先建立扣减依据；扣减、流水、状态同事务；撤销按实际扣减返还。旧 ledger 正 quantity 表示扣减，reversal 为负；转换到新账本必须明确符号，不得直接求和当实存变化。
- `zhihou-erp/stock-pick-service.ts:284-343` 支持部分撤销；`:346-391` 对活跃订单分配；`:394-424` 整体事务中可能跳过不足库存的 pick，并非“所有业务项全成功否则全部失败”。新 API 必须明确原子批次或逐项结果，不能暗改语义。
- 在 `S` 的 TypeScript 与 database 中搜索 bundle/warehouse/override/组合/仓库、并检查匹配文件：未发现独立库存仓库、BOM/套装表或通用库存 override 表；找到的是上述折扣覆盖、清货标志及尺码选择。**这是限定检索的缺项证据，不是现场不存在仓库/套装业务的证明。** JSON、外部 ERP、其他版本仍待确认。
- 现有测试源码：`inventory/y2-binding-identity-repair.test.ts:25-59` 覆盖重抓后恢复、显式清空、重复候选与跨店；`zhihou-erp/stock-pick-performance.test.ts:30-113,124-157` 覆盖共享库存、重复操作、失败回滚、转换及 450 规格批量查询（候选上下文 3 次 SQL、库存读取 1 次）。本次未运行，不能报告通过或实际耗时。

## 3. PostgreSQL 目标模型（待 A 批准）

原则：人工库存身份与平台抓取缓存分离；物理存货由库存格/内部 SKU 唯一持有，多个销售 SPU/SKU 只链接同一存货，不复制余额。默认先保留“一个共享库存组织”，店铺独立授权；不能仅凭货号自动推断租户或库存归属。

### 3.1 类型、约束与索引

内部主键建议 `bigint GENERATED ALWAYS AS IDENTITY`，API 以十进制字符串传输，避免 JS Number 超限；稳定外部 ID、货号、SPU/SKC/SKU、订单号用 text，保留前导零/大小写原值。所有时间使用 timestamptz（UTC 存储，展示时转换），旧无时区时间必须由业务确认来源时区；布尔用 boolean；金额用 numeric(20,6)+currency，重量 numeric(18,6)，折扣/比率 numeric(12,8)。首期库存以“件”整数 bigint；不得用浮点。JSON 用 jsonb 只存原始属性、审计快照和经验证的扩展，关键关联与数量必须结构化。

规范化算法版本化，保留 raw 与 normalized；不要机械用 PostgreSQL lower/citext 代替 SQLite UPPER/TRIM 或 JS 尺码规则，Unicode、空白、大小写碰撞先报告。NOT NULL、CHECK、FK、唯一键必须数据库强制；跨行合计约束由事务锁+受控写入口维护，不能伪装成 CHECK 子查询。

| 拟建实体 | 主要列、键、约束与访问路径 |
|---|---|
| organization / shop / membership | shop 外部平台账户标识+外部店铺标识唯一；membership 复合键 user/shop/role。inventory_scope 对共享组织授权；数据层复合 FK 包含 organization_id，阻断跨组织串绑。账号秘密放独立密钥管理，不写业务快照。 |
| inventory_product / color / item | 保留人工 note、clearance、排序、尺寸顺序、图片及管理主档 link；color 唯一 (product_id,normalized_color)，item 唯一 (color_id,normalized_size)，item 即旧 cell 的稳定内部库存 SKU；软归档，账本引用 RESTRICT。 |
| inventory_alias / inventory_spu_link | alias 保存 raw/normalized code，按经批准的 inventory_scope 唯一；spu_link 记录 shop+platform+spu 稳定身份以及 old/global scope unresolved 状态；同一物理库存允许多 SPU。默认不因引入 shop 丢弃原全局冲突约束，作用域变更需显式映射与评审。 |
| catalog_identity / catalog_snapshot | identity 持久化 shop、platform、catalog_type、SPU/SKC/SKU 层级及外部键；snapshot 可替换。外部 SKU ID 缺失时存 unresolved，不用名称造稳定 ID；采用非空外部 ID 的部分唯一索引，父子复合 FK 校验层级。 |
| inventory_binding / binding_history | 对可履约销售 SKU 采用 direct XOR bundle：mode=direct 时 item_id 非空且 bundle_version_id 为空；mode=bundle 时相反，以 CHECK 强制互斥，并用 FK 校验目标和组织。显式 unbound 单独保留不参与履约。保存 spu_link、catalog_identity、来源 manual/confirmed/derived、版本、有效期、证据和审核人；唯一 (organization_id,sales_sku_id,version)，同一 SKU 同一有效时刻最多一个映射，不允许 direct 与 bundle 同时生效。颜色级候选配置与 SKU 履约映射分离；颜色级与格级旧绑定分表或分别部分唯一，解决旧 NULL 语义。 |
| business_product / purchase_link / pricing_override | 保留旧主档、链接排序、weight/value 来源、SPU 级折扣及人工备注；明确字段覆盖优先级：人工覆盖 > 已确认业务值 > 最新抓取默认，显式清空不同于未配置。货号不强行唯一；价格范围 CHECK，url 无凭据快照。 |
| setting / size_conversion | setting 以组织/用户作用域+白名单 key 唯一、值 jsonb+schema_version；转换配置关联稳定目标 identity+source item，不只存旧 target_key；保留目标/来源尺寸、清货策略版本和确认人。 |
| warehouse / location / unit | warehouse 唯一 (organization_id,code)，location 唯一 (warehouse_id,code)。若无历史仓库事实，经批准创建“遗留未分仓”虚拟仓并显式标注，不按猜测拆量。unit 保存最小计量单位；换算 numerator/denominator 正整数，版本化，不能隐式四舍五入。 |
| inventory_balance | PK (organization_id,warehouse_id,item_id)，on_hand>=0、reserved>=0、reserved<=on_hand，version bigint；available=on_hand-reserved 派生，不三份独立更新。无记录时先 INSERT ON CONFLICT DO NOTHING 再锁。复合 FK 校验仓与 item 同组织。 |
| inventory_event / inventory_ledger | event 有 kind、idempotency_key、payload_hash、actor、来源业务 ID、correlation_id，唯一 (organization_id,operation_namespace,idempotency_key)。ledger 追加-only，含 event_id、line_no、item、warehouse、delta_on_hand、delta_reserved、unit、业务快照、reversal_of；唯一 (event_id,line_no)，两种 delta 不可同时为零；余额 FK RESTRICT。索引 (组织,仓,item,id)、(业务引用)、(event_id)；大规模后再评估按时间分区，避免分区削弱唯一性。 |
| sales_order / order_line / reservation / allocation | 订单唯一 (source_account,external_order_id)；缺 ID 才用经审核的账户+订单号，line 用订单内稳定行键；订单数量、剩余待履约数量非负。reservation 记录 item/仓、分配行、reserved/consumed/released、状态及 version，守恒 total=remaining+consumed+released；active 部分索引按 item/仓/到期时间，订单索引 (shop,status,updated_at,id)。 |
| shipment / return / receipt | 使用源系统事件键与分次操作行键唯一，保存实际出库/验收入库数量及原事件引用；付款退款与实物退回分开，不能退款即加库存；采购/入库未完成状态与外部请求幂等键延续。 |
| bundle / bundle_version / bundle_component | 首期新增能力不是已存在数据：bundle_version 唯一 (bundle_id,version)，component PK (version_id,item_id)，数量>0；发布后不可修改，禁止自引用/循环。订单固定 BOM 版本及单位换算，禁止用最新版本重算历史；虚拟组合只扣组件，实物组装要组件出库+成品入库同事务，不能双扣。 |
| migration_run / id_map / link_manifest / exception | run 固定绑定 source_snapshot_id/fingerprint、冻结点、schema 指纹及转换版本；id_map 唯一 (source_snapshot_id,source_table,old_id,target_entity)，FK 指向不可变快照身份；跨快照另有 stable_id_map 唯一 (source_instance,source_table,old_id,target_entity) 维持同一目标身份，源 ID 重用进入异常。manifest 保存完整旧关系、快照与稳定身份；异常有类型、候选、责任人、裁定、审核版本，未解决不进入可写库存路径。 |
| outbox / inbox | 与业务事务同写 outbox；inbox 唯一 (source,event_id)；异步投递至少一次，消费幂等，保留请求 payload_hash 与结果，不在数据库事务中等待外网。 |

对所有高频 FK 建索引，PostgreSQL 不自动替引用列建索引；看板用键集分页与批量 JOIN，禁止每个 SKU 查询一次。不默认全字段 GIN；仅明确 JSON 查询再加适用索引。审计表业务角色禁 UPDATE/DELETE，服务角色与迁移角色分权。

### 3.2 直接映射、套装与版本有效性（R3）

SKU 履约映射统一管理，不能把多个直接 item 绑定当成套装。有效期使用非空左闭右开 tstzrange，发布版本对同一组织/SKU 的区间禁止重叠；拟用 btree_gist 支持的 EXCLUDE 约束（扩展需 DBA 批准）。若不能安装扩展，须采用锁定 SKU 身份行的受控发布事务和数据库触发器拒绝重叠，并禁止旁路写；不可仅靠页面检查。状态/有效期切换与 version 乐观校验同事务完成，已用于订单的映射内容不可改写，只能关闭旧有效期并发布新版本。

订单接纳时锁定/确定生效映射，将 mapping_id/version、mode、bundle_version_id（若有）、组件 item/单位/换算版本/每套数量/展开数量及摘要写入不可变 order_fulfillment_snapshot 和明细。仅发布且不可变的 BOM 可引用；履约始终读订单快照，不重新查“当前 BOM”。已接纳订单换映射须取消剩余预留并产生经审核的新订单修订，保留原快照。虚拟套装选择 bundle 路径扣组件；预组装成品作为独立 item 选择 direct 路径扣成品，组装事件另行扣组件入成品，不能一次销售同时走两条路径。

## 4. 选择性迁移、关联清单与稳定匹配

### 4.1 保留范围

1. 必保：Y2 主档、货号/SPU 别名、颜色/尺寸顺序、清货、备注及本地图像内容引用、实际 quantity；所有显式规格链接、显式解绑、尺码转换；人工主档/采购链接/覆盖值；用户/店铺/权限的必要身份映射。
2. 必保闭包：所有活跃和未完订单、配货、分配、实际扣减状态/流水、同步快照；未完采购与入库任务和外部幂等标识；人工确认/修正的供应商 SKU 绑定及其所需 link/catalog 最小身份。即使主档 source_type=lifecycle，只要被人工库存、链接或未完业务引用就不能删除。
3. 设置仅迁白名单（定价、界面偏好及业务确认的库存规则）。连接设置、token、密码、cookie、加密密钥不进文档或 manifest；另由管理员在受控环境重新配置/轮换。不能整表复制 system_settings。
4. 可重建：平台商品展示属性、生命周期 current 缓存、可再获取的图片和统计；先保存稳定关联身份，再重抓。历史采购/订单审计按保留政策独立归档，不因“产品可重抓”丢弃。原始 API 响应、浏览器会话不属于迁移最小集。

### 4.2 manifest 与旧新 ID

未来授权后生成的每条 manifest 至少包含：run_id、source_instance（非连接串）、schema_fingerprint、source_table、old_pk、relation_type、父/子 old_pk、old_row_ids、inventory product/color/cell 身份、raw/normalized 货号和色码、platform/account/shop 身份、catalog_type、SPU/SKC/SKU ID/code、管理主档/采购链接引用、explicit_bound/unbound/unknown、人工来源、旧目标键、更新时间、证据摘要哈希、目标 entity/id、match_rule_version、状态与异常编号。这里只规定字段，不产生真实数据文件。

`id_map` 必须覆盖库存、用户、店铺、图片、业务主档、订单/行、配货/分配、供应商绑定；复合旧键使用规范 JSON 编码，禁止字符串随意拼接。所有关系先落 staging，先映射父再映射子，FK 验证后发布；不能假设新旧 ID 相等或用插入顺序猜映射。多对一合并须有独立批准记录，不自动去重吞行。图片另做内容哈希及存在性核验；备注图不可用平台重抓替代。

### 4.2.1 固定源快照与迁移幂等（R5）

source_snapshot 保存 source_instance、T0/水位、一致性副本内容 SHA256、schema_fingerprint、关联资源清单摘要；fingerprint 覆盖数据内容而不只是 schema。run、id_map、manifest、staging 行、期初与 legacy deduction 依据全部通过 FK 绑定该固定快照；运行中不可更换源文件。导入前重新验证指纹，不一致立即拒绝。转换版本和审定映射摘要也固定，禁止同 run 暗换转换规则。

同一源快照和同一转换/审核版本的重复提交返回既有 run/结果：已成功行 no-op，未完成行按检查点恢复，不能重新分配目标 ID 或重复期初。相同指纹但不同转换规则也必须走审核变更，不能当作新库存再导一次。源内容改变须创建新 snapshot 和新 run，引用 predecessor_run，形成逐行增删改、关联和数量 delta 报告，经 A/业务审核后执行；stable_id_map 复用目标身份，不把新快照所有行再次插入。

期初另设 opening_batch（唯一 inventory_scope+cutover_epoch），每个仓/item 的 opening_entry 唯一 (opening_batch_id,warehouse_id,item_id)，并 FK 指向快照/run；该唯一约束不能只依赖 run_id，否则新 run 会双开账。零期初也登记 opening_entry（不生成零变化 ledger）。已发布期初不可覆盖；后续新快照差异只能产生经审核的增量事件，不能再生成另一套 opening。已有 PG 新写入时须结合事件水位排除已处理变化，不能以新源绝对余额覆盖 PG 余额。发布期初、余额、映射和检查点在同一事务，避免提交后断线重试重复记账。

### 4.3 重抓后的匹配顺序

1. 优先沿人工确认关系恢复：组织/平台账户/店铺+SPU+SKC/SKU 平台 ID，验证父子层级与唯一候选；本地 row_id 仅历史证据。
2. 平台 ID 不存在时，才考虑同一已确认作用域内的 code，需唯一、无历史身份冲突并经审核。名称、图片相似或色码文本只能产生候选，不能自动扣库。
3. 多 SPU 共享一 cell 保持共享；direct 模式同一销售 SKU 指多个物理 cell 默认阻断，若需多仓拣选应为一个 item 的仓余额选择，不用冲突绑定模拟。bundle 模式多个组件必须来自第 3.2 节经发布的 BOM 与订单快照，而非多个 direct 绑定。
4. 显式 unbound 必须保持；unknown 与空值分开。平台删品保留身份墓碑和人工关系，停用销售映射而非删除库存。重抓只换快照，不覆盖人工设置。
5. 冲突分类：缺店铺、跨店同 SPU、SKU ID 重用、货号标准化碰撞、候选 0/多条、孤儿、尺寸矛盾、被删源格、旧目标键不可解析、缺图片。每类进入异常队列，保留余额但冻结受影响的自动配货；不把全部数量放到任意候选或默认零。A/业务负责人签字后重放映射，审计规则版本。

## 5. 库存事务、幂等、订单与单位

### 5.1 事务协议

每次写入由同一个 pg client 执行 BEGIN/COMMIT：先登记/读取幂等事件（同 key 同 payload 返回原结果；同 key 不同 hash 拒绝），锁定订单/预留及相关余额；所有写路径统一锁顺序（组织→订单/业务行稳定排序→仓/item 排序），写 balance、reservation、ledger、业务状态、outbox 后提交。READ COMMITTED 配合明确行锁和条件更新为默认；涉及范围分配的复杂路径用 SERIALIZABLE 并有界重试 40001/40P01。锁等待超时明确失败，不静默部分完成；重试沿用幂等键。

多组件/多库存格必须先汇总重复 item，再按同顺序 `SELECT ... FOR UPDATE`，全部验证可用量后一次提交。`SKIP LOCKED` 仅用于任务队列，不用于悄悄跳过客户请求的指定库存。网络调用在事务外，失败通过 outbox 重试/补偿，不能跨外部系统假装分布式 ACID。

### 5.2 操作不变量

- 预留 q：on_hand 不变，reserved+=q，必须 available>=q；同订单行所有预留不得超剩余需求。取消/超时释放 reserved，不能增加 on_hand。
- 发货 q：对实际已预留的 item/仓，on_hand-=q、reserved-=q；先锁 reservation，分次发货累计不超预留/需求。无预留发货须走显式审批事务，不旁路改余额。
- 人工盘点：用户提交期望余额版本与实际盘点值；锁后生成差异 ledger，不裸 SET。新 on_hand<reserved 则阻断并由业务决定释放/重分配，不能夹断为零隐藏短缺。
- 退款不等于退货；仅经验收可售实物回到可售仓增加 on_hand。损坏品入隔离仓；退回数量不得超原实际出库减已退数量。订单取消若已出库，不能简单反扣账，走退货/纠错事件。
- 每次反向操作链接原 ledger/event，累计可反数量受锁保护，不允许删历史流水。旧配货撤销语义与真实物流退货区分，避免旧“撤销扣减”被误认成已收实物。
- 调仓双边事件同事务：源仓扣/目的仓加；运输中采用在途仓。不制造库存总量。组合商品订单固化 BOM/version；数量展开使用最小单位精确整数，不能进位/截断。若业务需要称重/分数，先批准 numeric 精度、单位和计价规则后扩展，首期禁止隐式分数。
- 唯一写入口维护 `balance = opening + Σ(post-opening ledger delta)` 与 `reserved = Σ(active reservation remaining)`；账本是审计真相，balance 是事务内同步投影，不能异步最终一致来防超卖。

## 6. 期初余额与未完订单处理

冻结点 T0 由业务/DBA 共同签署。先冻结全部库存写入口与同步/回调消费，再取得一致性授权副本与完整清单；捕获在途外部操作，外部成功但本地未记账的任务必须人工核验，不直接重发采购/出库。

- 默认采用“当前数量作期初”，每个 legacy cell 经映射对应一个 item/仓；T0 的 quantity 作为 on_hand 期初事件，包含 source cell/run/T0、数量哈希及审批。不得再次应用 T0 前扣减流水，否则重复扣减。旧日志只作审计来源，不假装可以完整回放（人工改量与七天清理已证明不完整）。
- 占用初算来自 picked-adjusted，但最终须逐 pick 对照 deduction_state、实际日志及 ledger、voided、allocation、snapshot。state/日志/字段不一致不能直接取最大值；生成差异报告人工裁定。已扣数量已包含在期初实存中，不再预留或扣第二次。
- 未扣且仍有效的拣货量转为 reservation；不受订单分配约束的待分配 pick 保留独立人工预留来源，禁止迁移时凭空释放。若 reserved>on_hand，阻断该项上线，不能使用 max(...,0) 掩盖缺口。
- 已扣未发：建立 opening fulfillment 状态与历史扣减依据，不再次出库；后续确认发货只转履约状态。若旧“扣减”实为拣货转移而非出库，须业务批准改为暂存/待发仓模型并重新核对总实存，不能开发者猜测。
- 未配订单迁需求/行身份；部分配/部分扣/部分发/部分退逐行迁累计量及剩余量；失活订单查明取消、漏抓或已完成原因，不能把 is_active=false 一概当取消。
- 每个原 pick/snapshot/order/采购外部请求都保留映射与去重键；未来重抓订单 UPSERT 稳定身份，不按新 sync_batch_id 重建业务订单。商品重抓先不解锁扣库，待 manifest 对接完成。

### 6.1 T0 已扣未发的显式事件规则（R4）

新增不可变 legacy_opening_deduction 依据实体：记录 source_snapshot_id/fingerprint、源 pick/order/line/cell、原扣减日志/状态/流水引用及摘要、T0 已净扣数量、item/仓、opening_batch_id、裁定人及语义。其用途是证明“扣减已含在期初实存中”，不是 post-T0 负向 ledger；不能为满足引用而重放旧扣减。缺完整历史日志时须注明证据等级和人工裁定，未经裁定不得开放反向操作。

| 场景 | 事件与账本规则 |
|---|---|
| 导入 T0 已扣未发 | 保存 legacy_opening_deduction 与 opening fulfillment 数量；库存只由当前实存 opening 进入账本，不额外扣减、不为已扣部分建立 reserved。 |
| T0 后确认该已扣部分发货 | 写幂等 legacy_fulfillment_confirmed 事件、shipment/履约状态与 outbox；锁定依据及订单行，累计确认不超未撤销已扣量。**零账本行（zero-ledger transition）**：不写 delta=0 的 ledger，不修改 on_hand/reserved；第 5.2 节常规发货双减规则不适用于该部分。混合新旧数量须拆为明确子项，只有新预留部分正常扣账。 |
| T0 后撤销旧已扣但未实际发出部分 | 核实实物可返还后写 legacy_deduction_reversal，正 delta_on_hand，delta_reserved=0；强 FK legacy_opening_deduction_id 指向上述依据。锁定依据，累计撤销不超过已净扣量减已履约量减已撤销量；同 key 重试 no-op。 |
| T0 后已实际发出再退货 | 必须关联 shipment、验收单及 legacy_opening_deduction，走 return_received，不用未发撤销冒充；锁定同一来源数量控制行，累计退回不超已发减已退，且与未发撤销共享已扣数量上限。退款本身无库存 ledger。 |

反向 ledger 对来源采用可校验的互斥引用：普通纠错指原 PG ledger，遗留撤销指 legacy_opening_deduction，均需 FK/类型 CHECK 与受控事务累计校验；不能把 source 引用仅写自由文本。依据与数量控制分离：依据不可改写，控制行原子更新，审计事件追加。T0 后的返还正向变化参与 opening+post-T0 delta 对账，但原扣减永远不再加入 post-T0 求和。后续重新配货必须新建预留/出库事件，禁止恢复旧已撤销事件导致重复返还或扣减。

## 7. 对账、切换与新写入后的回退

### 7.1 对账闸门

分别核验行数、规范化摘要、FK/唯一键、人工配置字段逐值相等、原图哈希、manifest 关系数（绑定/显式空/异常分别计数）、旧新 ID 覆盖率；按组织/仓/item 比对 on_hand、reserved、available，并汇总至颜色/商品/组织。数量容差为零；金额按批准精度规则比较，不采用任意误差。

未完订单核对 demand=已履约+取消+待履约，配货/分配不超需求，扣减与退款/实退各自守恒。运行 post-T0 总账重建余额，与在线 balance 必须完全一致。所有库存相关 FK 孤儿为零，活跃自动配货链接未解决歧义为零；允许隔离的历史异常必须有 A 和业务共同批准，不能算“全部匹配成功”。

### 7.2 切换顺序

先完成隔离环境演练与备份恢复验证→批准冻结窗口→停止旧写者/定时器/同步消费并设置单写栅栏→T0 一致性提取（需新授权）→迁移/重抓/重连→全量对账→业务抽样签收→切换读流量→打开 PostgreSQL 唯一写入口→逐步恢复后台消费者。旧库只读保留，禁止无事务保证的双写；若要增量迁移必须先建设可靠变更日志，不依赖 updated_at 轮询冒充 CDC。

### 7.3 回退分界

- **PG 尚无新业务写入：** 停新入口、验证无提交事件，再恢复冻结的旧入口；丢弃的是可重建的新环境，不动原始库。
- **PG 已有新写入：** 禁止直接恢复 T0 SQLite 备份，否则丢失新订单、出库与人工配置。先停两边写入和 outbox 投递，记录事件高水位及已完成外部副作用；优先修复 PG 前滚。确需回旧系统，使用事先演练的反向适配器，把 T0 后的设置、链接、订单、预留、扣减/撤销等增量按 id_map 与幂等键回放到隔离的旧库副本，再全量对账/业务批准，才可单写切回。
- 旧模型无法表达的新多仓、BOM 版本、退货状态不得压扁丢失：此时回旧系统路径判为不可用，只能 PG 恢复/前滚；首期应通过功能门禁延迟启用这些不可逆能力。PG PITR 只能解决其自身数据库恢复，不会撤销外部物流/采购成功，须依赖 inbox/outbox/人工补偿清单。
- 回退验收要求：切换后新写入业务 RPO=0（计划目标，尚未验证）；若恢复能力达不到则不可承诺可逆上线。冻结时长与 RTO 由演练实测后 A 批准。

## 8. 数据访问技术选择

| 方案 | 优点 | 成本/风险 | 本项目判断 |
|---|---|---|---|
| Drizzle + pg | TS schema、贴近现有 SQL、可审查 SQL 迁移；pg 方便锁、CTE、RETURNING、COPY 等 | 需掌握 SQL/事务；特殊约束和部分索引仍需手写；异步化改造范围大 | **建议候选首选**，不是已安装。Drizzle 管结构/普通查询，pg 同一连接负责关键事务，禁止嵌套另取连接破坏原子性。 |
| Prisma | 模型/类型与常规 CRUD 体验较好 | 现有大量手写 SQL、部分唯一、锁、批处理仍要 raw SQL；不能 ORM 自动推断库存并发安全；需评估 interactive transaction 与连接池 | 若团队更熟悉可选，但必须用同样并发/迁移验收，不能为采用 ORM 重写领域语义。 |
| raw pg | 对锁、批量 SQL、迁移语义控制最大；与当前 SQL 思路接近 | schema/type 漂移风险，需自行维护迁移登记、映射、校验与 repository 规范 | 可作为最小替换基线/关键账本实现；不是“没有 ORM 就不用 schema 管理”。 |

先建立 repository/transaction boundary，再把同步 better-sqlite3 改成 async；排查 SQLite 专属 `?`、INSERT OR IGNORE、PRAGMA、datetime、MIN/MAX 标量语义、AUTOINCREMENT、COLLATE NOCASE、lastInsertRowid 等。PostgreSQL 用参数化 `$n`、ON CONFLICT、RETURNING、正确 GREATEST/LEAST 与显式时间处理。DDL 由版本化部署步骤执行，应用启动禁止自动迁移；生产权限不含 DDL。连接池上限、超时、TLS、备份/PITR 和监控由 DBA 定义，配置秘密不入仓库。不得把迁移工具 dev/reset 命令用于现场。

### 8.1 具体迁移工具与部署协议（R2）

- **首选候选：Drizzle Kit + 经评审的版本化 SQL migrations。** 未来在开发/隔离环境用 Drizzle Kit 生成 SQL 与元数据，特殊约束和数据转换补充显式 SQL；提交评审后形成不可变、按依赖编号的迁移文件。部署只执行已审签文件，不在现场临时 diff/generate，不使用 schema push 代替版本化迁移。工具版本将在实施 lockfile 中固定；本轮未安装、未运行任何工具。
- **部署 ledger/checksum/lock：** 除工具自身 journal 外，由受控部署 runner 维护 migration_deployments，记录 migration_id、SQL 字节 SHA256、工具/应用版本、transaction_mode、依赖、started/applied/failed、执行者与时间/错误摘要。部署前逐一验证已应用 checksum；同 ID 不同 checksum 立即停止，历史脚本禁止原地改写。专用连接持有固定命名空间的 PostgreSQL session advisory lock，覆盖整个批次及非事务步骤；取锁失败退出，不并发部署。锁、执行及状态登记必须使用同一受控连接生命周期，断连后下一次执行先核验真实 DDL 状态。
- **事务内 DDL：** 可事务化迁移每个文件 BEGIN→执行→登记 applied→COMMIT，DDL 与成功登记原子提交；失败回滚后记录独立失败尝试。大数据回填单独分批、带水位与校验，禁止为保持单事务而长期锁住业务。迁移角色具备必要 DDL 权限，应用角色没有；部署设置 lock_timeout/statement_timeout，审查破坏性 DDL 和锁影响。
- **并发索引等非事务步骤：** CREATE INDEX CONCURRENTLY / DROP INDEX CONCURRENTLY 必须独立标注 nontransactional，不能放进 BEGIN，也不能交给默认整批事务 runner。保留 session advisory lock，先登记 started，执行后核验 pg_index 的有效/就绪状态、索引列/谓词/唯一性与批准定义，再登记 applied。崩溃可能留下 invalid index 或“DDL 成功但 ledger 未成功”；续跑先核验，等价有效索引可审计补记，invalid/不等价则停止并按已审签修复步骤处理，不能只靠 IF NOT EXISTS 当成功。删除/重建仍需批准，不自动 destructive retry。
- **Prisma 对照：** 采用 Prisma 时应配 Prisma Migrate，开发阶段生成并审查 migration.sql，部署使用 migrate deploy 路径；其 _prisma_migrations/checksum/锁机制需按固定版本验证，并与部署审计要求对齐。漂移/失败只允许有证据的修复/resolve，禁止 reset 或 db push；并发索引同样明确拆为无事务步骤并演练，不假定 ORM 自动安全处理全部 PostgreSQL DDL。
- **raw pg 对照：** raw pg 必须配 **node-pg-migrate（候选，未安装）**，而不是临时 SQL 脚本集合。使用版本化迁移、迁移记录表和明确的事务/非事务配置；其锁和 checksum 能力按选定版本核验，不足由上述部署 runner 补齐。三种路线共用 reviewed SQL、不可变 checksum、互斥部署、失败恢复与审计标准，不混用多个 runner 维护同一 schema 历史。

## 9. 测试与性能验收（本次均未执行）

未来使用合成数据/已批准脱敏副本，在独立 PostgreSQL 环境执行：

1. schema 与迁移：空库、各遗留建表分支、可空 product_code、重复 NULL 规格、坏 FK、跨店同名、中文/空白标准化；重复执行导入结果不变，中断续跑不重建新 ID、不重复期初。
2. 关联：多 SPU 共库存、重抓 row_id 全变仍正确、显式解绑不复活、候选多条不自动匹配、主档/供应商绑定/图片闭包完整、人工设置不被抓取覆盖。
3. 库存：100 个并发请求争用同一 item，总成功预留不超可用；重放同幂等请求 100 次只一事件；同 key 不同 payload 拒绝；扣减/部分撤销/重复退货/人工盘点与预留竞争均守恒；死锁重试及连接断开在提交前/后结果可恢复。
4. 订单/套装：部分履约、退款未退货、退隔离仓、旧已扣未发、失活订单、无订单 pick、BOM 改版后老单不变；多组件失败整批回滚；单位换算不可整除时拒绝。
5. 故障：outbox 重发、外部成功但确认丢失、迁移中断、备份恢复、PG 新写后回退/前滚演练。验证权限跨店/跨组织访问失败，日志不泄漏凭据。
6. 性能：继承 450 规格回归，候选批量读保持 O(1)/固定批次数而非 N+1；原测试的“3 次 SQL、1 次库存读”是基线意图，不强迫 PG 把事务写语句也压成 3 次。另用 10 万 item、100 万 ledger、1 万未完行、50 并发合成负载，固定机器规格与数据分布后测。
7. 拟定门槛（待 A/DBA 确认）：普通预留事务 p95<=200ms/p99<=500ms；450 规格候选查询 p95<=1s；看板分页 p95<=500ms；持续 30 分钟无超卖/余额漂移/重复外部动作；受控重试后错误率<0.1%。记录 EXPLAIN (ANALYZE, BUFFERS)、锁等待、连接池占用、WAL/磁盘和慢查询，结果不可从 SQLite 测试推算。容量增大仍须符合批准 SLO，未达标阻断切换。

8. round2 补充验收：direct/bundle 同时生效与有效期重叠必须被数据库拒绝，老单 BOM 快照不随新版变化；同快照重复导入 no-op，变更快照无审核不得执行且永不双开账；旧已扣确认发货 ledger 行数/余额不变，撤销/退回并发与重试不超依据上限；部署 checksum 篡改、双 runner 抢锁、事务 DDL 失败、并发索引中断及 invalid index 恢复均需演练。本轮只增加验收要求，未执行测试。

## 10. 分阶段 DAG、负责人、依赖与产物

角色为待指派职责，不表示已启动执行；A 是最终评审，业务库存负责人拥有数量/语义裁定权。

| 节点 | Owner | 依赖 | 产物与完成闸门 |
|---|---|---|---|
| P0 范围确认 | A + 业务 + DBA | 本计划 | 明确共享库存/店铺/仓/单位、扣减语义、保留期、授权与回退目标；批准技术路线 |
| P1 现场只读盘点 | DBA + 数据迁移负责人 | P0 及新授权 | 一致性副本、实际 schema/约束/规模、敏感项白名单、异常清单；不经自动迁移入口 |
| P2 模型与接口设计 | 后端 + DBA，A 评审 | P1 | ERD、DDL、事务/锁顺序、幂等契约、repository 边界、权限与时间/单位规范 |
| P3 迁移工具 | 数据迁移负责人 | P2 | staging、manifest/id_map、异常裁定、期初/未完业务转换、可重复导入与对账报告 |
| P4 PG 实现 | 后端 | P2 | 驱动/异步化、账本余额、订单预留、匹配、outbox；人工配置与页面兼容；新能力默认关闭 |
| P5 验证与演练 | QA + DBA + 业务 | P3 + P4 | 全量回归、并发压测、备份恢复与新写后回退证据、实际冻结/RTO 估计 |
| P6 切换审批/执行 | A 批准，DBA/运维执行 | P5 全闸门达标 | 签字对账、单写栅栏、T0/事件高水位、切换/回退 runbook；另获生产操作授权 |
| P7 稳定与扩展 | 后端 + 业务 + DBA | P6 稳定观察期 | 持续对账告警、保留旧库策略；另行批准多仓/BOM/分数单位及旧模型不可逆能力 |

关键路径 P0→P1→P2→(P3∥P4)→P5→P6→P7。P3 与 P4 可在后续不同实施者并行，本次 B-PC 全部自行完成调查，不进行任何委派。

### 10.1 分支/worktree 方案

当前仍在 main，仅文档新增。A 评审后，另行授权从已确认基线创建如 `plan/pgplan-20261115` 文档分支；实现使用 `feat/postgresql-inventory` 与独立 worktree/独立测试数据目录，避免 SQLite 自动初始化污染真实目录。具体路径由使用者确认，先检查 worktree 与未提交变更，不自动搬移/删除用户文件。迁移工具、领域事务、API 适配可分阶段 PR；数据库 DDL 先扩展后收缩，旧字段删除晚于回退窗口。B-PC 本次不 commit、push 或 deploy。

### 10.2 A 必须裁定的未决项

- 真实数据库位置/版本/规模与访问授权；是否还有隐藏于 JSON/外部 ERP 的仓库、套装、手工规则；本地无库不能消除此工作。
- 库存共享作用域与账户/店铺的确定身份；旧全局 SPU 唯一是否符合业务；缺归属历史数据如何人工裁定。
- quantity 是哪个物理阶段的实存，旧 adjusted 与已发货是否等价；期初日期、未完 pick/采购/入库状态与退款/实退口径。
- 是否首期仅“件”、仅遗留仓；套装属于虚拟销售还是预组装库存；是否允许负库存（本提案默认不允许）。
- 人工覆盖/显式清空优先级、设置白名单、凭据重新配置责任、图片与历史审计保留期、时间源时区。
- PostgreSQL 支持版本、运维责任、资源/连接池/PITR、Drizzle+pg 是否采用、SLO/RTO 与回退可表达范围。
- 冲突隔离可否部分上线、冻结窗口与业务签收人；任何未决量纲/身份/未完订单问题未解决时不可开自动扣库。

## 11. 交付核验规则

文件名在此前 PowerShell 默认管道编码传输中损坏，round2 将损坏字符误当作用户要求；现依据 A 提供的 UTF-8 Base64 恢复精确名称。已核验 B 自建草稿绝对源路径 `D:\Code\temuproductanlay\docs\plans\B-PC-temu库存与ERP关联-PostgreSQL重构与选择性迁移计划.md` 存在，绝对目标路径 `D:\Code\temuproductanlay\docs\plans\B-PC-temu自店铺ERP系统-PostgreSQL重设计与库存迁移规划.md` 不存在，然后在同目录重命名；未覆盖用户文件。最终只保留该正确命名的计划文件，R1 待 A 路径核验。

round2 已通过 read 工具分段回读全文；round3 回读最终文件标题与评审台账，并报告文件字节 SHA256、行数和 Git 状态，避免自哈希循环。必须证明 HEAD/分支未变、暂存和已跟踪 diff 为空、仅最终正确命名的计划为未跟踪文件；如有其他变化如实报告，不自行清理。本轮不重复全文。不宣称现场结构、数据、测试、迁移或回退已验证成功。

## 12. 评审台账：A 内容终审 → B attempt-02 round3

A round1 要求修订 R1–R5；A 最终内容评审已接受 R2–R5，仅限规划内容，生产与迁移尚未验收。round3 按 A 提供的编码修复文件名；R1 已由 B 修复，等待 A 路径核验。

| Finding | B 本轮处理 | 状态 |
|---|---|---|
| R1 精确名称与重命名 | 从 A 提供的 UTF-8 Base64 解码精确名称，核验绝对源/目标及目标不存在后重命名 B 自建草稿；更新标题与路径说明，纠正传输编码误判。 | B 已修复，待 A 路径核验 |
| R2 迁移工具 | 第 8.1 节补充 Drizzle Kit reviewed SQL、部署 ledger/checksum/session lock、事务及并发索引恢复；对照 Prisma Migrate 与 raw pg + node-pg-migrate（候选未安装）。 | A 内容评审已关闭（仅规划） |
| R3 direct 与 bundle 冲突 | 第 3 节定义 direct XOR bundle、数据库有效期/版本约束与不可变订单 BOM 快照；第 4.3 节同步限定 direct 冲突语义。 | A 内容评审已关闭（仅规划） |
| R4 遗留已扣事件 | 第 6.1 节明确零账本履约事件、可审计 legacy opening deduction 依据、反向引用/数量上限与不重放旧扣减。 | A 内容评审已关闭（仅规划） |
| R5 固定快照幂等 | 第 3/4.2.1 节补充固定 source fingerprint、快照映射与跨快照稳定映射、同源 no-op、变源新 run/审核 delta、跨 run 防双期初唯一约束。 | A 内容评审已关闭（仅规划） |

本轮无业务代码/配置/数据库修改，无测试、生产访问、提交或部署；未使用子代理/goals。R2–R5 已由 A 关闭规划内容评审，R1 已由 B 修复、待 A 路径核验；生产与迁移尚未验收，本计划不构成执行或上线批准。
