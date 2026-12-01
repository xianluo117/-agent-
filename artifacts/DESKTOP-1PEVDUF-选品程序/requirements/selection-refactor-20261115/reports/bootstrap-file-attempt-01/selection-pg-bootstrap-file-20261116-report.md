# selection-pg-bootstrap-file-20261116 attempt-01

requirement_id selection-refactor-20261115；worktree D:\Code\xuanping-worktrees\selection-refactor-20261115；branch refactor/selection-refactor-20261115；HEAD d1ba56de982677c89e6f663ddb73643f85cfa91b。

## 结果概览

本轮接受A批准的一次性--pwfile FILE方案，首先执行无副作用路径/ACL前检。**现有tmp ACL允许非受信任用户读取继承子文件，未满足批准方案第2条**，因此在创建密码前停止该动作；没有initdb新退出码/新87或3证据，不能称本轮bootstrap成功或再次initdb失败。未修改ACL、未写凭据/降为trust/改token/启动方式。

按用户失败后继续独立切片要求，实现第二个业务PG表适配：autoexcel_delivery_receipts的完整get/reserve/finish/reconcile端口、独立schema迁移0003、旧语义对比及离线SQL测试，不重写网页、不做生产切换。

## 最小计划与前置检查事实

顺序：核路径普通目录/owner及现有ACL→仅读独立审查→满足才允许随机128bit独占文件/官方--pwfile initdb/finally删除→成功后live。实际在ACL环节拒绝，没有进入密码/进程阶段。

路径workspace/.test-tmp/pg-validation-20261115/tmp均Directory、owner Administrators；现有tmp继承关键ACE：
- Authenticated Users Allow，0xE0010000（GENERIC_READ/WRITE/EXECUTE/DELETE），ContainerInherit|ObjectInherit，InheritOnly。
- BUILTIN Users Allow，0xA0000000（GENERIC_READ/EXECUTE），ContainerInherit|ObjectInherit，InheritOnly。
- Everyone Deny64只是DeleteSubdirectoriesAndFiles，不拒绝读。

不是仅目录可列出，而是将要创建的文件会继承广泛读取权。证据pg-bootstrap-file-acl.json与pg-bootstrap-file-tmp-acl-readable.json；独立Agent再次Get-Acl验证flags。A授权仅“无非信任读取权才创建且不得修改ACL”，所以不能以自主验收为由忽略此条件。

新增tools/password_file_preflight.py是保守**离线ACL证据评估器**，不执行OS访问检查、不修改ACL、不生成秘密或启动进程；eligible也不授予执行。发现未知ACE/不精确布尔事实/非32位mask都拒绝。当前实测结论由真实Get-Acl与人工/独立解释共同支撑，不用假输入证明OS安全。

第一次PowerShell ACL命令因foreach管道语法错误exit1，无副作用；修正语法后前检与flags输出exit0。不是权限绕过重试。

## 第二个业务持久化切片

- selection_pipeline/pg_delivery_receipt.py
- migrations/versions/0003_delivery_receipts.py（down_revision0002）
- test_pg_delivery_receipt.py

独立selection_receipts.delivery_receipts，原9字段加instance_scope形成三元PK(instance_scope,scope,operation_id)。instance_scope不改变原scope或幂等key。

- 明确lazy bounded psycopg Core engine，constructor无DDL/env/network。
- reserve原_json序列化/256KiB限制/原key hash，atomic INSERT ON CONFLICT DO NOTHING RETURNING后READ COMMITTED SELECT，既有body/path不同拒绝；unknown重复reserve返回原回执、changed=false，不重发任何POST。
- get返回原9字段；finish保持旧无条件state/response/error更新，不偷偷改变业务状态机或声称成功不可变。
- reconcile仅DB当前unknown且path/body/key/response/error/evidence六字段IS NOT DISTINCT FROM CAS匹配才成功，保留对账方法/hash/原响应及错误，不覆盖并发变化。
- 独立0003迁移无CASCADE/自动grant，旧ReceiptStore及客户端不切换。原投影runner仍pin0001并拒绝其他revision；不误清0002/0003。

