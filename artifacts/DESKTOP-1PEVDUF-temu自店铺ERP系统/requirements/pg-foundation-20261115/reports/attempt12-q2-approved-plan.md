# attempt12-plan — 已批准Q2最小纵向实施规划 / NOT_RUNTIME_ACCEPTED

requirement pg-foundation-20261115；task pgexec-20261116-q2；attempt12-plan。
Session session-a9582a73-9242-46a8-8bba-4121b36221c4；cwd D:\Code\temuproductanlay-pg-foundation-20261115；branch req/pg-foundation-20261115；HEAD dd1ca17d55643718161143865fdda061a3645a30（基线，不是实现提交）。

## 1. 本轮核实与保全
已检查技能目录：browser/ACL技能不匹配源码只读规划；本地modal skill说明只针对确认弹窗，本轮无弹窗实现，不调用技能操作。未发现AGENTS.md；读取根package脚本、web package、attempt11计划及attempt10报告。无子Agent。
一次任务进程检查（排除诊断shell）匹配0；仅说明该时点未观察到其他任务writer。独立枚举当前tracked修改与apps/packages untracked实现，39/39哈希匹配Q1 manifest；重新拼接原始tracked binary diff及排序untracked no-index binary diff，当前SHA256实测：8a2ee4faced7e1a4bc50f4eb78cec6746ef2b314a9920d4d45811d0663aac86f，与历史相同而非直接沿用历史值。39源码、继承manifest/计划及full.patch保全B本地evidence/attempt12-plan-inherited；不镜像源码/patch。末检见JSON。

## 2. 用户决定已生效（不再作为业务未决）
- 保留现有共享库存关系，不按店铺拆散共享cell；仅管理员使用，管理员查看本项目专属PG库存域中的全部组织/批次库存，不增加用户-店铺授权裁定作为阻塞。
- 无分仓数据归默认仓；先做按导入批次冻结只读核对页。展示“导入时数量/批次时间”，不是当前可用量；不混入balance/current binding。
- Linux指定根/www/wwwroot/temuproductanlay只作为未来部署位置登记；A的SSH未验证，本轮不连接Linux。不授权生产导出、停服、切换、迁库或全局配置变化。
- 默认仓是未来导入/查询域的显式约定，不代表搬动已有生产数据。旧PG opening仓键已非空：读适配器不得UPDATE/COALESCE改写它；历史仓ID保留，UI可标来源仓。新无分仓导入使用服务端固定默认仓ID（建议default，实施时配置明确），只读Q2不创建仓。

## 3. 真实依据与最小文件范围
S=apps/server/src，W=apps/web/src，P=S/pg-foundation。
- S/index.ts:55–66挂现/api登录中间件；S/auth/middleware.ts:28–44负责session，:47–59真实requireAdministrator以auth.user.role判403。新路由须按requireAuthentication→requireAdministrator→配置/参数处理→PG顺序，不能由Q1 factory替代。未登录401、非admin403且不触发PG。
- S/routes/api.ts:373–379仍是SQLite列表；W/api/client.ts:210–219与W/App.tsx:123,253现库存入口保持不动。W/App.tsx:138起已有admin菜单条件可复用，新页仍需服务端guard，隐藏菜单不是安全门禁。
- P/migrations/0003_inventory_slice.sql:2–7批次org/id/state；:13–41层级text ID与多relation；:51–54冻结触发器。P/migrations/0001_foundation.sql:56–60 opening数量、仓、run；:95–98快照/期初不可变。0002:7–18补migration_run组织快照FK及opening.snapshot_id，可用来核实际batch→snapshot链而不只猜ID相等。
- P/inventory-import.ts:120–136 rejected先存证但不生成快照/库存；published创建snapshot/run/opening；:143–148关系和审核底稿保存。0005:28–33 manual_fields提供脱敏字段；0006:2–8标legacy证据状态，旧批次缺投影时明确不支持/不可核对，不编造字段。
- Q1 inventory-query-dto.ts:5–16数值ID/非负sort/单identity；:50–65全内存anchor分页不能接SQL页片。validation.ts:2允许非空text标识；数据库identity/组织键为text，不能把sku-a等转数字。

