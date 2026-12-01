# attempt25：SQLite＋资源备份/恢复离线运行手册

**仅方案；未导出、未恢复、未运行数据库或运行时验证。** 任务 pg-channel-20261116 / pg-foundation-20261115；B工作树 `D:\Code\temuproductanlay-pg-foundation-20261115`，分支 `req/pg-foundation-20261115`。本轮只读B源码/既有证据，写新文档及封存清单；无C连接、discovery/auth重试、脚本/依赖/权限/服务/数据库变更。技能目录已匹配，浏览器/ACL/模态框均不适用，无需Harness事实查询；workspace及已查祖先无适用AGENTS。

## 1. 先过路径与授权门，不把候选当生产事实
- 用户 `inventory-discovery` JSON **仍待提供**。即使返回候选文件存在、大小/权限，也不能证明它是活跃库或真实DATA_DIR。
- B `apps/server/src/config.ts:30–34,65–84`：DATA_DIR可覆盖默认data；库名为`database/temu-analytics.sqlite`，资源有images/imports/backups/temp及zhihou-inbound-labels/tasks，另有独立browser目录和security密钥路径。**不得把默认路径当C实参，不打包整个data目录。** security、browser会话/凭据默认不在资源白名单。
- 最小后续证据沿用已限定请求：先根批准精确路径与非秘密AST/字符串路径解析器，才读 `/www/wwwroot/temuproductanlay/apps/server/src/config.ts`；`apps/server/dist/config.js`仅在后续精确源码/编译引用证明相关时申请。只提取DATA_DIR解析关系及database/images/imports/backups字面量，不执行模块、不读.env、不展开环境变量、不dump进程环境/cmdline。源码默认仍不是活跃配置证明；不能确定时保持UNKNOWN，另列精确证据缺口。
- 确认活跃库/资源根、文件清单、输出位置、接收方、保密方式、T0窗口和容量后，**用户必须明确批准生产导出**。A仅处理获批通道基础设施，不代替B做业务读取。停服、恢复、PG真实导入分别审批；本手册不构成执行授权。

## 2. 当前代码核查：既有备份不能直接当迁移一致性保证
| B证据 | 已核实行为与边界 |
|---|---|
| `backup/backup-service.ts:136–177` | `wal_checkpoint(TRUNCATE)`后统计并把主库、images、imports加入ZIP；未使用SQLite online backup API；代码未见覆盖其他写入者/资源写入的整体屏障。checkpoint返回并不等于后续复制期间无新WAL提交。 |
| 同文件`12–23,51–69` | manifest v2只含日期、import batch、metric、product统计，不是SHA256/逐文件bytes/count清单，也不是手工库存关系校验。 |
| 同文件`88–115,175` | automatic有同日替换及最近3日期保留清理；不能让迁移原始备份受该保留策略管理。 |
| 同文件`189–206,209–243` | 校验integrity及3张基础表；恢复会pre_restore、checkpoint、close、覆盖DB、递归重建images/imports并删temp。缺少手工库存全关系/foreign_key_check验证，**不得对生产直接调用作演练**。 |
| `inventory/y2-inventory-service.ts:971–1002` | 每次日志写入清理7天前记录，列表另有限1000条。**历史7天日志不能重建T0期初库存**，更不能视为完整CDC。 |

## 3. 备份方式决策与WAL边界
**优先候选：经另行审批的SQLite Online Backup API。** 在已确认活跃连接/库上使用SQLite备份API（例如经审查的Python `sqlite3.Connection.backup` 或项目库支持的对应API）生成一个新、独占命名的目标快照；不执行当前应用模块。源连接只读，目标为批准的导出文件；设置忙等待/进度预算，记录开始/完成时间、结果与SQLite版本。API成功产生数据库事务一致快照，但不提供images等外部文件的同一时刻一致性，也不自动证明T0时刻。持续写入/超时/空间不足则中止该次交付并保留失败记录，不把半成品发布。

**备选：单独批准的停写/停服冷备。** 明确所有写入者（web/worker/定时任务等）已停止，按审查流程正常关闭连接并验证无后续写入，才能复制一个稳定完整状态。冷备应明确主库及必要journal/WAL侧文件如何一致保留、如何在工作副本恢复；不猜测主库“已经包含最新提交”。任何checkpoint/服务停止均是有副作用操作，另行批准，绝不本轮执行。

