# 独立复审 round2 / attempt-review-02

requirement=pg-foundation-20261115；task=pgexec-20261115；审查对象attempt-03 / repair-round1。

## 双层结论

- **阶段切片：代码修复方向认可，但修复交付验收 REQUEST_CHANGES。** H1/H2/M1原代码问题关闭；M2新schema约束代码修复认可，但非空升级验证未完成，保持部分开放。新增R2-U1（high，迁移验证缺口）及R2-T1（medium，输入边界覆盖缺口）。本轮没有确认新的会错误扣库/超卖的受控业务路径bug；不把证据缺口冒称已复现数据损坏。
- **整项目验收：NOT_ACCEPTED / G1 OPEN。** 旧SQLite15失败未重跑、未解除；PG16通过不能抵消。已知全量非目标不重复列为新bug，也不默认为完成。

## 独立核验及权限边界

reviewed_commit=dd1ca17d55643718161143865fdda061a3645a30，实测HEAD，**不是实现提交**；implementation_commit=null。
reviewed_diff_sha256=873c7e7511f14bc0d4567450666cc4a5aa35449489a97779aacbd9c3961dc81b。
manifest SHA256=ebab3b5e7d28a02b294440e57fb9d9367930e46bb5e9e960d5f01433018de7ee。

独立用git diff --name-only HEAD与git ls-files --others --exclude-standard apps/server/src/pg-foundation取文件集（2 tracked+10 untracked），与manifest完整12项相等；每文件原始字节SHA256均一致。并非只核验报告中的patch：用Node获取git diff --binary HEAD原始stdout Buffer，再按JS sort排序未跟踪源码，对每个执行git diff --no-index --binary /dev/null <path>（exit1为预期有差异），原始Buffer按序拼接后SHA256，不归一化、不含artifacts。重算值、指定值、保存patch原始字节hash完全一致。

全文读本轮8个新增/修改文件及0001/schema/server package；lockfile全JSON解析比较HEAD，结合round1完整diff审查和相同字节hash：没有本轮新依赖/安装脚本变化，既有包version/integrity无改变。0001、schema.ts、server package与lockfile均与round1字节一致。0001 SHA256仍043e48e071c9d39fc87b2c6702b905923e7c8ad050658bb3bc68989f2cb1a700。0002为新迁移，未重写历史。

已读取repair-round1-report、test-repair-round1、status-repair-round1与manifest。沿用前轮已读取的正式273行规划及项目约定。当前skills browser/ACL均不匹配，没有浏览器任务或权限异常，未加载无关skill。未启动Agent、未共享写会话；没有执行源码、测试、安装、构建、数据库连接/写库；仅写review-round2.md与review-round2.json。只读Node用于Git/文件字节哈希、锁文件JSON比较及非UTF8退出码证据解码，不执行业务模块。

## 原finding逐项复核

|ID|代码结论|证据/范围|
|---|---|---|
|H1|**原bug关闭；专项边界证据另见R2-T1**|validation.ts:6-25 strictObject、真boolean、字符串整数、actor/evidence/approval；import.ts:12及repository.ts:39在取client前parse；quantity helper:15另加typeof。缺unbound/null/字符串false不会再默认direct。repair.test.ts:18-42覆盖前轮主要反例，spy无connect。|
|H2|**关闭（当前受控合成命令路径）**|repository.ts:70-78 event→command_fact→balance/ledger→outbox同client同事务；0002:23-47不可变fact、复合kind/source/余额FK与延迟必须有fact约束。事实保存数量、actor、evidence_hash、审批actor/hash、完整validated command；confirm有legacy_id，ship/release有reservation_id。0002:48-53按legacy来源重建数量。|
|M1|**关闭**|client-lifecycle.ts:10-25外层finally总是release(true)；migrate.ts:38-53保留主错误，回滚、审计、unlock清理错误附加；repository.ts:27同样保留主错。故障测试真实断连、pool计数归零、后续查询/迁移成功、timeout恢复默认。|
|M2|**约束代码修复；升级验收部分开放**|0002:7-19 run补org、opening补snapshot，复合(org,snapshot,run)及legacy同snapshot opening FK；repair.test.ts:70-85明确23503负例，日志也对应具体FK。现有行回填、触发器恢复及事务失败回滚未实测，见R2-U1。|
|G1|**OPEN，blocker级整项目验收闸门**|本轮未跑旧回归；旧logs/regression.txt:403-404为2 files/15 failed。当前Node/依赖环境问题并非PG16可证明已解决。|

### H2语义进一步核对

repair.test.ts:44-68覆盖同余额legacy-a/b、部分confirm及同key重放只一事实、reverse审批actor、source强关联、控制量清零后从view重建、ship reservation引用、不允许UPDATE事实、无fact事件提交拒绝。reconcile-repair-round1.txt:8-19显示a confirmed3/reversed0，b confirmed1/reversed1及6条fact，数量重建与控制量相符。

foundation.test.ts:72-80同时断言confirm ledger总数不变及完整balance(onHand/reserved/version)不变。repository.ts:65,76-77只有非零delta才改余额/账本；confirm仍有event+fact+outbox。审批hash已写入列及JSON，测试目前仅专门断言approval_actor，源码/DDL支持hash但没有逐字段核对hash和完整command的专项断言；建议补强，不否认原丢信息bug已修复。事实列与JSON/hash由受控repository一致写入，不将其夸大为任意旁路DML下自动验证全部语义。

