# 选品 README / runtime 发布报告

## 结果

**已普通提交并 push main 成功，push exit 0；远端 refs/heads/main 精确等于本地 HEAD。**

| 项目 | 实际值 |
|---|---|
| session_id | session-2da7f73f-7e21-4b8e-aa15-2d8bc3e926d3 |
| 主机 / 工作区 | DESKTOP-1PEVDUF / D:\Code\xuanping |
| branch | main |
| base_commit / 提交父节点 | 6c1d349a6bb2eed50127f5ff3e360db007ad6c8e |
| commit / 本地 HEAD | 901f1a392d04e2ca5a2cefe20909f0971d1cf1ec |
| origin fetch / push | git@github.com:xianluo117/1688xuanpin.git |
| 远端 refs/heads/main | 901f1a392d04e2ca5a2cefe20909f0971d1cf1ec |
| 提交标题 | feat: publish catalog image scoring and supplier runtime guide |

fetch 前后远端均为基线，无分叉/上游新提交；普通 commit、普通 push，无 force、reset、clean、stash、prune、额外 worktree 或集成 agent。使用既有项目 Git 身份，未改全局配置。无其他团队 writer；既有服务和其他会话进程未动，按用户本仓独占授权串行操作。两项后台命令均已收集完成。

## 实际发布：27 路径

- `.gitignore`
- `README.md`
- `artifacts/us-market-image-scoring-20261118/attempt-02-implementation/STARTUP.md`
- `catalog-title-rules.example.json`
- `docs/catalog-real-supplier.md`
- `docs/catalog-service.md`
- `migrations/versions/0007_image_scoring.py`
- `requirements-catalog-service.txt`
- `selection_pipeline/catalog_service.py`
- `selection_pipeline/catalog_service_runtime.py`
- `selection_pipeline/catalog_supplier.py`
- `selection_pipeline/image_scoring_api.py`
- `selection_pipeline/image_scoring_bridge.py`
- `selection_pipeline/image_scoring_schema.py`
- `selection_pipeline/image_scoring_secrets.py`
- `selection_pipeline/image_scoring_store.py`
- `selection_pipeline/image_scoring_vision.py`
- `selection_pipeline/templates/base.html`
- `selection_pipeline/templates/catalog_products.html`
- `selection_pipeline/templates/catalog_products.js`
- `selection_pipeline/templates/image_scoring.css`
- `selection_pipeline/templates/image_scoring.html`
- `selection_pipeline/templates/image_scoring.js`
- `tests/catalog/test_catalog_real_bridge.py`
- `tests/catalog/test_image_scoring_integration.py`
- `tests/catalog/test_image_scoring_ui.py`
- `tests/catalog/test_image_scoring_vision.py`

逐路径 add，只有必需且已脱敏的评分 STARTUP 单文件使用 `git add -f -- <精确路径>`；没有整个 artifacts force-add。当前 README 未改，SHA256 为 `02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0`。评分18项工作树 SHA256/bytes 全与前轮 SOURCE-HASHES 相同；Git按现有规则规范化 base.html 的 CRLF，记录同时保留工作树和 INDEX hash，不伪称原始字节相同。

本轮仅最小修正 supplier/service 文档：明确本机任务档案与临时工具不随源码发布，不承诺旧临时服务仍运行；链接规则样例。业务实现、迁移、依赖和测试未改架构。26处相对 Markdown 链接/锚点均在 Git 索引中闭合；本地 Python 相对导入、模板继承/共享样式、0006父迁移与离线 runner 在发布树中闭合。提交后27项 SHA256/bytes逐条精确匹配审阅过的 INDEX 记录，暂存区无残留。

## 验收范围

**离线测试通过；真实联调未执行。** 本轮执行37项 Python（评分30、supplier/高清合同7），2.786s / OK / exit0；独立真实JS合同1项，0.246s / OK / exit0。命令、限定范围、替身和警告见 CHECKS。评分关键路径走真实应用/仓储/解码及合成DPAPI，不以 mock 业务实现冒充评分验收。既有 supplier 的HTTP预算用例使用内部 Service/Store stub，只作传输限制断言，不能当真实supplier→PG全链验收；该既有测试隔离方式作为范围偏差披露，未借发布重写测试。

复用评分 attempt-02 的 REPORT/REVIEW/STARTUP/SOURCE-HASHES 和 README attempt-02-integration 报告；旧120项限定回归为前轮证据，本轮未重跑、不累加。历史广域670次/16ERROR及已披露的fixture副作用保留，本轮未运行广域或读取其他仓。

秘密扫描限定本次27个暂存文本，覆盖密钥签名、provider token/JWT、DPAPI blob、URL凭据与路径排除，辅以实际diff及前轮绑定审查。首次扫描对负向测试的合成userinfo URL误报 exit1，核实后只精确放行该fixture，最终exit0；没有打印敏感发现值。不是全历史秘密审计。

## 排除保留与未执行

- 用户既有 `temuautoimage-main.zip` 删除继续保留，未提交删除/未恢复；历史zip仍在原提交树，不擅改历史。
- `.image-scoring-deps/`、venv/cache、plan、运行数据、其他 artifacts/reports、`.one-product-runtime-20261118/`、本机 one_product runtime/recovery/secure 工具与其独立测试排除保留。未知敏感文件未打开，未读取旧临时秘密。
- 未暂存 .env、真实 config、真实密钥/DPAPI资料、DB/WAL/journal、生成图或运行数据；`image_scoring_secrets.py` 是加密实现源码，不含真实密钥。
- 未部署、连接/迁移真实PG、启停服务、生产探测、真实模型/图床/供应商/付费/生图或浏览器联调；仅离线生成迁移SQL/合成SQLite替身。未读取或修改另外两个仓。
- 参数偏差：多次工具调用误附 sandbox_permissions；当前danger-full-access直接执行，无审批提示或提权，不当作额外授权。日志曾由PowerShell追加产生混合编码，已保留原内容无损转UTF-8，原扫描失败和stderr均保留。

## 报告交付

本目录 PLAN.md、REPORT.md、CHECKS.md、commands.log 四份脱敏报告供A按 SYNC-MANIFEST.json 原生scp。manifest.files仅四项，source_path绝对路径、sha256、bytes、reviewed_commit=最终commit；不含源码/env/db，不自哈希。四报告完成后计算清单，再独立复算核对，不再改四报告。报告不额外提交，不为追求目录全clean清理用户现场。