**禁止活跃WAL库只拷主文件；也禁止在线顺序拷DB、-wal、-shm就宣称一致。** 已完成API快照若为自包含目标库，应在复制前关闭目标、检查稳定且无需待重放侧文件；异常侧文件/热journal交审查，不删侧文件求通过。不使用 `immutable=1` 掩盖活跃WAL或变化中的文件。

## 4. 资源时间轴与最终追平
- 批准精确images/imports等集合；是否还需labels/tasks由实际引用决定，未知不自动扩展。保留手工配置、备注、顺序、关联及必要资源，不仅保存库存总数。
- 记录数据库快照区间、资源复制开始/结束UTC、源时区和目标T0定义。资源mtime用于排查而非完整性证明。预复制可降低窗口成本，但不是最终一致备份。
- T0切换前需另行批准短暂停写/不可变资源版本方案：冻结DB和资源相关写入，获得最终一致DB快照，对批准资源集合重算清单并追平新增/改变/删除（删除只作为差异记录，不能删原始备份）。再核验DB引用资源哈希/大小和最终数量。没有可靠增量序号/全量差异核对就不能“只按时间复制新增”。
- 如果无法保证资源版本与DB快照对齐，标记未完成，不发布、不真实导入。7天库存日志不覆盖完整删除、资源变更或T0初值，不能替代追平机制。

## 5. 容量、交付清单和B保留结构
容量预算分别覆盖源侧快照/打包临时空间（含WAL增长）、传输目标、B原始包、解包原件、至少一套可丢弃工作副本、恢复演练副本及未来PG数据/索引/WAL/暂存。按已批准实测字节求和并留余量；磁盘/inode/quota不足即停止，不靠删除旧备份腾空间。本轮没有容量实测。

源侧**已完成且关闭的快照/资源集**建立清单：snapshot-id、T0/捕获窗口、方法、批准范围、相对路径、每文件SHA256和bytes、文件数、总bytes、侧文件状态、DB表/关系统计版本。传输后B对同一集合重算target清单，逐文件hash/bytes、集合和总数均一致；对活跃DB原路径hash不要求等于快照，比较的是同一快照产物。包级hash之外仍需逐文件清单。拒绝未知条目、路径穿越、绝对路径、重复覆盖和未批准symlink。

建议逻辑分区（实际绝对路径另批）：`original/<snapshot-id>`原始只读/隔离保留、`work/<run-id>`可变工作副本、`drill/<run-id>`演练区、`evidence/<run-id>`受限校验记录。**不得在原始备份上解包覆盖、修库、迁移或打开应用；不可用工作结果覆盖原始包。** 原始只读是未来保管要求，不是本轮chmod/ACL操作。DB及资源、计数明细和业务路径清单均按敏感数据受限保存；本public mirror只交文档/脱敏状态，不镜像DB、源码、.env、密钥、登录信息或原始业务记录。DB本身可能包含凭据列，不能因为备份“完整”就公开分发。

## 6. 未来仅对B工作COPY的只读核验
先确认COPY来自一致已闭合备份，非生产路径、非original，hash/bytes已与源快照对齐。另批后才使用独立Python标准库sqlite3连接COPY：安全构建文件URI，`mode=ro`、`uri=True`；禁扩展加载、query_only=ON，支持时trusted_schema=OFF；超时/进度限制；不import项目、不调用migration、不写pragma修复。在一致只读事务内运行：
- `PRAGMA integrity_check` 全结果必须仅ok；不是只截首行。
- `PRAGMA foreign_key_check` 必须0违规；缺少FK定义不能证明所有业务关联正确。
- 完成关闭后COPY hash/bytes仍与前值一致；有侧文件/不稳定或异常则保留证据、停止，不自动修复。

