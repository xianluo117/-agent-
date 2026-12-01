# B-PC headless 模型最小追加维护

- 目标机器：B-PC / DESKTOP-1PEVDUF，用户 ED，原生 SSH Alias `b-pc`。
- 配置维护授权：仅新增模型及独立备用启动 patch；不启动 Harness、不调用模型、不接触业务工作区或 C。
- 实际 DSH 版本：0.2.2-rc.1。
- 配置：`C:\Users\ED\.dsh\profiles\headless\cordis.patch.yml`。
- 精确备份（仅 B 私有目录，不镜像）：`C:\Users\ED\.dsh\profiles\headless\cordis.patch.yml.before-gpt-6.1-sol-20261116-1820.bak`。
- 备用 patch：`C:\Users\ED\.dsh\profiles\headless\fallback-gpt-6.1-sol.patch.yml`。

## 脱敏差异

在现有唯一 `llm-pi-ai / config / providers / newapi / models` 尾部最小插入：

```yaml
- id: gpt-6.1-sol
  name: gpt-6.1-sol
```

保留原 provider 协议 `openai-responses`、URL、凭据引用、其他模型和所有其余配置，不输出秘密。

主默认配置前后完全相同：

```yaml
provider: newapi
model: 公司-gpt-6-astra
reasoningEffort: medium
```

独立备用 patch（创建前已确认不存在）：

```yaml
- id: agent-default-model
  config:
    provider: newapi
    model: gpt-6.1-sol
```

备用 patch 未添加或猜测 reasoningEffort/off/none，也没有修改主 profile 的 reasoning 设定。

## 验证

1. 使用 B 已安装 `yaml` parser，修改前 YAML Document 无错误。
2. 修改前精确备份原字节，备份 SHA256 一致，ACL SDDL 与原文件精确相同；备份内容未输出/镜像。
3. 用 YAML AST range 定位 models 尾部，保留现有文本，仅插入两行。
4. 修改后 parse；深比较结果仅新增 `{id,name}`，新 ID 恰好一次；其余整个配置完全相同，agent-default-model 完全相同。
5. 使用 B 已安装 `cordis-plugin-include` 实际导出 `applyEntryPatches` 测试备用 overlay：agent-default-model 被替换为 newapi/gpt-6.1-sol，reasoningEffort 不继承主 medium，其余 entries 深比较相同。
6. 写后回读：主配置 ACL 未变化，备份/备用 patch ACL 与原文件精确一致，没有扩大访问权限。
7. 未运行 LLM 网络测试、未启动/续接业务 Harness、无 C 动作、未重试既往 Harness SSH Agent denial。

Hashes:
- 原配置/备份：`F20CB37516C01DE8424297B327FB02C8302E68E979716ADEEF35432DF57C83E9`
- 新配置：`994A3704D4A8F3CB6705C6484CE0FACBA855AD57813320D8F4B00B4C1FFD385A`
- 备用 patch：`08C2333D4B0FF8120FE53893E953E3AA39761FCBFFF37A2F09EABC3B9DC09213` /80 bytes。

## B 安装代码证据

安装根 `C:\Users\ED\AppData\Roaming\npm\node_modules\@deepseek-ai\dsh`：
- `node_modules\@deepseek-ai\dsh-llm-pi-ai\lib\index.js:1036-1046`：模型允许 id/name，id required；本次不猜测附加能力。
- `lib\bin.js:105`：`--patch <path>` 为启动额外 overlay，非持久默认写入命令。
- `lib\profile-boot-e2mS45fC.js:225-246`：profile/home 后叠加 invocation patchFiles。
- `node_modules\@deepseek-ai\cordis-plugin-include\lib\index.js:262-264`：patch 中 config 整项替换，非深合并；所以 fallback 未携带原 medium。
- `node_modules\@deepseek-ai\dsh-headless\lib\index.js:322-329`：选 runtime defaultModel；续接时显式 agent.model.select(configured)，只在同 provider+model 且未指定 effort 时保留旧 effort。

## 备用启动形态（尚未执行）

```powershell
& 'C:\Users\ED\AppData\Roaming\npm\dsh.cmd' --profile headless --patch 'C:\Users\ED\.dsh\profiles\headless\fallback-gpt-6.1-sol.patch.yml' --session-id '<已核实项目空间的session_id>' '<任务>'
```

先设置正确工作区及进程 CurrentDirectory，遵循既有派发流程。仅在持续模型路由/上游错误且留有主模型失败证据后，显式备用派发；权限/业务错误不触发，不自动循环切换。新模型实际服务可用性尚未网络验证。`--patch` 不持久改 profile 默认，但运行的具体会话可记录其新模型选择。

## 失败记录

初次读取编译入口误用安装中不存在的 `lib/args.js`，ENOENT；修正为已安装 `lib/bin.js`，只读核实成功。无配置写入失败。
