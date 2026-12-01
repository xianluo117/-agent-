# attempt-04 / repair-round2 实施报告

host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement=pg-foundation-20261115；task=pgexec-20261115。
branch=req/pg-foundation-20261115；worktree=D:/Code/temuproductanlay-pg-foundation-20261115。
reviewed_commit=HEAD=dd1ca17d55643718161143865fdda061a3645a30，仅基线，implementation_commit=null。已读review-round2.md/json，唯一写session，无子Agent/goal。无匹配的浏览器/ACL技能任务。

## R2-U1
新增upgrade.test.ts：每场景独立新库，先仅执行0001，再直接以其真实DDL构造非空组织、source、run、id_map、两item/余额/期初（含零量）、pending reservation、legacy依据与零控制、opening及opening-reservation事件/ledger/outbox。随后首次执行0002。
合法路径逐表JSON聚合比较14表的旧列全部数据（ID、数量、关系、event/ledger时间与内容），仅排除新回填列；明确检查run组织/opening快照回填、无伪造command_fact、两版checksum、再次migrate没有新attempt且数据不变，触发器状态O及实际UPDATE被拒绝。
三个失败路径各用新库：不可恢复业务历史在DDL前拒绝；错误组织run导致复合FK失败；同组织错snapshot导致legacy来源FK失败。断言SQLSTATE/错误、旧数据完全一致、0002无applied、started/failed审计存在、新列/表/view/function/约束无残留、immutable_opening仍启用且实际阻止修改。构造坏关联只使用0001允许的run UPDATE，没有禁用trigger或删改历史绕过约束。
0001和0002均保持历史字节：
- 0001: 043e48e071c9d39fc87b2c6702b905923e7c8ad050658bb3bc68989f2cb1a700
- 0002: 3fc662a9da16137da6022aaa81d5308966d89e0225a3a8b72ad981b6b4514092
升级测试未发现需修正的迁移bug，因此不增加0003、不改历史、不删约束。旧有不可恢复业务历史依旧fail-closed，不能把合成升级证明推广为真实生产恢复。

## R2-T1 / H2
新增boundary.test.ts，18种非法原生JS值分别检查snapshot quantity、operation quantity/item/expectedVersion，含NaN/Infinity/-Infinity（直接传值，绝不JSON序列化变null）、空串/空白、负Number/字符串、Number0/1、分数/指数/前导零、MAX+1/null/undefined/object/garbage。统一断言ZodError且pool.connect为零。另验证零只允许opening/count/version，reserve/release/ship/legacy/pending/item拒绝；BIGINT_MAX字符串在schema的quantity/item/version及各事件合法、MAX+1拒绝。
validation.ts唯一行为修补：refine调用BigInt前再次检查整数regex，避免对garbage抛原生SyntaxError，保持稳定ZodError契约；合法接受范围未扩大。
repair.test.ts补reverse command_fact全部字段精确相等，包括approval actor/hash、actor/evidence、source、数量、完整command JSON，另确认event payload_hash匹配及confirm完整command。

## 故障注入边界与自审失败
故障前查询并断言host(inet_server_addr())、port、current_database、当前连接PID，日志输出FAULT_TARGET_VERIFIED/MIGRATION_FAULT_TARGET_VERIFIED。事务故障还核对controller同实例同库不同PID；迁移max1预检后复用连接，在自终止SQL内再次核验地址/端口/库/PID，否则拒绝执行。
首轮PG38通过/2失败：新预检把inet::text的127.0.0.1/32当纯地址，另预检断言失败后测试自身未finally释放导致pool.end等待超时。修复host(inet_server_addr())及预检finally release，保留首轮失败日志，在新六库最终重跑。未因失败终止任何未核验backend；未连接已有服务。

## 范围与G1
本轮只新增upgrade.test.ts、boundary.test.ts，修改validation.ts、repair.test.ts；无依赖/默认SQLite入口变化。G1仍OPEN，不安装运行时、不重跑旧回归，原15失败证据保留。真实退货、三层全量资产与未完业务适配、生产权限/审签迁移包/PITR/切换回退仍非目标，不声称完整迁移或整项目验收。

## 隔离及证据交付
专属PGDATA=data/temp/pgexec-20261115-attempt-04-repair-round2，端口55441事前空闲，仅127.0.0.1；旧实例/目录不覆盖、不删除。停止状态及最终计数见status-repair-round2.json和test-repair-round2.md。无ExecutionPolicy Bypass、策略更改、commit/push/merge/deploy。
旧current manifest独占复制到implementation-manifest-attempt-03-current-snapshot.json；新manifest记录全部tracked+新增源码14文件及diff算法，不用HEAD代替实现。源码patch与数据库仅留B，不可镜像。evidence/mirror-allowlist-repair-round2.json列允许传A的相对路径和原字节SHA256；其自身hash由最终答复提供。全部旧报告/失败日志不覆盖，当前manifest按要求更新。封存后停止写入，待独立round3。
