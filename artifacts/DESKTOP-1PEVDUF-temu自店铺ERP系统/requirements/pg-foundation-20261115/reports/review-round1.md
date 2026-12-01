# 独立审查 round1 — REQUEST_CHANGES

- requirement：pg-foundation-20261115；task：pgexec-20261115；attempt：attempt-review-01。
- reviewed_commit=dd1ca17d55643718161143865fdda061a3645a30（实测 HEAD；基线提交，不是实现提交）；implementation_commit=null。
- reviewed_diff_sha256=03156b103a93e2b51406e6ea98f58b17d421af9acbf28ab349b7418bfb060264。
- 结论：**REQUEST_CHANGES，不通过本轮交付闸门，更不批准生产导入/切换。** 2 high 切片问题、2 medium 切片问题；另有 blocker 级回归验收闸门未过。没有以生产非目标缺项凑成切片 bug。

## 独立性、约定与核验方法

未启动其他 Agent，未执行应用、安装、构建、typecheck、数据库连接或任何写库测试，未修复实现。仅写本报告与 evidence/review-round1.json。运行的 Node 命令仅内存解析、哈希、Git只读调用及 JavaScript 强制转换演示。

已检查项目递归 AGENTS.md 与 D:\\AGENTS.md、D:\\Code\\AGENTS.md，均不存在；读取 README.md、根/server package.json、server tsconfig、bootstrap、两份实施报告及 manifest。会话 ACL skill 不匹配（未遇访问拒绝）；项目 Modal 与紫鸟浏览器 skill 不匹配，未加载无关技能。

原正式规划完整读取273行：D:\Code\temuproductanlay\docs\plans\B-PC-temu自店铺ERP系统-PostgreSQL重设计与库存迁移规划.md；独立 SHA256=bd542598c31e5d6ce9c5b126be40e3b7d8e197097328f5c2a464b1f14d62f277。

独立通过 git diff --name-only HEAD 获取两个 tracked 文件，通过 git ls-files --others --exclude-standard apps/server/src/pg-foundation 获取六个新源码，非从 manifest 反推清单。逐个文件原始字节 SHA256 全部一致。六个新文件全文阅读；server package 全文阅读；lockfile 全文件 JSON 解析、逐 package 与 HEAD 全量比较，加完整 Git diff 审阅（非仅检查头部）。

差异算法：Node spawnSync 获取 `git diff --binary HEAD` 原始 stdout Buffer；六个未跟踪源码路径按 JavaScript sort 字典序排序，分别获取 `git diff --no-index --binary /dev/null <path>` 原始 stdout（exit1 在该命令表示发现差异）；按顺序 Buffer.concat 后 SHA256，不做换行/编码归一化，不含 artifacts。独立重建值与指定值、既存 implementation-local-only.patch 原始字节 SHA256 三者一致。不是只对现成 patch 算 hash。

## Findings（修复要求不代表本轮执行修复）

### H1 / high — 显式绑定状态未做运行时校验，unknown 被默认为 direct

- 位置：apps/server/src/pg-foundation/import.ts:7,11-12,31-35；repository.ts:11-13。
- 触发：来自 JSON/JS 的 identity 缺 unbound、unbound=null 或空串时，校验只检查 account/shop/spu/sku truthy，随后 `identity.unbound ? ... : ...` 创建 direct；字符串 `"false"` 反而创建 unbound。调用者对该输入计算正确 fingerprint 即可越过 snapshot gate；TypeScript interface 不验证运行时数据。数量校验同样缺 typeof，RegExp.test(1) 为 true、BigInt(1) 有效，未兑现 integer string 契约，超安全整数 Number 可能已经丢精度。
- 影响：合成导入自身也会把未知绑定解释成明确可用关系，违背正式规划127-128行 unknown 与显式空分离原则；哈希只能验证收到的内容，不能验证语义。报告的“缺身份/未知语义拒绝”不能泛化到这些字段。
- 要求：在事务前用严格运行时 schema 验证所有输入，boolean 必须真布尔，缺失/unknown 拒绝或隔离；quantity/ID必须按契约字符串，验证非空作用域和T0带时区；禁止隐式强转。补缺失/null/字符串boolean/Number与超安全整数用例，断言无任何写入。

### H2 / high — 零账本履约事件没有保存来源与数量，审计无法还原

