# Release checks

## 实际加载
- session: session-040ba06e-b3d5-4051-8036-86db36e8c3a2。
- 工具 `skill(name=readme-crafter-skill)` 实际调用成功。
- `read` 实际完整读取 C:\Users\ED\.agents\skills\readme-crafter-skill\references\repo-integrity.md（1–138）、style-guide.md（1–400、401–480）、quality-checklist.md（1–274）。不是只读取skill摘要。
- Quick Mode / API Service + Web Application / Source-first / 操作者与维护者 / Developer Utility。手工扫描旧README、配置、依赖、入口、Git及历史证据。

## Hard-compare（实际暂存树）
树OID：`c75a155bb9a8861240ea34b6eecf00dedae392e7`。verify_release.py从git index读取，不仅检查工作区存在。

| 项 | 核验结果 |
|---|---|
| README vs build/依赖 | 服务lock 19个版本与已装metadata逐项一致；pip check成功；旧标准库lock单独说明，不编造包发布 |
| README vs public surface | API路由、create_app factory、worker main、CLI main真实存在；Uvicorn/worker/CLI help执行；无OpenAPI UI承诺 |
| README vs 配置 | README的8个IMAGEGEN环境名与sample集合精确一致；默认值、同源前端、loopback外部替身约束逐项人工对源码 |
| README vs 本地链接 | README及SERVICE全部相对链接指向提交树；无ignored artifacts或B机器绝对路径；没有fragment链接，锚点无悬空项 |
| runtime依赖闭合 | API/business/delivery/pg_store/worker、web三资源、两SQL、lock与测试均在index；AST本地相对import闭合；无跨项目import/subprocess业务依赖 |
| UI/交付事实 | 前端prepare→submit→activate、Bearer、内存token、seed、同色父图；outbox同事务/HTTP回库均对源码；没有冒称真实图床或默认双写 |
| 源码继承证据 | 前轮32文件raw SHA256全部匹配；集合0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed。未修改业务源码 |
| staged审阅 | 20路径，1773插入/83删除；新增文件先逐个read；README/SERVICE staged diff单独审阅；无额外tracked工作区差异 |
| 秘密扫描 | 全index路径和文本签名扫描：无.env/DB/私钥/token高风险签名；凭据相关行只记录文件/行号并人工审阅，值为模板占位符、运行时变量或显式测试替身 |

## 本轮实际离线执行
- `python -B -X utf8 -m unittest discover -s tests -p test_pg_business.py -v`：1/1，0.107秒，exit0。
- `python -B -X utf8 -m unittest discover -s tests -p test_service.py -v`：12/12，5.486秒，exit0。
- `python -B -X utf8 -m imagegen_service.worker --help`：exit0。
- `python -B -X utf8 -m imagegen_service validate-input fixtures\two-colors`：valid=true，exit0。
- `python -B -X utf8 -m uvicorn --help`、`python -B -X utf8 -m imagegen_service --help`：成功，入口/参数匹配。
- `python -m pip check`：No broken requirements found，exit0。
- `node --check imagegen_service/web/app.js`：exit0。
- `git diff --check`、`git diff --cached --check`：exit0；只有Git CRLF转换提示，无空白错误。
- `verify_release.py`：AUDIT_PASS，exit0；git diff --exit-code 无额外工作区差异。

PowerShell把unittest写stderr的正常输出显示为NativeCommandError包装，实际unittest均OK且进程exit0，不是失败后略过。没有安装依赖、创建虚拟环境、启动PG或执行迁移；依赖安装命令是与lock/已装环境比对，不冒称干净机器重装通过。

## 历史复用与限制
读取前轮 attempt-02-functional-cycle/REPORT.md 与 SOURCE-HASHES.json。正式独立双服务HTTP、双PG、三槽6资产、delivered及清理已验；本轮没有重跑这些链路。历史编排只读选品入口不进入本仓库业务依赖。

**离线测试通过；真实联调未执行**（真实外部供应商）。8×8模型、identity图床为替身；真实模型/图床/桶、浏览器点击、5/24容量、压力、生产部署未验。保留skip，不关闭认证或校验。

## README Quality Check Results
Passed：3秒定位、源码安装/配置顺序、命令准确性、扫描层次、公共入口、配置一致性、分发姿态、时效、链接、证据诚实及许可状态说明。
Copy-Paste/Solo：命令和必要环境已核对；需操作者提供独立PG、选品既有商品与凭据。没有将占位配置当成自动可用系统，也没有声称本轮全新环境在线安装/浏览器启动通过。
Fixed：旧README称尚无HTTP服务；服务缺失依赖说明；SERVICE原本引用ignored验收合同及B绝对PG路径。均改为当前提交树中的事实与可移植文档。
Not applicable：库包root exports、注册表发布、CI徽章、截图真实性（未提供截图）。
Recommendations：
1. 在独立授权的浏览器上传/提交/下载闭环通过后补一张脱敏工作台截图（正文操作章节，约1280px宽PNG）。
2. 在真实模型/图床授权验证后补独立的供应商兼容与图片质量记录，不把替身测试改称生产验证。
3. 由权利人确认LICENSE；未确认前不添加许可徽章。
