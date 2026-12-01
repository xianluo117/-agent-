# CHECKS — README release

session_id: `session-3be34401-0fa2-4646-a871-a4e426f956f6`

## Skill 与模式
- 实际工具调用：`skill({name: "readme-crafter-skill"})`。
- 实际 read：`C:\Users\ED\.agents\skills\readme-crafter-skill\references\repo-integrity.md`（1–138）；`style-guide.md`（1–300、301–480）；`quality-checklist.md`（1–274）。
- Quick Mode；中文源码运行 Web 应用，不是发布 npm 包；操作者优先，API/MCP 集成人员其次。无编造 CI、徽章、截图或开源许可。

## README hard-compare（针对 Git 索引，不只是工作区）
索引树：`675e25c9d48e8613af063cca35bb34f7e02ef83a`；546 tracked 文件；本次24暂存路径。

| 比较 | 核实依据 | 结果 |
|---|---|---|
| package/build metadata | package.json、两处锁文件、MCP/package.json、requirements.txt | 所有 README npm run 脚本存在；start 需 build，读取 dist，不再误写 Vite |
| 真实入口/public surface | server/index.js、external/bootstrap.js、export_route.js、exports/worker.js、MCP 两入口 | 应用而非库；不宣称包根 exports，真实两路生成接入同步 |
| 配置样例/读取 | .env.example、server/config/environment.js、temu-sync/service.js | 四项 TEMU_SYNC 全部匹配；默认5000、100–30000；服务端加载；示例凭据空值 |
| 文档/资源/锚点 | git show :README.md 与 git ls-files | 14个Markdown链接全部在索引；无行号伪链接，无 ignored artifacts 或B机器绝对路径；README无片段锚点链接 |
| 依赖闭合 | 新增/修改 JS 相对 import 对照索引 | 全部可解析到已跟踪文件；新测试移除 ignored 前轮 venv 默认路径，改 PATH/显式测试变量 |
| 生成事实 | export_sheet.py/export_template.py、生成正确性测试 | 最终XML真实单元格快照；失败/预检无成功快照 |
| 持久/UI事实 | SQLite迁移v4及schema、TemuSyncStatus与两个UI入口 | pending/synced、刷新、显式补传；无自动分片/无限容量承诺 |

自动比较脚本保留在本地 `verify-index.py`（不提交、不列传输清单）；手工审阅全部待提交源码差异与新增文件。秘密扫描覆盖私钥块、常见 GitHub/AWS token 及敏感文件路径；配置示例认证值必须为空。测试中的 synthetic 凭据是公开测试替身，不是真实秘密。未读取真实 .env，不打印运行密钥。没有声称正则扫描可证明不存在任何秘密。

## 本轮实际离线执行
环境：Node v26.13.1、Python 3.12.0；README推荐Node24，未在本轮另装Node24。现有 Node 锁定依赖复用，未更新 package/锁文件。

| 检查 | 结果 |
|---|---|
| Node：temu_sync + external_database + environment + environment_roles | 最终32/32，exit0（同步3、SQLite11、环境18） |
| Python：temu_generated_rows_test.py | 4/4，exit0，含仓库欧区模板真实解析/导出与逐单元格比对 |
| npm run build -- --outDir artifacts/readme-release-20261117/attempt-01/runtime/dist | 108模块，exit0，不覆盖原dist |
| Python依赖检查 | 初次缺Pillow；仅保留任务venv按既有requirements安装Pillow13.0.0；最终pypinyin0.55.0/Pillow13.0.0 import通过 |
| git diff --check / git diff --cached --check | 通过；CRLF提示不是错误 |
| 索引 hard-compare | PASS，exit0 |

### 失败及最小修复（不隐藏）
1. 初次shell PATH无python，Python命令未执行；初次日志数字exit继承旧LASTEXITCODE无效，已在commands.log明确更正。初次Node28/32，三个同步用例因缺Python失败。
2. 加入前轮保留venv Scripts到本次进程PATH后重跑。发布测试默认仍使用PATH，不依赖B机器绝对路径或前轮artifact。
3. 既有environment隔离测试遗漏vite-watch模块，ERR_MODULE_NOT_FOUND；仅修测试fixture的模块URL，未关闭任何认证/配置泄漏断言。最终32/32。
4. 提交初次缺Git作者身份exit128，无提交；后续使用命令级代理身份重试，不改全局配置。

## 复用前轮证据，未伪称本轮重跑
源：`artifacts/temu-product-integration-20261117/attempt-01/REPORT.md`、`TESTS.md`（本轮实际read）。
- 前轮Node3/3、Python4/4、SQLite11/11、UI108模块；本轮对应主要项已重跑。
- 正式本地双方真实HTTP/选品隔离PG：当时2/2；旧工作台两事件，生成→断网持久化→显式补传→完整查询→幂等重放；不把后补断言倒推为当时已执行。
- 异步路径本项目真实生成、保存、下载及pending已验；未另发第三条跨端事件。
- external_exports旧失败三项：自动导出三轮预检seen=[]；422/契约变化Missing expected rejection；图片/物流校验期待false实际true。原HEAD archive三项同样失败。
- lenient_export缺商品上传模版-衬衫-Y1.xlsx：0tests/exit5；本轮不补假模板，不为发布改变旧业务。
- 单事件100产品/2MiB，超限pending无分片；无新边界压测、拆包或取消上限。

**离线测试通过；真实联调未执行**（本次发布未调用真实外部供应商/Temu/模型/图床）。正式本地双方真实HTTP/PG已验单列如上。本轮loopback为合同替身，不是对方真实服务。未浏览器点击/视觉验收，未运行全套旧回归，未启动生产服务或迁移生产库。

## Skill quality checklist
通过：3秒用途、源码配置与命令一致、独立运行路径、扫描层次、事实新鲜度、公共接口边界、配置一致性、分发姿态、README链接、证据诚实性。首次成功须用户安装Python/依赖并提供有效模板；供应商能力需实际凭据，不承诺完全离线。无截图与许可文件已明确。

建议（非本轮开发）：补一张脱敏工作台与同步状态截图；补脱敏模板→下载短演示；由所有者明确许可；将现有离线回归接入CI后再添加真实状态徽章。
