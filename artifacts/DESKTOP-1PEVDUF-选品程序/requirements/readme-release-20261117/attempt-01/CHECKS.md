# README release 检查记录

任务 catalog-readme-release / readme-release-20261117 / attempt-01。
会话 session-91558aea-4412-42b6-8c4e-e4a575b98ce6。

## Skill 真实加载

已调用 skill(readme-crafter-skill)，使用工具返回的完整指令；以 read 实际读完：
- C:\Users\ED\.agents\skills\readme-crafter-skill\references\repo-integrity.md（138行）
- C:\Users\ED\.agents\skills\readme-crafter-skill\references\style-guide.md（1–350、351–480）
- C:\Users\ED\.agents\skills\readme-crafter-skill\references\quality-checklist.md（274行）

Quick Mode、中文、source-first API/内部工具、操作者优先。Windows 人工扫描替代 bash 扫描脚本；没有访问 A 治理路径或其他项目源码。用户声明唯一writer；list_agents仅lead，index.lock不存在；本机进程名快照无git/python，未知node进程不擅杀，不据此保证所有外部writer绝对不存在。

## 本轮执行

| 检查 | 结果 |
| --- | --- |
| tracked / staged / untracked / ignored / remote / branches / history / worktrees | 已核实；初始tracked和staged干净，大量未跟踪实现和验收产物分别处理 |
| git fetch origin | exit 0；初始HEAD与origin/main一致，ahead/behind 0/0，不需要合并 |
| 离线单测 | 43/43，0 skip，exit 0；service harness 12 + Temu 19 + catalog import 12 |
| pip check | No broken requirements found，exit 0；使用选品已有专用service venv，未安装依赖或借用其他项目环境 |
| 命令帮助 | catalog_service_runtime、catalog_import、主selection_pipeline、catalog_storage_cli均exit 0 |
| README最短预览 | 实际执行对应PowerShell示例（解释器替换为已有service venv）；accepted_count=1、rejected_count=0、dry-run；只保留唯一合成临时文件 |
| git diff --check / --cached --check | 通过；Git仅提示LF→CRLF正常转换 |
| 暂存白名单 | 15路径逐一git add；无git add .；未暂存env/数据库/venv/产物/参考工程 |
| 提交树hard-compare | 直接git show :PATH读取index，15文件与工作文件文本一致，26个本地链接/显式锚点在index有效 |
| 源码依赖闭合 | AST解析和递归内部导入：18个Python文件；外部依赖均在服务清单或FastAPI传递依赖中，旧编号延迟pypinyin在可选read-web清单 |
| 已验收实现保全 | 前轮SOURCE-HASHES中的12个文件SHA256逐项完全一致，且均在index |
| 秘密审查 | staged文本私钥/AWS/GitHub/API-key模式检查 + Python credential赋值审查 + 人工完整源码阅读；仅明确synthetic测试token及文档占位值，无真实凭据发现；不声称扫描可证明所有未知秘密绝对不存在 |
| staged diff审查 | README/指南/ignore完整diff已阅读；新增源码与迁移/测试/依赖已逐文件完整read，index与已读文件一致 |

### 检查失败与最小修正

第一次静态依赖审计exit1：遍历到旧product_number.category_initials函数内延迟导入pypinyin，审计白名单未区分可选功能。读取product_number.py与pg_product_number.py后确认服务只复用create_number_engine；pypinyin已在requirements-read-web.txt声明。审计增加该声明和服务未调用category_initials的明确断言后复验通过，未关闭检查、未修改业务代码或依赖。首轮主CLI帮助输出中文编码不佳，按README建议用-X utf8复跑正常exit0。工具初次状态调用因空justification参数未执行，随后成功完成检查；未造成文件修改失败或Git状态变化。

## Hard-compare矩阵

| README主张 | 提交树证据与结论 |
| --- | --- |
| Python源码运行、3.11+服务 | runtime/main真实模块；catalog_service用asyncio.timeout，修正旧3.10+指导；不虚构包/CLI发布 |
| FastAPI/PG独立启动 | requirements-catalog-service、catalog_service_runtime；loopback8765、显式JSON、无dotenv；不会启动其他程序 |
| 认证配置 | runtime.configuration与create_app；顶层两字段、Bearer>=32、权限/租户绑定；说明启动会持久绑定，不误写成完全无写 |
| 迁移前提 | env.py/alembic.ini/0005/0006；owner基线先部署，显式url与allow_online，不编造裸alembic命令 |
| 1688与R2/COS输入 | catalog_import/source_normalization、存储代码及两个JSON模板；输入桶与生成图床区分，无自动双写/生成图回输入桶承诺 |
| 生图来源/task/result | catalog_service与0005；source绑定真实accepted快照、先注册任务、代次摘要校验、证明字节不入PG，最多100当前代结果 |
| Temu生成记录/查询 | temu_service/temu_schema/0006；完整元数据、幂等同ID、新键历史保留，draft/null平台ID与可空source_product |
| 三程序边界 | 服务只HTTP，独立PG；历史本地桥接明确非当前服务依赖，不把sidecar/import/subprocess写成启动前提 |
| 测试与限制 | 43项本轮离线通过；前轮PG/双程序证据单独说明；不虚构供应商/生图实联调、性能、生产部署 |
| 链接与资产 | index内26个链接/锚点有效，无ignored artifacts链接、机器绝对路径、虚构截图/CI |
| public exports | 不适用已发布库；明确源码应用，指南中的内部import是仓库维护迁移片段 |

## 质量清单

通过：3秒定位、离线复制运行、离线独立首跑、标题可扫描、API准确性、配置对齐、源码分发定位、现状更新、链接完整性、类型完整性、语气一致与证据诚实。服务启动/迁移是前置数据库与安全注入完成后的操作说明，本轮不声称新环境生产部署实测；外部视觉资产暂缺已注明。无LICENSE已明确，不虚构许可。

## 复用而非本轮重测的证据

- service-pg-20261117/attempt-01/core-02/live-result.json：status passed，5项正式HTTP步骤及PG计数1；真实FastAPI runtime，不是fakePG。已停任务进程。
- temu-product-integration-20261117/attempt-01/normal-acceptance-02/live-result.json：status passed，33/33；迁移0006，2 records/4 snapshots/1图片结果。
- 同目录cross-query-verification.json：2条真实autoexcel事件，GET200、重放200/reused、同record_id、draft/null平台ID；来源null事实以既有REPORT/TESTS为依据，不猜造平台关联。
- 前轮最初cleanup_failed及后续重跑通过均保留，未把失败记录改绿。发方SQLite/真实导出内部过程来自前轮授权报告，不在本轮读其源码或库。

**离线测试通过；真实联调未执行**（真实外部供应商）。前轮本地正式HTTP/PG与autoexcel双程序实测单列如上。未做部署、生产迁移、付费、压测、Redis或扩业务。

## 后续建议（非本轮阻塞）

1. 获授权后补真实生图程序→产品服务的联合投递证据，独立于合成合同测试。
2. 补真实R2/COS SDK序列化与桶读写兼容性验收，再更新相应限制。
3. 有真实可公开UI后增加脱敏截图；确定许可证和CI流程后才增加对应链接或徽章。
