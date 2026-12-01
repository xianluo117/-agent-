# 独立只读审查（task-4）

## 结论：有条件（仅代码审查，非联调验收）

在本轮明确限定的 **offline PNG 8×8 / identity 外部替身 + 真实 PostgreSQL/API/worker 业务实现** 范围内，未发现足以确定阻断当前主链的源码实质缺陷。不能据此宣称真实选品 catalog 关联和结果回库闭环已通过；该事实缺口见 F1。此结论不要求改架构，也不要求创建替代 product。

审查人：core-reviewer，未参与实现。未修改源码、未提交 commit、未运行功能测试/压测/5或24并发测试/额外故障边界矩阵、未访问其他项目、未读取 private-runtime.json 或运行凭据。本轮唯一写入为本报告。没有启动服务、worker 或数据库操作。

## 冻结与复核

首先读取 `SOURCE-HASHES.json`，逐一读取所列文件字节计算 SHA256；**32/32 匹配**。按 ASCII canonical JSON（files 列表、对象键排序、紧凑分隔符）重算集合摘要：

`source_set_sha256=0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed`

报告落盘前再次复核所列 32 文件，mismatches=0。manifest 自身文件 SHA256：`6628d00a254aab888138b91380298eedd7cfa562a37205e5096e1d75bbe80a84`。

说明：环境中 `python` 命令不存在，最初只读 hash 命令未执行成功；改用 PowerShell Get-FileHash 与 SHA256 完成校验，不涉及运行项目测试。

## 唯一事实缺口

### F1 — 真实 catalog 商品关联、注册确认及回库可见性尚无联调证据

**性质：验收事实缺口，不判为已证实的源码 bug。**

- `imagegen_service/api.py:188-204`：held 任务先调用远端 register，再激活；异常保留 held。`delivery.py:102-108` 向 `/api/v1/generation-tasks` 发送 tenant/product/source_generation/request/task/input_digest，不创建 product/source。真实商品存在、来源版本有效与该关联获 catalog 接受，仍必须由真实 catalog 证明，而非用户输入或本地 digest 自证。
- `delivery.py:85-92,102-108`：注册侧接受 200/201 JSON object；本项目不能单独证明接收端确实建立正确关联。没有真实接收端响应契约及证据，不将此推定成 bug，也不能说“不可伪造真实关联”已完成验收。
- `delivery.py:111-118`：push 检查持久化 payload digest，并校验返回 result_id。`pg_store.py:151-173` 的 delivered 表示该发送/确认链成功，**不额外证明选品页面已显示真实商品结果**。
- `tests/test_pg_api.py:125-137` 明确 mock `register_task` 的失败和成功返回；`tests/test_pg_business.py:21-40` 证明本地三槽执行和 envelope/hash，而不连接真实 catalog。`core-regression.log:2-14` 的 8 项通过不能升级为真实 catalog 闭环通过。
- `delivery.py:55-74`：offline 模式限制 catalog 为 loopback；`worker.py:70-74` 要求显式 offline。真实选品地址和测试凭据尚待 A，因此本轮也不能推定待提供地址符合当前允许访问范围。此处仅记录事实，不建议现在扩大网络权限或重构。

**复核条件（沿既定主链，不新增测试矩阵）：** A 提供经授权的真实选品地址/测试凭据及已采集商品关联后，核对同一 tenant/product/source_generation/request_id/task_id/input_digest 的注册、实际结果 push、result_id 确认与选品侧回库可见性。不得通过新建伪 product 或 mock 接收端替代；不得在报告中记录凭据。

**F1 复核 hash：**

| 路径 | SHA256 |
|---|---|
| imagegen_service/api.py | 68be5ef370a83ca27af1a2b02059354339bf0dd96b3295b90d02448767ecf59a |
| imagegen_service/delivery.py | 133cf79959494c26b2fc53b4d92b6d3c7a0d78dac1aabaea6e40a422d89cfe82 |
| imagegen_service/pg_store.py | 84903e30f022bd7058b743f448161b53625af22017bdb776b670b33ea6e860c4 |
| imagegen_service/worker.py | 6eeb6723ddb8a8c6ae2ac1322c9f09c90d2199c6b007966874f95c576bfedf10 |
| tests/test_pg_api.py | 0248289e1aaf54fcf7dfc60206ffbe5a4f04e98fca62258553bf28e9c73118c2 |
| tests/test_pg_business.py | 1e2200dd4bc7afd7796d06d68b724b4ddfc15535f8b996e85756508bb20ed36f |
| artifacts/service-pg-20261117/attempt-01/core-regression.log | 4d838425f9dd0e0c5739f3307f84bbf10aae7da170e34bfcbf71e7fe72a413dc |

## 主链代码核对记录（非新增问题）

### 用户配置与旧三槽语义

- `business.py:19-98` 将上传图、颜色选项、标准色、SKU、可选模特参考、三槽 prompt/instruction/silhouette、模型版本及 seed 放进冻结 manifest；不是独立虚构 product 记录。1–2 色，每色恰好三槽，slot2/3 固定依赖同色 slot1。
- `business.py:128-175` 验证 tenant/product_key/source_generation、asset 集合及实际字节 hash，调用旧 `contracts.validate`。`contracts.py:228-281` 验证三条不同 instruction、模板摘要、图像、同色父依赖和预算。
- `business.py:201-268` 按槽执行，引用真实本次 slot1 结果 hash，prompt=resolved_template+instruction，模型配置及 seed 进入 execution 和其 digest；与旧 `service.py:106-137` 的执行语义一致。silhouette 保存在槽模板及 input_digest 中，而非另一个真实模型构图控制参数；没有把它夸称为真实模型已生效。
- `business.py:178-198,240-258` 明确 offline，外部模型可为本地替身；默认 `contracts.py:99-104` 为 8×8 PNG。处理图为 identity，`.invalid` URL 不可达；结果明确 `offline=True, asset_urls_reachable=False`。这是用户许可的外部替身范围，不把它误记为 PG/API/worker mock。

