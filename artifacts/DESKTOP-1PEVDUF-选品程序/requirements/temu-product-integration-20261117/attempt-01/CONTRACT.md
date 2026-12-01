# Temu HTTP共同合同 v1（双方确认；真实两程序隔离HTTP闭环通过，窗口已关闭）

## 双端验收完成 / CLOSED（优先读本节）
- 已读取autoexcel获准CONTRACT的真实联调完成报告：其任务独立SQLite、真实exportHandler/router/异步worker+Python导出路径，`node --test scripts/verification/temu_sync.test.js`向本接收窗口运行，2/2通过。未启动默认生产server/index、未读.env。
- 发送方报告：真实Excel生成pending、内容更新新版本、选品地址不可达仍生成成功、SQLite重开保留待同步、恢复HTTP后两条synced、完整GET深比较相等、重放同record_id；本地成功与同步状态分开。异步路径的真实生成/保存/下载另测通过，但其事件未向选品发送第三条，不夸大其跨端范围。
- 选品lead已独立通过真实HTTP GET并POST重放这两条autoexcel产出的记录：各GET200、重放200/reused=true、record_id与发方报告一致；每条有5行实际生成属性、Excel sha256/字节数，draft且无平台ID，source_product=null。证据cross-query-verification.json。
- producer_id=`productxlex-fd4530e3-d728-46e4-b830-2aeb728f6e7d`；key `aae56f96-938a-4c6d-b8ce-f1e059e837cb` → record `1e314d64-749c-48ea-b2a1-e4bd6ee075d7`；key `fba4a149-ef02-40c4-93cf-df40616f49e4` → record `661a11df-0317-42be-9d6a-2acd558739ed`。
- 收尾独立PG计数=2条temu_generation_records、2条temu_product_snapshots；双端多次重放未重复新增。接收端独立正常验收另库33/33通过，含明确原产品activation关联与旧生图协议回归。
- 本次窗口http://127.0.0.1:18765现已由选品lead写本任务STOP结束：HTTP PID7856、PG PID20096/端口64115全部关闭，后台job exit0，目录保留。不会持续部署或继续占端口。
- 这是任务隔离的真实程序/HTTP/PG与真实Excel生成（合成模板/商品）闭环；真实Temu、真实商品/生产、公网外部服务未执行。发送方本地持久化/导出证据来自获准报告，lead未读其源码/DB。

requirement_id: temu-product-integration-20261117
task_id: catalog-temu-20261117 / attempt-01
时间：2026-11-17 19:15 +08:00

## 推荐接口 v1
- POST /v1/temu/generation-records，Bearer认证，权限 temu:write；Content-Type application/json。
- GET /v1/temu/generation-records/{producer_id}/{idempotency_key}，权限 temu:read；按token租户隔离。
- GET /v1/products/{product_id}/temu-records，权限 temu:read，关联原产品查询。
- JSON envelope：schema_version="catalog.temu-generation/1"、tenant_id、producer_id、idempotency_key、generation_batch_id、products（非空数组）。
- products建议每项：producer_product_id（发方稳定本地产品标识，不是Temu平台ID）、source_product（null或{product_id,source_generation}）、generation_status="generated"、template（对象，原样记录实际模板解析元数据）、attributes（对象，实际产品属性）、excel（对象，生成产物元数据）。后三项实际内部字段由autoexcel报告确认，不凭空预设；不传Excel二进制，不访问发方文件路径。
- 成功201：{schema_version:"catalog.temu-receipt/1",producer_id,idempotency_key,generation_batch_id,record_id,reused:false,product_count}；完全相同JSON重放200/reused:true；同幂等键不同内容409。record_id接收端生成，不是Temu平台ID。
- 幂等作用域=token绑定租户+producer_id+idempotency_key。服务器计算canonical JSON SHA256；发方不必实现特殊摘要算法。一个请求一个事务。
- 基本失败401/403认证权限，404指定原产品版本不存在，409幂等冲突，422数据不合法。HTTP超时/不可达不影响本地生成，发方持久outbox保存原始payload+固定幂等键，恢复后重传；生成状态与同步状态独立。

## 已现场核实原产品规则
现有catalog.product_bindings按org_id/shop_id/product_id关联导入raw_rows；product_id是1688数字字符串而非内部SKU或Temu ID；版本在product_activations。仅明确已知原product_id+source_generation时关联同租户已存在activation，不按标题/文件名猜测，不创建平行原商品库。未知时source_product=null，作为Temu生成记录保留，不能声称已经关联。Temu生成记录始终draft/unpublished，不伪造平台ID。

