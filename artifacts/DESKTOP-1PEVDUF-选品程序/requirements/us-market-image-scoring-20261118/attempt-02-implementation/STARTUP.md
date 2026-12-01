# 启动、迁移、真实初筛桥接与使用

requirement_id=us-market-image-scoring-20261118；attempt-02-implementation。
以下为以后运行负责人执行的步骤；**本轮未执行真实PG迁移、服务启动、真实图片下载或模型调用，未部署。** 不把现有5432或前序单品环境当本模块测试资源。

## 1. 环境与权限

从D:\Code\xuanping源码运行Python3.11+。复用FastAPI/SQLAlchemy/psycopg/Alembic栈；requirements-catalog-service.txt现含Jinja2和Pillow。必要时在获准的新运行环境安装该清单，勿修改正在运行的旧服务环境。本轮只把Pillow/Jinja2/pypinyin及MarkupSafe装到`.image-scoring-deps/`，未改既有venv；该任务依赖目录不是部署包、不进SOURCE-HASHES/同步清单。

评分密钥使用**Windows当前运行用户的DPAPI**加密后存PG，scope绑定org/shop/config_version。Web与worker在同一现有产品服务内、同运行用户解密，不需要另设明文key文件。迁机/换运行用户前要安排凭据重新配置和未完成批次处置；不能丢旧DPAPI用户资料后声称旧队列仍能解密。非Windows环境当前明确不支持这项加密实现。

沿用`selection_pipeline.catalog_service_runtime`显式注入`CATALOG_SERVICE_CONFIG`，不加载.env，不回退前序凭据。顶层database_url/principals/result_limits保持既有合同；不要将评分LLM key放进该JSON或argv。

在原有principal权限集合中，按角色显式授权：
- 查看：`product:read`或`image-score:read`。
- 主动评分：`image-score:write`，并授予上述读权限以查看产品/配置版本。
- 配置模型：`image-score:configure`，并授予读权限。
- 生产者来源/初筛桥接：既有`product:write`，不是普通viewer能力。

tenant/org/shop仍由服务端token绑定，不允许浏览器自选归属。报告无真实token。反向代理/访问层必须使用HTTPS，不能记录Authorization、请求体中的api_key或原始图片；runtime默认127.0.0.1，访问日志关闭。页面token只内存，页面重载/断开即清空；密钥提交后即清空输入。

## 2. 数据库基线与0007迁移

先由catalog owner确认已有selection_catalog.import_batches/raw_rows基线和0001–0006正式迁移已按既有指南应用。旧0005验证在线owner基线，不能用create_all或offline head输出冒充全链迁移。新0007只创建本模块五张表，不修改旧筛选结论或生成图片合同。

已经获准真实数据库维护时，使用现有安全注入配置：

```python
from alembic import command
from alembic.config import Config
from selection_pipeline.catalog_service_runtime import configuration
url, _ = configuration('CATALOG_SERVICE_CONFIG')
cfg = Config('alembic.ini')
cfg.attributes['url'] = url
cfg.attributes['allow_online'] = True
command.upgrade(cfg, '0007_image_scoring')
```

这是未来有副作用的维护片段，本轮未运行。不要对未知库自动建表/升级，不使用生产5432试探。离线已实际执行的仅`0006_temu_records:0007_image_scoring` SQL生成和SQLite外部PG替身。

## 3. canonical来源合同及真实初筛桥接

原始XLS/XLSX没有本轮样本，**未声称已实现店雷达原始表头自动映射**。最小可执行canonical JSON记录如下（下列均示意，不作真实商品/初筛通过证据）：

```json
[{
  "source_platform": "1688",
  "product_id": "123",
  "product_url": "https://detail.1688.com/offer/123.html",
  "title": "来源原始标题",
  "main_image": "https://PUBLIC_IMAGE_HOST/item.jpg",
  "dianleida_category": "来源原表的完整类目路径"
}]
```

也接受`main_images`字符串列表（同品最多前8个不重复图）。类目优先`dianleida_category`，其次明确原表`source_fields`中的`店雷达类目/商品类目/类目`；不使用旧category阶段的long_pants兜底。来源必须准确保留原表类目，不人工臆造美国类目。图片需要公网HTTPS、443、可解码PNG/JPEG/WebP，不跟随重定向/读取本机内网。

### 3.1 既有来源导入与活动绑定

先用既有离线preview（不会筛选）：
```powershell
<python> -B -m selection_pipeline.catalog_import import --file <canonical.json> --org <ORG> --shop <SHOP> --mode dry-run
```

旧catalog_runtime CLI默认仍绑定前序隔离任务，不要复用其硬编码环境；一般运行负责人可在既有catalog owner中显式注入通用CatalogStore。示例只在获准PG里执行：

```python
from selection_pipeline.catalog_service_runtime import configuration
from selection_pipeline.pg_product_number import create_number_engine
from selection_pipeline.catalog_pg import CatalogStore
from selection_pipeline.catalog_import import preview_file
url, principals = configuration('CATALOG_SERVICE_CONFIG')
# 显式选择已授权tenant，不打印token/config。
p = next(v for v in principals.values() if v['tenant_id'] == 'AUTHORIZED_TENANT')
engine = create_number_engine(url)
try:
    path = 'APPROVED_CANONICAL_FILE.json'
    repo = CatalogStore(engine, org=p['org_id'], shop=p['shop_id'])
    preview = preview_file(path, org=p['org_id'], shop=p['shop_id'])
    receipt = repo.commit_file(path, preview_id=preview['preview_id'],
        expected_file_sha256=preview['file_sha256'], actor='AUTHORIZED_OPERATOR')
finally:
    engine.dispose()
```

