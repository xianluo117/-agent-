# 启动与独立部署说明
requirement_id=temu-product-integration-20261117 / task_id=catalog-temu-20261117 / attempt-01

## 选品接收端
复用现有requirements-catalog-service.txt（FastAPI/uvicorn、SQLAlchemy、psycopg、Alembic）。本轮未引入Redis或新框架。运行目录D:\Code\xuanping。

1. 运维显式配置独立选品PG，保留已有catalog owner baseline与0005服务表；本轮新增0006_temu_records。禁止在不明现有库上自动建表/迁移。
2. Alembic使用现有安全入口：构造Config('alembic.ini')，attributes['url']=显式postgresql+psycopg URL，attributes['allow_online']=True，再command.upgrade(config,'0006_temu_records')。本轮仅在任务全新隔离PG执行验证，未授权部署/生产迁移。
3. CATALOG_SERVICE_CONFIG由操作人注入受保护环境JSON，结构仍为database_url和principals；principals每个token映射tenant_id/org_id/shop_id/permissions。token至少32字符。接收需要temu:write，查询需要temu:read；旧product:read/product:write/result:write权限保持独立。不要将真实配置、token、URL写到报告或命令输出。
4. 启动命令：`.service-pg-20261117-venv\Scripts\python.exe -B -m selection_pipeline.catalog_service_runtime --config-env CATALOG_SERVICE_CONFIG --port 8765`。只监听127.0.0.1，跨机器TLS/网关部署不在本轮执行范围。
5. 禁用隐式PG*环境发现；服务不会加载dotenv或发现另一项目配置，也不会启动/探测autoexcel或生图。只依赖自身PG，远端程序不运行不影响启动与原接口。

## 集成
HTTP合同见同目录CONTRACT.md，路径采用/v1/temu/generation-records（旧生图仍/api/v1/generation-results）。接收端不访问任何发方文件路径、不下载图片、不读取另一数据库、不跨工程import或subprocess。
发方应配置自己的base URL、token、tenant及持久producer实例身份；本地生成记录与待同步outbox独立。生成成功不能等待选品HTTP，恢复时使用原payload和幂等键补传。401/403应修配置后再发，409须检查键复用问题，不应自动更换键掩盖冲突。

## 离线验收
任务专属venv复用既有已安装依赖；验收脚本tools/temu_pg_live.py由独立测试writer开发并主Agent审查。正常验收命令：`.service-pg-20261117-venv\Scripts\python.exe -B tools\temu_pg_live.py --execute --run-id <全新小写标识>`。真实跨端窗口命令：同解释器运行`tools\temu_pg_live.py --serve-cross --run-id <全新标识> --seconds 900`；HTTP18765若占用即拒绝，不终止他人进程。READY提供本任务STOP路径，可由本任务owner写入标记正常收尾，finally只关闭自建进程，保留文件。不得重复使用已有run-id，不对旧cluster运行停止命令；只能非5432 loopback PG。具体实际结果见TESTS.md。
真实双端联调窗口/合成凭据在CONTRACT更新；该凭据非秘密但严禁生产使用。测试结束主Agent只停止本任务自建HTTP/PG，不删除目录，保留日志且不将db/env加入同步清单。
