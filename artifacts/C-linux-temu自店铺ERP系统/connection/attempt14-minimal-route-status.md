# C-linux 最小路由核实（2026-11-16）

- task_id: pgexec-20261116-recovery
- attempt_id: attempt14
- artifact_host: kvm17711
- artifact_project: temu自店铺ERP系统
- artifact_requirement_id: pg-foundation-20261115
- 飞书工作簿 revision 161；机器简表 row5 / 工作区简表 row5，写入 ok:true，目标区域已回读。
- SSH目标: c-linux / root@94.249.174.107:2243。
- SSH配置: D:\agentcode\多agent\artifacts\C-linux-temu自店铺ERP系统\connection\C-linux.ssh-config。
- 用户提供项目目录: /www/wwwroot/temuproductanlay；尚未由执行端核实。

## 实际执行

原生 ssh.exe，BatchMode=yes，ConnectTimeout=10；远程命令仅 `hostname; whoami; command -v dsh || true`。

- hostname: kvm17711
- whoami: root
- command -v dsh: 无输出，仅说明本次非交互 shell PATH 未解析入口；不推断所有安装位置均无DSH。
- 远程组合命令 exit0。

## 四态

- SSH: 成功（A端ssh-agent公钥连接）。
- 远程进程: 最小探针退出。
- Agent: C端未启动Harness会话，无session_id。
- 业务验收: 未执行。未读项目文件、数据库或配置，未导出/停服/修改生产。

B-PC既有独立审查 session-547f99ed-59d8-4763-bdc1-ba4feb847564 已通过原生SSH续接，负责恢复审查证据并规划最小Linux只读执行链。A端私钥不复制至B；A端连接成功不表示B具有相同认证能力。
