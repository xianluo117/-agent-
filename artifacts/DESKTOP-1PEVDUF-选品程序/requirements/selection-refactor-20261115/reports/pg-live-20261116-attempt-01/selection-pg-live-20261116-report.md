# selection-pg-live-20261116 attempt-01

requirement_id: selection-refactor-20261115

## 结果：已找到可信安装并实际尝试初始化，但未启动任务集群/live断言未执行

本轮不再下载。查到已安装PostgreSQL18.7，验证三工具有效EnterpriseDB Authenticode签名并实际运行版本命令。按用户最新授权评估兼容性，将门禁显式扩为16/18（17/19仍拒绝）。实际执行独立initdb返回exit1：Windows版不接受`--pwfile=-`作为stdin，且报告restricted-token错误87/3。没有降为trust、写明文凭据文件或绕过受限令牌；没有启动/停止其他服务。

首个失败属于编排代码对工具stdin能力的错误假设，已承认并移除该可执行路径；restricted-token报错属于必须保留的执行边界信号，不能以改环境/启动方式消除安全限制。本轮不假称完成真实PG迁移/权限/快照验证。

## 安装定位与来源信任事实

- worktree D:\Code\xuanping-worktrees\selection-refactor-20261115
- branch refactor/selection-refactor-20261115；HEAD d1ba56de982677c89e6f663ddb73643f85cfa91b。
- 注册表安装元数据Base Directory：D:\Program Files\PostgreSQL\18，Version18.7-1，Service ID postgresql-x64-18。
- 精确bin：`D:\Program Files\PostgreSQL\18\bin`。
- `postgres.exe --version`和`initdb.exe --version`均输出PostgreSQL18.7，exit0；`initdb.exe --help`exit0。
- postgres/initdb/pg_ctl签名Status均Valid；签名主体 `CN=EnterpriseDB Corporation, O=EnterpriseDB Corporation, L=Wilmington, S=Delaware, C=US`。
- postgres.exe SHA256 `4E67C961AC182A36C44A18FEFCB5548D1AD5B40B252ABB9CFA1259112D7FAF75`
- initdb.exe SHA256 `1BB6B320887E52E45D1CDF0E7DB57ADED35854992CABC31BDBA525F774708483`
- pg_ctl.exe SHA256 `5083FB9353A569AB00CEFB8BEE79F2E9B98B96AE527FDAE2FB30A2737D11AFF4`

以上为实际安装文件签名/本地hash，不是官方公布checksum；未核实原安装包下载URL/时间，不伪造来源链。只在常见位置、PATH、安装注册表定位出这一安装；没有递归扫描所有磁盘，不声称整机绝无其他安装。详细tools.json。

现有服务Running，PathName指向安装bin和`D:\Program Files\PostgreSQL\18\data`；仅读取必要归属元数据，未打开其配置/凭据/业务数据。结束仍Running。

## 目录归属与隔离

批准任务根已有普通目录（不是reparse），Owner=BUILTIN\Administrators，包含空downloads子目录。未能证明该downloads由本任务创建，因此保留不碰。预检data/log/tmp及本次marker不存在；端口55432无监听。

本次只新建log、tmp和owner-20261116.json记录任务归属；marker是在批准任务根内的非秘密文件。未覆盖已有downloads或旧reports。尝试data初始化失败，data未留下。报告授权目录reports中存证据。

编排尝试PID仅为Python进程，不是postmaster；没有任务数据库PID。未全局安装、未改Windows服务/防火墙、未接触旧实例账号/数据。

## PG18兼容性与代码改动

单写者Agent250551e2-a4ec-4da4-ab72-18e7af5b5563只修改validate_pg_live.py/test_pg_live_gate.py。安装依赖SQLAlchemy2.0.57、psycopg/psycopg-binary3.3.9、Alembic1.20.1。安装包文档SQLAlchemy PG正常支持9.6+，psycopg dialect支持同步Core；当前schema仅常规text/int/timestamptz/复合PK/FK/check/index，无PG18 PERIOD特性或反射依赖。没有静态重大不兼容证据，但**不是live兼容证明**。

版本门禁改为明确major allowlist(16,18)，注释记录20261116用户批准；测试160000/160006/180000/180007允许，15/17/19拒绝。未改旧尺码/滑档/Web/入口。

