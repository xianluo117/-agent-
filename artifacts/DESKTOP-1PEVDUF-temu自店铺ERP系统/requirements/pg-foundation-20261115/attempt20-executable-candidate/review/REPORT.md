# attempt20-executable-candidate 独立静态审查

## 结论：STATIC_ACCEPT（仅静态实现，不授权 C 执行）

未发现本次范围内需要阻断的已确认实现缺陷。attempt19 的双硬禁确已移除；此结论不沿用旧版双禁验收，不是账户创建、mail/PAM/SSH 或业务运行验收。用户本轮仅授权审查及本地实现，不含 C upload/check/apply/rollback。不得以审批 token 代替另行根授权。

## 范围与证据来源

已先检查会话技能目录：browser-skill、diagnose-windows-sandbox-acl 不匹配本任务，无需加载。workspace glob 未发现 AGENTS.md；D:\AGENTS.md、D:\Code\AGENTS.md 不存在。工作区分支读到 req/pg-foundation-20261115。写者已完成封存的状态来自用户交接，不另行声称验证进程历史。

通读 candidate manifest、provision.py 全部391行、wrapper、两套完整测试、根 REPORT.md、status、seal。保留清单按 JSON 逐项计算文件字节哈希和长度。仅在本 review 目录新建报告、JSON、额外隔离 mock 测试及 allowlist；未修改 candidate、旧 bundle 或 source。无 websearch、C访问、真实账户工具、production main/import、agent/key/SSH、ACL/preset/global 变动。未创建后台 job 或子代理。

## 关键实现检查

### 启用与审批

provision.py:30-35 保留精确 --system --uid49371 --gid固定组，以及固定 home/shell/comment、password!、no-create-home/no-user-group/no-log-init。无 -K/--key、无 -F/--add-subids-for-system。53-80 的 runner 精确四种 argv 白名单仍在，creation 禁止分支已移除。303-314 的 main 不再有无条件 apply 拒绝，但仍要求 EUID/EGID0、准确审批 token 和 apply 的 --channel-config-reviewed。

locked-account 验证在207-225，spwd 前置在324-328，仍失败关闭；锁定 ! 不等于 PAM/pubkey 登录可用。审批声明只是外部 channel-only sshd/PAM 审核的确认，不自动完成或验证该审核。内部 run/helper 不是抵御任意 root Python 调用的授权边界。

### 诊断

37-80：256-byte 分块读取、最多4096-byte retained prefix，输出固定类别、allowlisted basename、exit和truncated；无原始 stderr/argv/凭据，OSError 详情 redacted，无 shell。保留输出/内存有界；总读取等待时间无界，此限制与既有实现一致且已披露，不自动 kill 账户工具。

### mail 路径、mapping 与碰撞

82-143 仅 lstat/readlink 固定父 /、/var、/var/spool、/var/mail、/var/spool/mail 和两个固定账户叶路径。无目录扫描、内容读取、hash或删除。真实父必须 root-owned 且无 group/other write；symlink 仅两端之间的明确绝对/相对拼法，必须 root-owned、只能一端为 alias，目标另一端已确认是真实可信目录。未知 alias、祖先 symlink、双 alias/循环、缺父、元数据异常均拒绝；不会 resolve 未知 target。

117-126 按 canonical 父 dev/inode 去重，只对固定 canonical 叶做 lstat；任何已有 inode（空文件、目录、悬空链接等）均碰撞。仅叶 FileNotFoundError 候选为缺失，并在133-140复核全部父身份/模式/owner/mapping；其他 OSError 失败关闭。父 dev/inode/mode/uid/gid/target 都纳入快照，不以 mtime/目录大小制造无关失败。

331 的 mail 前检早于343起任何 channel 文件变动及353账户变动，也早于 complete apply no-op。check/rollback 不扩大 mail 范围。两端真实且不同父则分别检查；相同 inode 或支持 alias 去重。可信父检查是严格条件：常见 group-writable/sticky mail 目录可能被拒绝；不得由审查结论推导放宽权限或自动修复。

### 后检与错误优先级

145-163、356：useradd 通过 finally 后检。成功后出现任何 spool、mapping 漂移、父权限变化或 lstat 异常立即失败交根，不删除、不回滚、不重试。若已有 useradd 主异常，后检仍尝试，失败只输出固定 SECONDARY 标记并保留原异常；stderr 写失败也不覆盖主异常。groupadd 或更早步骤失败没有 useradd，不声称执行 useradd 后检。

