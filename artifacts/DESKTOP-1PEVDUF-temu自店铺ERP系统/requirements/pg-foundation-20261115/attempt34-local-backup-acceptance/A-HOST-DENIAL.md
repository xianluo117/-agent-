# attempt34 本地备份验收：宿主拒绝与终止记录

- artifact_host: DESKTOP-1PEVDUF
- artifact_project: temu自店铺ERP系统
- artifact_requirement_id: pg-foundation-20261115
- task_id: pg-channel-20261116
- attempt_id: attempt34-local-backup-acceptance
- session_id: session-5a6fa776-c573-43c6-8dae-463872d35d4f
- branch/worktree: req/pg-foundation-20261115 / D:\Code\temuproductanlay-pg-foundation-20261115
- base_commit: dd1ca17d55643718161143865fdda061a3645a30（历史基线，不是本轮实现提交）
- 本文件来源：A 端收到的真实 Harness NDJSON 与根协调转述；不是 B 端数据库验收报告。

## 已观察状态

飞书路由顺序刷新成功，登记及回读 revision216。首次请求发生 TLS handshake timeout，单次工作簿只读重试恢复。

SSH 身份：DESKTOP-1PEVDUF / desktop-1pevduf\ed。启动前指定会话活动进程查询未返回匹配项。续接 session 事件 cwd 正确，turn31 启动。使用原主模型配置，无 --patch 或备用模型切换。

启动参数包含常规 `--permission-mode workspace-write --add-dir D:\TemuData\manual-backup`。turn31 step1 的 glob 仓库检查完成；随后实际备份验收 pwsh 请求在宿主执行前被拒绝：

```
Error: Windows ACL confinement does not support additional writable directories; remove the extra grants or use a supported host
```

该 pwsh 包含目录元数据、SHA256 与公开 phase1.json 生成，但执行未获准；因此本轮没有从这些命令获得目录、校验或数据库内容证据，也未生成已验证的 B phase1.json。没有运行 integrity_check、foreign_key_check、数据库复制、迁移或应用启动。

## 收束结果

- 本地跟踪 job_id: pwsh-b592289ddd8e4e98。
- 根协调要求停止数据库访问后，调用 job_kill；随后 job_output 返回 `status: killed, killed before exit`。
- 本地 SSH/Harness 跟踪进程被中断，没有正常远程 exit code；未另开远程进程探测确认 B 子进程是否完全退出，故远端最终进程状态标记“未独立确认”，不以本地 killed 冒充远端正常退出。
- 没有移除 add-dir 重试，没有换 cwd/权限模式，没有修 ACL、复制数据库到工作区或通过其他工具访问外部数据。
- 不再启动新 writer；本轮数据库验收停止。

## 根协调转述的用户证据

`USER_REPORTED_HASH_MATCH`：用户在 B 普通 PowerShell 对下述文件计算 SHA256，并与 SHA256SUMS.txt 对应值按大小写无关比较一致：

- source: D:\TemuData\manual-backup\temu-analytics.sqlite
- SHA256: 92CE132CCA713C83B6B60D1C2789E6FB888325EACF66B4DB6D034433F9B36E69

该值不是 Harness 亲读；尚无本轮 integrity/FK/前后原件不变证明。根协调统一提供用户只读校验步骤；本代理不再尝试数据访问。

## 四态

1. SSH：已建立。
2. 远程进程：曾启动；本地 job 被取消，B 子进程退出状态未独立确认。
3. Agent：turn31 在业务工具拒绝后等待期间被中断，无正常 completed verdict。
4. 业务验收：用户报告哈希一致；Harness 实际完整性/FK验收未执行。

数据库、checksum 原文、业务行、凭据均未镜像到 A。本文件只记录公开错误、路径、哈希及状态。
依根协调要求本轮结束，不把权限配置错误解释为数据库损坏。
日期：2026-11-16 Asia/Shanghai。
版本：A 原始证据记录，无 B 源文件同步哈希可对照（非镜像）。

备注：取消请求不等于远程进程退出证明；后续若需要确认，应先由根协调安排仅 Harness 生命周期的受控核查，不恢复数据库访问。
