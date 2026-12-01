# inventory-review-03 / attempt-07 独立只读复审

## 判定与空间键

**阶段：NOT_ACCEPTED，不能据109项通过关闭全部D1–D4。** 四项HIGH中，R2-L01、R2-U01关闭；R2-A01、R2-R01原缺陷已实质修复，但相关新失败语义/所有权缺陷仍阻断完整关闭。S04关闭；S03/S06部分完成、仍开放。不是以生产非目标否定本阶段：阻断只涉及本次新增审计和清理代码。整体G1继续OPEN，生产源适配、实际业务接入和总目标均未完成。

独立实测完整空间键：host `DESKTOP-1PEVDUF`；project `temu自店铺ERP系统`（任务约定）；cwd `D:\Code\temuproductanlay-pg-foundation-20261115`；requirement `pg-foundation-20261115`；task `pgexec-20261115-next`；implementation attempt `attempt-07`；review `inventory-review-03`；branch `req/pg-foundation-20261115`；HEAD `dd1ca17d55643718161143865fdda061a3645a30`。HEAD是基线，不是实现提交。

读取repair02-report/tests/recovery-01/manifest、review02正式四HIGH及接受要求、当前修改实现和新增测试。未发现AGENTS.md；本会话browser/ACL及本地前端modal skill均不匹配只读源码审查，未运行对应技能操作。未启动其他Agent、未执行项目源码/测试/数据库连接/构建/安装/策略修改/Bypass/commit；仅Node内联只读Git和字节/JSON核查。唯一新写为本报告及配套JSON。没有复制秘密原串、raw内容、全进程命令行。

## 1. 独立全diff及保全

- manifest原字节SHA256：`3ddf5dd6361fdf31989f1951bde433e83b679f8262419aee4de3e7ca1c3a95a2`，与用户指定一致。
- Git status：2 tracked修改（apps/server/package.json、package-lock.json），untracked源码目录与artifacts。独立枚举所有tracked修改及apps/packages全部untracked源码，集合为35，含Python/JSON/SQL/TS；35/35原字节hash匹配manifest。
- 从 `git diff --binary HEAD` 原始stdout加排序的各untracked `git diff --no-index --binary /dev/null <path>` 原始stdout重新构建，而非仅hash现成patch：`e762420425d983a7ae017a68b9b7ebe8358ebb24cea2132f88113b8e29ce0ced`。
- artifacts不属于该源码diff，这是明确算法边界，不将海量PGDATA/历史日志列为源码；固定fixture/脚本另由70条指纹检查。
- `inventory-repair02-inherited` 31/31与attempt06 manifest匹配。当前其中7项改变：extract/import/lifecycle/ndjson/offline/repair.test/migrate；其余24未变，新增audit、repair02.test、repair02-upgrade.test、0006四文件。
- 旧0001–0005全部原字节保持，hash逐项在JSON。新增0006不修改旧表/数据，只读状态视图。

## 2. 正式四HIGH逐项接受情况

下文P为 `apps/server/src/pg-foundation/`，A为 `artifacts/requirements/pg-foundation-20261115/scripts/`，L为同需求logs目录。

### R2-A01 HIGH — PARTIAL / OPEN（原输入失败审计已修，新终态失败语义未闭合）

有效修复：P/inventory-import.ts:30–36把parse/approval/digest置于audited包装内；P/inventory-audit.ts:5–6,19–29使用编译固定任务上下文，不信任approval org为审计授权，独占文件+fsync保存started/terminal，仅输入hash、固定失败码/SQLSTATE，不复制错误message。库存DB回滚不再删独立文件审计。

接受证据：P/inventory-repair02.test.ts:20–27明确ZodError、INPUT_SCHEMA、INPUT_DIGEST、P0002/DATABASE_P0002；21派生表均零；:28–30语义拒绝有SEMANTIC_REJECTION，:34变审核有CHANGED_INPUT。L/inventory-repair02-pg-5.txt:23–34对应21测试通过。摘要方式满足此前“摘要/受限payload”二选一要求，不要求所有任意非法输入原文永久保存，避免额外泄密。

