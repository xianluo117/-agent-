# B-PC 选品程序：导入闭环差距核实与最小补齐

- 主目标：[产品库导入与并发改造](<B-xuanping-选品程序-产品库导入与并发改造.md>)。
- requirement_id：catalog-20261116。
- task_id：catalog-import-gap-20261117；attempt-02。
- 路由：B-PC / DESKTOP-1PEVDUF / ssh.exe b-pc / 192.168.1.170:22 / ED。
- 工作区：`D:\Code\xuanping-worktrees\catalog-20261117`；分支由B核实应为catalog/catalog-20261117。
- 预期基线：4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4，B须现场回读。
- 会话：session-1c6633eb-4201-4f1e-8da3-cdc0cadab143；新任务空间首次启动未带session-id。会话登记row49。

## 紧急优先级（2026-11-17 11:20）

用户已将本项目列为紧急处理名单。优先交付导入关键路径，先测核心路径和受影响高风险项；减少重复规划及无新证据的中间汇报。保持当前单一写入会话，不并发启动第二个writer。当前轮回收后立即向B派发紧急优先级和下一关键功能；Git推送、部署及生产数据操作仍分别按明确要求处理。

## 目标与终点

JSON/CSV → dry-run校验预览 → 显式入库 → 查询批次/产品。先按环节核实现有代码，在已有明确业务合同内补齐小缺口并运行回归。交付已实现/部分实现/待实现/待业务决策矩阵和下一功能增量，不重复泛化S0盘点。

## 执行范围

- B先检查分支、HEAD、status及并行写入者，保护既有成果。
- 已合入基线的内容直接复用。main和旧选品worktree只读比较，必要缺失业务源码/测试/文档可由B自行核对纳入本工作区，不要求用户逐文件审批；原始文件保留。
- 使用现有来源、字段映射、唯一键、重复导入、坏行处理合同；不擅自新定业务规则。已确认PG事实源、Redis后续任务层、dianleida_1688来源、CLI优先，不重新请求相同决策。
- 有明确合同的小型纯代码缺口直接实现并测试。测试失败在范围内修复复测。实质未决规则集中给推荐和具体选择。
- 先读技能目录并加载匹配技能；采用轻量Git流程，不为普通改动增加独立集成流程。

## 排除项

不fetch/pull/push/Git commit/merge/deploy，不碰生产、不借用ERP项目凭据或服务。不读取.env或秘密，不搬运行数据库/venv/cache，不删除原成果。不调用付费模型/图片或真实外部交付。

## 验收

- 解析/预览/入库/查询每环节有路径、命令或测试证据。
- 有效文件、缺字段、重复导入、部分坏行和查询有可复现用例与预期/实测区别。
- 回归记录准确命令、计数、结果和修复经过；离线/合成证据与真实PG/来源验收分开。
- 输出改动复用清单、HEAD、实际session_id、未决项和明确下一功能小目标。
- B报告位置：`reports/catalog-import-gap-20261117/attempt-02/REPORT.md`，附最小证据日志及SHA256SUMS.txt，返回绝对路径和SHA256供A镜像。

## 执行记录

- 用户要求继续后完成飞书workbook-info→机器→工作区→会话读取，row49登记成功。
- attempt-01远端EncodedCommand长度超限，Agent未启动；A已收集exit1。
- attempt-02以SSH stdin传任务，短EncodedCommand仅用于最小探针；hostname/whoami/cwd/DSH0.2.2-rc.1核实成功。
- attempt-02作业pwsh-3e666ae0372040f4已中止并收集exit1：B重复write工具参数错误，未获得落盘或测试成功证据。A按实时进程链验证后仅结束catalog launcher PID8084及子进程11024，复查已退出；独立生图进程保留。错误原文：Error: sandbox escalation to "workspace-write" is not strictly wider than this call's current "danger-full-access" mode；另一次为Error: invalid justification: expected a non-empty sentence。
- attempt-03已通过正确PowerShell Set-Location启动续接同一session-1c6633eb-4201-4f1e-8da3-cdc0cadab143；job=pwsh-dade16b293ad41cc。要求先验证最小任务文件写入、纠正工具字段，再完成预览源码与核心/全量回归；不重做泛规划。新报告路径reports/catalog-import-gap-20261117/attempt-03/REPORT.md。
- 路由偏差：Harness session事件cwd为C:\Users\ED；B实际执行命令显式workdir为D:\Code\xuanping-worktrees\catalog-20261117，已回读分支catalog/catalog-20261117、HEAD4d1c6bc。session cwd元数据与目标不一致，已登记，不报告空间完全一致；后续需修正启动方式，不并发启动第二个写入Agent。
- B已开始代码/历史合同比对并委派只读比对，不是再次S0文件迁移审批。
- 治理文档属于A调度产物，不表示B现场技术规划已完成。
