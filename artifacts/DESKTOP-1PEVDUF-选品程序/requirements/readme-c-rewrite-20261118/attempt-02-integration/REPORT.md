# 选品 README 最终串行整合报告

## 1. 身份与结果

- requirement：`readme-c-rewrite-20261118`；task：`catalog-readme-c-integration`；attempt：`attempt-02-integration`。
- 现场实际核对：B-PC / `DESKTOP-1PEVDUF` / `D:\Code\xuanping` / `main`。
- 实际 session_id：`session-8dbf344a-70eb-4198-9e97-1da4d6b02fb1`（只读取DSH会话身份环境项，未读取凭据）。
- 实际最终作者：用户最新明确授权的 **B模型档案 `newapi/gpt-6.1-sol`**，本session内独立完成源码核对、README撰写整合与检查，未委派文案作者/其他agent。
- 作者链说明：据用户简报，C新整合会话turn1/2均429且零工具，不构成完成；隔离稿 `session-2c6bf893-7d7f-47f1-8518-54c05c3da9d5` 确由C编写，但有仅按committed HEAD判断的过期事实。本轮未读取/复制/覆盖隔离稿或attempt-01报告，直接按原仓当前源码重新撰写。**本成品不是“纯C独立成品”**。
- reviewed_commit / 前后HEAD：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，仅Git基线；dirty/untracked实现有效，不把未提交当未实现。
- 最终README：`D:\Code\xuanping\README.md`；SHA256 **`02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0`**；**21873 bytes**。

已完成中文用户部署首页，覆盖用途、输入输出、三程序HTTP分工、显式配置/权限、PG owner基线与0007、同服务产品/评分页、无费用首次预览、真实初筛前提、可选多品评分、历史/部分失败与部署边界。README不再是旧验收流水账，不含venv教程、虚构容器托管或任意Excel自动映射。

**本轮限定离线测试通过；真实联调未执行。** 只对CHECKS所列实际检查作此结论；不是安装/启动/生产可用承诺。

## 2. 源码核对，不以报告代替代码

实际加载 `readme-crafter-skill`，并完整读取repo-integrity/style-guide/quality-checklist三refs；先写短PLAN再连续实施，无普通确认等待。

已读取评分attempt-02的REPORT、REVIEW、STARTUP、SOURCE-HASHES，并与以下当前实际代码对照：

| README事实 | 实际核对的源码 |
|---|---|
| 正式入口、loopback、配置JSON与result_limits | catalog_service_runtime.py、catalog_service.py、migrations/env.py |
| 同服务真实产品/评分页面与生命周期worker | catalog_service.py:343–351；image_scoring_api.py:61–76、149–173；catalog_products.html/js、image_scoring.html/js |
| 配置版本、留空保留key、加密scope及Windows限制 | image_scoring_store.py:81–116；image_scoring_secrets.py |
| 真实初筛佐证、完整来源digest/代次、四阶段、来源类目及8图 | image_scoring_bridge.py；image_scoring_store.py:118–173 |
| 1–50品、预览UUID配置CAS、历史/部分成功、unknown不重发 | image_scoring_store.py:184–313；image_scoring_api.ScoringWorker；实际JS费用确认与分页逻辑 |
| 实图bytes、公网HTTPS限制、四维30/25/25/20、null/非预测 | image_scoring_vision.py完整阅读；API的live_market_data=false与结果版本字段 |
| 0007五表且不改旧结论 | migrations/versions/0007_image_scoring.py、image_scoring_schema.py |
| 来源preview、accepted、隔离DB commit限制 | catalog_import.py、source_normalization.py、catalog_runtime.py、catalog_pg.py |
| 三程序HTTP结果与Temu draft | catalog_service.py、temu_service.py；autoexcel/adapter.py |
| 原CLI四stage/飞书/环境加载顺序 | cli.py、config.py、handlers.py；.env.example仅安全样例，未读真实.env |
| 当前依赖/可选输入资产配置 | 三份requirements及R2/COS example JSON；既有docs按需阅读 |

REVIEW所述R1–R6已关闭为前轮独立审查结论，本轮没有冒充重新独立代码审计；只重新核对相关事实与18项hash不变。

## 3. 旧基线错误如何修正

1. **“只有API/没有真实页面”**：改为同catalog runtime提供`/products`和`/image-scoring`，明确旧web_read/demo是另一套应用，不能据此否认新页面，也不能把demo认证当生产身份。
2. **“评分开发中/藏掉未提交实现”**：当前真实UI/API/worker/持久记录已存在，按源码写出版本配置、权限、主动确认、1–50品/每品8图、部分成功及历史，同时保留真实联调未验边界。
3. **“只迁移到0006”**：主维护片段到`0007_image_scoring`，说明owner基线、五表和降级破坏性。旧docs不越界改，在README显式指出旧示例仅为基础合同，并给当前STARTUP补充。
4. **“顶层只有两个配置字段/图片Web依赖可忽略”**：修正可选`result_limits`；catalog服务清单已含Jinja2/Pillow；不以help可运行推断当前解释器已具备渲染/解码依赖。
5. **accepted/标题类目误用风险**：明确accepted非初筛；可信producer佐证必须绑定全canonical摘要与真实generation、同run四stage证据；只用原表店雷达类目，不用long_pants或标题猜市场类目。
6. **通用生产commit假命令**：实际读到旧catalog_runtime硬编码database/owner/数据目录，README不提供其commit作正常导入；转向现有owner显式CatalogStore注入与HTTP激活指南，并说明没有页面原始Excel导入器。
7. **启动/查看的费用边界**：查看/保存配置不创建新评分，但runtime生命周期会消费旧queued；专门增加启动可能计费的警告，不误导把启动当无副作用检查。
8. **文档自查修复后复验**：首版临时文件示例改为实际纯内存preview_bytes，避免本轮越过只写文档范围；AutoExcel/图床键名缩写改全称，9个样例键逐项检查；最终重新跑23链接/8围栏/6段PS语法/AST及18hash。

