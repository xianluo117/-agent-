# attempt-07 inventory-repair02 最终测试与清理

## 有效最终轮次 round5
直接命令：`node artifacts/requirements/pg-foundation-20261115/scripts/inventory-repair02-run.mjs 5`。
job pwsh-33fe5016413a4815已收集：completed，exit0；结果python=0/typecheck=0/pg=0/stop=0/fingerprint=0。

- 全目录vitest：10文件，109/109，无skip。基础40+inventory18+repair01 25+transport2+upgrade2+repair02 21+repair02-upgrade1=109。
- 分类：20纯JS边界、2本地文件测试、87真实PG suite项。PG suite包括数据库环境内输入/子进程故障测试，不声称每项都执行数据库SQL。
- Python：保留17个方法全部通过，exit0。
- root typecheck：shared build→server noEmit→web，exit0。
- 历史0001–0005继承字节核验未变，新增0006仅legacy状态可追溯视图；U01测试实际安装到0006，旧rejected批次返回legacy-0003-restricted-raw，重复迁移保持全旧值。

## 日志精确路径
均在 artifacts/requirements/pg-foundation-20261115/logs/：
- inventory-repair02-pg-5.txt / inventory-repair02-pg-5.exit.txt
- inventory-repair02-python-5.txt / inventory-repair02-python-5.exit.txt
- inventory-repair02-typecheck-5.txt / inventory-repair02-typecheck-5.exit.txt
- inventory-repair02-before-5.json / inventory-repair02-after-5.json
- inventory-repair02-owner-5.json
- inventory-repair02-stop-5.txt / inventory-repair02-stop-5.exit.txt

## 指纹绑定
前后各70条：tracked修改、apps/packages全部未跟踪实现源码（含Python/JSON/SQL/TS）、使用的固定SQLite/packet fixture及生成器/runner脚本。前后原字节相同且当前逐条再复核无变化。
两个文件SHA256均：079eca3e9322de09f6a142542406940e128027849bde5a44b67afb6f06e5318e。
Python测试自身新建的坏fixture为运行输出，不伪称测试前已存在；其生成器在前后指纹中，实际db.commit/ro断言见测试代码及日志。

## 实例归属及清理
本轮新PGDATA：evidence/inventory-repair02-pgdata-5；端口55469，127.0.0.1，owner attempt-07，启动前空闲。runner直接现有PG CLI，finally按精确此目录停止；stop日志server stopped，exit0。结束只读核查该目录postmaster.pid不存在、55469监听数0。旧round4残留postmaster.pid仍存在且未处理，不混称为本轮清理目标。不连接/停止既有服务。

## 历史失败与限制
round1 typecheck2、round3一个NULL负例定位错误均保留；修复后全回归，未放宽指定断言。round2的106仅当轮计数。round4中断没有PG exit/after/stop，完全保留，不补造；其26项部分日志不能当通过。round5是恢复授权后的完整新轮。
四项R2-A01/L01/R01/U01以当前有效测试提交独立复审，不自称review PASS。G1旧15失败继续OPEN，未重试/安装。没有执行策略改动/ps1绕过、Git提交推送合并部署或生产访问。源码/raw/数据库/受限audit均只留B，镜像仅精确白名单。
