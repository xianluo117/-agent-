software

# B-PC 选品程序：前端视觉交互重构计划

## 1. 任务边界与完整性

- 目标：在当前 worktree 重构 FastAPI/Jinja2 只读选品工作台的视觉与交互，不改底层服务协议，不增加框架依赖，不停止现有 18766 演示服务。
- 当前路径：`D:\Code\xuanping-worktrees\selection-refactor-20261115`。
- 当前分支：`refactor/selection-refactor-20261115`，已是隔离分支；不再切分支、不 commit/push/merge。
- `AGENTS.md`：当前 worktree 未发现，已记录为不存在。
- 既有改动：`.gitignore` 已修改；PG/迁移/网页读模型等大量未追踪文件来自本次改造前工作，全部保留，不覆盖、不回退。新改动仅限本计划、模板/CSS、必要的 `web_read.py` 授权上下文与测试/截图/报告。
- 技能来源：完整加载 `design-taste-frontend`，正文路径 `C:\Users\ED\.dsh\skills\taste-skill\SKILL.md`，frontmatter `name: design-taste-frontend`；已完整读取适用的 `references/copy.md`、`copy-voice.md`、`system.md`、`layout-v4.md`、`sections.md`。Browser skill 来源 `C:\Users\ED\.dsh\profiles\headless\node_modules\@wxg-prc-cpg\browser-skill-dsh-plugin\skill\`，已读 cooperation 规则。headless dump-config 因受限模式无法写 `C:\Users\ED\.dsh\profiles\headless\cordis.yml`（EPERM，未申请扩大权限）。

## 2. 事实与设计决策

- 页面类型：`software` / `site-kind: software`，面向选品运营人员，销售的是授权商品数据查询与受控 CSV 导出；不是营销落地页。
- Voice：technical-dry；句子短、事实优先、动作明确；不编造业务统计、客户、价格或证明。
- 视觉系统：专业工作台而非通用 dashboard。暖白背景、深墨文字、琥珀强调色、青绿只用于成功状态；细边框、较少阴影、统一圆角；`Noto Sans SC` + `IBM Plex Mono` 仅通过本地系统回退，不引入外部依赖。
- 页面结构：固定导航（选品工作台、批次进度、导出反馈）、hero 工作区标题与授权范围提示、条件筛选、结果表格、空/错误状态、详情页证据分组、批次进度页阶段轨迹、导出反馈页。
- 交互：保留现有路由、query 参数、字段列表和 POST `/api/v1/exports` 语义；筛选仍 GET；详情链接、批次进度、上一页/下一页、CSV 下载均使用现有路由。键盘焦点清晰，窄屏转卡片列表，不增加业务功能。
- 权限：由服务端 `Principal`/`visible_product` 继续裁剪字段；模板只显示已授权筛选器；viewer 不显示未授权 category/status 筛选、导出入口、导出反馈或统计性导出提示；不把客户端隐藏当作授权边界。
- 安全语义：保留 CSRF、Origin、导出审计、速率/行数/字节/时限、CSV 防公式、租户/批次隔离；不把导出改成 autoexcel 或远端写入。

## 3. 实施顺序

1. 新增共享 `read.css` 与 `base.html`，改造四个 Jinja 页面，保留原有字段和 POST 表单。
2. 在 `web_read.py` 增加 `/assets/read.css` 静态响应/模板上下文授权开关；必要时仅添加只读展示所需上下文，不变更 API 契约。
3. 补齐网页回归测试：viewer 字段筛选/导出不可见、列表路由参数、详情、批次进度、导出表单 CSRF/Origin 仍存在。
4. 运行相关测试，再运行完整 `python -m unittest discover -p 'test_*.py'`；失败自行定位修复。
5. 启动独立 loopback 测试任务（不碰 18766），用已安装 browser-skill 实际验收桌面与窄屏：筛选、分页、详情、进度、真实点击 CSV 下载、viewer 权限；截图保存任务目录 `reports/frontend-redesign-20261116-shots/`，不保存凭据。
6. 审查最终 diff，报告 `reports/frontend-redesign-20261116-report.md`，区分既有改动与本次改动。

## 4. 验收门槛

- 模板可渲染、所有控件有可见标签/名称、Tab 顺序合理、窄屏无横向滚动。
- viewer 只能看到当前 Principal 授权字段及允许的筛选；exporter 才能看到导出表单；服务端拒绝逻辑不变。
- 浏览器证据覆盖真实点击流程；若工具或运行环境阻碍，报告具体错误，不伪报通过。
- 不修改原 `D:\Code\xuanping`、PG 服务、既有演示进程或其他进程；不提交任何 commit。
