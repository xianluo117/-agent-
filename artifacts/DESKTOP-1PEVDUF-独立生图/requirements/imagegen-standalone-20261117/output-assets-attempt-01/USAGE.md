# 本轮使用与验收

工作目录 `D:\Code\imagegen-standalone`；使用现有 `.venv\Scripts\python.exe`，无安装、无环境诊断、无外部调用。

## 离线验证命令
```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_output_assets.py -v
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p test_self_hosted.py -v
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -v
```
本轮实际 runner 为 `artifacts\imagegen-output-assets-20261117\attempt-01\run_validation.py`，用独立文件句柄保存 stdout/stderr、命令、时间、退出码及源码hash；证据采用独占创建，重复运行会拒绝覆盖，不要删除旧日志重跑。上列 unittest 命令可直接重复。

## 已有 CLI 不变
继续使用 HANDOFF.md 的 freeze → validate-input → submit → worker-once → export → verify-export → consume 命令。示例包是历史 fake 双目的地 fixture；不要把它理解为本轮新增双写。
本轮 `test_host_only_no_storage_and_source_binding` 使用现有合同合法的 `required_destinations=["image_host"]`，重算input_digest，以真实文件/SQLite/结果校验执行六任务，仅外部生成/图床为fake，确认无storage调用。未改版本化合同或默认历史fixture。真实业务输入应由选品生成冻结包，不由生图管理桶/采集/建立商品关联。

## 新图床协议核心（不是完整生产适配器）
`imagegen_service.self_hosted.SelfHostedProtocol` 依据原参考自部署图床客户端：
- 显式 HTTPS origin、token 参数、注入 `transport(Request) -> (status:int, body:bytes)`；没有默认网络transport、凭据加载或登录。
- `upload(filename=..., data=..., sku=..., ratio_width=..., ratio_height=..., min_short_side_px=...)` 构造 Bearer multipart POST `/api/images/upload`，字段 `files/sku/ratio_width/ratio_height/min_short_side_px`。
- `get(image_id, filename=..., sku=...)` 构造 GET `/api/images/{id}`，检查返回id/filename/sku/status/revision/employee；不自动轮询或重试。
- 成功返回已校验的元数据 dict。pending/processing 抛 `ImageNotReady`（包含 image_id）；HTTP/JSON/关联错误/超时抛不泄露响应或token的 `SelfHostedError`。
- mock 请求只指向保留示例域 `images.example.test`，由内存函数处理，不发网络请求。参见 tests/test_self_hosted.py 的7项测试及多组subTests。

**未实现/不要使用为生产接口：**网络transport、login/auth刷新、upload丢回执按sku/filename唯一查询、processed URL/下载及处理后bytes/hash校验、转换为结果receipt、worker/CLI接线。当前metadata成功不等于可校验结果交付成功；现worker仍只允许fake，绝不以换URL冒充真实adapter。协议核心不负责PNG解码，现有包验证/worker负责；上传字节与供应商处理后字节不可假定相同。

## 安全/回滚
不执行真实模型/图床/桶/PG，不索要凭据、不部署、不付费、不提交。
有效基线为 BASELINE-VERIFIED.json + preservation-tree；最初不兼容PowerShell路径方法产生的 BASELINE-HASHES.json/preservation 不是有效基线，原样保留。
回滚仅涉及 imagegen_service/adapters.py/service.py 与新增 self_hosted.py/test_output_assets.py/test_self_hosted.py，先按最终hash确认无其他writer更改，再由授权者从保全副本恢复已改文件；本轮不自动删除任何文件。attempt-05 规划仅在标题后追加本轮续更，历史正文保留。
SYNC-MANIFEST.json 仅同步报告/说明/日志及hash说明，不同步源码、测试脚本、preservation、数据库、env或凭据。

离线测试结果以 REPORT.md 最终段及 tests-full.log 为准；真实联调未执行。
