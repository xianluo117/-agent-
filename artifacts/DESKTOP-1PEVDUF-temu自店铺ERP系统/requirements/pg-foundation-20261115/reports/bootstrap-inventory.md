# PostgreSQL foundation bootstrap 盘点与实施交接

- requirement_id: pg-foundation-20261115
- task_id: pgexec-20261115
- attempt_id: attempt-01
- artifact_host: DESKTOP-1PEVDUF
- artifact_project: temu自店铺ERP系统
- artifact_requirement_id: pg-foundation-20261115
- 用途: A 派发独立实施 session 的 bootstrap 证据、环境盘点与边界；不是生产迁移/上线验收。
- 盘点日期: 2026-11-15（本机 +08:00）
- 结果: BOOTSTRAP_READY；允许隔离开发，生产闸门未满足。

## 1. 权限、约定与基线

用户已批准 PostgreSQL + Drizzle + pg 及保留库存资产路线。本轮仅只读调查、创建分支/worktree、写本需求状态与报告。没有实现代码、安装依赖/系统服务、运行测试/构建/应用、连接生产/本机数据库、导出、停服、commit/push/merge/deploy。没有读取 .env、密钥、SSH 配置或数据库内容；进程命令行只在内存中分类，未输出原文。

可用 skill 仅 diagnose-windows-sandbox-acl；未出现 ACL 异常，不匹配，未加载。递归 glob 未发现项目 AGENTS.md；D:\AGENTS.md、D:\Code\AGENTS.md、项目根 AGENTS.md 均核实不存在。现有 artifacts 目录/额外产物约定未发现，采用用户指定 artifacts/requirements/<requirement_id>/。

原根: D:\Code\temuproductanlay；原分支 main。
base_commit: dd1ca17d55643718161143865fdda061a3645a30。
原工作区唯一未跟踪内容为 docs/plans 正式规划，已跟踪与暂存 diff 为空；未搬移、覆盖或提交该文件。
正式规划完整读取 273 行：
D:\Code\temuproductanlay\docs\plans\B-PC-temu自店铺ERP系统-PostgreSQL重设计与库存迁移规划.md
SHA256: BD542598C31E5D6CE9C5B126BE40E3B7D8E197097328F5C2A464B1F14D62F277。
该规划未跟踪，因此不会随 worktree checkout 出现；A 新 session 必须从上述绝对路径读取并核对哈希，不得误认为丢失或擅自提交。

创建前仅一个 worktree、仅 main 分支；目标路径及需求分支均不存在。已创建唯一分支 req/pg-foundation-20261115，独立工作区 D:\Code\temuproductanlay-pg-foundation-20261115，HEAD 与 base_commit 一致。没有切换 main。

活动写会话核验：Git index.lock/HEAD.lock/config.lock 不存在；发现多个 PowerShell 与两个 agent-like Node 进程（PID 14712、1500），其命令行未命中项目名；本轮工具子进程可能包含项目字符串/检索表达式，不能算另一个开发服务器。未发现明确指向本项目的其他业务写者，但仅靠进程元数据不能证明不存在其他会话/远端写者；没有读取会话历史或终止进程。A 在新 session 写前应再次核验独占，禁止并行复用本分支/worktree。

## 2. 生产数据来源：已定位的资料路径与缺口

证据：docs/user/README-linux.md:3-5、140-180；docs/user/linux-migration.md:24-48；apps/server/src/config.ts:11-16、30-34、65-84；README.md:147-168。

资料说明 Debian 12 + 宝塔 Node 项目，项目根 /www/wwwroot/temuproductanlay，单实例 npm start。部署模板 DATA_DIR=../../data（相对 apps/server），所以默认生产候选 SQLite 为 /www/wwwroot/temuproductanlay/data/database/temu-analytics.sqlite。运行配置来源为 /www/wwwroot/temuproductanlay/apps/server/.env 及进程环境；可覆盖默认路径，不能宣称候选路径已现场确认。
相关人工图片候选 /www/wwwroot/temuproductanlay/data/images；原始导入 /data/imports；任务数据 /data/zhihou-inbound-tasks、/data/zhihou-inbound-labels（后四项 /data 指同项目 data 目录）。浏览器目录可独立配置；安全密钥由管理员另管，不进入迁移 manifest。页面系统备份 ZIP 不等于完整迁移副本。

