# B-PC 两程序Git推送与未合并分支核查

- 用户2026-11-17 17:09明确要求Git推送并检查未合并分支；授权整理本次成果提交、相关普通合并、常规push，不部署/生产写/force-push/删除分支。
- 路由：B-PC / DESKTOP-1PEVDUF / b-pc ED 22；Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd。选品从D:\Code\xuanping-worktrees\catalog-20261117开始核实，主仓D:\Code\xuanping；生图D:\Code\imagegen-standalone。
- 总体业务目标：两个GitHub仓库保存已完成业务实现，并明确哪些其他分支尚未合入默认分支。
- 当前阶段（17:36收口）：**已完成Git目标验收**。两仓均普通推送main成功，并由B实时ls-remote核对远端OID；所有本地/远端分支无尚未合入main的独有commit。A仅回收报告日志验收，选品27份、生图11份源目标SHA256全部一致；飞书会话row56/57写后回读ok:true revision316，并修正启动登记曾将G状态/H会话ID错置的问题。选品session-33a9fda7-2014-437e-8d83-5894693d7e75 / job pwsh-e17387a3158c4273、生图session-c3a83868-ae6c-4289-9da5-6473f3e0573a / job pwsh-7195ef579e1c4bbd均turn1 completed，外层exit0已收取。Git推送完成不等于业务全量通过或上线。
- 小目标：检查writer、worktree、全本地分支及fetch后远端分支、默认分支/remote URLs/HEAD/dirty；保护未提交/未跟踪/ignored；整理相关成果、查秘密、白名单暂存核diff；提交常规合并推送并回读远端OID。
- 范围：相关本次业务及前序依赖成果纳入，普通无冲突相关分支可合并；其他未合并分支列明独有commit/是否cherry-pick等价/工作树残余，不盲目合入无关或未审成果。真实业务冲突需报告，不强推、不清理/删除/reset/stash。
- 验收：报告起始/提交/目标/远端OID、分支矩阵、排除项、测试范围；远端ls-remote与推送commit一致；提交前敏感文件扫描，不传env/凭据/数据库/虚拟环境/cache/源码备份。生图首次提交不得把整个混合目录全add。
- 离线验收即可，真实联调未执行；已知选品40专项通过、全量552 errors35 skipped54因缺fastapi/sqlalchemy/pypinyin；生图72通过。新增合并差异运行受影响测试，完整回归能运行则跑、缺依赖不扩大环境排查。不可用旧测试数字冒充新跑。
- 交付：B对应artifacts/git-push-20261117/attempt-01/REPORT.md、BRANCHES.md、命令/测试日志、SYNC-MANIFEST.json只白名单报告说明日志hash。A scp镜像核hash→飞书回写→用户汇报。
- 需求/任务：选品requirement=catalog-20261116 task=catalog-git-push-20261117；生图requirement=imagegen-standalone-20261117 task=imagegen-git-push-20261117；attempt-01。
- 下一步：本次Git任务结束，不自动继续业务改造或部署。后续若安排上线测试，先单列选品依赖/SDK兼容验证和真实联调范围；没有将这些缺口标记为已验证。

## 最终证据与分支清单

| 项目 | 推送目标与远端回读 | 整理结果 | 本轮测试边界 |
|---|---|---|---|
| 选品 | main / `835c67cb10373c9d402d3446ef29eaf6f0a3a567` | 23路径白名单提交；main快进整合catalog，前序提交一并正常推送 | main专项50项：30通过20跳过；全量安全范围527项errors35/skipped54，缺fastapi/sqlalchemy/pypinyin；两项跨生图库模块未跑，真实SDK未装 |
| 独立生图 | main / `02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf` | 34文件首次发布；master保留且与main同commit | 新跑72/72通过，44.747s，CLI help/input校验成功；模型仍fake |

- 选品local main、catalog/catalog-20261117与origin/main同835c67c；dependency-repair-20261117为4d1c6bc，落后1/独有0；refactor/selection-refactor-20261115为6e6b051，落后2/独有0。全部祖先检查成功，git cherry及独有commit列表空。
- 生图local main、master与origin/main同02ea5c3，全部独有0/patch差异空。origin/HEAD为符号引用而非额外业务分支。
- 已盘点各worktree的untracked/ignored，历史报告、备份、环境、数据库保留本地，不随merge进入main，也没有推送；不将无未合入提交等同于磁盘所有文件均已入库。
- 选品：[报告](<../../../../artifacts/DESKTOP-1PEVDUF-选品程序/requirements/catalog-20261116/git-push-attempt-01/REPORT.md>)、[分支矩阵](<../../../../artifacts/DESKTOP-1PEVDUF-选品程序/requirements/catalog-20261116/git-push-attempt-01/BRANCHES.md>)、[远端原始回读](<../../../../artifacts/DESKTOP-1PEVDUF-选品程序/requirements/catalog-20261116/git-push-attempt-01/remote-after.log>)、[同步记录](<../../../../artifacts/DESKTOP-1PEVDUF-选品程序/requirements/catalog-20261116/git-push-attempt-01/sync-record.json>)。
- 生图：[报告](<../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/git-push-attempt-01/REPORT.md>)、[分支矩阵](<../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/git-push-attempt-01/BRANCHES.md>)、[远端及分支原始回读](<../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/git-push-attempt-01/branches.log>)、[同步记录](<../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/git-push-attempt-01/sync-record.json>)。
- A验收来源为B冻结报告/日志及哈希，不是A重新执行源码测试。生图离线测试通过；选品专项离线通过但全量缺依赖未通过；两项目真实联调未执行。没有强推、删分支、部署或生产写。生图首次作者缺失失败后使用仅命令级Agent署名完成，未修改持久Git身份。工具权限字段及日志编码偏差保留在B审查报告，不作全程无偏差声明。
