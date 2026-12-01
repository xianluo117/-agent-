# 已确认服务间合同 — catalog.generation-result/1

依据用户最新明确协调指令，替换此前pull+ack及imagegen.catalog-result提案。仅只读核对获准的选品 CONTRACT.md：该文件18:15草案字段与本指令一致，草案待定措辞以用户最新确认覆盖。尚未据此宣称真实HTTP联调通过。

## 固定HTTP push
POST /api/v1/generation-results。Bearer token仅单tenant result:write，由选品配置tenant→org/shop，生图不得推测相等。不跨库、不import/subprocess选品，不从结果自动建商品。
JSON字段且仅这些：schema_version='catalog.generation-result/1',tenant_id,product_id,source_generation（正整数且非bool）,request_id,task_id,result_id,input_digest（64lowerhex）,assets,payload_sha256。
assets每项且仅role,url,sha256,content_base64。role 1..64 ASCII标识；url HTTPS、无userinfo/fragment、<=2048；不拉取任意URL。内容base64解码真实PNG，服务真实核hash。1..16项，总decoded<=1MiB，整个请求<=2MiB。
payload_sha256：移除自身后json.dumps(ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':')).encode('ascii')计算SHA256。数组顺序有意义，禁止重复键/未知字段。
201新结果PG提交，200同内容重放，409身份/来源冲突，404缺产品/任务，403tenant不符，422内容hash/digest/格式，413体积超限，503数据库不可用。网络超时只重放PG outbox里完全相同结果对象，不重生成模型、不更换result_id规避冲突。

## 产品来源与执行顺序
产品必须已从采集accepted raw row建立，不另造平行库、不手工逐条补绑。
管理端PUT /api/v1/products/{product_id}/source body {tenant_id,batch_id,row_number,source_generation}，选品验证已有accepted行。
1. POST生图 /v1/tasks 获task_id，任务初态held，不可执行。
2. POST生图 /v1/tasks/{task_id}/activate 自动调用选品POST /api/v1/generation-tasks body {tenant_id,product_id,source_generation,request_id,task_id,input_digest}；使用单独task_token配置，注册成功才queued。
3. worker执行→PG完整结果和outbox原子提交→HTTP自动push→选品PG关联成功→outbox delivered。
4. GET选品 /api/v1/products/{product_id}?tenant_id=... 核实真正产品关联。只有outbox不算闭环。
未知商品/任务不创建，过期版本不覆盖，跨tenant拒绝。用户不需逐图手绑。

## 生图API与旧manifest适配
Bearer配置token→tenant。POST /v1/tasks body精确字段 {tenant_id,product_id,source_generation,input,assets}；input为完整imagegen.input/1.0.0，assets是relative_path→base64内容对象。Idempotency-Key必需，同tenant/hash重放同任务，异内容409；request_id另有唯一约束防绕过unknown。
外层product_id必须与input.product.product_key相同；外层正整数source_generation必须与旧input.product.source_generation的规范十进制字符串完全匹配，所有asset_generation照旧同代验证。不能猜generation-1→1。适配发生在生产者冻结输入之前，重新计算原input_digest。
GET /v1/tasks/{id}；GET /v1/tasks/{id}/result；POST /cancel；POST /activate。其他租户id等同不存在404。

## 稳定role与边界
每logical_job_id使用 j+SHA256(logical_job_id UTF8)前40hex，再加_original或_processed。role共50/51字符，稳定唯一；同一请求若hash截断碰撞将在结果构建时拒绝（不悄合并）。完整job/color/slot/父图/执行摘要/manifest/source assets留在生图PG结果GET查询，不塞入选品精确字段。
每色三槽，每槽保留原图和processed图两项，所以每色6项；本轮单task最多两色=12项，三色18项提交明确422 CATALOG_ASSET_LIMIT_MAX_TWO_COLORS_PER_TASK，调用方须按颜色拆完整三槽任务（不同request_id），不能截断。输出字节实际超1MiB明确unknown/错误，不投递残缺结果。
离线图床identity transform，原图和processed字节可相同但role不同；https://assets.example.invalid/offline/... 明确是不可真实访问的替身URL。真实图床发布/真实模型吞吐均未验，不能视为产品图片可达。

## 配置隔离
IMAGEGEN_CATALOG_CONFIG_JSON按tenant配置{url,task_token,result_token}。无默认token，不读.env；日志不输出token。offline=1仅允许loopback catalog服务，禁止真实远端调用。存活API默认127.0.0.1。
当前状态：合同已获用户确认；实现进行中；真实选品PG HTTP闭环未验。
