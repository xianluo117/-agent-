# 最短启动与功能调用（本轮独立PG产品服务）

范围：离线合成数据库/HTTP；不启动生图、不访问真实模型/桶/图床；不生产迁移。用户18:22已取消压测/故障矩阵，本说明不要求这些测试。

## 1. 任务隔离环境
```powershell
# 在 D:\Code\xuanping
.\.venv\Scripts\python.exe -m venv .service-pg-20261117-venv
# 若环境已存在不要重复创建。pip仅任务临时目录且禁用全局缓存。
$env:PIP_CONFIG_FILE='NUL'
New-Item -ItemType Directory -Force .service-pg-20261117-tmp | Out-Null
$env:TEMP="$PWD\.service-pg-20261117-tmp"
$env:TMP=$env:TEMP
.\.service-pg-20261117-venv\Scripts\python.exe -I -m pip --no-cache-dir install -r requirements-catalog-service.txt
```
依赖：既有FastAPI/SQLAlchemy2/psycopg3/Alembic；Uvicorn是ASGI进程适配器。环境与数据库不进入证据同步清单。

## 2. 一条命令运行正常业务闭环
```powershell
# 首轮与core-02证据已存在；复跑请选择未使用的新标识，不删除历史目录。
$env:CATALOG_SERVICE_SYNTHETIC_RUN='core-03'
.\.service-pg-20261117-venv\Scripts\python.exe -B tools/service_pg_live.py --execute --core
```
仅新建 `.service-pg-20261117-attempt01` 合成PG，动态127.0.0.1端口（非5432），初始化既有catalog两表，跑正式Alembic迁移，启动单个HTTP服务。执行真正导入→source绑定→任务注册→HTTP结果入库→同内容重放→GET查询及DB结果计数，然后停止自己的HTTP/PG并保留证据。若旧目录/日志已存在则拒绝覆盖，不删除旧证据。**不得不带--core启动原压测套件。** 真实外部模型/桶/图床未执行。

## 3. 持续服务启动配置（示例，无真实凭据）
由操作者为已授权专属数据库设置显式环境JSON，不读dotenv或密码文件、不打印连接串。必须先由catalog owner部署现有selection_catalog.import_batches/raw_rows，然后Alembic upgrade到0005_catalog_service。服务启动不会建表。真实部署另行授权。
```powershell
$env:CATALOG_SERVICE_CONFIG = @'
{"database_url":"postgresql+psycopg://SERVICE_USER:REPLACE_ME@127.0.0.1:65432/CATALOG_DB?sslmode=disable","principals":{"REPLACE_WITH_AT_LEAST_32_RANDOM_CHARACTERS":{"tenant_id":"tenant-a","org_id":"org-a","shop_id":"shop-a","permissions":["product:read","product:write","result:write"]}}}
'@
.\.service-pg-20261117-venv\Scripts\python.exe -B -m selection_pipeline.catalog_service_runtime --config-env CATALOG_SERVICE_CONFIG --port 8765
```
该示例不会自动创建数据库，65432不是已运行承诺；TLS示例只适用loopback离线测试。真实非本机部署需TLS和权限角色。服务仅绑定127.0.0.1，无Redis，无生图import/subprocess，无跨业务表写入。真实凭据不得放报告/argv/git。

## 4. HTTP顺序
Authorization: Bearer <服务凭据>；Content-Type: application/json。
1. `PUT /api/v1/products/123/source`：`{"tenant_id":"tenant-a","batch_id":"<existing accepted batch>","row_number":1,"source_generation":1}`。
2. `POST /api/v1/generation-tasks`：`{"tenant_id":"tenant-a","product_id":"123","source_generation":1,"request_id":"request-001","task_id":"task-001","input_digest":"<64 lowercase hex>"}`。
3. 生图方push `POST /api/v1/generation-results`，完整schema和摘要算法见CONTRACT.md。新结果201，完整同内容重放200，已真实PG提交才返回成功。
4. `GET /api/v1/products/123?tenant_id=tenant-a`：产品当前generation、公开normalized字段和results数组；每项有result_id/task_id/source_generation/assets(role/url/sha256)。最多100项，当前版本过滤；不返回证明base64或原始扩展字段。

curl示例（请求JSON保存为调用者自己的文件；不能把真实token或文件同步到证据）：
```powershell
curl.exe -X POST http://127.0.0.1:8765/api/v1/generation-results -H "Authorization: Bearer $env:CATALOG_CALL_TOKEN" -H "Content-Type: application/json" --data-binary '@result.json'
curl.exe 'http://127.0.0.1:8765/api/v1/products/123?tenant_id=tenant-a' -H "Authorization: Bearer $env:CATALOG_CALL_TOKEN"
```

## 5. 迁移与回滚
现有migrations/env.py只接受显式 `Config.attributes['url']` 和 `allow_online=True`。可由受控Python进程加载上述configuration()取得URL后调用 `alembic.command.upgrade(config,'0005_catalog_service')`。0005验证owner baseline，静态创建tenant_bindings/product_bindings/product_activations/generation_tasks/generation_results；不接管/替换产品来源快照。
回滚先停HTTP，再显式 `command.downgrade(config,'0004_backup_receipts')`，会删除本轮关联/结果/租户映射，故必须先备份；不删原始import_batches/raw_rows。未授权生产执行。正常闭环测试不执行压测或故障矩阵。