之后原有`PUT /api/v1/products/{pid}/source`提交`tenant_id/batch_id/row_number/source_generation`显式激活。导入accepted**不是**初筛通过；此时UI会显示缺初筛，不可提交评分。

### 3.2 从真实旧flow导出初筛

在同一canonical来源、同一源代已确实完成原sku/spec/title/category的前提下，由获准操作者显式选择正确旧flow数据库及product_key：

```powershell
<python> -B -m selection_pipeline.image_scoring_bridge --flow-db <APPROVED_FLOW_DB> --product-key <EXACT_PRODUCT_KEY> --output <NEW_PRIVATE_PRESCREEN_JSON>
```

模块只用SQLite URI mode=ro与query_only，不启动旧Storage构造/不跑任务/不调用模型，不发现私有路径、不读checkpoint。输出只创建新文件，含4阶段实际task_id/成功/通过及规则版本、flow-run引用、完整canonical source摘要与真实flow generation；任何失败/未完成/排除都会拒绝导出。输出不含原SKU完整响应。

由可信生产者发：
`PUT /api/v1/products/{pid}/prescreen`（product:write）：
```json
{"tenant_id":"AUTHORIZED_TENANT","source_generation":1,"snapshot":{"schema_version":"catalog.prescreen/1","reference":"flow-run:REAL_RUN_ID","source_digest":"FULL_CANONICAL_SOURCE_SHA256","source_generation":1,"stages":{"sku":{"task_id":"REAL_SKU_TASK","status":"succeeded","result":{"result":{"status":"success"}}},"spec":{"task_id":"REAL_SPEC_TASK","status":"succeeded","result":{"decision":"pass","data":{"rule_version":"ACTUAL_RULE_VERSION"}}},"title":{"task_id":"REAL_TITLE_TASK","status":"succeeded","result":{"decision":"pass","data":{"rule_version":"ACTUAL_RULE_VERSION"}}},"category":{"task_id":"REAL_CATEGORY_TASK","status":"succeeded","result":{"decision":"pass","data":{"rule_version":"ACTUAL_RULE_VERSION"}}}}}}
```

以上仅合同形状，不是让人手填通过；实际snapshot直接读取exporter结果提交。PG校验完整source_digest与目标generation一致并只绑定当前已存在活动商品，同代不同snapshot409，不自动创建产品。flow generation与PG source_generation必须准确一致；不一致先由owner核对来源/激活映射，不改数字冒充。来源补类目或SKU输入更新后必须重新取得该完整来源的初筛证据，旧摘要不能套新源。

信任边界明确为**authorized_producer_attested**：服务验证scope/来源/代次/阶段合同，不远程重新执行所有旧筛选，也不提供防恶意管理员伪造的签名系统。现阶段原业务无更直接的通用初筛PG事实，因此这是最小可追溯适配，不把accepted当pass。上游未来可直接按同合同发送，不用复制DB。

## 4. 启动和前端操作

在获准空闲端口、运行用户和配置准备后，用现有入口：
```powershell
<python> -B -m selection_pipeline.catalog_service_runtime --config-env CATALOG_SERVICE_CONFIG --port <AUTHORIZED_FREE_PORT>
```
本轮未运行此命令、未改变现有服务。运行端口不能猜用当前5432/旧服务端口。

- `/products`：真实活动来源/店雷达类目/初筛状态，只读，不触发模型。
- `/image-scoring`：同服务的实际业务评分页面。先输入本服务Bearer token（仅内存），有configure权限才显示模型编辑表单。
- 填写OpenAI兼容HTTPS base_url（例如实际供应商v1路径）、明确支持图片的model、api_key并保存；页面脱敏GET确认版本。留空key表示保留旧key。保存本身零模型调用。
- 选择当前页1–50个有真实pass初筛的产品，预览图数/类目/模型版本，确认费用后显式提交。翻页清空选择（界面已说明），支持产品及批次分页。缺图/类目项可保留不足记录但不发模型。
- 后台由同app lifespan每2秒扫描durable queued，一品/请求顺序执行、可同品多图。HTTP GET不执行任务，页面不自动轮询/重发付费调用。
- 手动刷新批次看逐品状态，历史按产品可回读。模型已改时旧预览409要求刷新，不静默换模型；旧批仍解密旧版本配置。同幂等键同请求返回原batch，新评分必须新key新批，不覆盖旧结果。
- 缺图/不可读/无视觉/JSON不合法明确失败或不足，无纯标题后备；网络结局未知保存unknown，不自动重新计费。10分钟未完成的running在后续扫描标unknown，不自动回pending。

## 5. 结果与物理边界

实际发送的是下载后解码验证的图bytes（base64 data URI）及显式image_id/product_id标签，不是仅把图片URL当标题文字。模型POST前PG保存实际图sha256/input_digest；结果保存四维/程序总分/简短理由/可见图证据/风险/不足/模型与规则版本/时间。`capture_basis=scoring_time_download_not_import_time_verification`只证明评分时实际字节，不能证明URL在导入当时未变化。仅供同类目/同版本辅助比较，无实时市场数据或销量概率。

普通viewer可看授权公开字段但不能PUT配置或POST付费；API key不出GET、不进输入快照/日志/URL/本地浏览器存储。生成图/图床/AutoExcel不由本模块启动，原pass/exclude/eligible不被评分写回。

## 6. 回滚/未验

本轮无真实DB写入或上线。未来撤回评分版本：暂停新增评分入口及本worker的部署版本，不停原有业务服务，不删unknown或成功结果。0007降级会删除本模块五表（含历史密文）；必须先备份并获批，不碰owner原source表/旧筛选表。迁移代码、离线SQL、SQLite替身不等于真实PG已验；浏览器未验，外部供应商/模型未调用。