## 实际初始化命令与失败

父Agent启动：

```powershell
.\.venv\Scripts\python.exe -B tools/run_task_pg_cluster.py --approve-task selection-pg-live-20261116
```

exit1。它唯一实际执行的PG初始化命令（密码从内存经stdin，不在argv）：

```text
D:\Program Files\PostgreSQL\18\bin\initdb.exe
-D D:\Code\xuanping-worktrees\selection-refactor-20261115\.test-tmp\pg-validation-20261115\data
-U task_bootstrap --auth=scram-sha-256 --pwfile=- --encoding=UTF8 --locale=C
```

initdb exit1，日志：
- could not create restricted token: error code 87
- could not re-execute with restricted token: error code 3
- could not open file "-" for reading: No such file or directory

密码仅随机内存生成，未被initdb接受，未写文件/报告/argv；保留输出对精确密码再次脱敏。日志完整见pg-live-20261116-initdb.txt；命令exit记录见run.json。

无pg_ctl start/stop、无SQL连接、无CREATE ROLE/DB执行。不把“没有运行”写成已停止。未尝试用命名管道、明文文件、trust、PG_RESTRICT_EXEC或其他token开关/服务账户/权限扩大来绕过。

## 独立审查及后续安全修复

只读Agent b54a4be6-1a37-4d89-8d01-36f1a48ac665审查发现原新编排器缺少通用reparse/归属/启动失败停止竞争保护（现场观察目录普通，未发生重定向），建议在已知不支持安全bootstrap前禁用自动路径。

已将失败源码原样保存为**不可作为Python脚本直接运行的文本证据** `pg-live-20261116-failed-orchestrator.py.txt`，不修改原内容；当前tools/run_task_pg_cluster.py仅解析精确task参数并返回BLOCKED/exit2，先于环境读取、凭据生成、目录/进程动作。新增test_task_pg_cluster.py断言无这些副作用。复审确认门禁生效，无live成功结论。后续不能直接执行旧失败文本；须先解决安全通道/执行边界并实现完整归属保护。

所有Agent先检查AGENTS/技能；本轮无浏览器，无意外文件ACL拒绝，catalog两技能不适用。未用ACL修复技能改变token或安全边界。

## 回归命令

- Agent `.\.venv\Scripts\python.exe -m unittest test_pg_live_gate test_pg_read test_migration_audit -v`：42 tests OK/0.747s，exit0。
- 父Agent `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`：最终结果见补记，日志pg-live-20261116-tests-full.txt。
- `git diff --check`：exit0。

这些是离线/隔离测试，不以mock称live。真实迁移、约束、读角色拒写、tenant、snapshot、rollback、upgrade/downgrade重建断言均未执行；PG后端浏览器未启动。26种业务表迁移/生产切换仍未完成，保持原范围说明。

## 停止/保留与下一条件

cleanup.json实核taskDataExists=false、postmaster.pid不存在、55432无监听、已有postgresql-x64-18仍Running。没有任务cluster可停，未终止任何其他进程。保留log/tmp/marker和原downloads，未自动删目录。

已授权常规验收不重复询问；但必须先有**此Windows安装可用且获准的纯内存bootstrap输入通道，以及兼容现有受限令牌的执行条件**。当前只读到--pwfile FILE说明且实际stdin约定失败，不能靠假设继续。可由A/环境负责人在其已有合规执行通道初始化专属SCRAM空cluster并以已实现内存provider交付随机双角色凭据，或修复运行环境边界后继续；不允许Agent自行绕过token/写明文密码文件。后续仍只使用127.0.0.1:55432及任务新data，不复用现有服务。

## 最终测试/指纹补记

完整隔离回归 **471 tests / 94.445s / OK / exit0**（含旧模块导入重复用例，不是471个独立业务场景）。PG18在线断言仍未执行。独立复审收齐，未覆盖旧失败证据，无git提交/推送/合并。

最终源码指纹pg-live-20261116-final-fingerprint.json SHA256：`366233F45C8C2F44B30FB8FE6119DC0E428EAF16D3342B3F2DCA40E81E570219`，覆盖未跟踪源码/模板/tools/tests/migrations/依赖声明。全部文件hash见selection-pg-live-20261116-evidence-sha256.txt。