拟新增最小纵向范围（名字为实施提案，尚未写文件）：
1. packages/shared/src/pg-inventory-review.ts：冻结核对DTO/请求和关联集合契约，shared导出入口最小新增export。
2. P/inventory-review-query.ts：参数化查询、单client只读事务、字段白名单与页片组装；必要把schema/游标拆一个inventory-review-contract.ts，避免大而空的架构。
3. P/inventory-review-routes.ts：仅GET批次列表与批次产品核对两端点；P/inventory-review-config.ts：显式开关、专属连接/游标密钥校验和lazy Pool（只在admin请求且配置完整时用）。
4. S/index.ts：新独立/admin路径挂载，原SQLite路由顺序/行为不切换；若从router内部挂guard须保证二者均存在，集成测试证明。
5. W/api/pg-inventory-review.ts、W/pages/PgInventoryReviewPage.tsx、W/App.tsx：新增admin菜单与只读路由，原Y2页不替换；文本数量显示不经Number，不提供编辑/导入/导出/扣减按钮。
6. 本需求scripts新增直接纯测试/证据runner；独立PG集成测试源码可新增但运行受环境门禁。旧39源码原则冻结，Q1模块不改；0001–0006绝不改。若需要新最小projection view/授权迁移才新增0007，单独review，禁止以此给restricted raw开放访问。

## 4. 已确定的Q2契约修正
- ID是非空有界UTF8 text，拒绝NUL/非法编码，不trim、不去前导零、不parseInt；canonical数量仍0..int64 MAX十进制字符串。过长历史键明确错误，不截断。
- color源sort_order按有符号int64字符串解析，包含负数与NULL（存在性/type按底稿区分）；不clamp为0。product/cell原无sort，明确按ID稳定序，不伪造source sort。建议统一ID的PG COLLATE "C"字节序并与直接mapper UTF8字节比较一致；保留源ID原文，不承诺沿袭旧数值ID展示顺序。此为新核对页技术契约，不重排存储。
- 名称/货号/颜色/尺码白名单逐字段保留NULL与空串/原始文本；不可用单一name掩盖字段缺失。排序nulls位置固定并写游标版本。多关系分别挂product/SPU、color级cell=NULL或具体cell，状态unknown/unbound/direct和审核冻结标记原义保留；identityId text，多关系不可取首条。
- 每cell一个opening数量，按org/warehouse/item/snapshot/run核对；relations单独查/分组，禁止多关系JOIN乘积重复合计。没有opening、投影不全或数量非法返回可辨“证据不完整”，不是0。
- DTO称importQuantity；没有可证历史version就NULL/不提供currentVersion，不能编造0。rejected只有状态摘要不造层级；published不等于审计健康/每attempt成功。可显示legacy证据状态，不读受限packet/review内容回传。

## 5. 新API与数据库读取设计
建议 GET /api/admin/pg-inventory-review/batches 和 GET /api/admin/pg-inventory-review/products?org=...&batch=...&cursor=...。所有org/batch是候选：admin guard先行，再在本项目专属库确认组织、批次及快照存在/匹配；管理员全部可见不表示可以指定任意连接串/schema/SQL/别项目库。不接受客户端role/scope、warehouse映射或连接信息。

每次请求单pool.connect/client：BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY；本地statement/lock超时；查询批次/快照→产品keyset limit+1→前limit产品全部color/cell→opening及多关系→白名单组装→COMMIT；异常ROLLBACK保主错，finally release保诊断。不复用P/repository.ts:31的FOR UPDATE事务，不用多次pool.query伪装同快照。
SQL全部值参数化$1...；ORDER BY为固定白名单，不拼客户端键。product keyset用完整唯一键(org,batch,id)的页内id COLLATE "C"；scope已固定，limit+1判hasMore。子树不截断；总子行/响应预算超限明确错误且不输出残缺树，可返回需缩小产品页，不悄悄丢行。
游标新版本绑定org/batch、冻结模式、snapshot/fingerprint/review_hash、排序版本、limit及仓语义/过滤；HMAC验证后解析不可信载荷。Q1 anchor mapper不复用分页，只复用可兼容数量校验或直接新契约，单独review。跨请求一致性由不可变batch、source_snapshot、opening与同批原始关系保证，不由事务snapshot号伪造；请求中按RR避免页内读取不一致。批次数据修复/新导入必须新batch/版本；选不同批次清cursor。不读可变balance/binding，默认仓不混合有仓历史。

