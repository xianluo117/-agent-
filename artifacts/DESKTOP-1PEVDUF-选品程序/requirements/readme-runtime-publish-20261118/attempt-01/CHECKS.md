# 发布检查记录

session_id=session-2da7f73f-7e21-4b8e-aa15-2d8bc3e926d3；cwd=D:\Code\xuanping；branch=main。
base_commit=6c1d349a6bb2eed50127f5ff3e360db007ad6c8e。
reviewed_commit=901f1a392d04e2ca5a2cefe20909f0971d1cf1ec。

## 本轮实际执行

**离线测试通过；真实联调未执行。** 仅对以下范围作结论，不声称全库测试、真实PG或生产可用。

```powershell
$env:PYTHONPATH='D:\Code\xuanping\.image-scoring-deps'
.\.service-pg-20261117-venv\Scripts\python.exe -B tools/run_isolated_tests.py tests.catalog.test_image_scoring_integration tests.catalog.test_image_scoring_vision tests.catalog.test_image_scoring_ui tests.catalog.test_catalog_real_bridge
# Ran 37 tests in 2.786s / OK / isolated_exit=0

.\.service-pg-20261117-venv\Scripts\python.exe -B -m unittest tests.catalog.test_image_scoring_ui.ImageScoringUIContracts.js_contract_with_offline_dom_and_fetch_fixtures -v
# Ran 1 test in 0.246s / OK / js_exit=0
```

使用现成解释器与本仓已验收小依赖，不安装/升级包。隔离runner清除继承应用配置，禁止真实PG、外网DNS/连接、非合成SQLite、非fixture env和子进程；独立JS入口以Node VM与合成DOM/fetch运行真实页面JS，不启动浏览器/服务。

- 评分30项：权限、真实来源摘要/代次与四阶段初筛、配置脱敏与版本冻结、队列CAS、真实app lifespan worker、实际Pillow解码、合成secret的Windows DPAPI往返、图片字节与输入hash、unknown/部分失败/历史、SQLite文件回读、0006→0007离线SQL、页面资源与UI静态合同。
- supplier/高清7项：默认/显式限制、hash与字节预算、路由预算隔离、runtime兼容、来源不冒用seed、历史失败不继续/未知POST不重发。是限定合同检查，不是实际供应商调用或真实PG全链。
- 既有 `test_hd_http_limit_only_applies_to_results` 内部mock Service/Store，只验证HTTP预算路由；不以该stub证明本地业务闭环。其余评分端到端以真实应用/SQLAlchemy仓储/合成SQLite对外部PG作替身，外部模型/下载用注入transport。保留旧测试范围，不为发布重写业务或扩测试治理。
- 独立JS1项：真实JS配置/费用确认/多选/分页/权限/版本CAS/历史/断开竞态，DOM/fetch为外部替身。
- Starlette/httpx弃用警告保留；PowerShell将原生stderr包装为RemoteException文本，原生进程exit均0，不误报为测试失败。

## 静态、暂存与发布检查

| 检查 | 实际结果 |
|---|---|
| 分支/HEAD/remotes/staged/untracked/ignored | main及指定origin；进场staged空，原现场逐类记录 |
| writer | list_agents仅lead；无index.lock；依用户独占授权串行；最终hash无漂移 |
| fetch + 初始ls-remote | exit0；远端main等于base |
| 前轮评分18项 SHA256/bytes | 暂存前、静态扫描时均精确一致；复用绑定REVIEW，不冒充新独立审计 |
| README SHA256 | 02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0，未更改 |
| 逐路径add + 唯一STARTUP force-add | 27项精确白名单；无add .、无目录force-add |
| staged diff / diff --cached --check | 通过；27路径、2843 insertions、149 deletions；业务diff复用前轮源码hash审查并核接线，supplier/runtime实际读取 |
| 工作树与INDEX内容 | 27项逐字节匹配（现有Git CRLF规范化除外）；记录两类hash |
| 秘密扫描 | 首次exit1为既有负向测试合成URL；人工核实后仅精确fixture放行，最终exit0，源码未改；发现值不打印 |
| 文档依赖 | 26处相对Markdown链接/锚点在Git索引中存在；STARTUP精确入库 |
| 代码/模板依赖 | Python AST/本地相对导入、模板继承、共享read.css、0006父迁移、离线runner、样例JSON闭合 |
| commit | 普通提交exit0；父节点精确base；27项逐条匹配审阅的INDEX SHA256/bytes |
| push | git push origin main；exit0 |
| ls-remote | 两次exit0；refs/heads/main精确等于901f1a392d04e2ca5a2cefe20909f0971d1cf1ec |
| 发布后stage/工作树 | staged无残留；27发布文件无新增dirty；zip既有删除和其他原untracked/ignored保留 |

扫描限27文件：UTF-8文本/非二进制、敏感路径排除、私钥/provider token/JWT/DPAPI签名、URL明文凭据审阅；不是通用凭据发现保证，不读取真实env/config来比对。Git的LF/CRLF警告保留，未修改全局配置或强制格式化。

## 复用而非本轮执行的证据

- `artifacts/us-market-image-scoring-20261118/attempt-02-implementation/SOURCE-HASHES.json`、REPORT、REVIEW、STARTUP、TESTS：18源码hash绑定及前轮30Python+1JS、旧120限定通过。
- `artifacts/readme-c-rewrite-20261118/attempt-02-integration/REPORT.md`：当前README 02575f71与既有文档验证。
- 旧120未重跑、不与本轮37+1累加；旧广域670/16ERROR保留，不重跑。旧跨工程fixture偏差属前轮历史，本轮不读其他仓。
- 原始Excel映射、浏览器、真实视觉能力、PG0007迁移/部署和外部业务联调仍未验收；没有运行正式启动或迁移片段。

## 交付与异常处理

首次静态扫描误报经最小精确fixture确认后继续；没有force push或业务改架构。commands.log曾因Windows PowerShell Tee-Object追加造成混合UTF-8/UTF-16，已按编码边界无损转UTF-8；未删除首轮失败记录。工具参数多次误附sandbox_permissions，在当前danger-full-access未触发审批/提权，作为执行偏差披露。

最终manifest只列PLAN.md、REPORT.md、CHECKS.md、commands.log。四报告写毕后计算SHA256/bytes，再按清单独立复算核对；之后不再修改四报告。A只传四报告，不源码/env/db/密文或依赖。报告位于本机ignored目录，不追加报告提交、不清理用户其他dirty。
