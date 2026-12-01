# PLAN — readme-c-rewrite-20261118 / attempt-01

Mode: readme-crafter Quick Mode (no approval wait). Author: C main author (independent).

## Facts baseline
- Worktree HEAD 6c1d349a6bb2eed50127f5ff3e360db007ad6c8e (detached, clean).
- Fact source: main repo current working tree (same HEAD, dirty: 7 tracked files changed + untracked scoring/supplier files by another writer). Read-only.
- Evidence snapshot time: 2026-11-18 (git state recorded 10:15:57+08:00).

## Structure (new, not old headings renamed)
1. 一句话 + 你能做什么（店雷达规范表 → 离线预览 → 入 PG 产品库 → HTTP 对接生图/Temu 草稿；旧 SQLite 筛选流水线并列）
2. 三个程序如何分工（表格 + 数据流图）：选品/产品库（本仓）、生图程序、autoexcel；只经 HTTP，不共享库、不互相 import
3. 输入边界：只接受 canonical JSON/CSV；原始店雷达 Excel 映射未核验
4. 首次使用最短路径
   - 4.1 无凭据离线首跑（标准库）：dry-run 预览 + 成功判据
   - 4.2 产品库 API：安装 → 配置 JSON → owner 基线 + 迁移 → 启动 → 验证（认证 GET）→ 浏览器 /products（当前工作区代码）→ Ctrl+C 停止
5. 旧筛选流水线（SQLite，可选，会访问外部服务）：最少命令 + 恢复入口
6. 常见失败
7. 更多文档链接
8. 可选图片评分：一句话

## Rules
- Every command/env/default hard-compared to source; clone dir `1688xuanpin` == `Set-Location`.
- No venv tutorial, no Docker/systemd, no full env dump, no full API table, test runner only under "开发".
- Links checked against worktree HEAD and main repo; dirty-only targets flagged in CHECKS.md.

## Outputs
README.md; artifacts/.../{PLAN.md, REPORT.md, CHECKS.md, commands.log, SYNC-MANIFEST.json}