未实现本表历史快照导入导出、角色部署与真实PG两连接竞态；其他24种业务表仍缺PG切片。现在有product_numbers和回执两个adapter代码，不等于两表已经实际迁移，更不等于26表完成。

## 测试与独立审查

实施Agent7f05410d-38cf-450e-9c9b-e09da8e6a843只写回执三文件，release后主Agent加unknown测试。只读Agent d419b61b-c95d-4886-900b-b907d310f567审ACL及adapter；全部结果已收齐，无并发同文件写入。

审查修复：ACL未知ACE类型不能跳过、路径事实需exact bool、caller非str安全拒绝、mask排除bool/超32bit。回执无阻碍旧契约实现的问题；补unknown重复reserve明确不新建intent。finish后独立get存在旧有并发返回/无条件更新语义，未声称新CAS保障。

可用技能检查：本轮无浏览器、无意外ACL拒绝，现有ACL不满足安全条件是预期前置判断，不使用ACL修复技能擅改权限。未发现适用AGENTS。

真实命令：
1. 只读ACL前检：修正后exit0。
2. `tools/run_isolated_tests.py test_password_file_preflight`：初版3通过/exit0。
3. 实施Agent `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_pg_delivery_receipt test_autoexcel`：48 tests/6.696s/OK/exit0。
4. 父Agent `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_pg_delivery_receipt test_password_file_preflight`：最终12 tests/0.972s/OK/exit0。
5. 完整隔离回归：见最终补记及pg-bootstrap-file-tests-final.txt；初版全量保留pg-bootstrap-file-tests-full.txt。
6. git diff --check exit0。

**测试性质**：回执合同测试在合成SQLite内存库执行Core语句，同时生成PG方言SQL；覆盖旧返回/状态/序列化等价和顺序CAS变化。不是PG live，不验证真实锁等待/事务并发/权限。AlembicSQL实际离线生成，无DB。未将这些结果写成live通过。

## 清理与未覆盖

pg-bootstrap-file-cleanup.json确认本轮创建凭据文件0、匹配bootstrap-*.pw残留0、无任务postmaster.pid、55432无监听，原postgresql-x64-18仍Running。没有任务服务可停，未停止其他服务、未删除旧目录/证据、无提交推送合并/上线。

本轮未调用initdb，故不能判断正确pwfile接口下87/3是否仍致命；此前关于令牌致命性的证据限定继续有效。PG投影与product_numbers/回执live验证、真实权限/并发/rollback、PG网页验收均未完成。

## 下一精确决策

当前阻断不是密码文件授权缺失，而是批准的ACL前提不成立。A/管理员需在原任务tmp范围提供仅任务身份/SYSTEM/Administrators可读且子文件继承正确的私有ACL，或另明确授权仅此任务tmp权限收紧；本轮禁止修改所以未做。随后重新核验canonical/reparse/owner/继承、独占密码文件→官方--pwfile→finally精确删除→实际退出码诊断，保持原token不绕过。不能把Users广泛读权默认为可接受风险。

详见pg-bootstrap-file-prerequisite.md，业务切片范围见pg-delivery-receipt-slice.md。没有用关闭入口恒BLOCKED当修复；已推进业务切片和测试。

## 最终补记

最终完整隔离回归 **503 tests / 96.142s / OK / exit0**（计数含旧模块导入重复用例）。全部本轮job已收集，全部子Agent结果收齐；无服务遗留。

最终源码指纹pg-bootstrap-file-final-fingerprint.json SHA256：`478BEBE331E9F1E3299D07C748FE168799D83CC5D373BB0AE30D74F0309849BB`，覆盖全部源码/模板/tools/tests/migrations/依赖声明及未跟踪文件。证据hash见selection-pg-bootstrap-file-20261116-evidence-sha256.txt。
