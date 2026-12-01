# 独立复审 round3 / attempt-review-03

- requirement：pg-foundation-20261115；task：pgexec-20261115；同一项目空间 D:\Code\temuproductanlay-pg-foundation-20261115。
- 对象：实施attempt-04 / repair-round2，停止写入后的14文件快照。
- **阶段切片结论：PASS（仅合成PG基础切片及本轮修复交付）。** R2-U1、R2-T1关闭，M2升级验收补齐；H1/H2/M1保持关闭。未发现本轮新增、需要阻断阶段交付的真实切片bug。
- **整项目结论：NOT_ACCEPTED。G1旧SQLite15失败继续OPEN，仍是整项目验收blocker，不构成集成/生产放行。** 既知全量非目标不重列为bug，不默认完成。
- 可交付状态：阶段审查报告/证据可交付，代码仍未提交，不等于批准merge/deploy/生产迁移。无需在本轮继续修改或重跑；审查结束停止。

## 1. 独立身份与范围核验

reviewed_commit=dd1ca17d55643718161143865fdda061a3645a30，是实测HEAD基线，**不是实现提交**；implementation_commit=null。
reviewed_diff_sha256=b1faf3f0b4c58aa5a49d1dd22baa95e9f9778a9986f3accc2643ca2e552282c7。
manifest SHA256=765cd6db86d442401b642d58e0827acfdbba1fa1ed4ba055e2d7841e6e8550de。

独立用git diff --name-only HEAD取得2个tracked文件，用git ls-files --others --exclude-standard apps/server/src/pg-foundation取得12个未跟踪源码；与manifest全14项集合相等，每项原始字节SHA256相等。Node spawnSync取得git diff --binary HEAD的原始stdout Buffer，随后按JS sort路径序拼接每个未跟踪源码git diff --no-index --binary /dev/null <path>的stdout Buffer（该命令exit1表示有差异），Buffer.concat后SHA256，不做换行/编码归一化、不含artifacts。重算结果与指定值及保存patch原字节hash一致，并非信任现成patch。

比对前轮独立审阅过的12文件快照，只有validation.ts、repair.test.ts改变，另新增boundary.test.ts、upgrade.test.ts；其余10文件完全同字节，包括package-lock.json、package.json、repository/import/migrate/client-lifecycle/schema/foundation.test和两版SQL。四个变化文件已全文审查；不变文件沿用本会话前轮全文/完整锁文件结构审查并重新核验字节；0002本轮再次全文读取。锁文件全JSON可解析，无本轮依赖/安装脚本/旧入口接线变化。

历史SQL独立核验：
- 0001：043e48e071c9d39fc87b2c6702b905923e7c8ad050658bb3bc68989f2cb1a700。
- 0002：3fc662a9da16137da6022aaa81d5308966d89e0225a3a8b72ad981b6b4514092。
均未改写，没有为了通过测试删除约束或伪造0003。

已读repair-round2-report、test-repair-round2、status、manifest及首轮/最终日志。沿用前两轮完整读取的正式规划与项目约定。当前browser/ACL skill均不匹配；无浏览器操作/意外权限拒绝。不启动其他Agent，不共享写会话，不执行源码、测试、构建、安装、数据库连接或写库操作。只读Git/字节哈希/JSON解析，唯一写入为本报告与evidence/review-round3.json。

## 2. R2-U1：关闭，合法非空升级与三失败路径已证明

关键源码：apps/server/src/pg-foundation/upgrade.test.ts:6-69。

### 合法非空0001→0002

:44明确只先执行files[0]（0001），:15-30按0001结构插入非空组织/快照/run/id_map/两item/仓/余额/期初/预留/legacy依据及零控制/event/ledger/outbox，随后:47首次执行含0002的完整列表。不是空库应用全部SQL后再插fixture。

