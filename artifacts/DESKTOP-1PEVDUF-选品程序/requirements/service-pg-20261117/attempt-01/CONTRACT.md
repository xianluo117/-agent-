# 接收合同 catalog.generation-result/1（已实现HTTP边界）
18:22用户确认继续该push合同，A已实送生图方；来源/任务/结果关联规则已确认，不再等待技术选择。服务接收方已实现以下入口，正常PG HTTP闭环已通过（core-02/live-result.json，正式runtime启动，201/201/201/200/200及DB结果计数1）；外部模型/桶/图床真实联调未执行。合同送达不等于双方真实HTTP联调完成。
原18:15草案保留的“建议”字段以本文精确JSON作为当前接收实现；若生图方变更字段须显式同步，不隐式兼容。

## 路径与认证
- `POST /api/v1/generation-results`：生图服务 HTTP 投递，Bearer token 绑定单一 tenant、result:write 权限。
- `GET /api/v1/products/{product_id}?tenant_id=tenant-a`：产品及当前版本与已入库结果，需 product:read。
- `PUT /api/v1/products/{product_id}/source`：产品库管理权限，显式关联已有 accepted observation；不是生图方接口。
- `POST /api/v1/generation-tasks`：产品库管理权限，派发前注册 task_id/request_id/input_digest 与现有 product/source_generation；不是结果自动创建产品。
生产须 TLS 和独立服务凭据；离线只绑定127.0.0.1。拒绝无认证401、scope不符403。token只来自显式配置，不读dotenv，不进日志。服务间无需共享数据库。

## 结果 JSON（建议精确形状）
```json
{
  "schema_version": "catalog.generation-result/1",
  "tenant_id": "tenant-a",
  "product_id": "123",
  "source_generation": 1,
  "request_id": "request-001",
  "task_id": "task-001",
  "result_id": "result-001",
  "input_digest": "<64 lowercase hex: pre-registered input commitment>",
  "assets": [
    {"role": "main", "url": "https://assets.example.invalid/result.png", "sha256": "<64 lowercase hex>", "content_base64": "<image bytes encoded as base64>"}
  ],
  "payload_sha256": "<canonical envelope digest excluding payload_sha256>"
}
```
建议离线验收用 content_base64 携带字节，服务实际算 sha256，避免仅校验hash格式就声称校验图片内容。正式对象存储引用方案可后续约定可信签名/受控拉取；本轮不进行任意URL抓取、无SSRF入口。内容证明字段需生图方协商，未确认前不声称兼容现有 result 包。限制请求2MiB、assets 1..16，解码总字节1MiB；url为HTTPS无userinfo/fragment，长度<=2048；role为1..64 ASCII标识。结果存资产元数据/关联，不作为图床；图片持久可达性本轮不保证，离线URL为mock。

payload_sha256 规则：移除自身字段，Python `json.dumps(obj,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':')).encode('ascii')` 的SHA256；整数generation，不接受bool/浮点；重复JSON键、额外未知字段拒绝422。数组次序参与摘要。该摘要不是认证，Bearer是认证。

## 状态及重放
- 201：新结果与产品关联已在PG事务提交；body `{ "result_id":"result-001", "reused":false }`。
- 200：同tenant/result_id且完整规范化内容相同；`reused:true`，无第二条关联。
- 409：同result_id不同内容、task/result身份绑定冲突、source_generation不等于当前版本或注册任务版本。
- 404：授权范围内产品/任务不存在；不泄露另一租户对象。
- 403：请求tenant不匹配认证tenant。
- 422：格式、payload digest、资产bytes/hash或已注册input_digest不符。
- 413：体积超限；503：数据库暂不可用（安全错误，不返回SQL/连接字符串）。
客户端对超时/503重试完全相同请求；不得重生成result_id规避冲突。当前版本门优先于重放：若产品已切换到新source_generation，旧版本即使曾入库、完全相同重放也返回409，不回滚当前版本。不同task结果可累加到同产品；同task限定一个结果。本轮接收成功不是本地outbox/receipt，而是PG关联结果可GET查出。

## 来源和任务管理 JSON 建议
PUT source body：`{"tenant_id":"tenant-a","batch_id":"<existing import preview_id>","row_number":1,"source_generation":1}`。服务验证该行accepted且product_id匹配；初次1，后续只能当前+1，完全一致幂等；同代不同来源409。
POST task body：`{"tenant_id":"tenant-a","product_id":"123","source_generation":1,"request_id":"request-001","task_id":"task-001","input_digest":"<64hex>"}`。任务注册不调用生图、不执行CLI，不对任意来源版本自动补记录。

映射：既有输入 `schema_version=imagegen.input/1.0.0`、tenant_id/request_id/input_digest、product.source_generation 已在本库 catalog_assets.py 可见；既有结果 `items` 与 assets 转换及 result_id 规则需生图方确认。token→(org_id,shop_id)来自服务端显式配置；product数据来自已有selection_catalog.raw_rows.evidence.normalized。
本轮实现固定content_base64作为必选内容证明，已由合成HTTP客户端跑通；不再以技术选择等待阻塞功能交付。URL仅存引用，不主动抓取、不保证其内容与证明字节一致；不校验图像解码/视觉质量。旧包items→assets及result_id仍须发送方按本合同显式适配，未做实际生图方端到端验证。

GET响应：tenant_id/product_id/source_generation/normalized/results/result_limit。normalized只含product_id/source_platform/product_url/title/main_image；results每项result_id/task_id/source_generation/assets，assets仅role/url/sha256，无base64。当前版本最多100项，尚无翻页接口。错误body为`{"detail":"稳定错误码"}`，成功source/task均有reused。
