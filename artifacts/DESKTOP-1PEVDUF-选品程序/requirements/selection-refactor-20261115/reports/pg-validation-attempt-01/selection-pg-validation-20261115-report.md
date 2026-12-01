# selection-pg-validation-20261115 attempt-01

requirement_id：selection-refactor-20261115

## 结论与状态分层

|层次|本轮事实|
|---|---|
|已实现|固定任务目标且默认离线的PG集成验证入口；26种业务表逻辑快照一致性/冻结回退比较工具；门禁/离线回归|
|真实运行通过|Python离线工具、门禁测试、安全plan命令、合成26表快照演练；最终完整隔离回归见末节|
|仅离线|现有PG方言/mock/Alembic离线SQL；新live入口的门禁测试不执行PG。没有用SQLite模拟PG|
|待批准/未执行|实际PG连接、在线upgrade/downgrade、约束/权限/快照/事务rollback的live断言；专属实例尚未分配|

本轮没有本任务明确可用的隔离PG实例、端口或凭据授权，未扫描其他数据库/服务、未读取秘密/其他项目配置、未启动Docker或数据库、未安装依赖/更改系统配置。没有自行选用现有实例。已完成不依赖实例的工作，提出可一次确认的具体资源方案而非泛泛“需要授权”。

## 工作区与保留项

- 工作区 D:\Code\xuanping-worktrees\selection-refactor-20261115
- 分支 refactor/selection-refactor-20261115
- HEAD/base d1ba56de982677c89e6f663ddb73643f85cfa91b
- 只写当前worktree；无git add/commit/push/merge，无权限扩大。
- 已读取上轮repair报告，未重复修改已通过web/桥；与repair-final-fingerprint对比确认web_read.py、read_web_demo.py、rules.py、size_mapping.py字节hash未变。旧入口/尺码/滑档逻辑保留。
- AGENTS：项目递归及D:\、D:\Code、worktrees祖先检查无适用文件。技能目录已检查：本轮没有浏览器动作或意外ACL拒绝，browser/ACL技能不匹配，无需调用。子Agent同样检查并报告。

## 代码交付

### tools/validate_pg_live.py（在线部分尚未运行）

默认/--plan仅输出方案，不提示密码、不建engine/连接。--execute需完整且精确：task=selection-pg-validation-20261115，host=127.0.0.1，port55432，database=selection_validation_20261115，owner/reader固定角色，confirm="destructive fresh-task-db"。

密码仅安全getpass，空密码及回显fallback拒绝，不读.env/密码文件/其他项目凭据，不输出DSN或driver错误。执行前检查PG*环境**变量名**并拒绝，不读取值；URL固定hostaddr，显式禁用SSL/GSS加密以避免本机测试误读默认证书。A须确认SCRAM-only pg_hba：禁GSS加密不等于能防恶意服务器请求GSS/SSPI认证。

待批准后将执行：
1. PG16、当前DB/双角色、NOSUPERUSER/NOCREATEDB/NOCREATEROLE/NOREPLICATION/NOBYPASSRLS、无membership、reader无CREATE/TEMP核验。
2. schema selection_read及任意schema的alembic_version必须不存在，不能接管已有部署。
3. 现有Alembic在线upgrade→合成seed→实际CHECK/NOT NULL/PK/FK SQLSTATE断言。
4. reader实际READ WRITE事务中SELECT成功、INSERT/UPDATE/DELETE/ALTER/CREATE返回42501；不能用25006只读事务拒写冒充角色权限。
5. 真实repository作用域/批次/导出；跨租户错配样本也属于allowed批次，避免批次过滤掩盖tenant错误。
6. 两个同时打开连接验证REPEATABLE READ旧快照/新事务新值及显式rollback；五表数据对比自身使用RR READ ONLY。
7. 有所有权/随机marker/精确表集合保护的downgrade→upgrade→重新seed，比较五表完整合成数据/DTO；最后删除自己拥有的schema/空version表，无CASCADE，不删DB/角色。

这证明对象仅是5表查询投影的重建一致性，不是downgrade保存历史数据，也不是26表业务回退。部分创建/marker失败或归属变化拒绝破坏性清理，须A检查专属库；必须独占空库，不能抵御恶意并发owner。

### 离线一致性/回退工具

- selection_pipeline/migration_audit.py
- tools/verify_migration_snapshot.py
- test_migration_audit.py

显式JSON逻辑快照v1，必须26种表名齐全，instance/table库存与实际表一一对应，空表明确；多实例/复合主键、完整columns、精确类型和重复key检查。输出差异key hash及摘要，不回显body/回执。输入32MiB上限，输出新文件拒绝覆盖。

原冻结body作为TEXT字符串时精确保留空格/顺序；结构化JSON比较按逻辑表示，不是原DB页/文件字节证明。bytes/decimal等tag只是导出约定，目前无实际导出器/tag解码验证。无法证明两边同时遗漏的库实例/列/行；export_completeness_verified与instance_inventory_completeness_verified明确false。

