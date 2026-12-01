# 测试执行记录

host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement=pg-foundation-20261115；task=pgexec-20261115；attempt-02。

## 测试/typecheck命令：6次，exit 0三次，非零三次
|命令|exit|计数/结果|日志|
|---|---:|---|---|
|npm.cmd run typecheck（首次）|2|本次新增fixture optional属性类型错误；修复|logs/typecheck.txt|
|PG_FOUNDATION_TEST=isolated-55439 npm.cmd run test -w @temu-analytics/server -- src/pg-foundation/foundation.test.ts|0|10 passed，首轮|logs/pg-test.txt|
|DATA_DIR=本worktree/data/temp/sqlite-regression-attempt-02 npm.cmd run test -w @temu-analytics/server -- src/inventory/y2-binding-identity-repair.test.ts src/zhihou-erp/stock-pick-performance.test.ts|1|2 files failed，15 tests failed；better_sqlite3.node缺失，伴随null.close清理错误|logs/regression.txt|
|npm.cmd run typecheck（第二次）|1|shared/server通过，web依赖未安装导致缺axios/react等；随后补装全workspace|logs/typecheck-final.txt|
|PG_FOUNDATION_TEST=isolated-55439 PG_FOUNDATION_DATABASE=foundation_final npm.cmd run test -w @temu-analytics/server -- src/pg-foundation/foundation.test.ts|0|最终空库10 passed，7.31秒（测试4.21秒）|logs/pg-test-final.txt|
|npm.cmd run typecheck（全workspace依赖后最终）|0|shared build + server + web全部通过|logs/typecheck-complete.txt|

以上测试累计20项通过（同10测试执行两次），15项失败；不是35个不同测试。未运行全量npm test/build，未宣称旧回归通过。

## 其他执行
- 固定依赖首次npm install exit1：better-sqlite3预编译下载超时，node-gyp无VS，日志install.txt（原UTF16）/install-utf8.txt。
- 固定pg/Drizzle --ignore-scripts exit0；@types/pg --ignore-scripts exit0；全workspace npm install --ignore-scripts exit0。日志install-noscripts/install-types/install-all.txt。没有系统编译工具安装。
- 首次直接调用start-isolated.ps1 exit1：脚本执行策略阻止，未执行initdb；仅进程级Bypass重试exit0。initdb/start日志保留。
- createdb foundation_final exit0；psql -X -v ON_ERROR_STOP=1 -h 127.0.0.1 -p 55439 -U foundation_test -d foundation_final -f probes/reconcile.sql exit0。
- stop-isolated.ps1 exit0；原PG服务仍Running；未连接原服务。
- git diff --check exit0；hash-implementation.mjs exit0。

## 已验证断言
事务迁移重复执行、checksum篡改、另一session部署锁、失败DDL原子回滚/续跑；固定快照幂等与变源拒绝；不同run返回原run、防双期初唯一；中途FK/唯一失败整笔回滚后重试；跨组织FK与不可变证据；direct/bundle排他门禁；库存不足reservation/event回滚；同key同payload返回原结果、异payload冲突；部分ship/release；100请求争用18可用，恰18成功，其余不足回滚；100同释放请求仅一结果；T0已扣确认零ledger，撤销审批/上限；解绑重抓不复活、人工note保留、另一SPU仍共享item；version盘点与ledger/active-reservation对账。

最终SQL对账：item1 on_hand=30,reserved=17,ledger_on_hand=30,active=17；回滚续跑item3 on_hand=20,reserved=3,ledger_on_hand=20,active=3。序列空洞是回滚后正常行为，不代表重复映射。

## 独立复验
请先只读review，不复用本分支写入。要执行时另获工作区写权限，在隔离副本安装workspace依赖；scripts/start-isolated.ps1固定任务路径且遇既有data目录拒绝，不能直接复跑覆盖保留证据。审查后换新的任务专属目录/空闲端口（测试默认固定55439），重新initdb，仅127.0.0.1，运行上述命令，最后仅停止自己的PGDATA。测试默认不设置PG_FOUNDATION_TEST时skip，不会连接默认生产PG。

仍缺真实源、全量闭包、生产角色权限、网络断线/提交后恢复、备份还原/回退、长期性能和旧回归绿灯。当前结论只能是合成PG阶段成果。