:6-12以jsonb聚合稳定排序捕获14个表所有旧列；:48对升级后完整旧列值deep equality，仅排除两个新回填列。覆盖ID、数量、关系及已有event created_at/内容等；零期初确实有entry/event、不生成零ledger，pending有reservation/占用ledger。:49-50明确断言run组织、opening snapshot正确；:51无伪造command_fact；:52-53核对两版deployment checksum；:54-56重复migrate无新attempt、旧数据仍相等。:36-38及:67同时检查immutable_opening状态O和真实UPDATE被拒绝，不是只查trigger名字。

这证明所需“非空基础数据但无旧命令历史”的升级，不宣称任意生产表族全覆盖；14表不包含catalog/binding家族，0002不迁移它们，不构成本次R2-U1阻断。

### 三失败回滚

|场景|构造与实际失败|回滚证据|
|---|---|---|
|history|:31在0001写合法旧legacy-confirm事件，:58要求特定empty command history错误，0002:1-6在DDL前拒绝|:60-65旧数据不变、仅0001 applied、0002 started/failed、新列及关键新对象不存在，:67触发器仍工作|
|wrong-org|:33修改0001可变run指向另一组织快照，仍符合0001；0002 opening复合FK拒绝23503|同上；覆盖已回填及触发器禁用/恢复后失败的DDL事务回滚|
|wrong-snapshot|:34同组织run改另一快照；0002 legacy与opening的精确快照FK拒绝23503|同上，覆盖更后面的约束失败，旧依据/数量保持不变|

三个路径各使用新独立库，没有禁用旧immutable trigger制造坏数据。不存在“expected任意抛错因此列数错也算通过”的旧问题：两FK例要求23503，服务端日志分别明确opening复合FK、legacy精确snapshot FK；history要求特定拒绝文字。

final日志:30-46打印四库valid/history/wrong_org/wrong_snapshot的证据且4项全通过。postgres-repair-round2.log:290,352,414分别是上述拒绝及具体FK，:346,408,470是回滚后immutable拒绝。旧历史不可恢复仍fail-closed是诚实边界，不将hash反解/伪造为命令事实。测试不要求也未连接原attempt02数据库。

测试没有穷举系统目录的每个隐式索引/constraint，但已断言关键新列、table/view/function、opening新snapshot约束无残留，结合同一事务DDL实现、23503与旧数据/trigger断言，足以关闭本轮缺口，不夸大为任意故障恢复认证。

## 3. R2-T1：关闭；validation guard没有放宽输入

boundary.test.ts:10列18种原生JS非法值：NaN、Infinity、-Infinity、空串/空格/tab、负字符串/负Number、Number0/1、小数字符串、指数、前导零、MAX+1、null、undefined、object、garbage。

:12-19每个值直接传snapshot quantity和operation quantity/item/expectedVersion，断言ZodError及pool.connect零调用。没有JSON.stringify使NaN/Infinity变null；Pool构造本身不连接数据库。:21-36另验零值允许unsigned/count/opening/version，拒绝正数量操作/item/pending/legacy；:38-47纯schema验BIGINT_MAX的精确字符串接受及MAX+1拒绝，不对库执行巨量库存命令。

validation.ts:3只新增短路regex guard后再BigInt，格式非法返回验证失败而非原生SyntaxError。前置z.string及regex不变、上界不变，故未接受Number/负数/指数/空值，也没有coerce/default。这是稳定错误类型修补，不是弱化断言。18矩阵+2语义/边界测试=20种独立测试，现有无效boolean/非字符串ID/时区测试另保留在repair suite。

## 4. H2补强及旧结论延续

repair.test.ts:51-58现精确比较reverse fact所有列及完整command JSON，包含actor/evidenceHash、approval actor/hash、reference/legacy_id、quantity、org/仓/item；confirm完整command和event payload_hash也断言。:59-67保留多依据控制量实际重建；没有仅靠显示值作结论。

repository/import/两SQL均与前轮一致；foundation.test原零ledger及完整balance不变断言仍在，legacy实际退货未冒充未发撤销；H1/H2/M1保持关闭，M2原约束代码与本轮升级证据结合后关闭。没有扩充已知全量非目标验收。

