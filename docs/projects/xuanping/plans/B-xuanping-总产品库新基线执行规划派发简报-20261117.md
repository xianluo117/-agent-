# B端选品程序总产品库新基线执行规划派发简报

- 日期：2026-11-17（Asia/Shanghai）
- 目标机：B-PC / DESKTOP-1PEVDUF；SSH Alias：b-pc；Harness：headless
- 项目：选品程序
- 当前基线工作区：`D:\Code\xuanping`
- 当前基线提交：`4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4`
- 新目标工作区：由B在目标机创建并核实 `D:\Code\xuanping-worktrees\catalog-20261117`
- 新分支建议：`catalog/catalog-20261117`（若已存在冲突，B停止并报告，不覆盖）
- requirement_id：`catalog-20261116`
- task_id：`catalog-20261117-baseline-execution-plan`
- attempt_id：`attempt-01`

## 任务阶段

本轮是**新main基线后的执行规划与首个可执行切片判定**。B必须先读取当前项目、已交付规划、Git状态、依赖、测试入口和旧worktree归属；确认新worktree从main `4d1c6bcf...`创建，不能把旧untracked成果、报告、参考工程或数据库误当作已提交基线。先写目标机-项目-目标简述格式的规划文件 `plan/B-PC-选品程序-总产品库新基线执行规划-20261117.md`，未完成规划和待决策清单前不修改业务代码、配置、数据库或服务。

旧总库规划仍是设计输入，不是实现验收；旧成果集成已完成且main最终HEAD为依赖提交。旧worktree `D:\Code\xuanping-worktrees\selection-refactor-20261115` 保留，不重置、不清理、不复用为本轮写入目录。

## 必须核实

1. B端自行核实main HEAD、分支、工作区、旧worktree、未跟踪文件、依赖、测试runner和真实入口，所有结论附命令/文件证据。
2. 将已确认范围与待用户/产品/技术决定分开：店雷达输入合同、PG事实源、Redis任务层、真实Web、硬筛评分30/25/20/15/10、pending_confirmation人工门禁、顾问默认零调用、autoimage角色/版本/hash、外部AutoExcel Agent+MCP、滑档未决策略等继续保留；解析库/Redis客户端/顾问库/资产存储等待确认项不得擅自选定。
3. 设计整体依赖图与最小纵向切片，优先识别不需要新增业务或技术选型、能在新worktree内独立实现和验证的切片；若任何实现会改变待决策语义，列为阻塞并暂停。
4. 分析新worktree对旧未提交成果的关系，给出白名单迁入或仅从已合入main复用的证据；不得复制dirty成果。
5. 输出测试/独立只读审查/A验收/提交/本地合并/回归/回滚步骤，并明确真实PG、外部接口、浏览器验收边界。
6. 如发现可直接实现的首片，给出单独实现任务合同（路径白名单、验收标准、命令、回滚）；本轮仍先停在规划，等A审查和必要用户决策后再实施。

## 约束

- A只负责飞书登记、原生SSH探针、启动/续接Harness、scp报告与验收；不代读B源码/Git/DB/服务。
- 首次B会话必须返回真实session_id；记录SSH、远程进程、Agent、业务验收四种状态。
- 不push、不deploy、不迁移业务库、不写生产；不读取凭据、密钥、外部用户数据。
- 报告同步到A镜像：`artifacts/DESKTOP-1PEVDUF-选品程序/requirements/catalog-20261116/reports/catalog-20261117/`，只同步规划/审查/脱敏日志/manifest/hash，不同步源码/env/DB。
- 完成规划和独立只读审查后退出，等待A审查和用户确认，不自行提交或合并。
