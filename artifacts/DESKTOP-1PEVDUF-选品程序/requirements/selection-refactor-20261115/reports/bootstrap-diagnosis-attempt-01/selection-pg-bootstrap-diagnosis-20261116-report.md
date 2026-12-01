# selection-pg-bootstrap-diagnosis-20261116 attempt-01

requirement_id selection-refactor-20261115；worktree D:\Code\xuanping-worktrees\selection-refactor-20261115，branch refactor/selection-refactor-20261115，base d1ba56de982677c89e6f663ddb73643f85cfa91b。

## 本轮进展（不是仅交阻塞摘要）

1. 核读完整initdb输出、失败编排源码、本机官方PG18.7手册，纠正令牌错误致命性推断；检查当前控制台能力；给出短暂凭据文件精确最小设计待A决定。
2. 实现26种表中第一份**真实业务持久化切片product_numbers**：PG事务分配器、幂等/碰撞、scope隔离、历史原值原子导入/一致导出、Alembic0002及快照比较工具。不是再加投影。
3. 独立审查修复、针对性与完整隔离回归完成；全量491 tests OK。

未重试initdb、未调整启动机制/token/ACL/权限、未读其他项目配置/凭据/数据、未启动数据库/网页或生产切换、无提交推送合并。既有网页及尺码规则未改。旧证据未覆盖。

## Bootstrap精确诊断

### 已证明的编排错误

失败源码通过subprocess.input送密码，同时argv给`--pwfile=-`。官方安装手册initdb.1（PG18.7）302-306及HTML168-170说明--pwfile=filename从文件首行读取；失败输出最后明确无法打开文件“-”。因此这是错误stdin约定，不是PG要求纯内存，不是SQLAlchemy/psycopg故障。

### restricted-token 87/3：纠正此前过度结论

日志两条token error之后仍有用户/locale/校验和初始化消息，再出现密码文件失败。**此前把两条token报错直接当成必然硬性致命根因，证据不足，本轮纠正。** 它们至少不是输出后立即终止的最后观察。但stdout/stderr合并及可能reexec结构不能证明精确调用分支/子进程权限，不能反推可安全忽略或一定fallback成功。

尝试取得官方src/bin/initdb/initdb.c、src/common/restricted_token.c、src/common/sprompt.c：本机安装无对应实现，仅官方manual；GitHub raw/HTML初次源候选被SSRF拒绝，未绕过。具体fopen/return/exit/Windows console fallback代码分支**未核实**。没有凭记忆伪造官方源码行号。完整来源与未知项在pg-bootstrap-source-diagnosis.md。

### -W与当前通道

-W是官方支持的提示选项；不是已证明在此pipe通道可用。当前无副作用isatty测量stdin/stdout/stderr均false；未获取匹配sprompt.c，不能确定是否打开console或回退stdin。未调用-W、不发送秘密、不探测token绕过。纯内存是此前安全约束，不是PG的要求。

### 下一精确决策

见pg-bootstrap-next-decision.md：优先取得可读取的匹配官方源码及可确认安全终端；如果A决定使用官方--pwfile文件方式，需单独批准一次性随机路径、独占创建、仅读现有ACL不修改、SCRAM、凭据不入argv/log/env、finally精确删除及存在性/句柄核验、不宣称SSD安全擦除。**本轮没有写凭据文件**。令牌报错仍不得通过更换启动机制/开关消除明确限制。恒BLOCKED入口只是防重复错误，不是bootstrap修复完成。

## 最小业务切片设计与实现

文件：selection_pipeline/pg_product_number.py、migrations/versions/0002_product_numbers.py、test_pg_product_number.py、tools/check_number_snapshot.py、test_number_snapshot.py。

