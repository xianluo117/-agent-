# B-PC DSH Skill Inventory

- 主机：`DESKTOP-1PEVDUF`
- DSH Home：`C:\Users\ED\.dsh`
- 目标会话：`headless`
- 工作区：`D:\Code\xuanping`
- DSH 版本：`0.2.2-rc.1`
- 检查方式：只读；未安装、未修改 profile、未修改项目文件。

## 范围结论

- **用户全局 DSH skills**：发现 2 个，均来自 `C:\Users\ED\.dsh\skills`。
- **共享 Agent skills**：未发现。`C:\Users\ED\.agents\skills` 不存在，且未设置 `DSH_AGENTS_HOME`。
- **项目 skills**：未发现。`D:\Code\xuanping\.dsh\skills` 和 `D:\Code\xuanping\.agents\skills` 均不存在。
- **插件提供的 skill**：headless profile 中的 BrowserSkill 插件注册了内嵌 `browser-skill`；它不是用户全局文件 skill。
- **Skills Manager 插件**：`@michengai/dsh-skills-manager` 是插件，不计为 skill。
- **headless profile 的 skill 基础组件**：`@deepseek-ai/dsh-skill`、`@deepseek-ai/dsh-skill-filesystem`、`@deepseek-ai/dsh-tool-skill` 均出现在只读 `--dump-config` 结果中。

## 技能表

| 精确 skill name | 实际 description / 用途 | scope | source path / provider | 可用性与验证 |
|---|---|---|---|---|
| `design-taste-frontend` | `tasteskill 2.5.1`；用于构建、设计、重设计、重做或审查专业公司网站，强调统一设计系统、真实照片和产品 UI、响应式布局、动效以及浏览器 checker/finish gate。 | 用户全局 DSH | `C:\Users\ED\.dsh\skills\taste-skill\SKILL.md`；`user-dsh` / `filesystem` | **可用，已验证**。新 Node 进程发现并加载成功：`found=true`、`complete=true`；frontmatter 名称与调用名一致。来源仓库为 `https://github.com/Leonxlnx/taste-skill`，commit `f6b76575f949707b4e3c37cd86cb44b0b98643e8`。 |
| `xuanping-skill-usage` | 在选品程序项目中指导 DSH Agent Skills 的发现、安装、显式调用和验证，尤其是 `design-taste-frontend`。 | 用户全局 DSH | `C:\Users\ED\.dsh\skills\xuanping-skill-usage\SKILL.md`；`user-dsh` / `filesystem` | **可用，已验证**。新 Node 进程发现成功；frontmatter 名称为 `xuanping-skill-usage`。 |
| `browser-skill` | 使用注入的 `bsk_*` 工具在登录态 Chromium 中读取页面、填写表单、管理标签页、调试网站或测试 UI。 | headless 插件提供；非用户全局、非项目 | `C:\Users\ED\.dsh\profiles\headless\node_modules\@wxg-prc-cpg\browser-skill-dsh-plugin\skill\SKILL.md`；运行时内嵌注册，provider 为插件运行时（不是 filesystem 用户根） | **headless 可用性：已从插件源码确认注册路径**。插件源码注册 `browser-skill` 到 `ctx.skills`，并将 `bsk_*` 工具延迟到 skill 成功调用后。它随 `@wxg-prc-cpg/browser-skill-dsh-plugin@0.5.0` 提供；不属于用户全局 DSH skills。 |

## Disabled / unavailable observations

- 两个用户全局 skill 的 frontmatter 没有 `disable-model-invocation: true` 或 `user-invocable: false`，因此没有观察到禁用标记。
- `design-taste-frontend` 和 `xuanping-skill-usage` 的 provider discovery 在新进程中为完整状态。
- 未将 DSH 安装包内但未挂载到 headless composition 的 office、sandbox ACL 或 agent-preset 资源列入“当前 headless 可用 skills”。它们不是本次 headless 有效 catalog 的确认成员。
- `diagnose-windows-sandbox-acl` 是运行时可见的 skill catalog 项，但本次 B-PC 文件访问未出现需要它的 sandbox ACL 异常；它不在用户全局 DSH skill 根中，也未确认由当前 headless profile 的 filesystem provider发现，因此不列入已安装用户全局或 headless 有效 skill 表。

## Read-only commands and results

```powershell
C:\Users\ED\AppData\Roaming\npm\dsh.cmd --profile headless --dump-config
```

结果包含：

```text
@deepseek-ai/dsh-skill
@deepseek-ai/dsh-skill-filesystem
@deepseek-ai/dsh-tool-skill
@wxg-prc-cpg/browser-skill-dsh-plugin
```

用户全局 filesystem provider 的新进程检查使用 `dshHome=C:\Users\ED\.dsh`、`agentsHome=C:\Users\ED\.agents`、`watch=false` 和 cwd `D:\Code\xuanping`，输出确认两个 `user-dsh` skill；项目根与共享 Agent 根均为空/不存在。

## 说明

本报告只记录 skill inventory；没有把 DSH 内置 `plugin_manager` 或社区 `@michengai/dsh-skills-manager` 当作 skill，也没有记录凭据、API key、session ID 或无关文件清单。
