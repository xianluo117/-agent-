# B端选品程序旧成果集成前验收

## 路由与身份
- 机器：B-PC / DESKTOP-1PEVDUF；原生 SSH：b-pc；Harness：headless。
- 本轮工作区：D:\Code\xuanping-worktrees\selection-refactor-20261115。
- 预期现有分支：refactor/selection-refactor-20261115；由B重核。
- requirement_id：selection-refactor-20261115；task_id：selection-legacy-integration-review-20261116；attempt_id：attempt-01。
- 新目标、新工作区会话；不得复用主目录的 catalog 规划 session。

## 用户已确认的顺序
用户已确认：先整理本旧worktree已有成果，测试、独立审查、A验收后，在原需求分支提交；随后由独立串行集成流程本地合并到 D:\Code\xuanping 的 main，合并后回归，再从新基线创建总产品库需求分支/worktree/session。
本轮仅执行提交之前的整理、规划、复测、自审与独立审查，并向A交付。A验收并给出绑定文件清单和内容hash的放行后，另轮提交。当前不commit、不merge、不push、不deploy，不迁移业务库或改生产数据。
先前 catalog 规划的 S0 白名单复制新worktree建议已被用户这个顺序替代，不按旧S0先复制推进总库。

## 必经阶段与范围
1. 先读取本会话可用skill/MCP目录，匹配的skill必须完整加载；无匹配明确记录；子代理同样要求。不因目录名猜测skill已加载。
2. B自行核实Git、未提交成果和运行任务归属。先写 plan/B-PC-选品程序-旧成果集成前验收.md，列范围、步骤、测试、自审/独审、回滚和待确认项。此阶段不代做新总库功能。
3. 分类 tracked/untracked/ignored 的已有成果：每项纳入/仅保留证据/排除/待定，注明原因和需求归属。现有95项清单仅参考，不把它当完整文件集合；待定项需解决或明确阻止提交的原因。排除秘密、env、运行DB、虚拟环境、缓存、无关任务、参考ZIP/backup及只读autoimage工程，但不删除任何用户原件。不要在报告打印秘密内容。
4. 逐路径白名单清单含相对路径、size、SHA256、用途；冻结待提交内容身份，保存精确diff与摘要。禁用 git add .，本轮也不暂存或提交。主目录仅最小Git元数据读取，不写main、不清理用户规划文件。额外目录权限不代表授权改变范围。
5. 真实复跑相关与全量隔离测试，保存原始日志、命令、退出码、统计、失败修正；已有518/50只历史报告级，禁止当本轮通过。识别并报告skip/live阻塞，离线不冒充真实PG。保留现有防重复POST、权限、导出保护。可启动本任务回环地址临时演示，记录端口PID/清理结果，不终止归属不明旧进程。浏览器技能如可用则实际验收前端、筛选/详情/分页/CSV/viewer；不可用则给出明确覆盖缺口，不伪报实际浏览器。
6. 测试失败先定位；仅修复本旧成果范围内可证实缺陷，保留前后证据，重新冻结hash、重跑受影响与完整回归、重审。新框架/业务语义决定仍列两同类比较待确认，不借整理扩大需求。
7. 委派一个不参与实现的只读审查者，检查实际白名单diff/文件、测试证据、潜在秘密、遗漏依赖及提交可重现性；审查绑定manifest hash和base HEAD。修复后重新审查受影响部分。本轮不以已审规划代替代码审查。
8. 最终停止等待A验收，不自行提交；交付建议的精确提交白名单、排除清单、内容hash、base/branch、独立审查结论、测试原始日志与可迁移验收报告。报告注明哪些旧能力仅合并代码而未live、哪些仍未实现。

## 安全与交付约束
不修改DSH默认profile或系统策略，不读取账户/密钥内容；遇宿主拒绝按语义报告，不换通道绕过。不要给日常工具调用无故附加 sandbox_permissions。若需要真实权限扩大，说明具体操作并停该步骤。
只同步本轮规划/报告/脱敏日志/指纹清单到A，不同步源码/env/DB。B最终输出每份交付source_path和SHA256；A原生scp核验。报告需有 artifact_host=DESKTOP-1PEVDUF、artifact_project=选品程序、artifact_requirement_id=selection-refactor-20261115、task_id、attempt_id、session_id。新报告置 reports/legacy-integration-20261116/；不要覆盖旧报告。
本轮完成后退出，不挂起等A输入。

## catalog规划交接更正
上轮 session-fdec2426-681a-42ce-8436-2d846d2ee7d0 的飞书登记attempt-02为准，正文attempt-01为历史标记偏差。本轮独立attempt-01，不混淆两个任务。上轮三份产物已A拉取并核对SHA256；规划可作为以后总库设计输入，不代表实现验收。总库新选型待决定只阻对应新功能，不阻本旧成果复测。
