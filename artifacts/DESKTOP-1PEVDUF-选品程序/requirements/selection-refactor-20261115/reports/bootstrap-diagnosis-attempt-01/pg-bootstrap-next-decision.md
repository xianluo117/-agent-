# Bootstrap下一精确决策（本轮仅评估，不写凭据/不重试initdb）

## 纠正此前判断

纯内存凭据是任务此前的安全设计/授权约束，不是PostgreSQL要求。官方安装文档明确支持--pwfile读取文件首行、-W交互提示。当前失败已证明--pwfile=-被当文件，不能将subprocess.input等同工具支持stdin。

restricted-token两条error之后仍输出初始化用户/locale/checksum，最后报'-'无法打开。故之前“令牌错误本身必然硬性致命”的表达证据不足；至少不是打印后立刻终止的唯一证据。完整C源码未取得，不能判定其为可忽略fallback，也不能用改变token/启动方式尝试消除它。明确保留安全边界，不把假设当根因。

## -W当前通道

本次无副作用sys.stdin/stdout/stderr.isatty均false（pg-bootstrap-console-capability.json）。-W需要提示两次密码的具体Windows console打开/回退行为须查匹配源码common/sprompt.c；本机只有官方manpage，无对应实现，远程官方源码候选被SSRF安全阻断。当前通道没有可确认的安全交互终端，因此未调用-W、未发送密码、未测试stdin假设。

## 若A选择短暂凭据文件（新增许可，尚未执行）

这不是PG必需，但可能是当前非TTY通道最小且官方支持的输入方式。A需明确批准以下一次性设计，且先解决/确认令牌报错的执行边界：

1. 路径仅 `.test-tmp\pg-validation-20261115\tmp\bootstrap-<随机128bit>.pw`，不复用现存路径；先验证workspace/.test-tmp/taskroot/tmp无junction/reparse且canonical位于本worktree、owner标识属本任务。
2. 仅读取现有ACL确认无非受信任用户读取权；若权限不满足则停止，不在本轮修改ACL或扩大权限。
3. 以独占创建(x)写入单行随机bootstrap密码；不入argv（只文件路径）、环境、日志或报告；owner/reader密码仍内存注入。保持SCRAM，绝不trust。
4. 仅这个initdb子进程读该文件。超时/异常无论成败都finally关闭句柄并删除**经匹配标记和绝对路径核验的该文件**；不递归删除tmp，不处理其他文件。
5. 清除后检查文件不存在、无句柄残留/进程；仅记录路径相对名/hash化标识、删除是否成功，不记录密码或密码hash。删除失败立即报告、不继续启动。
6. 删除不等于磁盘安全擦除（NTFS缓存/SSD/WAL/备份限制），不承诺零残留。A必须接受短暂落盘风险。权限或令牌限制仍不得绕过。

## 更低风险替代

A提供获准的可交互安全终端并由操作者输入-W，或提供可读取的匹配官方源码用于确认Windows行为后决定；Agent不换启动机制绕过。现有业务服务/账户/数据均不用于此测试。

本轮继续独立的product_numbers业务迁移开发，不以恒返回BLOCKED入口当作bootstrap修复完成。旧BLOCKED仅防重复错误调用，真实bootstrap问题仍未解决。
