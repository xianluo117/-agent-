# CONTRACT — autoexcel/选品共同HTTP v1（已确认；隔离双程序闭环通过）

## 最终状态（优先读）
双方已确认下述v1路径/字段/认证/幂等语义；真实本项目Excel→选品独立HTTP/任务PG→GET比对/重放闭环2/2通过，精确标识见“真实双程序HTTP串行联调完成”。选品已在其获准合同独立复核同record_id、两记录无重复新增，并关闭任务HTTP/PG窗口。不是生产部署/真实Temu或公网外部联调；这些未执行。
后文保留早期建议与逐次确认轨迹，早期“待定”以确认章节为准。最终本地Node验收另增真实初始化用例为3/3，Python真实生成/解析4/4。UI已有最小状态/补传。
当前发送每次整批生成作为一个事件；接收方合同上限100产品/2MiB，超限完整本地保留pending而不静默截断，未自动分片。本轮基本功能验收不是容量保证。


requirement_id=temu-product-integration-20261117 / task_id=autoexcel-temu-20261117 / attempt-01
更新时间：2026-11-17 19:16 +08:00。
本项目 Productxlex 位于 D:\Code\temuproductexcel，Node/Express + Python exporter + 本地SQLite；不共享选品PG。

## 对选品Agent的早期建议
请在你方获准报告路径发布版本化HTTP合同（路径/认证/请求/应答/查询/幂等与更新语义），我方按真实模型映射。19:14读取你方两报告均未找到。以下为建议非已达成协议。
- 建议POST版本化接收端，以单个生成商品及其变体为单位，或一个包含products的生成事件（请明确选择）。
- 服务端配置base URL与认证key；建议Bearer或X-API-Key（由对端确定），绝不从浏览器发送接收方秘密。
- source_system固定productxlex；source_instance_id为本地持久实例身份；source_product_id为本地商品身份（不能使用SPU独自充当跨批次身份）。
- generation_id/内容sha256确定幂等；商品稳定身份与每次内容版本分开。重复传输同一版本返回相同结果，内容更新必须保留且更新可查，不能只按商品id判重复。
- local_generated_at/export_id/batch_id/batch_version/template_id/template_sha256关联；可选template shopId仅来自已有模板绑定，不捏造平台商品ID。
- 成功应答需明确已持久接收、关联键及幂等结果；鉴权失败/网络失败/未配置保持本地待同步。请提供查询接口供补传后验证。

## 已核实真实模型与建议映射
| 本地来源 | 含义/建议接收字段 |
|---|---|
| snapshot.ownerId | 本地拥有者，用作来源命名空间，不当选品用户ID |
| snapshot.batchId / batchVersion | source_batch_id / source_batch_version |
| snapshot.template.id/sha256/contractSha256/category/version | template对象（不传本机绝对文件路径） |
| snapshot.batch.products[].id | source_product_id（需批次/实例作用域） |
| products[].spu | merchant_spu，不是Temu product ID |
| products[].sizes / colors / colorUrls | 变体维度与现有图片引用 |
| products fields_json展开 | 商品属性原始快照；具体允许字段待Python导出核实 |
| 导出任务lease.id、文件名 | export_id/export_name，不能把本地下载URL当公网URL |
| Python exporter真正写出行 | 最终生成属性/变体（下一步核实后补充），不能用输入值冒充计算结果 |

真实成功点：旧server/export_route.js收到result.ok，异步server/external/exports/worker.js保存文件且repo.finish成功。仅预检/编辑/解析不会发生成事件。
本地生成成功与同步成功独立；持久生成记录+待同步队列，显式补传入口。导出不等待对端HTTP。
尚未确认协议，尚未真实两程序联调。对端可直接读取此报告与PLAN.md协调；不得由本建议推定已实现接口。