**未关闭原因R3-A01（HIGH，实质新缺陷）：** audit.ts:28的`operation()`包含已提交的DB事务（repository.ts:26先COMMIT再返回）。随后终态auditEvent若因磁盘满/权限/IO失败，落入:29，写failed并throw；若第二次写成功，会将**实际已提交库存**记录为failed；若第二次也失败，则只有started且调用者仍获失败。offline.ts:37已返回发布结果前，:40–42清理或清理审计也可能失败覆盖成功。库存事务原子性没坏，但API/审计的“失败”不能被当作零库存事实。当前P0002测试只覆盖COMMIT前错误，完全没有终态审计/清理在COMMIT后的故障。

**最小修复/acceptance：**明确区分operation失败、operation已提交但审计/清理降级、提交结果未知；已提交不能记录为publication failed或给出可被解释为未发布的普通错误。可使用事务内完成事实/outbox配合独立attempt、或显式已提交结果与可重试修复状态；保留原始主错误，不让审计写失败覆盖它。增加可控审计IO故障：开始写失败应零库存，DB P0002+审计失败应保留主错/可恢复状态，COMMIT后终态写失败及cleanup失败应证明库存仅一次、重试no-op、结果明确已提交或待确认而非零库存拒绝。

### R2-L01 HIGH — CLOSED（本批准合成关系范围）

P/inventory-lifecycle.ts:7–15增加pk=id、NULL/type/NUL及必要身份验证。P/inventory-import.ts:73–82校验原id/code及manual SKU父SKC；:89–102校验spec SKU↔SKC、SKC祖先SPU/shop与审核identity、同SPU/shop下manual color/cell对应一致；:95–99保留不同SPU合法共享cell，不将全部spec错误绑到首个SPU。

A/inventory-repair02-lifecycle-fixtures.py:5–19七份真实固定schema SQLite，:18显式commit，:19重开ro+query_only核已持久SKC引用；生成器并未通过任意异常算通过。P/inventory-repair02.test.ts:28–32分别要求lifecycle-cross-parent/cross-scope/raw-identity及pk/NULL错误；:30指定rejected后21派生表零；:33两direct SPU同cell共享一个item，旧MAX/0 opening和ledger断言仍保留。原100/900重抓测试继续在L/pg-5:91–92通过。不是生产同源delta更新，不作该外推。

覆盖限制：四份错误主例集中spec链；没有穷尽所有manual cell/color组合，但所要求漏校验分支已有明确代码和指定负例，未发现本轮足以继续阻断L01的确定错误。raw为NULL时不猜测身份，仍靠显式审核三态。

### R2-R01 HIGH — PARTIAL / OPEN（明文遗留已修，所有权清理不完整）

P/inventory-offline.ts:15–16明确Python输出`-`，stdout maxBuffer32MiB/15秒；E=inventory-extract.py:136–143支持stdout且不混入完成文字。offline:29–43从exclusive-create到extract/seal/parse/publication均在try/finally；磁盘transport只写随机owner，NDJSON走内存，再AES-GCM seal，包括nonzero/timeout部分stdout。原“异常提前退出留明文NDJSON”路径已经修复。

P/inventory-repair02.test.ts:35–55八种故障：nonzero/timeout真实子进程写部分stdout后exit7或超时；schema、vault、existing、cleanup、overlap、link均指定错误。existing预置文件不变，link父边界拒绝；密文不含明文片段。旧transport.test错误actor/key仍保留。资源extractor根边界检查未改，未发现新穿越实证。直接手工调用extractor的文件输出模式仍属受限B-local低层工具，不把“driver无明文落盘”夸大为所有CLI模式不写raw。

**未关闭原因R3-R01（MEDIUM，实质所有权缺陷）：** offline.ts:31写owner并仅保存stat；:41删除前只比ino/dev/size，**没有检查owner内容或mtime**。同一路径原地改写成相同长度（UUID为36字节）仍满足全部判断，将被unlink。现:39测试将标记改成不同长度，恰好触发size变化，没有证明同长度所有权变更安全。该缺陷不意味已发生资源删除，但不满足“身份不符不删”的明确接受标准，不能用当前测试称所有ownership变化均安全。handle.close后lstat/unlink还存在路径替换时隙；在无并行写者的任务假设下不夸大为任意OS对手攻击认证。