### HTTP、tenant、幂等与持久化

- `api.py:45-58,87-104,140-178`：无默认凭据；Bearer 决定 tenant，提交外层/manifest tenant 检查，查询/结果按 tenant 限定，摘要不暴露 payload/lease。
- `pg_store.py:45-58` 配合 `migrations/001_task_queue.up.sql:8-27`：任务初始 held；tenant+idempotency_key 与 tenant+request_id 唯一；同 key 同 payload 返回原 task，变更 payload 冲突。UI 不应在不确定提交结果时重新 prepare 新 payload。
- `api.py:188-204` 注册成功才尝试 held→queued；`pg_store.py:69-79` 的条件更新不会复活已取消任务。

### cancel、lease/fence、unknown

- `pg_store.py:74-79,82-116`：取消持久化，claim 使用行锁/SKIP LOCKED、递增 fence；续租及 dispatch 检查 owner/fence/running/未取消/未过期。
- `worker.py:20-67`：独立续租、每槽前及完成前检查；已 dispatched 执行异常进入 unknown，不自动重新模型执行。
- `pg_store.py:118-149`：结果、outbox、成功状态同事务写入；末端租约失效则回滚；过期且未 dispatched 可重新排队，已 dispatched 保留 unknown。取消不会擦除已有 attempt 信息；unknown 任务允许显式取消，但不自动重跑模型。
- migration up 用事务/advisory lock，outbox 引用结果；down 在存在任务历史时拒绝删除（`001_task_queue.down.sql:1-18`）。本次未执行任何 migration。

### 精确 push 与回库状态

- `delivery.py:21-52` 构造 `catalog.generation-result/1`：tenant/product/source_generation/request/task/result/input_digest、assets、payload_sha256；asset 恰为 role/url/sha256/content_base64，校验 PNG、hash、role 唯一、数量和字节上限，不静默截断。
- `business.py:242-268` 每 job 保留 original/processed 两种角色并提供 catalog_roles 映射；2 色共 12 个 assets，在 16 上限内。
- `delivery.py:111-131` 重送持久化原 payload，不再生成；确认 result_id 后标记 delivered；安全错误码持久化。`pg_store.py:60-67` 将生成状态与回库状态分开，避免“生成成功=已回库”的误报。真实接收端一致性仍见 F1。

### UI 上传 / prepare / submit / activate / 结果 / 回库

- `web/index.html:6-16` 与 `web/app.js:28-47` 对应同源 API：图片上传和白底 PNG 转换、颜色/三槽/seed 输入、prepare→submit→activate、held 重试激活、取消、手动任务找回、轮询、结果预览与 JSON 下载。
- `app.js:22,42` 保留 pendingSubmission 的冻结 prepared body/requestId/auth 以便提交不确定时复用；任务列表保存各任务自己的认证上下文。`app.js:39-41,47` 显示 delivery_status/error，succeeded 但未 delivered 继续轮询。
- `app.js:4-18` 链接仅读取非秘密关联字段，不从 URL 读取 token。`index.html:8` 明示 token 仅页面内存。
- `app.js:44-46` 从返回的 content_base64 展示/下载原图与处理图，不伪装为可达外部图床；`index.html:6,11-13` 明示固定 8×8、identity、尺寸控制未接入。
- `web/styles.css:1` 为工作台布局样式；此次是静态审查，没有运行浏览器交互或视觉验收。工具对 minified `app.js:42` 和 CSS 超长行有显示截断，因此不声称逐字符覆盖被截断部分或实际完成 UI 点击闭环；已列出的代码核对不替代 UI/真实 catalog 联调证据。

### 其余重点文件复核 hash

| 路径 | SHA256 |
|---|---|
| imagegen_service/business.py | 3b1d4e457e7f932b8066f2bf5b85e792b56ce1d2891fee931d727f4fc18da61f |
| imagegen_service/contracts.py | a3d59baf6fcffff884cca7cf6ed9d7abd2e2b12f5955ae7aeef5ddd90279c6bb |
| imagegen_service/service.py | 672363f75ed1f3e4da87204376a1dd85263a762f78c24dbfed11338b350cad1f |
| imagegen_service/web/app.js | ae9509c782b6729b673998ea6b2808c84d901999867aac4373a1fad298eb6c60 |
| imagegen_service/web/index.html | 15b23089644ce6efc4ab90d3239ad9f5cb2c569011792a4586d0f46a63d72c1e |
| imagegen_service/web/styles.css | 03912a2cee289b258c4a92212541fe7079ad37ae2b80e72b3e005530f73d41d9 |
| migrations/001_task_queue.up.sql | 1914f13fde2ff2b5b7ac4feeba890f0257a3753a2e79998b193acb548a01c8f4 |
| migrations/001_task_queue.down.sql | e5731fdda4114ccc6cfa40b4da336bf66632e234edb1f500d4813504e1445001 |

## 已有测试证据边界

`core-regression.log:1-16` 记录串行 8 项测试通过、exit_code=0；本审查只读取，不重跑。日志包括真实 PG API 基础行为、本地业务 envelope/参数，以及旧 service 的父结果冻结回归，**不等于真实 catalog 闭环，也不等于完整新 PG worker 实际联调验收**。未恢复用户 18:22 已取消的任何并发压力或额外故障边界工作。

最终判定：**有条件；限定源码主链未发现已证实阻断缺陷，真实 catalog 闭环待 A 提供既定联调条件。**
