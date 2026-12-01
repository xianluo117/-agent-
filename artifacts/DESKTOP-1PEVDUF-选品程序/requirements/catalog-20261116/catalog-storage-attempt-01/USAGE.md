# 真实输入桶适配与本地冻结桥 — 使用说明

工作区 `D:\Code\xuanping-worktrees\catalog-20261117`。本轮不运行以下真实桶命令；这些是后续上线测试操作说明。

## 安装与配置

本轮原解释器 PIL 13.0.0 可用；boto3/qcloud_cos 未安装。不要改共用生图 venv。由上线方在选品专用环境执行：

```powershell
# $SelectionPython 指向选品专用 Python >=3.10，且安装现有项目需要的依赖
& $SelectionPython -m pip install -r requirements-catalog-storage.txt
```

直接版本固定 `boto3==1.44.4`、`cos-python-sdk-v5==1.9.45`；非完整传递依赖锁。尚未实际安装或在真实 SDK 上核验签名。模板 `catalog-storage.r2.example.json` 与 `catalog-storage.cos.example.json` 不含秘密；复制到自有配置位置，替换账户 endpoint / bucket / region。凭据只由部署方注入对应 env 变量，禁止提交 env 文件。配置只接受变量名，不接收凭据值，也不自动读取 `.env`。无需 SDK 的 `--help` 可先执行。

R2 endpoint 为账户级 HTTPS 官方域名，region 通常 auto；COS bucket 包含 APPID 后缀，region 如 ap-guangzhou，服务域名严格限制 `cos.<region>.myqcloud.com` 或同桶域名。不支持自定义域名/代理/非HTTPS。COS 备用默认关闭；仅部署方验证同 bucket/region 的兼容端点后设置 `fallback_enabled=true` 与 `fallback_endpoint_verified=true`。此标记是调用方明确确认，不是本轮真实兼容验证证明。

## 上传与读取（将产生真实网络操作，须另行授权）

在选品工作区：

```powershell
& $SelectionPython -B -m selection_pipeline.catalog_storage_cli --help
& $SelectionPython -B -m selection_pipeline.catalog_storage_cli --config config.json put reference.png inputs/product-1/reference.png <64位SHA256> upload-receipt.json
& $SelectionPython -B -m selection_pipeline.catalog_storage_cli --config config.json get inputs/product-1/reference.png <64位SHA256> downloaded.png
```

put：先检查对象，已有同内容返回幂等确认；不同内容冲突；明确不存在才条件写入；完成后下载字节校验，不信任ETag。网络未知只读同 key 核实，无法核实返回错误而不写成功回执。**不自动备用写、不跨桶双写**。客户端SDK自动重试关闭；SDK超时/服务错误仅符合限定条件时允许公开 get/head 备用，权限/签名/参数/hash 错误不降级。CLI 为避免秘密泄露只输出通用错误；API 的 `StorageError.code` 提供安全分类（如 write_outcome_unknown）。进程崩溃/本地回执落盘失败后不得猜测成功，使用同 key/hash 查询或重放API校验。

## 桶资产落地 → 冻结原协议包

1. 准备既有 `imagegen.input/1.0.0` draft JSON：见生图只读 `HANDOFF.md`；保留业务身份/商品/颜色/SKU/任务字段，`assets[].relative_path` 是冻结包内相对路径。
2. 显式 locators.json，**每个 draft asset_id 必须恰好一条**：

```json
{
  "provider": "r2",
  "bucket": "reference-input",
  "assets": [
    {"asset_id": "实际draft中的asset_id", "key": "inputs/product-1/reference.png", "sha256": "替换为实际图片小写64位SHA256"}
  ]
}
```

3. source.json：`{"source_type":"1688","source_record_id":"显式来源ID","source_snapshot_sha256":"实际来源快照小写64位SHA256"}`。只是调用方声明，状态仍为 `caller_claim_unverified`，不代表权威 catalog 自动映射。
4. local-assets、request-package、registry.json 均使用新的不存在路径；父目录需存在。

```powershell
& $SelectionPython -B -m selection_pipeline.catalog_storage_cli --config config.json freeze draft.json locators.json source.json local-assets request-package registry.json --imagegen-root D:\Code\imagegen-standalone --python D:\Code\imagegen-standalone\.venv\Scripts\python.exe
```

真实下载与SHA256验证之后，图片落地到local-assets；再调用原 `catalog_assets.freeze` / `handoff_tool.py`，生成已有协议 `input.json + READY + assets/...`，不新造wire合同。生图只消费此本地包，不连接输入桶。保留原包与来源登记，结果消费沿用 `python -B -m selection_pipeline.catalog_assets --imagegen-root ... consume ...`。

下载中失败可留诊断用部分local-assets，此时尚未调用freeze，不生成registry关联或READY包；不要把部分目录交给生图。注意继承的freeze先发布READY包再写registry，若最后登记落盘失败，可能留下完整READY但无有效registry；命令仍失败，必须同时检查退出码、有效registry与包hash，不得仅凭READY宣布整条桥接成功。receipt直接create-once写入，磁盘I/O失败也可能留不完整文件；它不是原子事务回执。新CLI不复用已有local-assets，以防覆盖旧成果。图片协议仍只支持既有有限PNG子集（每资产16MiB等），JPEG/WebP等原始1688图片必须先由调用方显式转为已确认协议支持的PNG；本轮未提供转码。桶层最大64MiB。不存在多租户授权、跨进程文件竞态防护或断电持久性保证；受信任本地单writer边界。

## 离线验证

使用原解释器 `D:\Code\imagegen-standalone\.venv\Scripts\python.exe`，加 `-B -X utf8`，`PYTHONDONTWRITEBYTECODE=1`。专项命令：

```powershell
& $p -B -X utf8 -m unittest -v test_catalog_storage test_catalog_storage_bridge test_catalog_assets
```

专项只替代外部SDK/network；SHA256、JSON/路径校验、真实侧车freeze/consume仍运行。详情以测试日志和REPORT为准。真实SDK安装、COS条件写参数、R2条件写和COS S3兼容范围仍需上线前真实受控验证。本轮无真实桶调用、无付费/部署/提交。