**最小修复/acceptance：**删除前核精确owner nonce与已持有句柄/路径身份，考虑mtime及父目录身份，只有确属本次文件才删除；变化时保留并记CLEANUP_FAILED，不删除既有资源。加同inode同size内容改写、路径替换/已有资源、相同尺寸不同标记测试。cleanup失败还必须遵守R3-A01的已提交结果语义，而非覆盖发布成功。不要通过更宽权限或Bypass“修复”。

### R2-U01 HIGH — CLOSED

P/inventory-repair02-upgrade.test.ts是真实分步非空升级，不是空库一次装完：
1. :14安装到0003；:15 seed实际item/balance/opening/ledger等；:16–23创建published和rejected批次、原raw、product/color/cell、spu/relation/map及显式legacy reader；:24捕获16表全旧列并验证raw UPDATE/DELETE拒绝。
2. :26对0004尾部注入22012；:27核全部捕获数据相等、restricted schema/typed_map无残留、raw ACL完全恢复、raw trigger启用及真实UPDATE/DELETE拒绝；:28成功0004后旧数据不变。
3. :29确实先写非空0004 attempt_row/typed_map，再:30捕获18表；:32对0005注入22012；:33证明旧表相等、provenance与redact函数不存在、summary view恢复、raw/attempt immutable保持。
4. :34成功0005，:35创建非空provenance并:36实测UPDATE/DELETE拒绝；:37应用0006、捕获和重跑迁移数据不变；:39 legacy显式授权可审旧raw但不能读restricted attempt（42501）；:40再验证immutable。

L/pg-5:50–51实际该测试通过。旧inventory-upgrade.test对基础18表和0003失败的证据亦保留，不用本次少表capture替代既有更广基础断言。JSONB全列值比对保全内部原文本/type，不伪称恢复JSONB存储字节序列化。

0006 `migrations/0006_inventory_legacy_status.sql:1–8`只CREATE VIEW；按provenance是否存在区分reviewed-provenance/legacy-0003-restricted-raw，并展示raw_rows/typed_rows，不回填虚构旧证据/目标。:38验证旧rejected仍为legacy状态。该标签证明记录存在，不独立认证批准合法或所有目标完整；不作为新的发布授权。此迁移没有修改raw/账本/触发器的语句，结合实际升级前后与幂等证据可接受。没有新增0006故障注入，不将其宣称为每DDL语句故障穷尽。

## 3. 历史finding与范围项总表

|ID|本轮状态/acceptance依据|
|---|---|
|IR01-B01|保持CLOSED。固定registry/schema.ts未变；全对象/真实DDL/hash负测在repair25及Python17继续通过。支持两固定CREATE-era家族，不外推任意现场schema。|
|IR01-B02|保持CLOSED。I:121–125 ordinal原行与去重raw；duplicate-pk指定拒绝回归保留。更广审计见R3-A01。|
|IR01-B03|保持CLOSED。I:109,116–118业务tuple/internal id双判重及既有身份检查保留；指定身份冲突测试通过。|
|IR01-B04|保持CLOSED。E:78–81原SQL列归一化及非TEXT拒绝不变；Python已commit BLOB负例通过。|
|IR01-B05|保持CLOSED。inventory_resources.py:22–52未变，完整受限PNG及CRC/截断/尺寸/必需chunk负测通过。|
|IR01-B06|保持CLOSED。inventory_resources.py:8–21和E:47–48,105–127先stat有界IO/资源最终复查未变；limit/deadline回归通过。|
|IR01-S01|保持CLOSED。I:105–109、145–147冻结颜色unknown与explicitClear/unbound路径保留，测试L/pg-5:85,90。|
|IR01-S02|保持CLOSED。0004/0005/投影代码未变，typed FK、图片排序、原字段投影回归通过；旧raw状态由0006明确，未假装回填。|
|IR01-S03|PARTIAL/OPEN。受限DB、普通role42501、vault、内存传输有效；独立审计/失败清理需R3-A01/R01闭合。|
|IR01-S04|CLOSED。R2-L01接受，白名单父链/重抓/未完业务拒绝有效；不支持订单采购迁入是批准边界，不是本轮新增缺失。|
|IR01-S05|保持CLOSED。projections.ts:14–32未变，2*MAX分层精确与旧MAX/0测试通过；多color/product分组隔离仍非实测穷尽。|
|IR01-S06|PARTIAL/OPEN。真实非空升级U01关闭，有界NDJSON有效；cleanup与发布终态语义需上述新缺陷修复。不是要求生产delta。|
|IR01-C01|本轮纠正保持有效，历史偏差保留。runner无ps1/Bypass/Set-ExecutionPolicy；无历史基线不能宣称从未改策略。|
|R2-A01 / R2-R01|PARTIAL/OPEN，新增R3-A01 HIGH、R3-R01 MEDIUM有具体源码路径和接受要求。|
|R2-L01 / R2-U01|CLOSED，以上独立证据确认，不依据自审表关闭。|
|G1|OPEN，未安装/重试旧SQLite回归；阶段状态与整项目状态区分。|

