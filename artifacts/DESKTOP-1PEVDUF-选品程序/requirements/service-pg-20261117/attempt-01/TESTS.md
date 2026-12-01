# 必要功能回归 — 实际范围
按用户18:22纠偏仅正常闭环；5/24压测、多实例故障矩阵与新增专项审查取消，旧脚本保留但未运行对应套件。

## 通过
1. 中断后AST：catalog_service.py/catalog_service_schema.py/0005_catalog_service.py/tools/service_pg_live.py语法通过。
2. 任务独立环境实际导入FastAPI/SQLAlchemy/psycopg/Alembic/Uvicorn/httpx；正常payload校验通过，原catalog metadata仍为两表。
3. 真实合成PostgreSQL18.7+单独HTTP进程，正式runtime模块启动：`CATALOG_SERVICE_SYNTHETIC_RUN=core-02` 后执行 `python -B tools/service_pg_live.py --execute --core`。
4. 原CatalogStore.commit_file真实导入source observation；PUT source201；POST task201；POST result201；重复POST200/reused；GET200可查result/task/image元数据；直接SQL结果计数=1。详见core-02/live-result.json，不以退出0代替这些业务断言。
5. core-02服务/PG均停止：HTTP PID17680/port61053 stopped=true；PG PID17424/port61048 server_stopped=true,pid_exited=true,port_closed=true。受控终止HTTP的returncode=1是清理动作。

## 首轮记录未覆盖
根目录live-result.json：正常业务同样通过，但清理检测HTTP端口关闭过早，status=cleanup_failed，整体退出2。随后独立进程/端口检查确认未残留，退出等待已修正；复核core-02通过。原证据保持，不把首轮整体写成通过。

## 依赖实际版本
Python3.12.0；FastAPI0.163.1；SQLAlchemy2.0.58；psycopg3.3.9；Alembic1.20.1；Uvicorn0.54.0；httpx0.28.1。安装在本任务.service-pg-20261117-venv，不修改其他项目环境。

## 未执行/不作声明
- 真实生图服务HTTP端到端投递未执行；本次发送者为合成HTTP客户端，不读生图源码。
- 真实模型、1688、桶、图床、付费接口未执行。图片url为example.invalid，内容证明为替身；不证明URL可达、图片格式/视觉质量。
- 未执行生产部署、迁移、回滚。隔离库upgrade成功；downgrade说明已提供但本轮未实际执行。
- 不跑历史依赖跨目录的test_catalog_assets/test_catalog_storage_bridge，不把历史测试当新通过；未宣称全仓库回归通过。
- 高并发容量和专项边界矩阵按用户取消；业务中的权限/版本/hash/唯一约束实现保留，不以实现存在冒充专项测试通过。

交付代码hash见SOURCE-HASHES.json。REVIEW只保留已做预审及处理说明；范围纠偏后未另启审查专项。
