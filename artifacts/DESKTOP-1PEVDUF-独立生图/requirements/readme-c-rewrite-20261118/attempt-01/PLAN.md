# PLAN — readme-c-rewrite-20261118 / imagegen-readme-c / attempt-01

- 原计划作者：newapi-claude/公司-claude-opus-5-5（C），已完成 README 主体。C 额度不足后，用户明确授权切换 B；最终修订、离线检查与报告由 newapi/gpt-6.1-sol（B）在同一会话接续，不是纯 C 终稿，也没有启动新 writer。
- 当前实际 session：`session-8ab42506-0bf0-4be7-b591-fb9afd33debe`（读取 Harness 提供的 DSH_SESSION_ID，未读取业务环境凭据）。
- 补充顺序：精确核查旧 dry-run 归属 → 只清理本任务残留 → 修正安全示例 → 非交互合成值 dry-run → 四报告与仅含四报告的 manifest。保留原始失败证据，不冒充完整测试套件。
- 写入范围：仅 `README.md` 与本目录。不改业务代码/测试/配置/依赖，不 commit/push/部署，不迁移 DB，不启停服务，不读 .env/凭据/DPAPI，不真实外部调用。
- 基线：HEAD `503c8a83291e17f969bbea8b83df89f5440cbf23`；README 等 11 个 tracked 文件与多项 untracked 文件在本会话前已脏，归属先前会话，原样保留。

## 步骤

1. 盘点：读 skill 三份参考、旧 README、`docs/NORMAL-RUNTIME.md`、`SERVICE.md`、`docs/TESTING.md`、示例配置、`api.py`/`worker.py`/`runtime_config.py`/`service_host.py`/`delivery.py`/`limits.py`/`business.py`、迁移 SQL。
2. 从零重写 README（Quick Mode，中文，面向使用者/部署者）：首屏定位与输入输出 → 能力 → 与选品/autoexcel 的 HTTP 分工 → 安装 → 配置（必填/可选，安全注入步骤 + 完整占位配置）→ 准备 PG → 启动 API/worker/Web → 首次使用 → 验证/停止 → 限制 → 更多文档。
3. 离线核对：环境变量与源码硬比对、相对链接/锚点、worker `--help`（静态确认 argparse 先于连接）、Markdown 围栏/表格、diff 审阅、敏感信息扫描、人读三项测试。
4. 写 CHECKS.md / REPORT.md / commands.log / SYNC-MANIFEST.json。