**实际手工库存核验集合**来自 `pg-foundation/inventory-extract.py:27–37,83–118`，需先核实真实副本schema，表缺失/变体不明即停，不能填0：
1. 行数：`y2_inventory_products/colors/cells/product_codes/product_spus/product_spu_specs/note_images/change_logs`（各带完整`y2_inventory_`前缀）及`image_assets`。
2. 关系：colors.inventory_product_id→products.id；cells.color_row_id→colors.id；codes/spus/note_images.inventory_product_id→products.id；specs.product_spu_id→product_spus.id，color_row_id/cell_id→colors/cells.id。记录总关联行数、有效连接数、NULL数、非NULL孤儿数、重复归一化别名/SPU冲突数，核对每产品/颜色/尺码分布，而非只比较总数。
3. 人工业务闭包：products.product_management_record_id→`product_management_records`；产品主图/备注图image_asset_id→`image_assets`；引用的SKC/SKU→`temu_lifecycle_skc_current/sku_current`→SPU→shop。保留原ID、原文/类型/NULL、备注/clearance/sizes_json、排序、商品编码别名、手工SPU/spec关联，不用新爬取覆盖。仅在受限COPY内统计，不能输出凭据列。
4. 库存数量按精确整数/字符串语义校验每格及汇总，保留0/负值/异常标记，不浮点四舍五入；每个统计口径需双方同定义。image_assets引用文件按批准资源根核对数量、缺失、SHA256/bytes与源记录，存在孤立资源单独计数不擅删。
5. `unknown`不等于已确认`unbound`。NULL/断链/缺证据先unknown；unbound需要人工明确判定及证据，不能把未知默认清空。direct关系要核对账户/店铺/SPU/SKU语义一致。

这是未来统计合同，不是本轮执行的SQL或实测数量；计数不能代替关系语义审查。

## 7. PG门、恢复演练与回滚
- 当前`inventory-extract.py:44–67,129`严格synthetic-closed-copy、固定schema、侧文件拒绝且要求product_management_records为空；`inventory-import.ts`只接受synthetic协议和人工决策。**真实库可能含该人工业务关联，禁止改标签假装synthetic、删关联或移除门后直接导入。** 真实导入需独立授权、schema/业务闭包设计和审查。
- 先用隔离合成数据验证PG schema/权限/事务/并发/失败恢复；再单独批准真实COPY导入至隔离目标，T0数量/关系/资源对账，unknown保持隔离。真实服务切换还需HTTP认证、浏览器及构建实测，不能以静态/UI模型mock替代。
- 演练先在隔离drill COPY恢复DB＋同一资源快照，执行第6节及关系/资源核验，记录RTO/RPO和失败点；任何应用启动/PG启动/服务动作另批。不要调用现有restoreBackup覆盖现网来“演练”。
- 切换前保留原始包及旧系统一致快照，定义根批准的恢复目标和失败停止点。切换失败若新系统已有写入，先隔离并保留这些新写入，明确如何对账/回放；不得直接回滚丢弃数据或双向写入。未经批准不停止服务、不覆盖DB、不删除目录，不自动恢复生产。

## 8. 当前证据状态与停止门
本轮实际读取 `reports/attempt14-review02.md:51–60`：历史15组模型测试/静态typecheck不能证明真实PG/HTTP/browser；当时build因esbuild EPERM仍未验证。又读 `attempt24-journal-repair/evidence/status.json`：12+10是通道transaction/mock，C更新及业务均未验证；不能迁移成备份/导入PASS。源码中的PG测试文件只是测试定义，不是执行结果。本轮未重跑这些历史测试，不假设历史结果覆盖新阶段。

**现状态：discovery JSON待提供；实际DATA_DIR/活跃DB待确认；生产导出未授权/未执行；资源快照与COPY检查未执行；真实PG/数据导入/HTTP/browser/build均未完成本阶段验收。** identity/probe用户成功证据只说明有限通道响应，不说明业务数据正确。下一步只收用户已有JSON，再列最小证据和批准门，不做自动连接/业务读取。

本次只生成此手册、空清单与保留证据/manifest。原50文件hash/bytes复核不变；base dd1ca17d55643718161143865fdda061a3645a30，继承fullDiff dbf2a50940848a9e72a32abcae34e223cff552c78e07061dde9d8129cdf6c88f，不重建。无委派/后台job；封存后STOP。
