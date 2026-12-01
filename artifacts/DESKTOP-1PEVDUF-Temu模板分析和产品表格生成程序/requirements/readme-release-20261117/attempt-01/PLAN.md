# README release 短规划

- task: autoexcel-readme-release; requirement: readme-release-20261117; attempt-01
- session_id: session-3be34401-0fa2-4646-a871-a4e426f956f6
- 授权目录：D:\Code\temuproductexcel；唯一执行 writer：lead。list_agents 仅 lead；现场进程存在其他 Node/Git，不停止他人进程，后续以逐路径 diff/状态核对写入范围。
- 起点：main，HEAD 4d4b98751181a67fc98a2590f42f97387f867aec，origin git@github.com:xianluo117/temuproductexcel.git；暂存为空，14 tracked 修改+6 untracked 实现/测试，ignored 为 artifacts、node_modules、Python cache。
- 已实际调用 readme-crafter-skill；read 已完整加载 references/repo-integrity.md、style-guide.md（两段）、quality-checklist.md。
- Quick Mode，中文、源码运行 Web 应用，面向操作者/集成人员。README 依次写用途、独立启动、生成流程、配置、API/MCP、同步状态/限制、验证与文档。无发布包/CI/平台上架承诺，无截图则明确尚缺。
- 核实结果：package 脚本/Node 与 Python 入口、真实导出和两路同步、SQLite v4、UI已存在；.env.example 缺4个同步项且含不适合作为公开默认值的 API Key，需置空。现有配置指南有启动/管理员行为陈旧描述，必要文档同步最小修正。
- 执行：写 README、修配置样例/必要文档；仅为独立复现修正新测试对 ignored 前轮 venv 的默认依赖；不改业务、上限或拆包，不触碰选品/生图。
- 验收：README 对 package/入口/样例/链接及最终 Git 树 hard-compare，依赖闭合、秘密扫描、diff --check；重跑受影响 Node/Python/SQLite/环境配置与前端构建，复用注明前轮双端 HTTP/PG 及旧失败证据。
- 发布：普通 fetch，安全同步；显式逐路径 add、staged 审阅后 commit/push main；ls-remote 核对 OID。禁止 force/reset/clean/stash 等。保留所有排除项原处。
- 交付：本目录 PLAN.md、REPORT.md、CHECKS.md、commands.log、SYNC-MANIFEST.json；清单数组仅上述四份 md/log 的绝对 source_path 与 sha256，不含源码/env/db。