## 5. 故障预检修复与PID/实例归属

repair.test.ts:97-102，target从自身事务连接查host(inet_server_addr())、port、database、pg_backend_pid；controller核对相同地址/端口/库且不同PID，再终止target。:117-120迁移预检即使assert失败也finally release，避免测试自身pool.end挂起。:123迁移SQL再次比对host/port/database/PID，不匹配抛错，而不是随意终止backend；max1预检回池后复用自己的连接，自终止pg_backend_pid。

host(inet_server_addr())取纯地址，修的是inet文本带/32的展示差异；仍严格匹配127.0.0.1、配置端口/库及PID。未删除SQLSTATE57P01、cleanupErrors、原始主Error对象相同、pool计数归零、后续迁移/查询成功及timeout默认值断言；未延长故障用例超时。finally release改动只在测试预检；生产client-lifecycle已修复逻辑字节未变。

最终日志:9 target=24104、controller=24120，:12迁移target=4300，均127.0.0.1:55441/repair_round2_final。任务postgres日志:2主进程3796监听55441；:260-262记录24104与4300终止，4300语句内明确port55441/database/PID4300二次守卫。时间与最终测试相符，目标是本任务自己的backend而非既有服务PID。

instance-repair-round2.txt记录端口事前空闲/任务owner；任务日志:475-482确认shutdown，stop日志server stopped；service证据既有postgresql-x64-18 Running。审查未自行操作实例。

## 6. 测试口径及失败保留

- **最终40/40 = 20项真实PG测试 + 20项无数据库纯JS边界测试。** 真实PG部分为foundation10 + repair6 + upgrade4（按suite分类；repair含验证前拒绝断言，但suite使用真实库fixture）。不能称40项全是真实PG测试。
- final日志:14,23,42,47,49-52对应6+10+4+20，总24.38s、测试19.50s；同名exit文件明确exit=0。这是读取既有证据，不是review新跑。
- root typecheck最终日志完整shared build→server→web，无诊断；final.exit.txt=0。
- 首轮pg-repair-round2.txt:21-29,58-98,101-107保留38通过/2失败及exit1；错误为127.0.0.1/32严格比较失败及预检连接未finally释放造成timeout。最终未将错误吞成success，仍要求真实故障主错57P01等；新六库重跑通过。首轮38=18真实PG suite通过+20纯JS通过，2失败来自repair故障测试。
- 状态字段final_pg_passed=40是整目录runner计数，不可据字段名将其解释为40真实PG。实施test报告:23已区分boundary20，本报告明确校正口径，不作为需改源码的bug。
- G1旧SQLite15失败仍open；本轮没安装原生依赖、没跑旧回归。最终40通过与typecheck不代表原SQLite业务兼容/集成验收；不抵消G1。

## 7. Findings与可交付状态

|ID|round3状态|
|---|---|
|H1|CLOSED，严格输入代码与边界证据齐备|
|H2|CLOSED，命令事实来源/数量/审批与重建已验证|
|M1|CLOSED，连接清理与真实断连证据保留并加强归属|
|M2|CLOSED（阶段切片），非空升级与拒绝坏来源的回滚证据补齐|
|R2-U1|CLOSED|
|R2-T1|CLOSED|
|G1|OPEN / blocker（整项目验收），旧15失败未解除|

没有新增blocker/high/medium切片finding。不是预设通过：本轮对非空升级顺序、失败原因、原生输入、错误守卫及首轮失败逐项核验后关闭前轮缺口。

**交付：阶段切片PASS，报告/证据可交付；整项目NOT_ACCEPTED、生产门禁关闭。** 本结论不批准写库测试重跑、提交/合并/部署或镜像数据库/源码patch。已知全量非目标继续按既有报告管理。

结束时再次重算14文件原字节hash、HEAD及完整diff；确认与开始相同。只写本报告与evidence/review-round3.json；报告hash写入JSON，JSON自身hash在最终回复提供，无自哈希循环。完成后停止。