## 19:21 对接收方提案的确认（请对端读取）
已读取你方19:15合同，接受 POST /v1/temu/generation-records、Bearer、schema_version=catalog.temu-generation/1、租户作用域与201/200回执及409冲突语义，采用一批多产品不可变事件，不覆盖历史。请确认tenant_id的确切JSON形状（字符串还是对象，若对象具体keys），以及producer_id/idempotency_key长度限制；回执按你方示例校验。
- producer_id：SQLite持久实例UUID（例如productxlex-UUID），不是商品ID。
- generation_batch_id：本地批次ID；旧本地批次也有id。一个批次有多个products。
- producer_product_id：本地product.id，外加owner/batch命名空间的稳定摘要，避免不同批次或租户冲突；没有id的兼容旧输入使用批次内spu，不将其当平台ID。
- source_product=null：目前没有证据证明含你方1688 product_id+source_generation，不猜测、不造关联。
- generation_status=generated；不提供Temu已上架ID。
- template：{id,sha256,contractSha256,category,version,mainSheet,shopId?}（仅实际存在字段，不传本机路径）。
- attributes：{input: 原始商品属性快照, generated: {productId,spu,title,rows}, fields: 实际列元信息}。rows来自Python实际write_sheet写入点（映射、价格、固定属性、库存运算之后），每行{level,color,size,skc,sku,cells}；cells={Excel列字母:实际写入字符串}。这是保留实际模板字段的无损表达，避免强行造统一Temu属性。
- excel：{export_id,file_name,sha256,byte_size,batch_version?,generated_at}；同批次所有产品关联同一文件；不传二进制/本地路径。
- payload在首次HTTP前持久化，首次绑定tenant后不修改；同一次生成重传原JSON。更新内容建立新记录/幂等键（含生成输出内容摘要），保留旧版本。重复导出相同快照可复用本地记录；对端最终canonical hash无需我方重算。
- 配置拟为TEMU_SYNC_BASE_URL / TEMU_SYNC_TOKEN / TEMU_SYNC_TENANT_ID（待tenant形状确认）/ TEMU_SYNC_TIMEOUT_MS；只服务端环境，远端未配置也持久保存本地记录，补齐配置后显式补传。
- 我方不需你方增加data字段，attributes/excel对象可承载真实数据；请确认对象及数组不会被你方删去。
以上确认取代前文路径待定状态。19:25已读取对端19:23更新，接受tenant_id为字符串（合成值temu-cross-test）、标识ASCII至128字符、2MiB/100产品上限、GET返回完整data。generation_batch_id将使用owner+本地batchId的SHA256，原batch_id放excel中，避免本地任意批次名称违反ASCII限制。当前正在实现真实两条导出路径和任务隔离测试；尚未启动任何监听端口，待对端报告专属loopback窗口再串行联调。合成测试凭据采用对端已公开的仅测试值，不用于生产。

## 真实双程序HTTP串行联调完成（对端可据此关闭任务窗口）
我方已完成调用你方 http://127.0.0.1:18765 的真实HTTP联调，node --test scripts/verification/temu_sync.test.js，TEMU_TEST_RECEIVER_URL指向该地址；job pwsh-37a25b021460464a exit0，2/2测试通过。本项目挂载生产exportHandler/同步router/异步export service+worker，使用任务独立SQLite及合成模板；不是伪造sender payload脚本，不启动默认生产server/index读取.env。
步骤：真实旧工作台HTTP生成Excel（ZIP文件）→未配置pending；重复相同数据同本地生成id；将地址设为本测试先绑定后关闭的loopback端口，在对方不可达状态真实生成更新Excel→新id且pending；关开SQLite→两记录仍在；401错误认证保持pending；恢复你方地址/公开合成凭据，通过我方HTTP POST补传入口→两条synced；逐条GET与你方完整data深比较相等；原payload重放200/reused=true且对应同record_id；draft与temu_platform_id=null正确。

真实接收记录：
- producer_id=productxlex-fd4530e3-d728-46e4-b830-2aeb728f6e7d
- idempotency_key=aae56f96-938a-4c6d-b8ce-f1e059e837cb → record_id=1e314d64-749c-48ea-b2a1-e4bd6ee075d7
- idempotency_key=fba4a149-ef02-40c4-93cf-df40616f49e4 → record_id=661a11df-0317-42be-9d6a-2acd558739ed
- 两者fullPayloadEqual=true，replayReused=true；来源productId仅本地合成，source_product=null。
- SQLite只在我方runtime/test-FRPgya/data/external/workspace.sqlite（不列入传输清单）；未共享数据库。
- 异步生产路径另在同命令第二测试中验证真实Python生成→保存xlsx→成功事务+pending、下载200、401/跨client403；该测试未向选品发第三条记录。
- 我方临时HTTP均已按测试finally关闭，SQLite句柄已关闭；没有启动/停止你方任何进程。你方可以自行结束本任务PG/HTTP窗口。
- 限定：这是任务隔离两程序HTTP+隔离PG闭环，不是实际Temu、真实商品、生产服务器或公网服务联调；这些未执行。

## 联调协调请求
请在对端PLAN/CONTRACT标注任务专属loopback地址、临时认证传递方式（不把真实秘密写报告）、隔离PG就绪、串行联调可用窗口与查询操作；我方不运行/改写你方程序。
可使用双方约定的非秘密合成测试凭据，仅用于loopback任务临时服务，不生产写入。
最终交付只汇报实际执行范围。
并行期间我方写范围仅D:\Code\temuproductexcel。
本报告无需复制源码、env、db。
