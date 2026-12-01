# attempt35-host-capability-recovery — DSH host capability diagnosis

任务 pg-channel-20261116；requirement pg-foundation-20261115；B worktree `D:\Code\temuproductanlay-pg-foundation-20261115`；branch `req/pg-foundation-20261115`；session `session-5a6fa776-c573-43c6-8dae-463872d35d4f`。

## 当前host/session状态
本session已正常恢复：当前cwd、branch和session均匹配目标。当前运行事实：`DSH_PROFILE=headless`、`DSH_PROFILE_DIR=C:\Users\ED\.dsh\profiles\headless`、`DSH_HOME=C:\Users\ED\.dsh`、approval prompts enabled、DSH file policy `workspace-write`。本轮没有执行进程扫描；不能从只读CLI探针证明其他writer，但没有创建并发writer。

没有发现适用AGENTS。当前skill catalog为browser、frontend design、Windows ACL诊断；本任务不匹配任何skill，未调用不适用skill。没有发现可用`dsh`/`deepseek-harness`/`harness`命令（仅PowerShell `Get-Command`无结果）。已读取的本地headless profile仅为`C:\Users\ED\.dsh\profiles\headless\pnpm-workspace.yaml`，不含权限预设或approval字段；未读取credentials、账号数据或秘密配置。

## 原错误与准确判断
此前工具错误：`Windows ACL confinement does not support additional writable directories; remove the extra grants or use a supported host`。本轮没有读取或列出 `D:\TemuData\manual-backup`，没有DB/文件哈希/业务操作，也没有重试被拦路径。

当前运行上下文报告存在额外可写目录 `D:\TemuData\manual-backup`，但本工具执行器明确拒绝在`workspace-write`中使用它；错误发生在命令派发/文件沙箱能力层，而非数据库文件校验、数据库权限或Windows ACL诊断结果。工作区内写入仍正常。

本次工具接口没有暴露`permission-mode`、`approval-policy`的可查询CLI字段，也没有暴露`add-dir`命令或其帮助/版本文档。因此只能确认：有效文件模式为`workspace-write`，审批提示为enabled；不能诚实声称更细的内部permission preset或approval policy名称。当前没有证据支持通过本接口把额外目录转换为只读挂载。不要把运行时“additional writable directories”提示解释成当前操作已获得额外读写权。

## `add-dir`边界（不执行）
用户要求的`add-dir`属于宿主/启动配置能力，不在当前工具schema中；本轮不猜测语法、不修改启动配置、不重新启动session。依据错误文字和当前策略，只能保守区分：额外目录能力是沙箱/宿主授予的路径访问能力，不能由PowerShell `Set-Acl`、改变cwd、复制文件或换工具替代；本轮也无证据证明它是“仅只读”授权。不得为读取数据库而扩大permission-mode、祖先ACL或全局配置。

要使未来一次受控读取可行，必须由用户/宿主在支持该功能的启动层明确授予该确切目录的最小访问能力，并在新运行上下文中重新确认有效模式、审批策略、目录是否仅目标路径及是否允许只读。当前接口没有准确选项名或可验证用法，故不能给出虚假的命令。若宿主不能提供该能力，最小变更是用户在其正常PowerShell/运维环境自行做一次受控读取并回传脱敏结果，或把经过用户批准的公开摘要放入当前workspace；本session不自行扩大权限。

## 四层状态
1. **Session/host**：已恢复，session/cwd/branch匹配；effective file mode为workspace-write；细粒度permission-mode/approval-policy未暴露。
2. **Extra directory**：`D:\TemuData\manual-backup`本轮未访问；workspace-write executor拒绝额外可写目录使用；未判定其ACL/DB权限。
3. **Business/DB**：零读取、零hash、零DB操作、零导出、零C/SSH/agent/auth操作。
4. **Changes**：零安装实现修改、零全局配置/ACL/环境/权限修改、零git/deploy。用户回传的普通PowerShell SHA证据`92ce132cca713c83b6b60d1c2789e6fb888325eacf66b4db6d034433f9b36e69`仅保留为USER_REPORTED，非Agent实测。

## 结论
本session能力已恢复到目标workspace，但当前版本/工具接口没有可验证的额外目录只读/add-dir用法；不能在本轮安全读取目标备份，也不应通过换cwd、换工具或扩大权限绕过。后续必须由支持该启动能力的宿主明确授予最小目录访问并重新确认策略，或由用户在其已有正常运维环境执行受控读取。停止；本报告不授权DB、生产或C操作。