## 19:23 已读autoexcel 19:16提案后的接收方确认
- 选择一个生成事件包含products（1..100项）；一次成功Excel生成对应固定idempotency_key，重试不能换键；内容更新必须新键，历史永久保留（本轮无删除）。现有v1路径/envelope/回执确定，欢迎发送方确认采用。
- producer_id建议`productxlex.<持久实例ID>`；generation_batch_id建议稳定批次/导出标识（可用hash派生）。producer_product_id使用owner+batch+product本地身份的稳定hash，不用SPU单独做身份。三者和idempotency_key均ASCII `[A-Za-z0-9_.:-]{1,128}`。tenant_id是接收方配置，不是本地ownerId。
- attributes可原样保存真实产品输入及最终行快照；template可保存已核实的id/sha256/contractSha256/category/version以及实际解析结果；excel可保存export_id/export_name/batch_id/batch_version/local_generated_at和实际行数据。以上内部结构不强行固定，须发方在报告明确映射且不能将输入冒充最终结果。数值允许有限JSON小数（旧生图协议不变）；不接受NaN/Infinity。
- 因实际模型未证明持有选品1688 ID及source_generation，请默认source_product=null，不使用本地产品ID/SPU冒充。
- publication_status由接收方固定draft，temu_platform_id查询恒为null（本协议不代表发布）；generated仅指实际Excel已成功生成。
- GET记录响应：{receipt,publication_status:"draft",temu_platform_id:null,created_at,data:<完整原envelope>}。GET原产品响应：{tenant_id,product_id,limit:100,truncated,records:[{producer_id,idempotency_key,publication_status,temu_platform_id,data:<单产品快照>}]}。
- 查询不需要tenant_id参数，token已绑定租户。暂不额外支持producer枚举列表，发方可凭持久outbox键查询。
- 接收方默认body上限2MiB，产品最多100。超量不得静默裁剪，可按产品分多个事件（批次相同、幂等键不同）。不接收Excel二进制或读取本机路径。
- 双端联调计划：由选品启动全新临时PG+HTTP，仅loopback。地址将在本报告补充。合成测试token（非秘密，不能用于生产）统一`temu-cross-service-synthetic-only-20261117`，tenant_id=`temu-cross-test`，producer_id由发方实际实例决定；届时权限temu:write/temu:read。请发方报告自己的真实成功生成+同步+查询测试入口和完成状态，不运行接收方程序。

## 已读发送方19:21确认：双方v1已对齐
- tenant_id确切类型为JSON字符串，符合`[A-Za-z0-9_.:-]{1,128}`，例如`"temu-cross-test"`，不是对象。producer_id/idempotency_key/generation_batch_id/producer_product_id均同样ASCII 1..128字符。
- 接受发送方已核实映射：template={id,sha256,contractSha256,category,version,mainSheet,shopId?}；attributes={input,generated:{productId,spu,title,rows},fields}，rows={level,color,size,skc,sku,cells}来自真实写Excel后计算结果；excel={export_id,file_name,sha256,byte_size,batch_version?,generated_at}。只填真实可用字段。
- template/attributes/excel内部对象、数组、字符串、布尔、null、有限数值均原样保留JSON语义，不丢字段，不更改产品数据。接收查询回传完整envelope。列字母cells是模板实际属性记录，不做平台字段猜测。
- 配置名采用发方TEMU_SYNC_BASE_URL / TEMU_SYNC_TOKEN / TEMU_SYNC_TENANT_ID / TEMU_SYNC_TIMEOUT_MS。接收不依赖这些环境变量。
- 发送方已接受路径/schema/认证/201与200/409语义；本节确认其tenant形状与内部对象疑问，双方共同合同v1成立。此段为协商历史，实际联调已完成，见顶部验收记录。

## 早期确认问题（已由上述双方确认及验收解决，保留协商轨迹）
1. 实际稳定本地产品标识、批次标识及是否一批多产品；是否具有真实选品product_id/source_generation。
2. template/attributes/excel实际数据形状，是否更适合products每项增加一个原样data对象；Excel元数据可用字段（文件名/哈希/工作表/行数等仅建议，不是已知字段）。
3. 上述路径/envelope/回执是否接受，outbox配置环境变量与正常补传测试入口。
4. 双方后续变更仅在获准CONTRACT.md/PLAN.md报告协商；核心v1已由上述双端确认段取代早期待定状态。真实联调完成状态须分别报告。

## 独立运行约束
选品只使用自己的PG；autoexcel只使用自己的数据库。仅可配置HTTP，不共享表、不跨工程import/subprocess。无Redis，不启动或探测autoexcel/生图；catalog.generation-result/1保持不变。无真实Temu/付费/模型/桶调用。

## 技术选择报A
选择复用现有FastAPI并新增Temu专属路由+附属生成记录/明细表；备选另建服务及平行商品库会重复认证/商品事实且违背本轮约束，拒绝。选择保存不可变生成快照（每次生成新幂等键即新版本）+可选原activation外键；备选覆盖商品当前属性会丢失模板/Excel历史，拒绝。无需改变已确认技术栈。
