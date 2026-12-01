# CHECKS — 离线验收

结论：**离线测试通过；真实联调未执行。**

| # | 检查 | 方法 | 结果 |
|---|---|---|---|
| 1 | 相对链接（12 个） | `check-readme.ps1`：Test-Path 解码后的路径 | 12/12 通过 |
| 2 | 锚点 `#选品同步可选` | 按 GitHub 规则从标题生成 slug 并比对 | 通过 |
| 3 | `npm run` 命令 | 与 package.json scripts 比对（dev / build / start） | 全部存在 |
| 4 | 其他命令 | `npm ci --ignore-scripts`、`npm ci --prefix MCP --ignore-scripts`、`python -m pip install -r requirements.txt`，与原 README 和 docs/API/服务启动说明.md 一致 | 通过（静态比对，未执行安装） |
| 5 | 环境变量键（16 个） | 与 .env.example、environment.js 白名单、scripts/*.js 比对 | 16/16 通过。`FRONTEND_BIND`/`FRONTEND_PORT` 只在 scripts/start-production.js 中出现，README 写的是“环境变量”，没有说可以写进 .env。脚本报出的唯一 FAIL 是 `VITE_`：它是警告文字里的前缀，不是配置键，属于误报 |
| 6 | 默认值 | 3001 / 5173 / 3400 / 90 / 5000 / 68% / 30 MB / admin，逐项对照 .env.example、vite 默认值、start-production.js、shared/profitMargin.js、records.js | 一致 |
| 7 | 健康检查返回内容 | server/index.js:34 | 与 README 一致 |
| 8 | 选品同步描述 | export_route.js:46-63、temu-sync/service.js、TemuSyncStatus.jsx | 一致：只发送一次；失败保持 pending；不自动重试；补传和刷新按钮存在；HTTP 仅允许 localhost/127.0.0.1/[::1]；只有本地记录写入失败才返回 500 |
| 9 | 存储路径 | template_registry/storage.js、records.js、db/connection.js、bootstrap.js、global_config.js、llm/store.js、export_template.py（tempfile） | 一致 |
| 10 | Git 跟踪状态 | `git ls-files templates global-config.json`、.gitignore | 与 README 中的提醒一致 |
| 11 | 构建 | `npm.cmd run build`（vite 8.2.2） | 退出码 0，108 个模块。产物 `dist/` 原本不存在，已在核对路径后删除 |
| 12 | Markdown 结构 | 代码围栏配对（8 个），163 行 | 通过 |
| 13 | 禁写内容 | 不含接口清单、测试数据、本机路径、attempt/hash、venv 教程、pm2 | 通过。docker/systemd 只出现在“项目未提供”的说明里 |
| 14 | diff 范围 | `git status --porcelain=v1` | 只有 ` M README.md` |

## 人工检查

- **3 秒测试**：标题加一句话（放入模板、录入商品、导出 Excel），通过。
- **快速浏览**：H2 依次为“能做什么 / 快速开始 / 配置 / 数据存放位置 / 选品同步 / 构建后运行 / 已知边界 / 延伸文档 / 许可”，通过。
- **首次成功路径**：环境 → 安装 → `npm run dev` → 打开 5173 → 系统设置填运费和操作费 → 上传并启用模板 → 录入商品 → 校验并导出，路径完整。
- **quality-checklist**：不写徽章，不写生产可用，不写未实现的功能，许可状态如实说明。

## 未验证

- 没有真实启动 API、网页或 MCP，也没有用浏览器打开页面。按任务要求，不启动服务。
- 没有执行 `npm ci` 和 `pip install`，依赖本来就存在于 node_modules。
- 本机 PATH 中没有 `python`（只有 `py.exe`），所以未验证模板解析和导出的端到端流程。
- 选品同步、图床、LLM、店铺服务没有真实联调，不调用真实或付费 API。
- 未运行 `npm test`，任务不要求重跑全量测试。
- Node 24 的兼容性未验证，本机版本是 v26.13.1。
