# GATE: OPEN

> 本任务目标是已有 FastAPI/Jinja2 选品查询工作台的前端重构，不是静态 marketing 页面。tasteskill 的静态 `index.html` gate/check 不能直接套在 Jinja 页面上；已用其软件类视觉原则、可访问性与动效约束，另外用真实 ASGI/浏览器验收。未伪报 `GATE: PASS`。

## 1. Skill 加载与来源完整性

- 用户显式调用：`/design-taste-frontend`。
- 已调用：`skill(name="design-taste-frontend")`，完整正文加载成功。
- 完整 skill 文件：`C:\Users\ED\.dsh\skills\taste-skill\SKILL.md`；frontmatter `name: design-taste-frontend`，版本描述 `tasteskill 2.5.1`。
- 已读取适用正文参考：
  - `references/copy.md`
  - `references/copy-voice.md`
  - `references/system.md`
  - `references/layout-v4.md`
  - `references/sections.md`
- 已加载浏览器 skill：`skill(name="browser-skill")`。
- Browser skill 来源：`C:\Users\ED\.dsh\profiles\headless\node_modules\@wxg-prc-cpg\browser-skill-dsh-plugin\skill\`；已读取 `references/cooperation.md` 和 `references/screenshots-and-canvas.md`。
- 项目中未发现 `AGENTS.md`；父目录 `D:\AGENTS.md`、`D:\Code\AGENTS.md`、`D:\Code\xuanping-worktrees\AGENTS.md` 也未发现。
- headless profile 检查命令：
  `C:\Users\ED\AppData\Roaming\npm\dsh.cmd --profile headless --dump-config`
  - 结果：失败，`EPERM`，尝试写 `C:\Users\ED\.dsh\profiles\headless\cordis.yml`；当前 workspace-write 不允许工作区外写入，且本会话禁止扩大权限。未绕过、未伪报 profile 组件检查通过。

## 2. 隔离、分支与既有改动

- 当前 worktree：`D:\Code\xuanping-worktrees\selection-refactor-20261115`
- 分支：`refactor/selection-refactor-20261115`
- HEAD：`d1ba56de982677c89e6f663ddb73643f85cfa91b`
- 主 worktree `D:\Code\xuanping` 未改动；当前 worktree 的 `.git` 元数据位于 `D:\Code\xuanping\.git\worktrees\...`。为避免在 workspace 外写 Git 元数据，本任务没有再次切分支。
- 未 commit、未 push、未 merge。
- 既有改动完整保留：`.gitignore`、PG/迁移/读取桥接代码、既有 `plan/` 与 `reports/`、既有未跟踪测试和工具没有 reset/clean/覆盖。当前 `git status` 中大量 PG 文件仍是既有未跟踪内容；本报告不将其冒充为本次前端改动。
- 18766 进程未停止，最终端口检查仍显示 `18766 -> PID 11200`。本任务启动的临时预览端口 `18767/18768/18769` 已清理。

## 3. 规划

已先写入：`plan/B-PC-选品程序-前端视觉交互重构.md`

- 页面类别：`software` / `site-kind: software`，因为这是授权数据查询工作台，不是服务营销页。
- 视觉抽取记录：
  - palette：`blue-black-cornflower`（近黑底 + 蓝色强调，适合软件工作台的高密度、可读性和操作焦点）。
  - type：`geist`（精确、技术、克制）；中文采用系统中文回退，不引入外部字体依赖。
  - hero dealer：`centred`；工作台不把业务数据藏进营销视觉，改为事实优先的标题/授权统计区。
  - skill deal 曾错误尝试 `--trade operations`，脚本明确拒绝未知 trade；随后用支持的 `saas` 成功抽取。错误已记录，不影响实现。
- 交互范围：导航层级、筛选、白名单排序、分页、详情、批次冻结进度、受控 CSV 导出反馈、空/错误状态、键盘可达、桌面/窄屏。
- 不增加导入、编辑、审批、重试、上架、autoexcel 写入或未确认业务统计。

## 4. 本次实现

本次新增/修改的前端相关文件：

- `selection_pipeline/templates/base.html`
  - 中文 `lang="zh-CN"`、`data-type="software"`、`data-page-type`/`data-site-kind` meta、viewport、description、theme-color。
  - skip link、固定同源导航、中文只读边界说明、显式合成数据提示。
  - 批次进度导航同时受 `batch_id` 与 `can_view_progress` 控制。
- `selection_pipeline/templates/read.css`
  - 同源 CSS，无 inline style；深色软件工作台系统、统一按钮/卡片/边框、清晰 focus ring、状态色、progress、窄屏卡片表格和 `prefers-reduced-motion`。
- `selection_pipeline/templates/read_list.html`
  - 授权筛选器只在字段授权时出现；排序只显示 `id` 和已授权字段；分页、清除筛选、空状态、导出行数上限提示、状态中文标签。
- `selection_pipeline/templates/read_detail.html`
  - 详情只显示 `visible_product` 传入字段；无 status 授权时不渲染“当前状态”统计。
- `selection_pipeline/templates/read_progress.html`
  - 冻结批次口径、商品/任务分开计数、状态分布、原生 `progress`、刷新入口；无内联样式。
- `selection_pipeline/templates/read_export.html`
  - 受控短期私有下载反馈、再次授权提示。
- `selection_pipeline/templates/read_error.html`
  - 浏览器中文错误文档，信息脱敏；API 仍返回 JSON。
- `selection_pipeline/web_read.py`
  - 同源 `/assets/read.css` 响应；共享字段/状态标签；`synthetic=False` 默认关闭、显式开启才显示合成标记；`can_filter_*`、`sort_fields`、`can_view_progress`；Accept/路径区分的 HTML 错误页；API/API 错误仍保留 JSON 语义。
  - 原有租户/批次过滤、字段裁剪、CSRF、Origin、审计、导出限制、CSV 公式防护未改写为客户端逻辑。
- `test_frontend_redesign.py`
  - 离线 ASGI 前端回归：viewer 无权控件/排序、页面语言/skip link/button type/CSP、同源 CSS、空状态、HTML/JSON 错误协商、错误脱敏、详情不推断无权状态、合成标记显式 opt-in。
- `tools/frontend_preview_20261116.py`
  - 仅任务验收用的合成双身份 loopback 启动器：exporter `18768`、viewer `18769`；不连接数据库，不含生产认证。

### 既有改动与本次改动区分

- 既有 PG/迁移/读取契约/大量测试和工具均未覆盖或回退。
- 本次真正新增的前端测试/工具/模板和本报告在 `git status` 中与既有未跟踪内容混在一起；审查时请按上面路径白名单查看，不能用“全仓库 untracked 数量”归因本任务。

## 5. 测试与命令结果

### 相关回归

命令：

```powershell
.\.venv\Scripts\python.exe -I -B tools\run_isolated_tests.py test_frontend_redesign test_web_read test_read_form test_read_http test_read_bridge test_pg_read
```

结果：**50 tests，OK，3.637s**。

第一次运行前端新增测试时发现 2 个失败：API 端点在 `Accept: text/html` 下错误返回 HTML；已修复为 `/api/` 保持 JSON，随后 50 项全通过。

### 完整合成回归

命令：

```powershell
.\.venv\Scripts\python.exe -I -B tools\run_isolated_tests.py
```

结果：**518 tests，OK，98.855s，exit code 0**。

说明：这是项目既有 best-effort 隔离 runner；它拒绝非 loopback 网络、`.env` 越界读取、非临时 SQLite、子进程和 psycopg 连接，但不是 OS 级防火墙/沙箱证明。完整回归包含项目已有 loopback HTTP fixtures 和临时 SQLite 测试；不连接 PG、不访问外网、不安装依赖。输出中的 CLI usage/error 是预期的参数拒绝分支，相关测试均为 `ok`。

### 额外检查

- `python -I -B -m compileall -q selection_pipeline\web_read.py selection_pipeline\templates`：通过。
- `grep` 模板 inline `style=`：无匹配。
- 端口最终检查：18766 仍监听；18767/18768/18769 已无监听。
- 未运行静态 `copy-lint.mjs`/`consistency.mjs`/`layout/check.mjs`：它们要求静态 `index.html` 与 skill kit，不适用于当前 Jinja 服务模板；这是 OPEN 而非伪造 PASS。

## 6. 浏览器实际验收证据

已用 browser-skill Agent Window，合成 loopback，不带凭据、不连接 PG：

- 桌面 1440 宽：商品目录加载，看到授权记录、筛选区、表格、导出入口。
- 真实筛选点击：填写 `类目=shirts`，点击“应用筛选”，结果从 30 条变为 15 条。
- 真实分页点击：点击“下一页”，页面显示第 2 页，看到公式样例标题 `=SUM(1,2)` 作为页面文本，不执行。
- 真实详情点击：点击商品编号 2，详情页按授权字段展示。
- 真实批次进度点击：导航进入批次进度，显示冻结批次商品/任务及 `unknown/succeeded` 分布。
- 真实 CSV：点击“创建 CSV 导出”，再点击“下载 CSV 文件”，browser-skill 成功下载到：
  `reports/frontend-redesign-20261116-shots/products.csv`，971 bytes，`text/csv`。
- viewer 权限：访问 18769，页面只显示 `关键词/批次编号/排序字段(id,title)/每页条数`；无类目、状态、更新时间排序、批次进度导航、导出按钮。
- 窄屏：使用 iPhone 14 emulation；筛选控件堆叠，表格切换为字段-值卡片布局，无横向滚动证据。
- 证据截图（均无凭据）：
  - `reports/frontend-redesign-20261116-shots/desktop.png`
  - `reports/frontend-redesign-20261116-shots/detail.png`
  - `reports/frontend-redesign-20261116-shots/progress.png`
  - `reports/frontend-redesign-20261116-shots/viewer-mobile.png`
  - `reports/frontend-redesign-20261116-shots/products.csv`

浏览器工具一次下载初始因目标目录尚不存在报 `os error 3`，先创建任务目录后重试成功；没有重复不确定的业务点击。

## 7. 权限、安全和未改语义

- 字段权限仍由服务端 `Principal.fields` 与 `visible_product` 控制；模板显示开关只是避免无权用户触发必然 403，不是授权边界。
- viewer 不显示未授权统计筛选和导出；服务端仍拒绝未授权 query/sort/progress/export。
- 租户/批次隔离交给 repository；网页不直连数据库、不初始化迁移、不调用远端业务。
- CSRF token、精确 Origin、主体绑定 HMAC、导出审计、速率/行数/字节/时长、有界导出和下载时复核均保留。
- CSV 对 `= + - @`、前导空白/控制字符加前缀，浏览器验收包含合成公式样例。
- CSP 未放宽到 `unsafe-inline`；样式由同源 `/assets/read.css` 提供。
- 合成数据仅在 `create_app(..., synthetic=True)` 的任务预览中显示，默认真实应用不显示；预览脚本明确无 DB/生产认证。

## 8. 剩余问题 / A 独立验收提示

1. `GATE: OPEN`：静态 tasteskill gate、layout checker 与 perf checker未对 Jinja 服务直接运行；应以本报告的 ASGI + browser-skill证据为当前验收依据，若 A 有真实服务入口可再接入专用 browser 测试。
2. 预览数据是合成数据，已明确标记，不代表真实授权数据；真实 PG 连接/租户数据/生产身份未在本任务访问。
3. `read_detail` 和产品 ID 的 URL 编码仍沿用既有路由参数语义；项目的 ID 若未来允许含斜杠，应在 query contract 中收紧 opaque ID 字符集或改路由设计，当前未扩大此业务范围。
4. headless `--dump-config` 受工作区外 `cordis.yml` EPERM 阻碍，未能核验三个 profile 条目；浏览器实际验收由已加载 browser-skill Agent Window 完成。
5. 未 commit/push/merge；A 应在同一 worktree 按上述前端白名单审查，不运行 `git clean/reset`，不要误删既有 PG 未追踪文件。

## 9. 更新预览方法

```powershell
.\.venv\Scripts\python.exe -I -B tools\frontend_preview_20261116.py
# exporter: http://127.0.0.1:18768/products
# viewer:   http://127.0.0.1:18769/products
```

仅供本地合成验收；Ctrl+C 停止本任务启动器。不要停止或重启现有 `18766` 演示服务。真实部署应注入已批准的 FastAPI app/auth/repository，不使用该 preview launcher。