本地 apps/server/.env、默认 data/database 与 data/test/database 的 SQLite 均不存在；全项目 glob 未发现 sqlite/sqlite3/db 文件；本进程 DATA_DIR、DATABASE_URL、PGHOST 均未设置。此结论不覆盖其他进程、其他磁盘或服务器，不证明生产为空。

具体缺口及责任：
1. A/运维提供生产主机/SSH 别名、实际运行用户、宝塔项目标识、部署 commit、实际 DATA_DIR 与独立资源目录的非秘密确认；目前没有可核实的远端端点。本轮没有网络探测/SSH。
2. DBA 提供另行授权的一致性只读副本及 snapshot_id、内容/schema 指纹、水位、WAL 一致性说明、资源清单；不得只拷活库主文件，不经自动初始化入口打开。
3. 迁移负责人核验真实 schema 分支、行数、quantity 总量、异常关联/孤儿/归属、图片缺失、未完订单/采购/入库闭包。现阶段只有源码证据，无现场数据统计。
4. 业务裁定共享库存作用域、旧扣减物理语义、T0、时区、件单位/遗留仓、白名单设置、显式清空与异常隔离策略；不得用默认值消除歧义。
5. DBA 确认目标 PG 环境、应用/迁移分权、TLS/连接池、扩展、备份/PITR、SLO/RTO 与生产授权。本地运行服务不等于获准测试数据库。

这些缺口阻断真实导入、真实数据验收和 P6 切换，不阻断下述合成数据隔离 P2/P3/P4 开发。正式规划 P1→P2 依赖在生产模型定版上保留；隔离实现为带显式假设的可执行基础，不冒充 P1 完成。

## 3. 工程与工具

