# repair-round2 测试报告 / attempt-04
host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement=pg-foundation-20261115；task=pgexec-20261115。

## 命令与退出计数
测试/typecheck共4次：exit0=3，exit1=1。
|命令|exit|结果|日志|
|---|---:|---|---|
|npm.cmd run typecheck（首轮）|0|shared/server/web通过|logs/typecheck-repair-round2.txt|
|npm.cmd run test -w @temu-analytics/server -- src/pg-foundation（首轮）|1|38 passed/2 failed；62.08s|logs/pg-repair-round2.txt|
|npm.cmd run typecheck（最终）|0|shared/server/web通过|logs/typecheck-repair-round2-final.txt|
|npm.cmd run test -w @temu-analytics/server -- src/pg-foundation（最终）|0|4 files，40 passed/0 failed；24.38s，测试19.50s|logs/pg-repair-round2-final.txt|
每条都有同名.exit.txt（UTF8）。累计78测试执行通过/2失败，对应40种测试两轮，不夸为80种。

PG环境PG_FOUNDATION_TEST=synthetic-isolated、PG_FOUNDATION_PORT=55441；首轮DATABASE=foundation_round2、REPAIR_DATABASE=repair_round2、UPGRADE_PREFIX=upgrade_round2；最终分别foundation_round2_final、repair_round2_final、upgrade_round2_final。升级prefix后缀valid/history/wrong_org/wrong_snapshot各为独立空库，合计12库；全部本任务新实例。

## 首轮失败及修复
两个故障测试预检把inet_server_addr()::text得到127.0.0.1/32与127.0.0.1比较，断言先于终止动作失败；迁移预检连接没finally释放，使pool.end等待超时。修正使用host(inet_server_addr())及预检finally release，不延长测试超时、不弱化断言。在全新六库复跑全部目录通过。所有原日志保留。

## R2-U1证据
upgrade.test.ts四测试：非空0001基础数据升级保持14表所有旧列值、ID/quantity/关系/event/ledger不变，run组织/opening快照回填、trigger启用、checksum及重复迁移无新attempt；旧command历史拒绝；错org和错snapshot分别23503，失败无applied/新列/表/view/function/FK残留、旧数据未变且trigger仍可阻止UPDATE。两轮均四项通过，未改0001/0002。

## R2-T1和H2证据
boundary.test.ts20测试：18种原生JS非法值跨snapshot quantity/operation quantity/item/version，全部ZodError且无connect；另零语义矩阵及MAX/MAX+1合法/非法边界。NaN/Infinity未序列化；合法MAX在纯schema验证，不执行巨量库存业务。repair.test.ts完整reverse fact逐字段及完整command、approval hash、event payload hash相等。
原foundation10、repair6仍全通过，含100并发不超卖、重放、对账、重建、FK、不可变与连接清理。

## 故障目标归属
最终日志逐条记录：127.0.0.1:55441 / repair_round2_final，事务目标PID24104、controller PID24120；迁移自终止PID4300。均来自自身连接的pg_backend_pid，终止前核验地址/端口/库/PID；迁移SQL再次检查，不匹配直接抛错。不是OS服务PID，不触及既有实例。

## 其他操作
initdb/start exit0；12次createdb成功；pg_ctl仅固定attempt04 PGDATA stop exit0，55441无监听，既有postgresql-x64-18仍Running。6个background jobs全部收集（5个exit0、1个exit1），与测试命令计数不同。git diff --check及hash脚本成功。无执行策略变更/Bypass、安装、原回归运行、commit/push/merge/deploy。
G1仍open，旧SQLite15失败不被本轮40通过抵消；仍不是生产验收。新hash/白名单见status与evidence。封存后仅只读review，重跑须另获授权并新建自己的目录/空闲端口/数据库，不覆盖保留证据。
