# 功能交付报告 — catalog-service-pg-20261117 / attempt-01
requirement=service-pg-20261117；2026-11-17。按用户18:22纠偏：本轮交付功能，不做5/24压测、多实例故障矩阵或新增专项审查。

## 结论
**独立FastAPI服务→真实PostgreSQL18.7正常业务闭环已通过。** 正式启动模块、source绑定、任务注册、HTTP结果接收入PG、相同内容重放、GET产品查图和关联均有真实响应及DB计数证据。不是CLI receipt/outbox/SQLite/fakePG。

证据：`core-02/live-result.json`；`status=passed`，`mode=core-only`，`loads=[]`，`database_result_count=1`。

|步骤|实际结果|
|---|---|
|现有CatalogStore合成文件导入|accepted observation真实入原catalog快照表|
|PUT /api/v1/products/123/source|201，绑定该已存在accepted observation|
|POST /api/v1/generation-tasks|201，固定product/generation/request/input_digest|
|POST /api/v1/generation-results|201，PG结果和产品来源关联提交|
|同内容再次POST|200 reused=true；数据库仍只有1条结果|
|GET /api/v1/products/123?tenant_id=tenant-a|200，result-core/task-core、图片url/sha256均可见|

## 入口与共同合同
- 结果push：`POST /api/v1/generation-results`，schema=`catalog.generation-result/1`。
- 字段：tenant_id/product_id/source_generation/request_id/task_id/result_id/input_digest/assets(role,url,sha256,content_base64)/payload_sha256。
- 任务必须先注册。Bearer凭据服务端绑定tenant、org/shop及权限；tenant↔scope数据库唯一持久绑定，不能凭客户端自报org/shop。
- 详细JSON、摘要算法、状态码、重放规则：`CONTRACT.md`。A已将该合同实送生图方；**未将合同送达等同于实际生图服务联调**。
- 正式启动：`.service-pg-20261117-venv/Scripts/python.exe -B -m selection_pipeline.catalog_service_runtime --config-env CATALOG_SERVICE_CONFIG --port 8765`。
- 显式环境JSON只有database_url和principals；不读dotenv/真实密码文件，不打印配置。最短安装、迁移、调用示例见`STARTUP.md`。
- 验收临时HTTP `127.0.0.1:61053` PID17680、PG `127.0.0.1:61048` PID17424已停止，不是当前常驻服务地址；需依STARTUP启动服务后再联调。

## 模型、实现与迁移
基线HEAD `4da9df4317fa77438fc0c8fe956da5fffc699830`，main，既有tracked未改，历史untracked保留，无commit/push。
复用selection_catalog.import_batches/raw_rows的权威来源快照；不建立平行商品字段库。新增tenant_bindings/product_bindings/product_activations/generation_tasks/generation_results仅存授权身份、显式来源代次和关联。
FastAPI+SQLAlchemy2+psycopg3+Alembic沿用已确认栈，Uvicorn提供独立ASGI进程，无Redis，无生图import/subprocess，不读生图源码、不写生图表。
`0005_catalog_service`为冻结增量迁移，校验旧catalog baseline后创建本轮表，不动态引用模型，不接管或删除原catalog。新合成库先显式建原两表后走正式迁移。回滚至0004删除本轮关联数据并保留原始快照；回滚步骤已提供，本轮未执行生产迁移/回滚或新增故障测试。

结果校验资产证明字节hash后仅持久化去base64的元数据及完整请求摘要；不把PG当图床。GET返回公开产品字段及当前代次最多100项结果，不返回来源扩展字段/证明字节。短事务和数据库唯一约束保留实现，但本轮没有容量/并发性能验证声明。

## 执行范围与失败记录
- 首轮正常业务5个HTTP步骤和真实PG计数均通过；总状态cleanup_failed，因为HTTP结束后立即检测监听关闭产生时序问题。原`live-result.json`未覆盖。随后核实原任务监听及进程已消失，修正有界退出等待。
- core-02使用正式runtime入口重跑同一正常闭环，通过且HTTP/PG清理确认均成功。Windows受控终止HTTP进程returncode=1是清理动作，不是业务失败。
- 安装初期pip卡在全局cache相邻临时文件；未排查旧Temp，禁用缓存并使用新任务临时目录后安装完成。中断/取消不当作业务验收失败。
- 依赖和AST/正常payload校验通过，详细版本见TESTS。
- **5/24压测、多实例故障矩阵、新增专项审查按用户取消；不是待补验收阻塞项。**
- **真实生图服务端到端投递、真实外部模型/桶/图床联调未执行。** 当前HTTP发送者为合成测试客户端，图片URL与证明内容为替身。hash通过只证明提交字节一致，不证明URL可达或图像可用。

## 证据与保全
`SOURCE-HASHES.json`绑定交付源码及复用关键源码；`SYNC-MANIFEST.json`仅列允许同步的报告/日志/哈希文件source_path+sha256。A仅scp白名单，不同步源码、.venv、数据库、配置或凭据。任务集群停止后保留，不删除旧成果。本轮目标为离线功能落地，不代表已生产部署。
