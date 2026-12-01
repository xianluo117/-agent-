# REPORT — Productxlex README 发布 / attempt-01

**已普通提交并推送 main，远端 OID 精确核验成功。离线测试通过；真实联调未执行。**

| 项目 | 实际值 |
|---|---|
| session_id | `session-d0e3b035-6d21-4974-aedd-905a188853e2` |
| 执行者 / 机器 | lead / B-PC `DESKTOP-1PEVDUF` |
| 唯一工作区 | `D:\Code\temuproductexcel` |
| 分支 | `main` |
| base_commit | `5078eccaf42c87fa71f1034e5001b108e99b119a` |
| commit | `340342a270dffb2f03393c090dcd5e82615d2455` |
| 远端 fetch / push | `origin` / `git@github.com:xianluo117/temuproductexcel.git` |
| 远端 refs/heads/main OID | `340342a270dffb2f03393c090dcd5e82615d2455`，等于本地 HEAD |
| push 结果 | 普通 `git push origin main` native exit 0；随后 `ls-remote` exit 0 精确相等 |
| 发布路径 | `README.md`（1 文件，117 增 / 111 删） |
| README SHA-256 / bytes | `6466586a4af6f2ef666401e23a608955b90837f2e76d29bdc10862c86ef6fd8a` / 9078 |
| 提交身份 | 单条 `git -c` 复用已有 `DeepSeek Harness <deepseek-harness@users.noreply.github.com>`，未改全局/本地配置 |

## 范围与依赖

当前 README 与前轮 C 已验收内容字节一致，未重写实现、未新增业务或迁移。现场只有 README dirty，index 原为空；所有实现、SQLite v4 迁移/同步 schema、测试、依赖清单和锁文件已在 base。12 个 README 相对链接均存在且 Git 已跟踪，1 个锚点有效，未发现需要额外提交的 dirty 功能或未跟踪依赖。确认 commit 仅含 README，提交后 README blob 与工作文件匹配，index 无残留。

## 本轮验收

- `npm.cmd run test:fast`：exit 0，7/7 通过；直接验证内部价格、组合/唯一性等逻辑，无内部 mock、无外部调用。
- README 离线静态检查：12 相对链接 / 1 锚点 / 16 具体环境键 / 3 个唯一 npm 脚本（4 次引用）/ 配对围栏，通过。
- `git diff --check`、`git diff --cached --check`：exit 0。完整 staged diff 审阅；白名单仅 README，新增内容 7 类秘密特征扫描 0 命中。
- 复用前轮 C `npm.cmd run build` exit 0、108 模块证据。本轮没有实现或依赖变动，不重复构建。
- 首次 fetch/ls-remote 是 base、ahead/behind 0/0；推送后两次远端查询均为新 commit。未遇到远端分叉。

## 排除保留

`artifacts/`、`node_modules/`、`server/__pycache__/` 忽略目录原样保留，不随 commit。历史 tracked `global-config.json`、`templates/` 未改、未暂存，也未打开真实配置内容。排除 .env、凭据/DPAPI、DB/WAL/journal、运行图片/输出、venv/cache 和无关计划；没有恢复或纳入无关用户删除。本轮未观察到 `temuautoimage-main.zip` dirty 删除。未读取/修改另两个仓库。无部署、PG 迁移、服务启停或真实模型/图床/付费/生图/导出/浏览器操作。

## 实际异常及最小修复

1. 首次 push 的 Git 进度 stderr 被 PowerShell `ErrorActionPreference=Stop` 提升成 shell exit 1；当时不据此宣称成功。查询发现远端已更新，再用仅调整原生命令 stderr 处理的普通 push 得到 native exit 0（Everything up-to-date），随后 ls-remote 精确核对。未 force。
2. legacy PowerShell 日志追加产生混合编码，read 工具判为 binary；只将本轮创建的 commands.log 按工具实录重写为 UTF-8 脱敏记录，保留上述错误。
3. Git 身份配置不存在，仅本条 commit 用与已有项目一致的代理身份。LF/CRLF advisory 未改变 README 的 SHA-256 或 canonical blob。

## 保留历史错误与未验范围

- 基线旧 `external_exports` 三项失败可在此前 HEAD 复现；lenient 旧套件缺 `商品上传模版-衬衫-Y1.xlsx`，0 tests / exit 5。本轮未重跑、未宣称修复或全套全绿。
- 前轮 C 静态脚本的 `VITE_` FAIL 是警告前缀误报；本轮仅在复核中排除此前缀，旧记录保留不改。
- 前轮 C 的 npm PowerShell 策略阻拦和 Python 不在 PATH 保留历史；本轮用 `npm.cmd`。Node 实测 v26.13.1，未另验 Node 24。
- 本轮未启动服务、未执行 Python 解析/导出、未运行全量 npm test、未安装依赖；真实外部供应商/选品/Temu/LLM/图床联调未执行。前轮已验收证据不冒充本轮真实联调。

## 交接

产物目录：`D:\Code\temuproductexcel\artifacts\readme-runtime-publish-20261118\attempt-01`。
四份脱敏报告为 PLAN.md、REPORT.md、CHECKS.md、commands.log；manifest.files 严格只列这四份及绝对路径、SHA-256、bytes、reviewed_commit。最终哈希完成后不再修改四报告。A 只 scp 四份报告，不传源码/env/db。本会话不发起 scp，不新增长期治理。
