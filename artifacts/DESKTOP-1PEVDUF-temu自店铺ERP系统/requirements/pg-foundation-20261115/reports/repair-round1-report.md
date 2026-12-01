# attempt-03 / repair-round1 实施修复报告

host=DESKTOP-1PEVDUF；project=temu自店铺ERP系统；requirement_id=pg-foundation-20261115；task_id=pgexec-20261115。
worktree=D:/Code/temuproductanlay-pg-foundation-20261115；branch=req/pg-foundation-20261115。
reviewed_commit=HEAD=dd1ca17d55643718161143865fdda061a3645a30，**这是基线，不是实现提交**，implementation_commit=null。

已读reports/review-round1.md和evidence/review-round1.json。唯一写入session，未启动其他Agent或goal；未出现需ACL诊断情形，浏览器skill不匹配。旧正式规划与bootstrap约束继续有效。

## 逐项修复
- **H1**：新增validation.ts，Zod strictObject运行时校验，先parse再取pool client/BEGIN。snapshot递归严格校验真boolean、字符串quantity/ID、非空白作用域、带时区合法T0、证据摘要、明确legacy语义。命令校验actor/evidence/approval、整数边界与kind；bind/recrawl/read同样校验输入。无coerce/default解释unknown，quantity helper另加typeof保护。新增缺失/null/string boolean/Number/超安全整数/错误ID/时区/额外字段负例；spy证明拒绝前未获取client，真实PG事件计数不变。
- **H2**：新增不可变command_fact：验证后的完整command、数量、actor、evidence_hash、approval actor/hash、强FK reservation/legacy来源及余额归属。event复合kind FK与延迟约束触发器要求每个业务命令有fact；同事务写入，legacy-confirm仍零ledger且余额三个字段均不变。legacy_control_rebuilt视图按各依据重建confirmed/reversed；真实测试包含同余额两个依据、部分确认与重试、返还审批、控制投影清零后重建、常规ship关联reservation、事实不可改与缺fact拒绝。审批标识只代表合成事实，不是生产身份授权系统。
- **M1**：新增client-lifecycle.ts，disposableClient所有出口finally release(true)，采用专用可销毁连接，不把session timeout/advisory lock带回池。rollback和unlock错误挂到主Error.cleanupErrors，不覆盖主错误；失败审计写入失败也保留主错。真实PG终止专属测试backend，验证事务主错误对象仍相同、rollback清理错误可见；迁移自终止backend后保留57P01及unlock/rollback错误、pool totalCount/waitingCount归零，后续迁移成功且新连接timeout均0。代价：本切片每次写销毁连接，性能不定版。
- **M2**：新增0002_review_repair.sql，run补organization_id及(org,snapshot,id)唯一键/FK，opening补snapshot_id并复合引用run；legacy复合引用opening的同一snapshot/仓/item。跨org run、同org错snapshot opening、legacy错snapshot，以及command事实错余额来源全部真实PG验证23503。

## 迁移历史与自审
0001 SQL保持原hash 043e48e071c9d39fc87b2c6702b905923e7c8ad050658bb3bc68989f2cb1a700，未原地篡改已应用迁移。0002遇已存在不可恢复的旧业务命令事件会fail closed，不能从hash编造审计事实；旧attempt02数据库未升级/未连接。非空历史修复需另行审签方案。0002对来源列的回填与trigger暂时禁用/恢复仅在迁移事务内；FK无法成立整笔回滚。
自审加强原并发测试每个拒绝原因均为insufficient stock；T0确认断言完整balance不变；修正新增snapshot列后的重复opening负例，避免只因列数错误通过；新增控制量真实重建断言。最终新空库重跑16项与root typecheck均exit0。

## 文件清单
本轮相对attempt02修改：import.ts、repository.ts、migrate.ts、foundation.test.ts。
本轮新增：validation.ts、client-lifecycle.ts、repair.test.ts、migrations/0002_review_repair.sql。
相对HEAD实现共12文件：上述8文件，加保持不变的0001_foundation.sql、schema.ts、apps/server/package.json、package-lock.json。精确路径和字节hash见manifest；无旧SQLite入口接线。

## G1：仍为未通过验收闸门
只读检查PATH/Get-Command/node版本、NVM_HOME/NVM_SYMLINK/FNM_DIR以及常见已配置目录。仅发现C:/Program Files/nodejs/node.exe v26.13.1；未发现已配置Node22/24，nvm/fnm默认目录不存在。没有全盘搜寻或下载兼容Node，没有安装VS、改全局Node、修改skip。按授权边界停止环境修复；本轮未重跑已知依赖缺失的旧15项测试，旧失败日志与结论完整保留。PG/typecheck成功不能关闭G1。

## 隔离及停止
新目录data/temp/pgexec-20261115-attempt-03-repair-round1，先验55440空闲，PG18.7仅127.0.0.1。创建foundation_round1/repair_round1及最终两个空库。只终止本实例内测试自己创建的backend用于故障验证，未连接既有PG服务。最终仅pg_ctl -D本任务固定目录停止exit0，55440无监听，既有服务仍Running。旧目录/数据未删未覆盖。本轮没有ExecutionPolicy Bypass或策略变更；工具命令直接执行。

## 封存及复审
当前diff SHA256=873c7e7511f14bc0d4567450666cc4a5aa35449489a97779aacbd9c3961dc81b。
当前manifest SHA256=ebab3b5e7d28a02b294440e57fb9d9367930e46bb5e9e960d5f01433018de7ee。
算法：raw git diff --binary HEAD stdout，后接按JS sort排序的全部未跟踪新源码git diff --no-index --binary /dev/null stdout，Buffer.concat后SHA256，不归一化，不含artifacts。
更新evidence/implementation-manifest.json；保留old snapshot implementation-manifest-attempt-02.json及旧patch；另存implementation-manifest-repair-round1.json及新local-only patch。源码patch/PG数据不传A，只交报告、日志、必要脚本/hash清单。
未commit/push/merge/deploy；所有jobs收集完成。封存后停止写入供独立只读复审。H1/H2/M1/M2为实施者修复声明，待独立验证；G1保持开放，生产门禁关闭。

仍非目标：真实退货/验收入库、三层人工主档与图片/覆盖、真实SQLite及未完业务闭包、跨快照delta、BOM、生产角色授权、防旁路超级用户篡改、PITR/切换回退与正式迁移发布包；不宣称完整迁移或生产验收。
