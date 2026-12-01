# REPORT — Productxlex / autoexcel Temu 产品集成

## 结论
已完成本项目生成成功路径接入、SQLite持久待同步、HTTP合同对齐及最小状态/补传UI。**真实本项目Excel生成→独立HTTP→选品任务隔离PG→查询/幂等重放的闭环通过**；对方不可达时仍真实生成Excel，本地记录重开数据库后保留，恢复后显式补传成功。

不把本地生成成功等同于同步成功，不把接收端record_id称作Temu上架ID。没有生产部署/真实Temu/公网真实外部服务联调；未提交、推送或合并。既有回归并非全绿，见下文与TESTS.md。

- requirement_id: `temu-product-integration-20261117`
- task_id: `autoexcel-temu-20261117` / `attempt-01`
- cwd: `D:\Code\temuproductexcel`
- 登记项目：Temu模板分析和产品表格生成程序（Productxlex）；package name=productxlex。
- 初始/最终分支：`main`
- 初始/最终HEAD：`4d4b98751181a67fc98a2590f42f97387f867aec`
- 初始未提交变更：无。
- 最终源文件变更数：20（14个已有文件增量修改、6个新文件）。
- 最终变更源码集合审计SHA256：`6f7f43280c64facf0264108a37cffefa87bfacde06d9d9470fc8f32392f0f240`。
- 算法：`git diff --name-only HEAD`与`git ls-files --others --exclude-standard`合并排序；每文件实际字节SHA256小写 + 两空格 + slash相对路径，每条LF；最后再对UTF-8串做SHA256。忽略的artifacts不参与该摘要，不是提交hash。

## 实现与真实入口

### 实际生成内容
`server/export_sheet.py`在映射、固定属性、价格、库存写入完成后，从最终序列化再解析的XML读取真实单元格。输出按产品分组的SPU/SKU行，含行号、颜色/尺码、SKC/SKU及列字母→实际字符串；`generatedFields`保留列/内部key/原字段名。避免输入值冒充最终计算结果，包含XML换行规范化。

`server/export_template.py`只在xlsx归档写完后返回`generatedProducts/generatedFields`；预检与失败不返回成功生成快照。既有`write_sheet`返回bytes和旧调用兼容；不顺手改动原严格导出中样例残留等旧行为。

### 两条业务成功路径
1. 旧工作台`POST /api/batches/export`：实际Python `ok`及产物存在后，下载之前持久记录；再发起不等待的HTTP尝试。网络失败不影响Excel下载。若本地磁盘/数据库记录失败，不虚报已可靠记录，会明确报`LOCAL_GENERATION_RECORD_FAILED`。
2. 异步外部批次`server/external/exports/worker.js`：Python成功、产物保存后，将生成记录与原有`repo.finish`成功状态置于同一个SQLite事务。事务提交后独立HTTP尝试，不把同步失败写成Excel导出失败。

`server/index.js`和`server/external/bootstrap.js`实际接入这些路径，而非无人调用独立同步脚本。

### 持久化与幂等
沿用本项目`node:sqlite`，新增第4版增量迁移，不切换PG、不与选品共享表：
- `temu_sync_identity`：持久producer身份。
- `temu_generations`：不可变生成payload、内容hash、pending/synced、尝试次数、非敏感错误码、回执。
- `temu_generation_exports`：每次实际导出与生成记录的关联。相同内容重复生成可复用记录但保留本地导出关联。

本地身份基于owner/batch/product，不仅用SPU；输入/实际输出/模板变化和已有批次版本变化产生不同内容身份，旧版本不覆盖。每个事件固定UUID幂等键，重传原JSON；首次发送前将配置tenant绑定写入SQLite，随后租户变化拒绝误投并保持待同步。HTTP接收成功但本机尚未记回执时，下次同键重传由接收端幂等处理。

### HTTP、安全及UI
- 对端版本化路径/schema/映射详见CONTRACT.md；实际source_product未知时null。
- 仅HTTP；所有运行时、服务、数据库各自独立。没有跨项目import/subprocess/共享DB。
- 服务端环境白名单：`TEMU_SYNC_BASE_URL`、`TEMU_SYNC_TOKEN`、`TEMU_SYNC_TENANT_ID`、`TEMU_SYNC_TIMEOUT_MS`。不读取/覆盖现有.env，不在前端设置接收认证。
- 非loopback必须HTTPS；不接受URL用户信息、query/hash或重定向，避免认证随重定向泄漏。
- 状态API只返回白名单计数/状态/回执/静态错误码，不返回token、URL、请求payload、远端异常原文。无新浏览器持久化。
- 旧工作台、外部批次均显示“Excel已生成/待同步/已同步”，提供刷新及显式补传。外部API沿用原认证和owner权限。
- 新生成自动尝试一次；重启/恢复后由UI或HTTP补传，不做不可控后台重试。

## 真实两程序联调证据

接收方提供任务专属`http://127.0.0.1:18765`与独立PG，我方仅通过HTTP调用，未读取其源码/数据库。公开合成凭据仅用于该loopback任务，不用于生产。

