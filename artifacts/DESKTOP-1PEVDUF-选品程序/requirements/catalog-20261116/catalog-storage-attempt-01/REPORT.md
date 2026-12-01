# 交付事实报告 — catalog-storage-20261117 / attempt-01

- requirement: catalog-20261116；B-PC / DESKTOP-1PEVDUF；同会话恢复 turn2。
- workspace: D:\Code\xuanping-worktrees\catalog-20261117
- branch: catalog/catalog-20261117；HEAD: 4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4。
- 本轮开始核查16:47，16:54代码冻结后才统一测试；17:00截止事实交付。用户确认旧writer已退出；实现子任务严格分文件，只读审查不写代码。

## 已交付

1. `selection_pipeline/catalog_storage.py`：真实官方SDK调用包装。R2 boto3 S3主路径；COS qcloud_cos官方主路径；明确配置并确认的COS S3只读备用。lazy import与client注入，不是运行时fake adapter。
2. put/head/get对象定位与真实SHA256核对。已存在同key同hash幂等；不同hash冲突；仅明确对象不存在才条件写。写后下载真实字节验证；响应丢失只查同key，无法确认则write_outcome_unknown。无自动备用写、无跨桶双写。
3. `selection_pipeline/catalog_storage_cli.py`：put/get/freeze可执行入口。显式provider/bucket/asset_id/key/hash定位，下载真实校验后落地，再通过原 `catalog_assets.freeze` 与既有生图侧车生成 `imagegen.input/1.0.0` 本地冻结包。没有改生图源码，没有新wire合同。
4. 严格配置/endpoint/路径校验；权限签名、参数、hash错误不降级；错误不打印SDK原始信息；无秘密模板与固定直接依赖清单。
5. 新增存储和桥接专项测试；保留原来源语义 `caller_claim_unverified`，未冒充catalog权威映射。原旧成果保全，不搬移/清理旧attempt。

## 验证事实

**离线测试通过；真实联调未执行。** 此句范围为本轮专项，绝不代表全量或真实SDK安装完成。

- 原解释器 `D:\Code\imagegen-standalone\.venv\Scripts\python.exe` 仅一次 import PIL：13.0.0成功。boto3、qcloud_cos、pytest不存在；既有requirements-read-web.txt不含桶SDK，源码搜索无既有可复用SDK适配。
- 冻结后专项：`-B -X utf8 -m unittest -v test_catalog_storage test_catalog_storage_bridge test_catalog_assets`，**40项，33.886秒，OK，exit 0**。包括未知写结果、失败不发布、权限不备用、真实下载hash与PNG解析、真实freeze/consume。
- 测试只替换外部SDK/network；业务SHA256/JSON/路径/冻结桥真实执行。模型/图床仅原生图既有离线fake fixture，不触发真实生成。
- 全量可运行回归：`-B -X utf8 -m unittest discover -v -p 'test*.py'`，**552 tests / 126.800秒，FAILED(errors=35, skipped=54)，exit 1**。已检查35个error条目（含子用例），均为缺少既有依赖 `fastapi`、`sqlalchemy` 或 `pypinyin`；不修旧环境、不掩盖失败。54项skip按既有测试依赖门禁跳过，不能称全量通过。详见regression-tests.log。
- PowerShell重定向产生的 NativeCommandError 包装是unittest stderr被PowerShell包装，并非测试失败；以unittest摘要和EXIT_CODE为准。交付日志统一转UTF8。
- 独立只读审查：SOURCE-HASHES 9/9匹配；BASELINE 84项中83项保持，唯一变化为授权追加本地规划。原源码/测试/旧交付文件未变。详见REVIEW.md。

## 未完成 / 上线前门禁

- **真实SDK未安装、真实桶/API联调未执行。** 具体版本已固定 `boto3==1.44.4` / `cos-python-sdk-v5==1.9.45`（PyPI公开元数据），但不修改共享生图venv。上线方在选品专用环境按USAGE安装；不是完整传递依赖锁。
- 官方文档抓取被工具SSRF策略阻断；已知API调用语义通过注入client契约测试，但尚未用真实版本SDK验证COS ForbidOverwrite/retry=0、R2 IfNoneMatch序列化及服务端支持。若不支持将fail-closed，不能声称真实可用性验收通过。
- COS S3只支持离线覆盖的put/get/head调用子集，其中自动备用仅get/head；不声称COS完整S3兼容，也不声称所有写失败自动恢复。fallback_endpoint_verified是调用方声明，实际兼容性仍需受控验证。
- 原冻结协议有限PNG格式，不含JPEG/WebP转码；1688采集下载/自动catalog映射/PG入库/图床输出不在本轮新增范围。生图只消费本地冻结包，输出图床仍归生图。
- 单writer受信任本地文件边界；不承诺对抗恶意文件替换、掉电事务或多租户授权。失败可留诊断目录。独立审查特别指出：继承的freeze先发布READY包后写registry，若登记I/O失败可能已有READY但无有效登记；receipt也为直接xb写入，I/O失败可留残片。必须结合命令exit 0、完整有效registry/receipt及hash才认定桥接成功，不能仅凭READY/文件存在。该既有非原子边界未在本轮修改，见USAGE。

## 安全与同步

无真实桶操作、无秘密读取输出、无付费、无部署、无commit/push/merge；未安装依赖、未诊断Temp/ACL。测试临时目录定位选品工作区内。未创建worktree或挪动旧成果。

`SYNC-MANIFEST.json`只白名单列报告、使用说明、决策、审查、测试日志及hash证据的绝对source_path和sha256；不列源码/env/db/凭据。SOURCE-HASHES.json为源码校验说明文件，不是同步源码授权。回滚只停止调用新CLI，保留证据；不自动删除任何已有成果。