## 6. 配置禁用与“PG已安装还需要什么”
本机公开检查：已知安装postgres.exe --version返回PostgreSQL 18.7；Windows服务postgresql-x64-18 Running。没有连接任何库/监听端口探测/建资源；服务Running不证明本项目库/权限/迁移/数据就绪。
本进程只检查名称是否设置：PG_FOUNDATION_TEST、PG_FOUNDATION_PORT、PG_FOUNDATION_DATABASE、PG_FOUNDATION_REPAIR_DATABASE、PG_FOUNDATION_UPGRADE_PREFIX、PGHOST、PGPORT、PGDATABASE、PGUSER、PGPASSWORD、DATABASE_URL均未设置。apps/server/.env不存在（没有读取内容）。P/foundation.test.ts:6–7存在专属测试标志和连接参数定义，含默认postgres库；这是历史测试代码不是部署配置，Q2不得沿用默认postgres或foundation_test身份。未查询其他项目配置。

最小外部配置/资源需求（提出，不执行）：
- 复用已安装PG服务即可，不必再装第二套PG。由有权限操作者确认服务端口/本地连接方式、创建本项目专属数据库与独立owner/migrator、独立runtime只读角色；非superuser，最小CONNECT/USAGE/SELECT到白名单表/view，禁DML/DDL/raw/restricted；view权限和底层owner语义须验收。测试另用专属可丢弃库/角色，不触碰既有服务里的未知库。
- migrator在专属库安装不可改0001–0006（及必要经review新版本），提供已批准批次证据；runtime不自动迁移、不在import时连库。运行时只读事务不是角色权限的替代。
- 本项目自己的启用开关、连接参数/安全凭据、server cursor签名key与默认仓映射；日志只给缺失变量名，绝不回传值。具体变量建议PG_INVENTORY_REVIEW_ENABLED/PG_INVENTORY_REVIEW_DATABASE_URL/PG_INVENTORY_REVIEW_CURSOR_KEY/PG_INVENTORY_REVIEW_DEFAULT_WAREHOUSE，均为待实现新配置，不声称当前已存在。
- 缺配置：功能明确disabled，admin收到503 FEATURE_DISABLED/CONFIG_MISSING，无自动fallback SQLite/localhost/postgres默认库/其他项目凭据；普通用户仍先401/403。不影响旧应用启动/写入口。
- 仅本地连接优先，不要求暴露公网5432；Linux环境版本、service/DB角色/SSH/网络均未知，不能用本机18.7外推。/www/wwwroot/temuproductanlay只登记路径，不部署。

## 7. 实施DAG、验证分层与结论
批准范围→冻结DTO/分页契约+真实admin guard→配置禁用/lazy资源→参数化单client查询/完整子树→独立API→admin核对页→纯测试/typecheck/前端构建→隔离PG权限/一致性验收→独立review。不需要再次问上轮五项问题。

|验证|可在后续正常允许路径开展|本轮状态/不得夸大|
|---|---|---|
|直接Node纯assert|文本ID/负sort/NULL/多关系不重复量/游标边界；mock client事务命令与清理；抽取路由handler依赖验证401/403先于PG|已有Q1直接TS执行经验，本轮未运行；mock不代表实际SQL隔离|
|root npm.cmd run typecheck|既有文件stdio路径，覆盖shared/server/web|Q1历史exit0，本轮不重跑|
|前端npm.cmd run build -w @temu-analytics/web|现apps/web/package.json:8为tsc -b && vite build，属正常构建候选|尚未验证该环境Vite子进程；若明确EPERM停止，不换路径绕过|
|实际PG|只读role拒绝写、RR同client快照、跨org/batch、keyset/NULL有符号排序、关系不倍增、legacy/拒绝批次、缺配置与错误不泄密|需有效隔离库/role/配置；不重试历史initdb87/3、fork EPERM、symlink1314|
|UI/登录集成|管理员全部库存，非管理员直访问也403，未知批次/禁用状态/分页/大整数正确展示|需集成运行环境，不能用构建通过替代|

结论：业务范围已足够，可立即进入Q2纵向静态实施与允许的直接验证，不再停在抽象模块/重复业务授权问题；本轮依指令仅规划并停写等待A审查。真实数据库验收/页面联调仍需专属库角色、项目配置和已批准数据/可运行环境。生产schema现场未知，真实批次缺失是数据交付依赖而非擅自导出生产。原G1和PG完整运行门禁未解除，不切旧SQLite默认写入口、不停服、不上线。保留全部历史报告，不更改Q1接受口径。