三快照相等仅表示调用者声称冻结前提下输入相等；freeze_and_no_new_writes_verified=false，production_rollback_authorized永远false。PG已有新写不能据此退回旧SQLite。旧SQLite中NULL主键异常行拒绝，不静默修复。详见pg-validation-offline-tool.md。

## 26表迁移缺口

静态grep找到27处CREATE TABLE对应26种表名，continuous_selection_intents两处属不同实例角色。**全部26种仍没有完整PG业务迁移**，不能把5张投影同名batches抵扣。逐表清单和不变量见pg-validation-26-table-scope.md。

缺失包括业务writer/直连reader迁移、完整source/rules/history/receipt、成功不可变、领取租约/fencing/代次CAS、精确outbox ack、编号稳定、unknown/付费意图不重放、旧入口保鲜投影、停写导入/逐ID对账/增量反向迁移。当前工具是验证基础，不宣称实现或迁移这些业务表。

## 独立审查与修复

- 实现Agent287bacdd-bef7-415b-9b99-68895947d027单写live入口/门禁测试/覆盖说明；主Agent单写audit工具/测试/报告。无同文件并行写，release后主Agent整合。
- 独立只读审查2c7583e7-1ecc-4d06-9cfa-0937fc0e4680已收齐初审和最终delta。
- 修复：版本bool/float误接受；26种清单完整性门禁；补多实例/复合key/schema差异样例；输出完整性未验证标识。
- 修复live门禁的ambient libpq配置继承风险：PG*名拒绝、固定SSL/GSS设置；补前置拒绝测试。
- 修复跨租户测试样例、SET READ WRITE顺序、全表快照隔离级别。
- 最终静态审查无阻碍离线交付的问题；不等于live执行授权/通过。已明确SSL-disabled loopback及SCRAM-only条件。

## 实际命令/退出码

1. `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_migration_audit test_pg_read`：初始22 passed，exit0。
2. 补审查后 `... test_migration_audit`：9 passed，exit0。
3. 最终针对性 `... test_pg_live_gate test_migration_audit test_pg_read`：**36 passed / 0.683s / exit0**（13门禁+9audit+14既有PG离线）。
4. `.\.venv\Scripts\python.exe -B tools/validate_pg_live.py --plan`：exit0，无连接/密码；pg-validation-plan-output.txt。
5. 合成26表三快照演练stdin：exit0；pg-validation-synthetic-rehearsal.json，production_rollback_authorized=false。
6. 完整隔离 `... tools/run_isolated_tests.py`：见末节与pg-validation-tests-full.txt。
7. `git diff --check`：exit0。

指纹复核首次stdin脚本把旧Windows反斜杠键按斜杠查询触发KeyError，未触发业务I/O；其PowerShell后续git命令掩盖脚本退出码返回0，不当作成功。修正路径规范化并显式传播退出码后exit0，确认已通过源码未变。

## 提交A集中确认（本轮不执行）

精确方案见 **pg-validation-instance-proposal.md**：
- PostgreSQL16系，A固定官方最新16系补丁及包hash；不自动安装。
- 独占新空库selection_validation_20261115，127.0.0.1:55432，不得复用未知/生产实例。
- 两个固定低权限角色selection_validation_owner/reader；A管理员另行配置SCRAM-only，不把管理员密码交验证工具。
- 本机非TLS/GSS加密仅测试策略；明确不适用于远程生产。
- 如需新portable cluster，唯一根目录 `.test-tmp\pg-validation-20261115\{bin,data,log,tmp}`，预算1GiB/20连接；**启动额外数据库服务尚未授权**，A可更小化为自行提供已启动专属实例。
- 工具只创建/销毁投影schema和自己的空版本表，关闭池；不CREATE/DROP DATABASE/ROLE，不改PG配置，不停现有服务。清理新cluster/目录须另批且核实绝对路径/PID。
- 完整待批准CLI已列方案；密码只交互getpass，缺安全TTY时拒绝，不改明文输入。

请A一次确认实例归属、PG补丁/端口、双角色权限/SCRAM、是否仅连接或另授新cluster生命周期及合成schema可销毁。审批前live仍为未测，不会自动执行。

## 未提交代码指纹

`reports/pg-validation-final-fingerprint.json`覆盖源码/模板/tools/tests/migrations/依赖声明，包括未跟踪文件。

SHA256：AEF59A7347ED8F5A91FD1E5B6AE3D21B445F09FEF8E1C6D3D3A80D7B362DD3C7。

报告/各证据SHA256见selection-pg-validation-20261115-evidence-sha256.txt。准确Git状态另存pg-validation-git-status.txt；本轮无staged/commit。

## 最终完整回归

**464 tests / 94.739s / OK / exit0**。无live PG测试被执行；既有test发现包含部分导入重复用例，不能表述为464个独立业务场景。完整日志pg-validation-tests-full.txt。所有本轮后台任务已完成收集；未启动任何数据库/网页服务，无本轮服务需清理。
