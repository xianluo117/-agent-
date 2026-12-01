# PLAN — Productxlex / autoexcel

- requirement_id: temu-product-integration-20261117
- task_id: autoexcel-temu-20261117; attempt-01
- 现场时间：2026-11-17 19:14 +08:00；授权截止今日22:00。
- 项目绝对路径：D:\Code\temuproductexcel。package.json name=productxlex；不是其他名称相似项目。
- Git：main，HEAD 4d4b98751181a67fc98a2590f42f97387f867aec；初始 git status --short 为空，无原有未提交变更。
- writer 核查：本会话仅 lead；系统存在其他 Harness/VSCode 进程，但未发现可确认的本目录其他 writer（命令行只做布尔匹配，不输出秘密）。不杀现有进程、不覆盖他人成果。后续持续检查差异。

## 已核实技术与入口
Node/Express + React + Python Excel exporter；已有 node:sqlite 本地 data/external/workspace.sqlite，不切PG。
模板入口 server/template_registry.js；真实解析由 Python scanner；商品快照 server/external/exports/snapshot.js；导出 server/export_template.py。
两条成功路径：server/export_route.js 的旧 /api/batches/export（result.ok 后下载）；server/external/exports/worker.js 的持久导出（Python ok + file save + repo.finish 成功）。需覆盖两条，不能只写独立脚本。
持久导出快照有 ownerId/batchId/batchVersion/template/batch.products；商品含 id、spu、sizes、colors、colorUrls 及 fields_json 属性。最终输出字段/变体需进一步核实 Python，不能将录入值冒充已计算Excel值。

## 实施顺序
1. 只读进一步核实导出字段、数据库迁移、安全路由、测试、UI；发布合同建议并等接收方版本化HTTP合同。
2. 复用SQLite持久生成记录/待同步；本地成功与HTTP同步分开，稳定幂等键+内容版本，失败保留；服务器环境配置认证，禁止浏览器保存秘密。
3. 接入上述真实成功路径与最小同步状态/补传UI；不以远端可用性阻塞核心业务。
4. 任务隔离临时目录/loopback离线测试。两程序联调须与选品串行，PG由选品负责，不读取其源码/DB。
5. 输出 REPORT/TESTS/STARTUP/commands.log 与两份sha256清单；不提交/推送/重置/清理原成果。

## 协调状态
19:14：获准的选品 PLAN.md、CONTRACT.md 尚不存在（read not found）。我方先给建议映射，接收方最终版本化合同优先协调，尚不假定API路径和认证已定。
允许读取对端仅 D:\Code\xuanping\artifacts\temu-product-integration-20261117\attempt-01\{PLAN.md,CONTRACT.md}。
重大新栈/业务歧义需两方案报A；当前沿用既有栈无新栈决策。
本文件为持续更新的现场计划，不是完成声明。
规划交付清单仅报告/说明/日志的绝对source_path和sha256，不包含源码/env/db。

## 命令安全说明
工具参数偏差如实记录：本轮可调用write/edit/pwsh schema强制sandbox_permissions字段，Lead调用携带当前同级danger-full-access并被执行，没有实际更宽权限/审批提示；子Agent调用被自动带workspace-write而拒绝，已停止且零文件写入，改由Lead整合、子Agent只读审阅。未以其他方式绕过文件访问拒绝。此前“后续不传该参数”的计划未能兑现，不作为已遵守声明。没有读取.env或输出进程命令行。
配置文件仅检查代码/样例键，不读取运行秘密。
本地原始文件保全以初始HEAD与最终diff核查。

## 待核实
- 实际生成的变体行/属性与导出文件关联的准确表示。
- 对端合同到位时间与串行联调接入方式。
- 系统已有进程不足以证明他人writer不存在，若发现写入立即只读协调。

## 初始操作结果
Get-Date/Get-Location/git rev-parse/git branch/git status/进程元信息查询均成功；第二次git log/status成功。两次对端报告read为not found，非服务故障。
"npm run"需管理员确认的项目约定已读取；本轮优先使用node直接运行任务测试，不启动默认生产服务。

