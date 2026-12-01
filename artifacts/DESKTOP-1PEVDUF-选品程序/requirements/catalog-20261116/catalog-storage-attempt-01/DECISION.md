# SDK / 协议决策 — catalog-storage-20261117 attempt-01

2026-11-17 16:49 Asia/Shanghai，同会话恢复 turn2。用户确认原 writer 已退出，无另一同目录 writer；本会话只在选品工作区写入，子任务严格分文件。

- branch catalog/catalog-20261117，HEAD 4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4。原未提交成果保存 BASELINE-HASHES.json；第一次 Git 中文转义路径造成单路径采集错误，已用 core.quotepath=false 重做完整84文件基线。
- A 主规划指定路径不可读取（not found），按用户简报与本地既有规划执行。
- 原解释器 D:\Code\imagegen-standalone\.venv\Scripts\python.exe 仅一次 import PIL 成功：13.0.0；boto3、qcloud_cos、pytest 均未安装。不诊断 Temp/ACL，不修改生图环境。
- 16:37 用户确认（16:46 追加恢复消息覆盖旧等待门）：R2 用官方支持 boto3 S3 主路径；COS 用 cos-python-sdk-v5 官方主路径；COS 的显式已核实 S3 endpoint 可作为受控只读备用。R2 S3 本身不算两种降级通道。
- 选定版本 boto3==1.44.4，cos-python-sdk-v5==1.9.45，PyPI 查询返回的具体版本；独立 requirements-catalog-storage.txt 固定直接依赖。当前不安装到共用生图解释器，以免改变另一会话环境。上线方可在选品专用环境安装；尚未验证安装成功。
- 官方页面尝试读取 https://developers.cloudflare.com/r2/examples/aws/boto3/ 与 https://cloud.tencent.com/document/product/436/12269 被工具 SSRF 阻断；不能宣称本轮完成在线文档核验。实现按已知官方 Python 调用接口，注入 client 离线覆盖调用契约；真实 SDK/桶联调仍待上线前确认。
- 原协议已只读核实 D:\Code\imagegen-standalone\HANDOFF.md 及 selection_pipeline/catalog_assets.py：imagegen.input/1.0.0，freeze/consume CLI，图片只使用本地冻结包。源归属保留 caller_claim_unverified，不自动映射 catalog。PNG 有限子集由既有真实侧车验证。
- put 不自动备用重写，未知写结果只读同 key 实际 bytes/SHA256 核对，否则 unknown。auth/signature/hash/config 错误 fail-closed；不存在与权限失败严格区分。只覆盖 put/get/head 子集，不声称 COS 完整 S3 兼容。
- 不读取秘密、不真实桶/API调用、不付费、不部署、不 commit/push/merge。网络工具仅公开元数据/文档查询。
