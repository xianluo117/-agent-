# 提交A一次确认的最小隔离PG实例方案（未执行）

当前没有明确归属本任务的数据库实例；本轮没有扫描端口、服务或凭据来猜测目标。以下为**新隔离测试资源申请**，不是已获授权命令。本方案不修改已有PG、系统服务、Docker、全局PATH/防火墙。

## 请A确认的具体资源

- 任务/用途：selection-pg-validation-20261115，仅合成查询投影集成验证，允许销毁其合成数据。
- 引擎：PostgreSQL **16.x，批准时的最新16系维护版本**；A固定具体补丁号及官方包SHA256后提供任务本地二进制。现有代码要求PG16主版本（具体门禁以runner为准），不要求系统安装。不自动下载安装。
- 网络：仅 `127.0.0.1:55432`，禁止 `0.0.0.0`、外部地址、默认5432或其他实例复用。该端口当前未做可用性探测；A确认空闲后分配，不会自行改端口。
- 数据库名：`selection_validation_20261115`；必须是仅本任务使用的新空数据库，无selection_read schema、无public.alembic_version。
- 任务目录根：`D:\Code\xuanping-worktrees\selection-refactor-20261115\.test-tmp\pg-validation-20261115\`。
- 子目录：`bin\`（官方portable工具）、`data\`（新cluster）、`log\`、`tmp\`。仅此根内可写；不碰Windows服务目录/注册表/全局配置。不写主仓库。
- 容量预算：先预留1GiB可用空间；合成样本很小，PG自身初始化/WAL另占空间；连接上限20，shared_buffers32MB，supervisor只绑定本机。资源设置由A提供/批准，agent不自动改系统。
- 认证：SCRAM-SHA-256，不用trust；仅批准本机loopback非TLS测试连接，runner显式sslmode=disable、gssencmode=disable避免默认证书/GSS凭据读取；不适用于远程/生产。运行进程不得含PG*环境变量，runner只检查变量名并拒绝，不读取其值。密码由A/交互getpass提供，本任务工具不读.env、PGPASSFILE/其他项目凭据，不打印DSN/密码，不存报告。A提供owner/reader两角色可交互输入的密码。

## 最小权限

1. A或运维用新cluster独立bootstrap管理员创建数据库和两个登录角色（管理员凭据不交给验证程序）。
2. `selection_validation_owner`：NOSUPERUSER、NOCREATEDB、NOCREATEROLE、NOREPLICATION、NOBYPASSRLS；本任务database owner。可创建/删除自己的selection_read、public.alembic_version和授予reader SELECT；不得有其他角色membership。
3. `selection_validation_reader`：相同受限属性，非database/schema owner，无角色membership；仅CONNECT数据库，USAGE selection_read、SELECT其中5表（由合成迁移后owner显式grant）。不得CREATE/TEMP数据库、CREATE public、DML/DDL。A撤销数据库PUBLIC CREATE/TEMP及public schema PUBLIC CREATE，owner保留必要建schema/version权限。
4. 验证程序不CREATE ROLE、不CREATE DATABASE、不改PG服务配置；会真实upgrade/seed/约束故障测试/rollback/downgrade/reupgrade及清理。所有改动只在这一个授权空database。

## 允许后的精确执行边界

先运行安全plan命令（无连接）：

```powershell
.\.venv\Scripts\python.exe -B tools/validate_pg_live.py --plan
```

批准后正式运行命令（本轮未执行）：

```powershell
.\.venv\Scripts\python.exe -B tools/validate_pg_live.py --execute `
  --approve-task selection-pg-validation-20261115 `
  --host 127.0.0.1 --port 55432 --database selection_validation_20261115 `
  --owner-role selection_validation_owner --reader-role selection_validation_reader `
  --confirm "destructive fresh-task-db"
```

必须显式指定执行、固定host/port/database和任务确认字串，再通过交互输入两角色密码；无安全TTY时getpass拒绝，不能改为命令行明文或其他项目凭据。不在命令行携带密码。A批准消息需明确该实例属于本任务且可销毁合成schema。

工具发现已有schema/version、角色越权、目标不符会拒绝；不自动接管/清理未知对象。失败时仅清理自己成功创建且所有权核对通过的对象，拒绝CASCADE。清理失败保留诊断并交A，不扫库删对象。

## 停止与清理影响

- 测试通过/失败都关闭自己的SQLAlchemy连接池；迁移清理删除本任务投影和版本表，不删除数据库或角色。
- 若A批准由Agent管理新portable cluster生命周期：只允许停止该根下data实例对应的PID，不终止其他postgres进程；停止后确认55432无任务listener。此授权**尚未授予**。
- A最终可删除本任务database/roles及上述目录（删除前核绝对路径和所有权），保留reports证据；此动作会销毁合成数据，不影响旧SQLite/业务PG。Agent本轮不执行这些步骤。

## A可选择更小授权

A直接提供已启动、专属本任务且满足以上固定目标/角色的空PG16实例；Agent只执行验证程序，不负责启动/停止数据库服务。这最符合当前“不启动额外数据库服务”的边界。如A希望不同端口/版本/名称，应明确批准后更新固定门禁与离线门禁测试，不能运行时绕过。