- 位置：repository.ts:55-69；migrations/0001_foundation.sql:52-55,74-90；foundation.test.ts:71-79。
- 事实：legacy-confirm 只更新可变 legacy_control.confirmed；event保存 key/hash/kind/余额结果，outbox也仅余额结果，零ledger意味着没有任何不可变行保存 reference、q、item、warehouse。hash不可反解原请求。两个依据指向同一余额时，事后无法确认某个 confirm 属于哪个依据、确认几件。常规 release/ship 的 ledger 也没有reservation来源关联。
- 影响：触发器只保护已经保存的字段，不能补回未保存的业务事实。无法从不可变事件重建confirmed控制量、核验来源归属或为未来真实退货引用发货证据。这是现有切片事件审计缺陷，不是要求本轮实现整个shipment系统。
- 要求：不可变event明细保存经过验证的命令语义、数量、操作者/审批证据和强关联来源；legacy confirm需可追溯到依据的履约明细，常规操作关联reservation。控制量应可由这些事实重建。补同余额多个依据、部分confirm与重试、重建控制量测试。

### M1 / medium — 迁移解锁失败会跳过 release，泄漏连接

- 位置：migrate.ts:42-44（并参照repository.ts:23）。
- 触发：已取session lock后，执行期间连接断开；finally中 pg_advisory_unlock 的query抛错，后面的c.release不执行，且覆盖原始失败。调用者捕获后重复迁移可耗尽pool；这是现有资源生命周期缺陷，不以“未做真实断线恢复”豁免。
- 要求：独立嵌套try/finally保证release；断连/回滚失败时销毁连接，保留主错误并记录清理错误；迁移设置的session timeout应恢复或使用专用销毁连接，避免回池污染。增加断线/解锁失败的连接释放测试。

### M2 / medium — opening_entry 的 run 归属缺少组织约束

- 位置：migrations/0001_foundation.sql:36-39,56-60（对比id_map:43-44已有复合组织FK）。
- 触发：一个合法组织A的balance/opening_entry，可引用组织B快照下的合法run_id；两个独立FK都通过。legacy_deduction:71-72也只分别验证同组织snapshot和opening存在，没有约束是该opening的run快照。
- 影响：期初审计能跨组织/错快照挂靠。当前importSynthetic受控路径没有构造此错误，但本切片声称数据库强制组织边界及固定快照关联；现有DDL未满足。foundation.test.ts:43-47只测balance跨组织，并未覆盖此链。
- 要求：给migration_run及opening来源建立包含组织/快照的可引用唯一键与复合FK，使opening、legacy依据、run、snapshot同源；增加跨组织run和同组织错snapshot负例。不要用生产RLS尚未做来代替数据模型FK。

### G1 / blocker（验收闸门，不归因为新源码业务回归）— SQLite15失败

- 位置：logs/regression.txt:8-24,458-465；reports/test-report.md:10,15；apps/server/package.json:18。
- better_sqlite3.node缺失，伴随清理null.close；两文件15测试没有获得通过证据。PG通过和typecheck不能替代旧入口回归。要求后续另行授权，在适配Node/原生依赖的隔离环境恢复安装并跑原定基线；不得改skip、弱化断言或以ignore-scripts成功安装判回归通过。本审查未重跑。

## 逐项审查结论与证据边界