## 4. 实际命令、退出码与限制

commands.log保存完整help、验证脚本和输出；没有Select-First截断，没有把-1报告为0。

- 四个模块help：catalog_service_runtime / catalog_import / selection_pipeline / image_scoring_bridge，全部真实exit0。
- 文档静态检查及原样内存dry-run：exit0，23相对链接/锚点、8围栏、2内嵌Python AST、1JSON/1dotenv；实际输出dry-run计数1/1/0。
- 7项已有纯预览测试：0.010s，OK，exit0；确切test.id见CHECKS。不mock本地业务实现；验证进程audit拒绝网络/数据库/子进程与非示例.env读取。
- PowerShell ParseInput：6段无语法错误；只解析不执行有副作用的部署/HTTP命令。
- `git diff --check`和README限定检查均exit0；最终修订后限定复查exit0。Git提示LF未来转CRLF，未执行格式转换或Git写入。
- `git rev-parse HEAD`、`git branch --show-current`、`git status --short`、`git diff --stat`/README diff只读核验；与进场状态相比，本轮新增tracked差异仅README，原有dirty/untracked和zip删除仍在。没有将整个dirty diff冒充本轮全为文档。
- 初始`Get-Command python`报CommandNotFound非终止错误，未伪报python可用；改用现成完整解释器路径。依赖metadata查询exit0，但Jinja2/Pillow/pypinyin在所选解释器缺失；未安装、未宣称安装/页面运行实测。未注入既有.image-scoring-deps作为“部署验证”。

本轮没有运行评分31新+旧120项套件；它们仅前轮报告通过。前轮旧广域670次/16ERROR并非全绿，且有跨工程fixture副作用，本轮不跑广域、不读其他项目/A文件/真实checkpoint。

未执行：PG连接/迁移、服务启停或部署、真实业务HTTP/模型/飞书/供应商/生图/图床/桶/autoexcel、浏览器验收、真实key/DPAPI数据读取、原始XLS映射、完整CLI文件dry-run、全量测试、依赖安装。离线检查不证明供应商视觉能力、PG迁移成功、URL导入时图像未变或平台已上架。

参数偏差单列：多次工具调用误附当前并不需要的sandbox_permissions字段（未遇拒绝、不是升级重试）；工具在已有danger-full-access下直接执行，未发生审批提示/授权提升。本轮不把此称为用户额外批准。

## 5. 源码保全与交付范围

评分SOURCE-HASHES的**18项SHA256和bytes在本轮编辑前、编辑后、最终文档复查均全部一致**。完整hash/长度清单在commands.log；源清单仍是评分attempt-02/SOURCE-HASHES.json。集合为：

- 6个image_scoring Python模块：schema/secrets/bridge/store/api/vision。
- 0007_image_scoring迁移。
- 6个模板/资源：image_scoring.html/js/css、catalog_products.html/js、base.html。
- catalog_service.py。
- 3个评分测试：vision/integration/ui。
- requirements-catalog-service.txt。

未改业务/测试/依赖/既有docs，没有恢复zip、stash/reset/clean、git add/commit/push/merge或分支/worktree操作。无后台job、无其他作者或服务进程启动。只落地README及本attempt目录五项交付，不覆盖旧报告/隔离稿。报告目录被既有ignore规则忽略，不等于不存在或不交付。

## 6. 未来发布必须一起带入（本轮不提交）

README链接的是当前现场真实存在的文档，不能只发布HEAD版README而漏掉当前实现。后续发布负责人需一起审核带入：

1. 当前18项评分实现/依赖/模板/测试集合及已修改runtime；当前dirty服务指南中的result_limits说明。
2. README必需链接 `artifacts/us-market-image-scoring-20261118/attempt-02-implementation/STARTUP.md`（当前被artifacts忽略，后续须有明确发布打包策略；若转正式docs则由单独授权任务完成，不能先留下坏链）。其REPORT/REVIEW/SOURCE-HASHES也应保留审计可追溯。
3. 现有未跟踪`docs/catalog-real-supplier.md`及其实际`selection_pipeline/catalog_supplier.py`，相应示例配置；必要已有docs/development.md、migrations/README.md与R2/COS样例保持完整。
4. 单独处理owner数据库基线部署runbook、旧docs迁移/Web描述同步；本轮不能越界新建开发文档。原始Excel映射样本、真实视觉联调与脱敏截图仍是缺口，不用虚构内容填补。

上述未来发布清单不是本轮scp白名单，也不是当前提交/部署授权。

## 7. A同步白名单

`SYNC-MANIFEST.json`形状严格为`{files:[{source_path,sha256,bytes,reviewed_commit}]}`，**只列PLAN.md、REPORT.md、CHECKS.md、commands.log四报告**，供A原生scp后核hash。manifest本身不自哈希，不列README源码/业务源码/.env/数据库/DPAPI/依赖/任何秘密，也不复制源码到报告。README最终hash单独记于本报告，A文件路径不在B读取。

改进建议见CHECKS：真实脱敏页面截图、owner基线/导入runbook与旧docs统一、原始Excel样本及授权真实联调，均需后续单独范围和授权。