新增 spool 只需识别为意外对象即停，不需要读内容/检查是否为空来自动处理。进一步 metadata/清理是另行根批准范围。该监测只覆盖本次两路径；若实际 mail 配置位于别处，不能据此宣称覆盖或批准搜索，应先另行审定配置/执行范围。

### 保留的状态、ownership 与 rollback

165-225、251-301 保留精确 owner/mode/type/link/bytes、账户/UID/GID/home/shell/comment/附加组、receipt 和未知路径拒绝；root IDs、可信祖先、非0 setgid 父拒绝、新 inode0:0、umask 后的精确模式不变。完整 filesystem 在349-350及354-355于每次账户创建前验证。check及缺 key/spwd 的 fail-closed 未弱化。

receipt241仍 revision3 状态格式，是精确状态归属凭据，不是 attempt20 部署证明；相同完整旧状态可匹配，不应声称一定由新版创建。rollback360-385保持已验证的固定对象、专用 UID 进程拒绝、无 userdel-r/递归删除/kill/mail删除。部分事务、receipt 丢失、崩溃仍可能需要人工复核；advisory lock不排除其他 root 操作。mail 前检至 useradd 之间不是抗恶意 root 并发的原子事务；既有无并发账户/路径改动前提仍必须满足。

wrapper 完全不变，精确 argv/UID/GID/groups、仅 identity/probe，非数据通道。

## 独立测试及覆盖限度

使用现有 C:\Windows\py.exe -3 -I -B；未调用真实 Linux 工具，无被拒 spawn 重试：
- candidate tests/static_unit.py：14/14 PASS；精确 argv、无-K/no-F、fake runner creation可达、两审批失败及通过后到 trusted_parent、诊断与边界。
- candidate tests/mail_unit.py：18/18 PASS；父/alias去重、循环/未知mapping、可信父、异常、已有inode、新spool、后检和主错误、AST接线。
- review/main_integration_mock.py：5/5 PASS。本审查额外提取实际 main/run/useradd_with_mail_postcheck 等函数，fake parser/import/OS/filesystem/Popen；检查真正的函数连接可走到 groupadd+useradd fake Popen、审批失败不产生事件、mail前检失败早于变动、成功useradd+新spool停止、useradd exit3+后检失败仍保留主错误。此代码只在 review，新建不改候选。
- 两 production 脚本 AST parse PASS，未 import/执行 production 模块。

合计37个独立运行的测试方法；子测试不加计。成功不证明实际 Debian 高 UID system 账户/mail-spool、PAM、SSH 或 C 权限行为。A installed 资料及原 rollback 状态仍继承交接，不是本审查直接 C 观测。无需新增网络研究，亦未进行。

## 字节完整性

- manifest：5623 bytes，SHA256 956af866af21ccc02ba0ac53aeed8289c8722da807433758cec548712b29b05f；与 bundle seal 文本相符。本轮用户未另给独立 digest，故不是外部签名/来源认证。
- provision.py：17725 bytes，SHA256 99e2b14d1c5d06c9d8020c497c99edb44dfce094edec84e263b0824c0d765d93。
- candidate 11/11 条 SHA256+bytes一致；旧 preservation-before 43/43一致；source50 50/50一致。
- source基准 attempt14-manifest.json：11487 bytes，SHA256 2a3a724e485bc00409acea22da741ad56bfc8b7650d7babbc51643995d6d07e1。没有重新生成 fullDiff。
- public输入102 bytes，SHA256 16f23a656e32365893acb9d97f2bd5fc955fadaa8981c15225a905f4297fc94b；wrapper831 bytes，SHA256 4d54d026498da63d64796874ad3165b696fd9d928ee90fbc0e5ffdd09ffe1a5b。无私钥或key工具操作。

## STOP

STATIC_ACCEPT仅说明当前可执行候选的静态实现通过本次独审。C未访问/未执行，runtime/business NOT_VALIDATED/NOT_ACCEPTED。根仍需实读并另行批准准确执行窗口、stage、host trust及channel-only配置范围；本报告不是任何 C 命令指令。review allowlist仅精确公共审查材料，无递归copy，destination未指定，无传输。无未收齐 jobs。STOP。
