# 使用与恢复边界

## 已实现协议与配置
- 原参考只读：`product_studio/publication/self_hosted.py:45-106`；`selection_pipeline/image_executor.py:400-550`。不修改选品工作区。
- POST `/api/images/upload` multipart：`files`, `sku`, `ratio_width`, `ratio_height`, `min_short_side_px`；GET `/api/images/{id}`；处理图URL为`{origin}/api/public/images/{employee}/{sku}/{filename-stem}/processed?rev={revision}`，逐段URL编码。
- `sku=product.product_key`，`filename=execution_input_digest.png`；执行digest已绑定参考图、颜色、槽位、来源代次。确定性文件名不是服务端幂等保证。
- 非秘密配置JSON仅允许：`origin`(HTTPS根地址)、`employee_id`、`target_config_version`、`ratio_width`、`ratio_height`、`min_short_side_px`。所有变换参数由调用方显式给定，无新增业务默认值。
- 输入合同保持`imagegen.input/1.0.0`：`destinations.image_host.adapter="self-hosted"`，target_config_version匹配配置；required_destinations必须仅`["image_host"]`。旧合同必填storage占位可保留但不执行。
- CLI默认fake，使用真实模式须明确`worker-once --mode self-hosted`、全局`--host-config`和`--host-token-stdin`。token由运行者安全输入stdin，不放命令行、配置文件、日志或env。**本次没有执行以下联网命令；上线前另需人工授权及真实联调。**

## CLI顺序（示意，禁止当成本轮已联调证据）
```text
.venv\Scripts\python.exe -B -m imagegen_service --state STATE submit INPUT_PACKAGE
.venv\Scripts\python.exe -B -m imagegen_service --state STATE --host-config NON_SECRET_CONFIG --host-token-stdin worker-once --task-id TASK --mode self-hosted
.venv\Scripts\python.exe -B -m imagegen_service --state STATE export TASK RESULT_PACKAGE
.venv\Scripts\python.exe -B -m imagegen_service verify-export RESULT_PACKAGE
.venv\Scripts\python.exe -B handoff_tool.py consume RESULT_PACKAGE INPUT_PACKAGE CONSUMPTION_RECEIPT
```
全局参数在子命令之前。submit/export/verify/consume不需要token，不发网络。Python入口`main(argv, transport=injected_callable)`用于离线CLI专项；`SelfHostedImageHost(..., transport=callable)`注入`Request -> (HTTP status, bytes)`。默认网络transport使用urllib，禁用代理环境发现/重定向/自动重试，HTTPS同origin、30秒socket超时、16MiB响应上限。socket超时不是完整操作墙钟总时限。

## 成功与消费
不是metadata成功就交付：upload→同ID GET严格核对employee/sku/filename/status/revision→处理URL下载→严格PNG CRC/像素流/尺寸/字节上限验证→本地sha256→receipt→worker成功→export再验→独立consume。只支持现有8-bit RGB/RGBA、非交错严格PNG子集；含非支持附加chunk/JPEG/WebP/超限图片会fail-closed，不暗中转码。最短边需达到显式配置；ratio参数仅绑定与发送，不猜远端裁切/像素取整规则。

`self-hosted.receipt/1`保存处理asset、source_sha256、execution digest、origin/employee/sku/filename、remote_id/revision/public_url和变换参数。结果包包含原始生成asset、处理asset、输入参考图source、执行描述、无秘密intent和remote ID sidecar。独立consumer重建执行来源并验证两类资产。`handoff_tool.consume`对self-hosted以处理图作为`items[].asset`，原生成图为`generated_asset`，publication保留完整receipt；不写catalog/PG。

本地hash保证所下载/导出/消费内容一致，不等于远端提供checksum、图像视觉正确、签名认证或长期公网可达。结果包校验明确`authentication=not-provided`。不要手工改intent/receipt来绕过验证。

## unknown恢复（禁止重发）
- POST前独占写入并fsync intent；网络超时/回执丢失后不再自动POST。worker unknown保持停止。
- 已持久化remote ID：显式配置后`reconcile TASK`只GET现有ID及处理图，成功后worker可继续未开始的其他job。
- 无ID：query/reconcile无唯一身份则保持unknown，不查询猜测、不声称not-found可重传。操作员从独立证据取得候选ID后，使用同样全局host配置参数运行`attach-host-id TASK EXECUTION_DIGEST REMOTE_ID`，只GET严格核对身份，再`reconcile TASK`。错ID不授权重传。该接口不证明服务端不存在重复记录；无法确认唯一原上传时应保持unknown并人工核查。
- token过期重新安全传入；origin/employee/config/参数必须与原intent完全一致。无login/password流程、无自动轮询、无取消远端请求协议。

## 本次离线验收命令
```text
.venv\Scripts\python.exe -B -m unittest discover -s tests -p test_host*.py -v
.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```
专项中仅网络效果替身，Service/SQLite/PNG/hash/export/CLI/独立consume真实执行；fake模型不代表模型效果验证。实际次数/结果看REPORT及日志。真实联调未执行。
