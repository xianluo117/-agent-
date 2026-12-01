# README 离线核验

目标：readme-c-rewrite-20261118 / catalog-readme-c-integration / attempt-02-integration。

**本轮限定离线测试通过；真实联调未执行。** 此结论仅覆盖下表实际执行项，不表示安装、服务启动、真实PG、视觉模型、浏览器或全库测试通过。

## 1. 实际执行

解释器：`D:\Code\xuanping\.service-pg-20261117-venv\Scripts\python.exe`，Python 3.12.0；PATH 中 `python` 不可用，未安装/改环境。所有Python命令使用 `-B`，没有生成新的pyc。完整脚本、输出与真实退出码见 commands.log。

| 检查 | 结果 | 执行边界 |
|---|---|---|
| `-B -X utf8 -m selection_pipeline.catalog_service_runtime --help` | exit 0 | 完整输出，无截断，不创建app/连接PG |
| `-B -X utf8 -m selection_pipeline.catalog_import --help` | exit 0 | 完整输出，不执行commit |
| `-B -X utf8 -m selection_pipeline --help` | exit 0 | 完整输出；参数help在load_env前退出 |
| `-B -X utf8 -m selection_pipeline.image_scoring_bridge --help` | exit 0 | 完整输出，不读取flow DB、不输出快照 |
| README相对链接及anchors | 23/23，exit 0 | 检查目标存在、显式HTML id/Markdown标题生成anchor；含STARTUP的3.1/3.2锚点，不访问HTTP |
| fenced blocks | 8/8，exit 0 | 成对围栏；1段JSON可解析、1段dotenv行格式可解析、6段PowerShell |
| PowerShell真实语法解析器 | 6/6，0个错误 | `System.Management.Automation.Language.Parser.ParseInput`，仅解析，不运行部署/HTTP命令 |
| 内嵌Python AST | 2/2 | 迁移片段只parse、不exec；纯预览片段才执行 |
| README原样内存dry-run示例 | exit 0 | `preview_bytes`真实规范化、无mock；mode=dry-run，input/accepted/rejected=1/1/0；不创建样例文件、不入库 |
| 既有纯预览测试 | 7项，0.010s，OK，exit 0 | 下列确切用例；未运行会创建临时fixture的CLI测试，也未扩成广域suite |
| `.env.example`键名对照 | 9/9，exit 0 | 仅示例文件，真实.env未读；修复缩写键后最终复查 |
| `git diff --check`（全当前dirty） | exit 0 | 保留历史dirty；Git仅提示LF→CRLF warning，不是检查失败 |
| `git diff --check -- README.md` | exit 0，最终修订后再跑 | 同上 |
| 源码18项SHA256/bytes | 前后18/18一致，0 mismatch | 对照评分SOURCE-HASHES清单，含dirty/untracked，不以HEAD替代 |
| 工作区范围 | 本轮新增tracked差异仅README | 原有7项tracked差异含zip删除均保留；报告目录被现有ignore规则忽略，仍实际存在 |

7项测试来自现有 `tests.catalog.test_catalog_import.CatalogPreviewTests`，在内存组装 `unittest.TestSuite` 执行：

1. `test_valid_and_reuse`
2. `test_identity_storage_bound_is_row_rejection_with_raw_evidence`
3. `test_deterministic_scope_hash_and_raw_bytes`
4. `test_missing_bad_duplicate_partial`
5. `test_csv_preserves_formula_as_inert_text`
6. `test_malformed`
7. `test_scope_mapping`

验证进程额外安装Python audit hook，拒绝socket connect/bind/DNS、SQLite连接、子进程和非示例.env文件读取。只比较实际输入输出与原有断言，没有把业务实现mock掉。unittest输出到stderr，被PowerShell包装为NativeCommandError记录，但进程真实退出0、7项OK；不是应用错误，也没有将非零退出改成零。

## 2. Skill hard-compare matrix / 人工复核

| 比较项 | 实际依据与判断 |
|---|---|
| README vs 依赖/运行元数据 | requirements-catalog-service.txt已含Jinja2/Pillow；保留source-first、Python3.11+、按功能清单；不猜包发布和容器部署 |
| README vs 公共入口 | catalog_service_runtime.main→create_app→install_scoring，真实/products、/image-scoring；不把web_read demo/测试/recovery当正式入口。此项目不是发布库，无npm/root exports消费示例 |
| README vs 配置 | runtime.configuration允许database_url/principals/可选result_limits；拒绝PG*、凭据发现；评分配置走页面API独立DPAPI版本，不混入VISION_*；原CLI.load_env与可选样例分开 |
| README vs 本地文档/资产 | 23链接/anchor通过；旧服务指南仍到0006、development旧Web说法过期的冲突在README显式限定；不越界改既有docs；没有伪造截图 |
| 初筛和来源 | bridge.validate_prescreen核完整canonical摘要、generation与sku/spec/title/category成功/通过；category_from_source只原表类目，images_from_source截前8图；CatalogStore accepted不替代初筛 |
| 评分和历史 | store.create_batch 1–50品、预览UUID版本CAS、immutable config、部分成功/历史；vision.WEIGHTS 30/25/25/20、null和live_market_data=false；unknown不自动重发；服务启动会消费旧queued已写警告 |
| HTTP分工 | catalog_service source/task/result与temu_service路径、权限及draft；没有注册任务自动生图或共享DB宣称 |

人工质量检查：首屏用途、输入输出、扫描层级、首次可见成功、权限/占位符、源码运行姿态、证据/时效性均已检查。Copy-Paste仅通过语法与源码/help核对，不称部署实跑；Solo Test仅离线预览实际通过，真实目录需owner准备/导入与授权，明确指向现有指南，未冒称零配置上线。

## 3. 缺依赖与未跑项目

所选解释器metadata实际存在：SQLAlchemy2.0.58、psycopg3.3.9、alembic1.20.1、fastapi0.163.1、uvicorn0.54.0、httpx0.28.1；**Jinja2/Pillow/pypinyin未安装在此解释器**。既有`.image-scoring-deps/`为前任务目录，本轮不注入PYTHONPATH、不安装，也不验证它可部署。help通过是因为页面渲染/图片解码依赖延迟导入，不能据此声称Web可运行。

未跑：pip安装、真实服务启动/停止、PG连接/基线创建/0007迁移、受保护业务HTTP、供应商/模型/飞书/图床/R2/COS/autoexcel调用、浏览器与截图、DPAPI真实密钥存取、原始XLS/XLSX映射、完整CLI文件dry-run、评分31项和限定旧120项重跑、广域suite。评分REPORT所述31新+120旧通过仅为前轮证据；其首次670执行/16 errors并非全绿，本轮未掩盖/复跑有跨工程fixture副作用的广域测试。

## 4. 建议与剩余文档缺口

1. 经授权真实浏览器验证后，提供脱敏/products和/image-scoring截图（约1440px宽，置于README首屏后），不拿合成demo冒充。
2. 由catalog owner形成专属数据库基线/导入runbook，后续统一旧docs中的0006与旧Web描述；本轮范围不允许新建开发指南或修改既有docs。
3. 获得原始店雷达Excel样本后单独核实字段映射；授权真实PG/视觉供应商联调再记通过，保留费用/unknown对账记录。

最终README：SHA256 `02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0`，21873 bytes。
