# repair-round1 测试报告
host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement=pg-foundation-20261115；task=pgexec-20261115；attempt-03。

## 测试与类型检查：4次命令，exit0=4，非零=0
|运行|命令|exit|结果|日志|
|---|---|---:|---|---|
|第一次类型检查|npm.cmd run typecheck|0|shared build/server/web全部通过|logs/typecheck-repair-round1-1.txt及.exit.txt|
|第一次全部PG|npm.cmd run test -w @temu-analytics/server -- src/pg-foundation|0|2 files、16 passed、0 failed；31.64s|logs/pg-repair-round1-1.txt及.exit.txt|
|最终类型检查|npm.cmd run typecheck|0|shared build/server/web全部通过|logs/typecheck-repair-round1-final.txt及.exit.txt|
|最终全部PG|npm.cmd run test -w @temu-analytics/server -- src/pg-foundation|0|2 files、16 passed、0 failed；23.24s，测试20.16s|logs/pg-repair-round1-final.txt及.exit.txt|

PG环境：PG_FOUNDATION_TEST=synthetic-isolated、PG_FOUNDATION_PORT=55440；首轮PG_FOUNDATION_DATABASE=foundation_round1，PG_FOUNDATION_REPAIR_DATABASE=repair_round1；最终分别foundation_round1_final和repair_round1_final，均新建空库。固定host=127.0.0.1、user=foundation_test。测试开关未设置时skip，不连接默认PG。
累计32次测试通过，是16种测试跑两次，不是32种独立覆盖。旧attempt02失败未抹除。

## 覆盖
原10测试保留：迁移/checksum/session锁/DDL回滚、snapshot重试/变源拒绝、导入中断回滚、FK、双期初、幂等冲突、部分ship/release、100请求18成功且82均库存不足、100重试一次生效、T0零ledger和完整balance不变、绑定重抓、version盘点/对账。
新增6测试：初始化修复fixture；H1多组严格输入负例且连接获取为零；H2多来源部分确认与重试/审批事实/实际控制重建/常规reservation关联/不可变及缺fact拒绝；M2多组23503来源FK负例；M1真实backend断线的事务主错保留/rollback诊断/连接销毁；M1迁移真实自断线、主SQLSTATE57P01及解锁诊断、pool归零/重试/timeout不污染。

真实断线测试仅pg_terminate_backend本任务连接pid；没有终止既有服务。未覆盖网络提交应答丢失等完整恢复协议，不扩大结论。

## 工具命令
initdb/pg_ctl start task instance exit0；4次createdb均exit0；psql审计probe exit0；pg_ctl stop exit0（监听检查无占用）；hash脚本exit0；git diff --check exit0。6个本轮background jobs全部已收集exit0。未执行ExecutionPolicy Bypass。

## G1未解除
logs/node-repair-round1.txt只读盘点没有已配置Node22/24，仅26.13.1；未重建原生依赖、未重跑旧测试。旧logs/regression.txt仍15失败，better-sqlite3预编译超时和无VS的原始安装失败保留。不能将本轮非零=0理解成旧回归绿灯。

## 再验证
保持本worktree只读review；若另行获准执行，应创建新的专属PGDATA和空闲端口，用PG_FOUNDATION_PORT设置测试端口，给两个测试文件各自新的空数据库名，再运行以上完整目录测试，最后停止仅自己实例。不得直接覆盖本轮或旧轮数据。
