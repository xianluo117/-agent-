# selection-pg-private-bootstrap-20261116 attempt-01

requirement_id selection-refactor-20261115；当前独立worktree D:\Code\xuanping-worktrees\selection-refactor-20261115；branch refactor/selection-refactor-20261115；HEAD d1ba56de982677c89e6f663ddb73643f85cfa91b。

## 结果（不混淆不同拒绝阶段）

已完成tmp路径/owner/ACL备份、最小修改设计及独立只读审查。实际唯一一次脚本调用被PowerShell系统执行策略在**加载阶段**拒绝（PSSecurityException: running scripts is disabled），**尚未执行Set-Acl**。没有换inline/icacls/ExecutionPolicy Bypass等方式重试。回读SDDL与备份完全相同，未创建秘密文件、未执行initdb或启动任务PG。

失败后继续独立业务迁移：本轮新增第三个PG业务适配`backup_receipts`，保持旧状态/unknown/JSON语义，不触碰原SQLite入口。代码/离线回归/独立审查结果见补记；不声称live通过。

## ACL前后及恢复证据

精确目标唯一为`.test-tmp\pg-validation-20261115\tmp`。Resolve-Path匹配固定路径，逐级至worktree无reparse，tmp为空，Owner=Administrators。原SDDL、当前账户SID和全ACE存pg-private-tmp-acl-before.json。

审核方案：SetAccessRuleProtection(true,true)将继承保留为显式；移除仅AU/BU Allow；保留SYSTEM/Administrators、宿主S-1-4-593715214-214688360及Everyone Deny DT等全部其他项；当前用户补原Modify+Synchronize的OI/CI继承，不赋WRITE_DAC/OWNER。owner/group不变，不遍历子树/祖先。

tools/harden_task_tmp.ps1执行前核原SDDL/身份无漂移、目录无未知文件；只有一个Set-Acl，没有fallback。独立审查33cb3793-8be4-4b77-8d97-e18c74f7990f批准静态限定范围，并要求成功后复核所有非AU/BU原ACE保留；实际被加载策略拒绝因此未进入secret阶段。

命令：`& .\tools\harden_task_tmp.ps1`，exit1，PSSecurityException/UnauthorizedAccess。这是执行策略拒绝，不是Set-Acl已运行后的AccessDenied，更不是initdb 87/3。完整拒绝文本摘要在pg-private-execution-boundary.md。

只读回读pg-private-acl-denied-readback.json：unchanged=true、protected=false、passwordFiles=0、listenerCount=0、taskPidFileExists=false。没有变更所以不需要恢复；不自动放宽隐私权限。若将来成功收紧后需恢复，pg-private-acl-plan.md给出仅Access SDDL恢复步骤及无秘密前提，未经操作不称恢复成功。

## 精确边界与后续

用户已授权tmp权限收紧，但当前宿主脚本执行机制明确拒绝。不能把授权解释为绕过运行环境安全策略。需环境负责人在其正常获准通道执行同一审查方案，或由宿主提供符合策略的执行通道；Agent不自行改策略/承载方式。

后续回读确认所有宿主拒绝项和必需SID不丢失、AU/BU读权取消，才允许已批准随机独占pwfile。当前官方--pwfile FILE动作未尝试，没有新的initdb退出码，87/3致命性仍未确定。没有以恒BLOCKED入口宣称修复。

## 本轮独立业务切片（已实现/离线已测）

实现范围：selection_pipeline/pg_backup_receipt.py、migration0004_backup_receipts、test_pg_backup_receipt.py；方法backup_receipt/start_backup/finish_backup。新增实例scope隔离，原6业务字段，start duplicate拒绝，finish保留bitable_import version1的succeeded/failed/unknown优先规则，否则按error决定，JSON兼容原Storage。无autoDDL/env/外呼，不切换旧入口。

原26种表目前已有product_numbers、autoexcel_delivery_receipts、backup_receipts三种业务adapter代码；不等于实际导入/迁移/生产验证，其他23种仍缺PG业务实现。实际PG投影和前两切片live测试亦未执行。

## 技能/单写者/安全

检查可用技能：本轮无浏览器；授权隐私加固不是意外ACL异常，未调用全局ACL修复技能。实际执行策略拒绝后不借技能绕过。未发现适用AGENTS。子Agent遵守相同边界。

ACL脚本主Agent单写；只读审查Agent不写；backup实现Agent858cd725-3308-4499-9a08-5b971dd450da仅三文件，release后审查。无新框架/全局安装/生产外呼/原服务变更，无git提交推送合并。

## 实际命令

- 原ACL备份/非reparse检查exit0；script调用exit1（未执行Set-Acl）；回读exit0。
- `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_task_tmp_acl_plan test_password_file_preflight`：5 tests OK/exit0，仅静态/离线门禁，不是ACL已生效。
- `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_pg_backup_receipt test_backup`：20 tests / 1.464s / OK / exit0（6新增+14旧）。
- 独立只读复审通过正常有效输入合同；畸形name=None等NOT NULL异常类型与旧SQLite通用duplicate ValueError不同，记录为未统一的异常边界，不静默声称全输入等价。没有live PG验证。
- 全量结果最终补记。

## 最终结果/指纹

完整隔离回归 **510 tests / 97.540s / OK / exit0**，日志pg-private-tests-full.txt（含旧模块重复导入，不是510个独立场景）。SQLite合同/PG编译测试不冒充live。全部子Agent结果已收齐，所有本轮job已完成。

最终指纹pg-private-final-fingerprint.json：`71F69310CD5E6BD87BA1C2A4960EE75A9A0CAAC608F56D9CDA7D05C7DB22B09D`，覆盖未跟踪Python/模板/迁移/tests/依赖声明及本次PowerShell脚本。

pg-private-cleanup.json确认ACL unchanged=true、secretFiles=0、55432 listener=0、任务PID文件无，原服务仍Running。未启动本任务实例，无需终止任何进程；没有恢复动作因为无ACL变更。

报告/证据hash见selection-pg-private-bootstrap-20261116-evidence-sha256.txt。旧失败证据未覆盖，全部秘密未产生/不入日志。