- 本项目命令：`node --test scripts/verification/temu_sync.test.js`，测试进程设置`TEMU_TEST_RECEIVER_URL`，job `pwsh-37a25b021460464a` exit0，2/2。
- 使用真实exportHandler/router/Python与独立SQLite，返回真实xlsx ZIP；没有使用伪造sender payload冒充生成路径。生产默认`server/index.js`未启动，避免读真实.env/生产数据。
- 未配置→pending；重复生成同内容复用id；配置不可达端口仍生成更新Excel→新id；关闭重开SQLite仍2条；错误认证401仍pending；恢复接收方后通过本项目HTTP补传→2条synced；GET完整data逐项深比较相等；重放200/reused。
- producer：`productxlex-fd4530e3-d728-46e4-b830-2aeb728f6e7d`
- key `aae56f96-938a-4c6d-b8ce-f1e059e837cb` → record `1e314d64-749c-48ea-b2a1-e4bd6ee075d7`
- key `fba4a149-ef02-40c4-93cf-df40616f49e4` → record `661a11df-0317-42be-9d6a-2acd558739ed`
- 选品在其获准CONTRACT中另行确认GET/POST重放同record_id、2条记录未重复新增、每条5行真实输出、draft/平台ID null，并关闭其专属HTTP/PG（job exit0）。我方只读该报告，没有直接读它的其他证据文件。
- 异步导出在本项目隔离测试真实生成/保存/下载及pending通过，**该路径的事件未单独向选品发送第三条记录**，不扩大跨端验收范围。

## 测试结果与已知限制
- 最终本项目Node基本验收3/3通过（含真实服务初始化未配置启动）。
- Python生成正确性4/4通过（合成模板与现场欧区模板实际解析/生成/逐单元格比对）。
- SQLite既有回归11/11通过。
- 选定既有导出回归5项通过；另3项失败已在未修改HEAD归档同样复现，不是本次修复范围。原全文件并发测试旧回调等待停滞，终止的仅本任务job。
- 旧lenient套件因缺少`商品上传模版-衬衫-Y1.xlsx`执行0测试/exit5；不伪造同名文件。另用现场存在的`欧区衬衫.xlsx`验证真实解析/生成通过。
- 前端108模块生产构建通过（输出任务runtime，不覆盖dist）；未执行浏览器点击/视觉自动化。
- 合同接收上限100产品/2MiB，本轮一生成事件对应整批，**超限仍完整保留pending，不自动拆分/裁剪**。超限需协调分批生成或后续协议扩展；没有压测/容量保证。
- 本地存储不可写无法承诺持久记录，这是本地存储故障，不是远端离线；不会伪报已可靠记录。
- 既有历史xlsx不自动追溯，只记录接入后的成功生成。

## 变更范围
新增：`server/temu-sync/service.js`、`routes.js`、`server/external/db/schema/temu-sync.js`、`src/products/TemuSyncStatus.jsx`、两份`temu_*`验证文件。
增量：环境白名单、两条导出及快照/保存事务、SQLite迁移、bootstrap/index、两处UI接入及已有数据库表列表断言。没有修改包依赖清单/锁文件、原模板、原配置或其他项目。

## 保全、writer与资源
初始Git干净；只读核实进程元信息并持续核对最终20文件范围。存在其他Harness/VSCode进程，不据此声称绝对无其他writer；没有证据发现本目录他人写入，也未停止任何原有进程。两子Agent被工具schema参数问题阻止写入，均零改动，改为只读建议/复核，所有改动由Lead整合。

工具元数据偏差：write/edit/pwsh schema要求权限字段；Lead携带当前同级danger-full-access调用被执行，无实际权限扩张/审批；子Agent被自动带workspace-write而拒绝后停止。此点如实记录，不伪称完全未携带该字段。

安装仅现有lock的Node依赖（`npm.cmd ci --ignore-scripts`）及任务venv的既有`pypinyin==0.55.0`。未使用模型/桶/Temu/付费API。保留任务venv、测试SQLite、合成xlsx、HEAD只读归档和构建产物在ignored runtime，未删原成果。

本项目临时HTTP按测试清理关闭；SQLite句柄关闭、scheduler/queue关闭；所有任务后台job均已结束/收集，唯一被主动终止的是已停滞的本任务旧回归job。对端PG/HTTP由对端自行停止并在其合同确认。未部署常驻服务。

## 交付与清单
同目录交付PLAN.md、CONTRACT.md、REPORT.md、TESTS.md、STARTUP.md、commands.log、SOURCE-HASHES.json、SYNC-MANIFEST.json。
两份清单只列报告/说明/日志的绝对`source_path`和`sha256`；不列源码/env/db/venv/构建文件供A拉取。SOURCE-HASHES为六份原始交付文档哈希，SYNC-MANIFEST再包含SOURCE-HASHES本身，均排除自身以避免自引用hash。最终代码审计使用本报告的集合摘要，不传源码。