npm workspace: apps/*、packages/*。当前 server 驱动 better-sqlite3；package.json 未声明 pg/Drizzle；存在 package-lock.json，node_modules 与 Vitest 本地入口不存在。
真实命令（来自根/server package.json，均未运行）：
- npm.cmd test：转发 server 的 vitest run --no-file-parallelism。
- npm.cmd run test -w @temu-analytics/server -- src/inventory/y2-binding-identity-repair.test.ts src/zhihou-erp/stock-pick-performance.test.ts：后续依赖安装后的定向基线候选。
- npm.cmd run typecheck：先 build shared，再 server/web typecheck；会生成构建产物，不是纯只读。
- npm.cmd run build：shared/server/web 顺序构建。
配置在 VITEST=true 或 NODE_ENV=test 时默认使用本 worktree/data/test；DATA_DIR 优先级更高，测试前务必核对并设置独立合成目录。旧 database 入口有初始化和自动迁移副作用，不能导入它来探测生产。

已实际检查 node --version=v26.13.1；npm.cmd --version=11.20.0。裸 npm 命中 npm.ps1 被 PowerShell 执行策略拒绝，改用标准 npm.cmd 仅查版本，未修改执行策略。Node 满足 package engines >=22，但项目部署建议 24，A 应统一可复现版本后跑测试。
PG 工具不在 PATH，但已定位 D:\Program Files\PostgreSQL\18\bin 下 psql.exe、pg_dump.exe、pg_restore.exe、postgres.exe、initdb.exe、pg_ctl.exe 均存在；仅执行 psql --version 得到 18.7。现有服务 postgresql-x64-18 为 Running；没有读取其数据目录内容、连接或改变服务。Docker CLI 存在，com.docker.service 为 Stopped，不据此断言 daemon 可用。本轮不安装/启动服务；A 可用经确认授权的独立测试库或隔离临时实例，不得默认借用现有库。

调查异常已解释：首次 Get-Item 查询不存在的祖先 AGENTS 返回 exit 1，已用 Test-Path 确认不存在；首次默认 C:\Program Files\PostgreSQL glob 返回 exit 2，已确认该目录不存在并从服务可执行路径安全提取真实 D: bin；均非访问拒绝。未掩盖测试失败，因测试未运行。

## 4. A 可立即派发的 P2/P3/P4 最小纵向闭环

统一边界：独立 PG 库/独立 DATA_DIR、仅合成 fixture、显式功能开关默认关闭；不切换现有 SQLite 默认运行路线、不让应用启动自动 DDL、不接生产凭据。可由同一个后续 session 顺序落地，P2 契约冻结后 P3/P4 才可逻辑并行，不能多人同时写同 worktree。

P2：实现 organization/shared inventory scope、warehouse（合成遗留仓）、人工 product/color/item、alias/SPU link、持久 catalog_identity/显式 binding、balance/event/ledger/reservation、migration snapshot/run/id_map/opening 的最小 schema 与 repository/transaction 契约。bigint 字符串 API、整数件、UTC、组织复合 FK、非负/预留上界、幂等 key+payload_hash、固定锁序必须落实。Drizzle 管 schema/普通查询，关键 pg 事务在同 client；跨组织/重复键/显式 unbound 约束有数据库测试。BOM、多仓业务、分数单位不开放，后续扩展不得破坏 direct/bundle 排他契约。

P3：合成 SQLite/纯 fixture → 固定 snapshot 指纹 → staging/manifest → 稳定 id_map → 人工主档/共享 cell/显式解绑和关系 → 当前实存唯一 opening + 未扣预留 → 对账报告。保留多 SPU 共一余额；未知归属/多候选冻结，不随意匹配。同源重跑 no-op、中断续跑不重分配 ID、变源未审核拒绝、跨 run opening 防重均必须自动化证明。加一条 T0 已扣未发 fixture：依据不可变、确认发货零账本、撤销受净扣上限控制，不重放历史扣减。设置只白名单，人工覆盖/图片引用与未完业务闭包不得被当缓存丢弃；未覆盖的真实表族必须显式报告 unsupported，禁止宣称已具备生产全量迁移能力。

P4：在同一 PG 事务完成幂等事件→余额锁→预留→部分发货/释放→账本/业务状态/outbox→结果读回；人工盘点走 version+差量 ledger。最小 repository/service 入口及可运行集成测试即可形成纵向闭环，不要求本次重写全部页面。覆盖共享库存、同 key 同 payload 重试/异 payload 拒绝、余额不足回滚、100 并发不超卖、重抓 catalog snapshot 不覆盖人工设置/显式解绑、opening+delta=balance 与 active reservation=reserved。关键并发测试必须真实隔离 PG，不用 SQLite/mock 冒充。

交付闸门：固定版本依赖/lockfile、审查 SQL migrations、checksum/部署锁/事务失败恢复测试、单一 migration runner、类型检查和旧基线回归、合成导入前后数量零差异报告。非事务并发索引要单独恢复协议，不在现场 schema push/reset。P3/P4 完成不等于 P5/P6；生产缺口、完整保留闭包、恢复/回退演练继续列为硬闸门。

## 5. 交接

A 在新 worktree 启动独立 session，先核验分支/HEAD/状态、阅读本报告与原绝对路径正式规划，接着实际实现上述闭环，不重复技术选型规划。本 bootstrap session 到此停止，不继续实现。所有本轮新增文件仅在新 worktree 的 artifacts/requirements/pg-foundation-20261115/。状态文件为 bootstrap-status.json；SHA256SUMS.txt 记录状态/报告字节哈希（不自包含哈希）。没有 commit，A 不应把未提交产物误作已入库文件。