|项目|独立结论|
|---|---|
|同client/回滚|repository.transaction:15-24单client BEGIN/锁/fn/COMMIT；import与全部写方法共用；余额、reservation、event、ledger、outbox失败一起回滚。Drizzle仅balance普通读，没有在写事务另取连接。断连清理见M1。|
|部署锁/checksum|migrate:14同session advisory try-lock覆盖批次；21-24逐个已应用记录要求文件存在且hash相同；30-38 DDL及applied同事务，失败另记attempt。CONCURRENTLY显式拒绝，非事务恢复不是已实现能力。当前SQL有效UTF8时字符串重编码hash等于原字节hash，对账日志checksum也等于实测SQLhash。|
|100并发|test:61-70确实发起100 Promise，pool max20（:7）；18成功、reserved18，另100同key释放结果一致。组织行锁串行所有同组织库存、绑定、重抓和整批导入；这不是100同时执行的数据库事务，也不是跨item吞吐证明。无p95/p99、连接池等待、长期负载证据。拒绝项只计fulfilled，未断言82失败全为insufficient；报告“其余不足回滚”强于断言。|
|幂等|operate:36-40对完整op canonical hash，同组织key唯一，组织锁防竞态；同key异quantity有测试。命名空间未分开（org,key覆盖所有kind），属当前约定限制。canonical只适用已验证JSON，目前须先修H1；不能当通用任意JS对象规范化器。|
|跨run/snapshot期初|import:14-19同source_instance仅一个snapshot，变源拒绝、同快照不同run返回原run；item source_key唯一与opening:59每组织/仓/item终身唯一防二次期初；零量登记opening不写零ledger。不是跨快照delta/stable_id_map实现；变sourceInstance属于新来源，不能宣称全局物理去重。来源FK问题见M2。|
|组织/店铺/显式解绑|catalog identity唯一含org/account/shop/spu/sku；binding复合org FK，允许多identity共享item；bind版本+history同事务，recrawl仅改snapshot。缺platform/SKC层级、shop membership与用户授权是已披露非目标；unknown门控见H1。|
|T0未扣/已扣|pending导入reservation+reserved ledger；legacy已扣只存依据，不重复扣、不占reserved。confirm不写ledger、不改balance版本（源码65-68验证；测试仅断言onHand与ledger，未断言reserved/version）。reverse要求true且上限quantity-confirmed-reversed，同组织锁保护。|
|确认后真实退货|导入5、confirm3、未发reverse2后，未发可撤=0；真实已发3理论可验收退回，但Operation没有return-received、shipment、returned控制量或验收引用，现有legacy-reverse会拒绝。不得放宽57行把confirmed重新计入可撤，否则混淆未发撤销和实退。实现报告:30明确无shipment/退货验收，因此判为诚实披露的阶段非目标，不宣称完整R4完成；后续必须独立return_received并与未发撤销共享来源上限。|
|未知旧扣语义|import:49仅接受already-deducted-not-shipped、64小写hex证据hash、truthy裁定人，其他semantics拒绝；仅合成假设，不证明真实扣减物理语义。裁定人空白/审批布尔不是生产授权。|
|审计不可变|六表有UPDATE/DELETE拒绝触发器；run、id_map与部署审计未同等保护，无角色分权/防TRUNCATE/旁路DML。报告已披露生产分权缺口；不能称数据库任意权限下不可篡改。H2另为当前事件信息缺失。|
|SQL构建发布|migrations():8按import.meta.url旁路径读SQL；server build仅tsc，tsconfig仅src/**/*.ts，没有复制SQL，也没有迁移CLI/npm script。dist-only调用migrations会缺文件；tsx直接执行migrate.ts本身也不会调用导出函数。报告:31已披露源码用法限制，现只有测试调用可执行路径；接受为源码fixture非目标，但正式发布前必须给带SQL的审签构建包/显式runner及空库演练，不得当部署路径完成。|
|lockfile/安装脚本|完整JSON比较：新增固定pg8.16.3、drizzle0.44.7、types/pg8.15.5及依赖；既有包仅3处dev→devOptional，无既有版本/integrity变化。package scripts未变；新增包无hasInstallScript新增。ignore-scripts是安装命令策略，不是仓库脚本修复；旧原生依赖故障仍在。install-all:7报20漏洞，缺基线归因，不把数量全归新PG依赖，后续需审计。|

## 日志核对与未完成范围

- logs/pg-test-final.txt:11-19：10 passed，测试4.211s，总7.31s，并发用例2.701s；不是本review新跑。reconciliation.txt:3明确foundation_final/127.0.0.1:55439，:8-9余额30/17、20/3与ledger/active相符；:14迁移checksum实测相符。
- logs/typecheck-complete.txt:2-15依次root→shared build→server→web，没有诊断，支持最终通过报告；日志未自带exit0签名，退出码仍是实施报告记录，未声称独立重跑。根typecheck确会build shared，故本review未执行。
- regression日志核对15失败及code1，保持G1。PG两次同10测试不能计为20种独立覆盖。未知legacy语义、真实退货、同shop跨org映射负例、断线提交恢复、每个审计表不可变等没有充分专项测试证据。
- 搜索apps TypeScript中的pg-foundation/InventoryRepository/importSynthetic只命中新目录；tracked源码/配置变更没有旧入口接线。旧业务仍SQLite；没有默认启用PG或启动自动DDL。
- 真实生产适配、人工product/color/item三层及图片/覆盖/设置白名单、采购供应商与订单闭包、BOM与有效期、真实source治理、outbox投递、角色授权、备份PITR、切换回退均未完成。报告27-37行总体诚实，不能因“纵向切片”称P2/P3/P4全部验收，更不能默认为P5/P6完成。

## 后续再审条件

先处理H1/H2/M1/M2并新增针对性证据；另获授权解决G1。继续保留生产门禁，不扩充本轮权限，不用退货冒充legacy撤销。下一轮重新封存全部tracked+untracked文件哈希与diff，再独立审查。当前仅认可已观察到的合成阶段成果，不给予通过结论。