## 限制
不调用真实Temu/模型/桶/收费服务，不部署、不生产写入；所有跨项目交互仅HTTP。
不做压测及额外边界矩阵。
不读取选品源码或其他项目。
不擅自占用选品运行资源。
不宣称未执行的真实外部联调。
不将未上架生成数据伪造成Temu上架ID。

## 19:36 阶段进度与串行联调声明
双方v1合同已对齐。真实Excel生成行快照、SQLite生成记录/待同步、两条成功路径及HTTP状态/补传入口已接入。合成Excel基本正确性3/3、真实本项目HTTP+loopback合同替身2/2通过；包括未配置、离线补传、重开DB、认证/作用域、幂等与更新。不是生产外部联调。
已读取选品READY窗口：http://127.0.0.1:18765，选品拥有其PG/HTTP生命周期。我方下一步仅运行自己的隔离SQLite+真实导出HTTP测试，调用该窗口，不运行/停止其进程，不读取其DB/源码。完成后将在本PLAN/CONTRACT记录producer/key/receipt及GET完整比对，由对端自行关闭。
实际测试命令入口：node --test scripts/verification/temu_sync.test.js；通过TEMU_TEST_RECEIVER_URL选真实接收方，否则只用loopback合同替身；Python依赖和PATH仅任务进程内配置。
UI子任务正在并行，Python子Agent因工具schema审批元数据问题未写文件，已由Lead实现并获其只读审阅。所有最终修改由Lead整合。
依赖现场：Node v26.13.1（README推荐24）；无PATH python但py -3.12可用；项目node_modules缺失，已npm.cmd ci --ignore-scripts安装现有lock依赖；创建任务runtime/venv，仅安装既有pypinyin==0.55.0。未覆盖.env或运行生产数据库。
PowerShell默认npm.ps1执行策略拒绝（外层曾exit0但命令实际未执行），改用系统npm.cmd成功；第一次合成模板缺固定字段、第二次缺成分选项的fixture测试失败后已修正测试夹具，第三次3/3通过，未修改业务规则来迎合测试。
后续仍需UI整合、既有回归与交付哈希。（当时状态；下方收尾更新取代）

## 19:50 收尾状态
真实两程序隔离HTTP+选品任务独立PG联调2/2通过，精确producer/key/record在CONTRACT；选品已独立GET/POST重放复核，两条记录未重复新增，并在其CONTRACT确认HTTP PID7856、PG PID20096/64115关闭，exit0。我方未操作其进程。
最终本地验收：真实候选队列+external bootstrap未配置启动、本项目真实Excel HTTP、离线/reopen/补传/查询及异步导出认证合计3/3通过；Python合成+现场欧区模板解析与实际单元格一致4/4；SQLite回归11/11；前端108模块构建通过，未做浏览器自动化视觉验收。
既有导出回归5通过、3失败；3失败均在未修改HEAD归档副本同样复现，另全文件旧并发测试因已不调用旧预检回调而等待，被终止的仅本任务测试job。旧lenient_export_test缺少商品上传模版-衬衫-Y1.xlsx，0测试执行/exit5，未伪造同名文件掩盖；已以现场存在的欧区衬衫.xlsx另测真实解析+生成通过。
所有源改动20文件，HEAD未改变；改动集合最终SHA256=6f7f43280c64facf0264108a37cffefa87bfacde06d9d9470fc8f32392f0f240。按逐文件SHA256+相对路径排序拼接再SHA256生成，详见REPORT/commands.log。
原成果未reset/clean/stash/delete/prune/提交/推送/合并，原模板未改；本任务venv、SQLite、合成文件、HEAD只读归档与UI构建均保留在ignored artifacts/runtime，不进入传输清单。
合同接收上限为每事件100产品/2MiB；本实现一生成事件对应整批，超限由接收方拒绝且完整本地保留pending，不静默截断。本轮未做自动分片、压测、额外边界矩阵；超限需后续协调分批生成/协议扩展，不宣称可无限批量同步。
交付清单只包含报告、说明、命令日志的绝对source_path与sha256；不传源码、env、DB、venv、构建产物。生产/真实Temu/公网联调未执行。

