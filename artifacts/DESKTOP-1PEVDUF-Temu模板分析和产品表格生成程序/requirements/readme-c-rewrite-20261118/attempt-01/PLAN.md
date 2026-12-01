# PLAN — autoexcel README C 改写（attempt-01）

- 需求：readme-c-rewrite-20261118 / 任务 autoexcel-readme-c
- 作者模型：newapi-claude/公司-claude-opus-5-5（本会话直接撰写，未委派）
- 技能：readme-crafter-skill，Quick Mode；已读 repo-integrity.md、style-guide.md、quality-checklist.md
- 写入范围：仅 `README.md` 与本目录

## 事实核对（源码优先）

| 主题 | 依据 | 结论 |
|---|---|---|
| 形态 | package.json `private: true`，无发布记录 | 源码运行的 Web 工作台，不写包安装 |
| 脚本 | package.json scripts | dev / build / start / start:api / start:frontend / start:mcp:http / test*；无 Docker、systemd |
| Node | `node:sqlite`（server/external/db/connection.js）、.env.example 首行 | 推荐 Node.js 24；MCP 单独 ≥20.12 |
| Python | spawn `python`(Windows)/`python3`；requirements.txt | 需 PATH 可调用；pypinyin==0.55.0、Pillow |
| `.env` | server/config/environment.js + server/index.js:16 | **代码会读取根目录 `.env`**，按角色白名单、进程环境优先、不读变体。与任务约束“后端不自动读 .env”冲突——以代码为准，在 REPORT 标注 |
| 端口 | index.js `PORT||3001` 绑定 0.0.0.0；Vite 默认 5173；MCP 3400 | 如实写 |
| 存储 | template_registry/storage.js、records.js、db/connection.js、bootstrap.js、global_config.js | templates/uploads、templates/parsed、templates/registry.json；data/external/workspace.sqlite 等；根 global-config.json |
| 选品同步 | export_route.js、temu-sync/service.js、TemuSyncStatus.jsx | 生成后写本地记录并尝试发送一次；未配置/失败只留 pending，不影响下载；本地记录写入失败才会返回 500；补传需手动 |
| 图床/LLM | global_config.js DEFAULT_CONFIG、image_host.js | 在“系统设置”配置，存 global-config.json；只链到现有文档 |

## README 结构

1. 标题 + 一句话（模板 + 商品 → Excel）+ 定位说明
2. 能做什么（5 条真实能力）
3. 快速开始：版本 → 安装 → （可选 .env）→ dev → 打开页面
4. 第一份 Excel（使用流程）
5. 配置：必需 / 可选分表
6. 数据存放在哪里
7. 选品同步（可选）
8. 构建后运行与 MCP（简短）
9. 已知边界 + 延伸文档 + 许可状态

删除：接口列表、测试数据/联调历史、v4 迁移细节、反代长段、回归命令清单。
