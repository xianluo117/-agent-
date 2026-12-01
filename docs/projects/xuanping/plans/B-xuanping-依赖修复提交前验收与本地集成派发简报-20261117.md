# B端选品程序依赖修复提交前验收与本地集成派发简报

- 机器：B-PC / DESKTOP-1PEVDUF；SSH Alias：b-pc；项目：选品程序。
- 本轮修复 worktree：`D:\Code\xuanping-worktrees\dependency-repair-20261117`。
- 分支：`dependency-repair-20261117`；base：`6e6b05177d015e36fae94f190c48230ad7b04917`。
- 目标：仅提交已独立审查通过的 `requirements-read-web.txt` 两行依赖声明 `pypinyin`、`Pillow` 及其归属报告；不得提交报告/本地wheel/临时venv或其他未审路径。
- 提交前必须复核：分支、base、精确diff、暂存路径、diff --check、秘密/运行时排除、主分支与受保护worktree不变。
- 允许：在该依赖修复分支精确暂存并本地提交；不push、不deploy、不改数据库/生产。
- 提交后：记录commit、parent、路径和hash；由独立串行集成会话在 `D:\Code\xuanping` 的 main 合并，合并后重跑测试和127.0.0.1 synthetic HTTP。冲突停止并保留现场。
- 现有证据：dependency-repair 报告247项manifest；baseline 22/10 errors，修复后相关153/full522/HTTP1/guards6均exit0；review APPROVED；live PG/生产未验证。
