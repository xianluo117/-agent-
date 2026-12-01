# B端选品程序旧成果本地串行集成回归

- 目标机：B-PC / DESKTOP-1PEVDUF；SSH Alias：b-pc；Harness：headless。
- 源需求工作区：D:\Code\xuanping-worktrees\selection-refactor-20261115；branch refactor/selection-refactor-20261115。
- 源提交：6e6b05177d015e36fae94f190c48230ad7b04917，parent d1ba56de982677c89e6f663ddb73643f85cfa91b，提交信息 selection: integrate legacy catalog read slices，精确53路径。
- 集成目标：D:\Code\xuanping main；不得推送、部署、迁移数据库或写生产数据。
- 新任务空间键：B-PC|DESKTOP-1PEVDUF|选品程序|D:\Code\xuanping|selection-legacy-local-integration-20261117|main|legacy-merge-regression。
- 必须新建独立Harness session；不得复用旧worktree验收session作为不同工作区任务。

## 任务
1. 先读取本简报和当前工作区真实 Git 状态；确认main当前HEAD、是否有未提交/未跟踪内容、是否有旧进程归属；不删除、不重置、不覆盖用户内容。
2. 在main集成工作区按当前用户专项授权，仅本地串行合并源提交6e6b05177d015e36fae94f190c48230ad7b04917；合并前记录target HEAD，确认源提交存在且内容来源清楚；禁止merge --abort以外的破坏性清理。
3. 发生冲突时停止，保存冲突路径和原因，不擅自选择业务语义；无冲突才完成本地merge并记录result commit、parent、合入路径。
4. 合并后在main运行相关回归和全量隔离回归，保存原始命令、stdout、stderr、退出码、测试统计到新报告目录 reports/legacy-local-integration-20261117/；保留真实PG/live/browser未验证边界。
5. 验证应用启动：仅在main工作区使用任务专属本机回环临时端口启动已有Web入口，记录PID/端口/启动与清理；用实际HTTP请求检查首页、列表、详情/CSV导出核心路径（若入口需要真实PG则记录明确阻断，不伪装为通过），不访问生产或外部服务。
6. 独立只读reviewer检查merge diff、测试日志、启动/HTTP证据、敏感文件和回滚点；不修改源码。生成最终报告，包含source_commit、target_before、result_commit、路径/hash、测试和未验证项。
7. 交付后停止，不继续总产品库实现；A将scp报告并核验哈希后更新飞书。不要修改源worktree，不要删除旧worktree或其untracked证据。