## 4. 最终测试绑定与中断轮判定

L/inventory-repair02-before-5.json与after-5.json独立原字节hash均为 `079eca3e9322de09f6a142542406940e128027849bde5a44b67afb6f06e5318e`；各70条，文件逐字节相同；逐条重读当前文件，70/70一致，无缺失/变化。A/fingerprint.mjs:4–10枚举tracked修改、apps/packages未跟踪源码及固定fixture/脚本；A/run.mjs:16和:27分别在测试前后写指纹并比较。不是mtime推断。生成器/runner和新输出fixture边界见实现测试报告，Python坏fixture是运行输出，不冒充测试前固定输入。

有效命令证据：`node artifacts/requirements/pg-foundation-20261115/scripts/inventory-repair02-run.mjs 5`（本review仅读，不重跑）。内部直接Python -B、cmd npm.cmd、PG CLI、本地vitest。

- L/pg-5:107–110：10文件109/109；源码计数40+18+25+2+2+21+1=109，即87 PG suite+20纯JS+2文件；PG suite含输入/子进程故障测试，不宣称每项都写SQL。
- L/python-5:1–22：17方法全ok；L/typecheck-5:2–15 shared/server/web完整；pg/python/typecheck/stop的exit文件均0。
- L/stop-5:1–2 server stopped，round5 postmaster.pid当前不存在；本review未连接/停止实例或扫描全机进程。
- round4 L/pg-4仅22行，boundary20+transport2+upgrade4=26部分打印；独立核pg-4.exit、after-4、stop-4及stop-4.exit均不存在。**不是通过，不补造，不用round5 stop冒充round4正常清理。** recovery-01:23–46对残留PID/未知退出原因的限制继续有效。
- round3 NULL负例先因whitelist拒绝的失败记录不抹去；当前repair02.test:32按table定位SKU，指定lifecycle-type未放宽。

证据限制：audit测试通过共享目录`audits().some(...)`查询历史hash，没有逐本次attemptId隔离；相同输入可能匹配前轮记录，因此运行成功不足以独立证明每次terminal文件新写。代码正常路径确会写，但补R3-A01故障测试时应按此次ID/前后文件集合断言started和终态，避免历史通过掩盖退化。此前同对象集错constraint、分组隔离等未穷尽项继续如实标注，不额外重开已经有效关闭的实现项。

## 5. 最小后续与停止

只需围绕R3-A01（提交结果与审计/清理故障分层）和R3-R01（精确所有权nonce）修复并加指定故障断言，保留四项原修复和已有109/Python17/typecheck回归及前后指纹。不得用预先选中的子集自称完整D1–D4通过，不必扩大到生产源/实际订单采购/通用schema。保持0001–0006已封存迁移不可重写。

本轮只写review报告/JSON；末尾再次重核35源码hash、HEAD/branch及完整diff、manifest与70条固定指纹；结果写配套JSON。报告hash由JSON及最终回复给出，避免自引用。审查结束停止，无源码修复/策略改动/commit。
