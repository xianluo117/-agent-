# attempt13 Q2 最小纵向实现交付

状态：IMPLEMENTED_STATIC_VALIDATED_NOT_RUNTIME_ACCEPTED_PENDING_A_REVIEW。源码自审后停止写入；不自封整体PASS。

- task pgexec-20261116-q2 attempt13-q2-implementation；req pg-foundation-20261115。
- session session-774b14ce-e346-4058-b609-ee5ed7fe1504。
- cwd D:\Code\temuproductanlay-pg-foundation-20261115。
- branch req/pg-foundation-20261115。
- HEAD dd1ca17d55643718161143865fdda061a3645a30，仅基线，未commit实现。
- 接收A批准68行方案；已完整读取attempt10-q1-manifest及attempt12-plan-inherited/snapshot.json。
- 已先检查技能目录，无AGENTS.md；浏览器/ACL技能不匹配本次源码实现，modal目录技能不涉及本页操作。读取README、root/web脚本、现有认证/入口/迁移/导入实现约定。
- 一次任务writer候选进程检查匹配0，仅证明检查时点未观察到候选；用户确认旧session exit0，未借用旧writer lock；无子agent。
- 独立39/39继承哈希及原始full diff复算：8a2ee4faced7e1a4bc50f4eb78cec6746ef2b314a9920d4d45811d0663aac86f。B本地保全 evidence/attempt13-q2-inherited（源码/原patch/清单），不镜像。

## 实现文件
新增 shared/src/pg-inventory-review.ts；shared index新增export。
新增 server/src/pg-foundation/inventory-review-{contract,config,query,routes}.ts；server index独立挂载。
新增 web/src/api/pg-inventory-review.ts、pages/PgInventoryReviewPage.tsx；App新增admin菜单和独立路由。
实际API、页面、guard链、变量名和缺省行为详见 attempt13-q2-contract.md；验证结果/未验口径见 attempt13-q2-tests.md。

## 自审
- 保留现共享关系，管理员本项目所有org/batch可见，不给客户端连接/schema控制权。
- 单client RR READ ONLY，固定SQL/值参数化，完整子树与关系独立分组，opening数量不受多关系倍增。
- UI醒目标冻结导入只读；无写操作/导出按钮；数量直接字符串；保留来源仓。
- missing opening/projection/legacy拒绝伪0；rejected无伪层级；published不表示审计健康。
- 原39文件（包括Q1与0001–0006）、旧Y2及SQLite写链保持；没有新增迁移。
- error响应不含原始PG错误，Pool idle错误及清理错误仅固定代码；lazy Pool缺配置不构造；未把完整review/packet传出。
- SQL文本与DI用例检查不等于PG执行；专库资源及runtime最小授权必须外部配置后验收。应用只读事务不能替代角色权限。

## 交付和封存
全部本轮产物位于本需求scripts/logs/reports/evidence，独立attempt13-q2前缀。
- scripts/attempt13-q2-{preserve,fixtures,loader,direct,run,seal}.mjs
- reports/attempt13-q2-{contract,implementation,tests}.md
- evidence/attempt13-q2-manifest.json：完整实现per-file SHA256、full/delta SHA256、测试exit及日志hash、脚本hash。
- evidence/attempt13-q2-{full,delta}-local-only.patch：仅B本地。full按tracked binary diff + sorted untracked no-index diff；delta对本轮新增文件取/dev/null，对3个入口修改取本轮继承快照，路径标示保留以供审核。
- evidence/attempt13-q2-mirror-allowlist.json：精确文件路径+SHA256，仅脱敏报告/日志/哈希证据，排除源码/patch/raw/数据库/env/凭据。本轮不传输。
- evidence/attempt13-q2-*-before/after-*.json：执行前后实现及测试绑定。

常规前端构建首次明确EPERM，已停止，无替代工具/权限绕过。PG真实权限/故障集成与浏览器登录联调未验。A随后独立review；不解除原G1/PG运行门禁，不切旧链、不上线。未连接生产、既有PG或Linux；未commit/push/merge/deploy。