- 建立selection_business.product_numbers事实表，不是页面投影；(scope,source_key)PK及(scope,number)UNIQUE；scope映射旧独立实例，8个旧业务字段以TEXT保留。
- 显式writer engine/required scope，constructor不连接/DDL，不自动读SQLite/配置。复用原category_initials、price_text、BEIJING，保留编号格式与日期口径。
- READ COMMITTED短事务、scoped-source稳定advisory xact lock、等锁后读原记录；同证据幂等返回原编号和时间，证据变化拒绝；最多1000候选后缀碰撞，ON CONFLICT DO NOTHING，不覆盖既有事实。
- import_rows授权输入8字段raw字符串，预检重复/类型；排序锁、任意conflict全事务回滚，不重算编号/价格/日期。最多1000行。
- export_rows单SELECT快照、上限10000，超限拒绝；是管理迁移端口非网页公开导出。
- 30秒协作预算+语句/锁/idle时限；不能中断任意Python回调，最后语句可能预算后完成，不称硬实时限制。
- check_number_snapshot检查原8字段一致性、顺序无关、重复/超限/输出已存在拒绝，仅输出差异key hash，不连接DB。
- 0002显式迁移/降级无CASCADE；降级会毁该表，**不等于业务数据回退**。任何未来切换/回退需停写导出新增编号及逐ID对账。

旧SQLite ProductNumberStore及消费者未换，原入口照旧。26种中1种有PG适配/迁移代码，25种未实现；该1种也未live验证/实际数据迁移/上线。不能把代码切片称“26表迁移完成”。详见pg-product-number-slice.md。

## 配套迁移防误清理修复

新0002加入Alembic链后，原投影live runner若仍upgrade head可能越过其所有权范围。已pin到0001_read_projection，并在downgrade前核验version表内容精确0001（降级后应空）；发现0002拒绝。增加回归，防旧投影验证误删新的业务schema。并发迁移仍要求外部独占协调。

## 子Agent与独立审查

- 56e2a8a5-6b55-4635-974d-cea07ead6d05只读诊断，仅写新诊断证据。
- 6417360e-5592-4595-8648-63ead29c3eb6独占PG业务adapter/0002/测试，release后主Agent整合。
- 40e6412f-419f-4ecb-978e-083eb641401d独立只读审查；主Agent写快照工具及runner guard，未并发同文件改动。
- 审查提出无界导入/事务预算、版本cleanup范围、快照CLI覆盖，均已处理或准确注明限制。最终无阻碍离线实现交付问题；真实PG同source并发/号码竞争/批量rollback仍待测。
- 全部子结果已收齐。所有Agent检查AGENTS/技能，无适用AGENTS；本轮无浏览器/ACL异常，catalog技能不匹配，未为了token问题加载ACL修复工具。

## 实际命令与结果

1. 控制台能力stdin脚本：exit0，isatty三项false；pg-bootstrap-console-capability.json。无密码/DB实验。
2. Agent `.venv\Scripts\python.exe -B -m unittest -v test_pg_product_number test_product_number`：19通过（16新增+3旧），exit0。
3. 父Agent `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_number_snapshot test_pg_live_gate`：22通过，exit0。
4. 父Agent `... test_pg_product_number test_product_number test_number_snapshot test_pg_live_gate test_pg_read`：55通过/2.823s，exit0。
5. 补快照CLI/重排序后完整 `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`：**491 tests / 95.029s / OK / exit0**。日志pg-bootstrap-diagnosis-tests-full.txt。含旧测试模块重复导入，不是491个独立业务场景。
6. git diff --check exit0。

PG测试为方言/实际离线Alembic上下SQL/事务mock，旧SQLite只是既有合成回归；没有一个live PG连接成功事实，不称真实并发验证。没有本轮任务服务需停止；未触碰之前log/tmp/downloads。

## 交付与指纹

最终源码指纹pg-bootstrap-diagnosis-final-fingerprint.json：
`6DC4C2BF8FAC63044A9A5EE9D0EF249812C4FA032C489776A21434F8B3115818`

覆盖未跟踪源码/模板/tools/tests/migrations/依赖声明。官方本机manual hash另存pg-bootstrap-manual-hash.json。报告及全部新证据SHA256见selection-pg-bootstrap-diagnosis-20261116-evidence-sha256.txt。当前Git精确状态另存pg-bootstrap-diagnosis-git-status.txt，无staged/commit。