legacy真实发货后退回仍没有return_received。confirm消耗的量不能再次作为未发reverse数量，这是正确边界；没有放宽原上限。审批字段是合成证据，不是身份授权；报告对此诚实。

## R2-U1 / high — 新迁移缺非空基础数据升级与fail-closed回滚证据

- 位置：apps/server/src/pg-foundation/migrations/0002_review_repair.sql:1-19；foundation.test.ts:14-25；repair.test.ts:13-16；reports/test-repair-round1.md:12。
- 当前两个suite都`migrate(pool, await migrations())`一次应用0001+0002，之后才插组织/导入fixture。测试报告也明确四库都是新空库。故UPDATE run/org、UPDATE opening/snapshot处理真实旧行的路径没有被覆盖；后续带数据重复migrate只会跳过已应用0002，不算升级。
- 同样没有构造旧命令事件后首次执行0002，验证其预期fail-closed、0002不登记applied、已有数据/触发器未被破坏。日志仅有0002_failure的通用除零DDL和9999断连，不是0002升级失败演练。
- 影响：尚不能接受“可升级”的阶段修复交付；特别是临时DISABLE/ENABLE immutable_opening、复合FK回填和错误关联拒绝要用旧行验证。未证明一定失败，也没有将旧attempt02数据连接/升级当成必须操作。
- 要求：另获执行权限后在新隔离库先仅应用原0001，构造非空合法source/run/item/balance/opening（含零期初、pending、legacy与零控制量且无业务命令），再应用完整migration列表；断言所有原ID/数量/ledger/event不变，org/snapshot回填正确、不可变触发器恢复、checksum正确、重跑no-op。独立场景构造不可恢复旧命令，断言0002拒绝及全回滚；再构造错组织/快照旧关联，断言FK失败且不残留DDL/禁用trigger。不允许为测试升级修改0001或伪造历史事实。

### fail-closed诚实性

0002:3只要存在六类业务命令event即在DDL之前抛错，这是保守合理的历史门控；hash不能反解原始命令，不可编造command_fact。repair-round1-report:16明确旧attempt02库未连/未升级、历史修复需独立审签，描述诚实。**有非空基础数据≠有不可恢复命令历史**：前者应可升级并需实测，后者有意拒绝。H2新事实并没有让旧事件自动可恢复。未对任意非法旁路数据库状态承诺恢复能力。

## R2-T1 / medium — 严格数值边界缺测试覆盖

- 位置：repair.test.ts:22-39；validation.ts:2-4,16-25；repository.ts:14-16。
- 已有数量反例仅Number1、超安全整数Number、null、对象、字符串1.1；空串只用于unbound，不是quantity。没有NaN/Infinity/-Infinity、quantity空串/空白、负数字符串与Number、'0'在positive/unsigned不同路径、9223372036854775807及+1、非法item/expectedVersion边界的专项断言。
- 静态结论：z.string拒绝NaN/Infinity等Number；regex拒绝空/负值；BigInt上界refine拒绝上溢；原H1强转漏洞看起来已修复。但不能把“代码有边界”报告成“测试已覆盖边界”。regex后的BigInt refine还可能对非法字符串抛原生转换异常；当前接口仍会reject，不据此声称误写库存，但测试应保证无client且错误契约稳定。
- 要求：为snapshot/operation/item/version分别补表驱动拒绝和合法边界接受测试；有效最大值可验证纯schema，不必对有库存的余额做巨大真实操作。非法输入断言connect未调用；零值按count/opening允许、reserve/legacy拒绝。NaN/Infinity需直接传JS值，不能先JSON.stringify变null造成伪覆盖。补后才关闭专项覆盖缺口。

## 断连PID归属、日志与吞吐

- repair.test.ts:6,88-94两个pool共用127.0.0.1+同port/database；PID来自transaction自身client的pg_backend_pid，再用同实例pool pg_terminate_backend(pid)，不是硬编码OS PID。:106迁移仅终止自身pg_backend_pid。
- postgres-repair-round1.log:1-4该日志实例主PID22932、监听127.0.0.1:55440；:43-45首轮终止2292/8040，:84-86最终终止22396/15104（15104记录自终止SQL），时间与final测试17:08:42起/23.24s一致。reconcile日志:3明确repair_round1_final在55440。证据交叉支持被终止backend属于任务实例；没有发现连接既有服务的代码。测试输出未额外打印PID/PGDATA，故不夸称有独立OS全局进程鉴证。
- stop日志server stopped，postgres日志:87-93显示任务实例正常shutdown；service证据显示既有postgresql-x64-18仍Running。本review未启动/连接/终止任何实例。
- final PG日志:28-31为16 passed、总23.24s；final typecheck日志包含shared/server/web。两个.exit.txt是UTF16LE BOM，read工具误识别binary；只读字节解码均为exit=0，不是忽略异常或改文件。旧SQLite失败保持开放。
- foundation.test:64现在逐一断言82个拒绝均insufficient stock，修正前轮证据过强问题。组织锁依旧串行；新增每写销毁连接会增加建连成本，final并发用例11.632s，不能直接与旧2.701s当受控benchmark比较，但显然不是吞吐验收。报告已披露代价；不要求本轮新增性能实现。

## 结束核验与产物

本轮只输出reports/review-round2.md、evidence/review-round2.json；完成时再次读取12文件字节hash并重算完整diff，要求仍为上述值。报告hash记录到JSON，JSON自身hash在交接回复给出（不自哈希循环）。G1和迁移升级证据未过前，不将四项代码修改直接等同交付通过。
