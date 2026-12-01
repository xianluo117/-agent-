# B-PC 选品程序：切换 1688xuanpin Git 关联与进度核查

## 路由
- 目标机：B-PC / DESKTOP-1PEVDUF；SSH Alias：b-pc；Harness：headless。
- 工作区：D:\\Code\\xuanping；目标分支由B端核实。
- 新任务空间键：B-PC|DESKTOP-1PEVDUF|选品程序|D:\\Code\\xuanping|git-remote-1688xuanpin-progress-20261117|main|git-remote-and-progress。
- 本轮必须新建 Harness session，不续接其他 worktree 或依赖修复 session。

## 用户目标
1. 将B端当前项目的 Git 关联调整为 `git@github.com:xianluo117/1688xuanpin.git`。
2. 查看当前任务进度、已完成/进行中/阻塞事项。
3. 给出后续目标状态、依赖关系、下一步验收与明确未完成项。

## 执行要求
- 先读取当前工作区真实 Git remote、分支、HEAD、status、worktree 与近期任务/报告证据；不删除、不重置、不覆盖用户内容。
- 只修改目标 remote URL；保留 remote 名称、分支和全部工作区内容。修改前记录旧值，修改后用 `git remote -v` 与 `git remote get-url origin` 回读验证。
- 不执行 push、pull、fetch、merge、rebase、commit、部署、数据库迁移或生产写入。
- 进度报告必须来自B端实际文件/命令证据；区分已完成、运行中、阻塞、未验证和后续目标，不把历史报告冒充当前通过。
- 完成后返回命令、旧/新 remote、当前 HEAD/分支/status 摘要、后续目标排序和验证边界。
- 任务完成前写入本任务报告（若项目既有约定则放入对应 reports 目录；不要把凭据写入报告），并保留原始命令/结果证据。独立只读审查本轮若时间允许，否则明确未执行。

## 禁止
- 不读取或输出密钥、令牌、密码、`.env` 内容。
- 不推送目标仓库，不访问 live PG/生产数据，不修改 source worktree 之外的其他项目。
- 若 Git remote 修改受阻，保留原值并报告精确错误，不用替代路径绕过。

## 交付
- 实际 session_id 与远程状态分离记录。
- 报告路径、旧/新 remote、Git 验证结果、任务进度和后续目标状态。
- 如有未验证项，逐项列出。 

## A端路由与恢复记录
- 初次派发时飞书CLI受 key storage lock 阻断，随后已成功重读工作簿、机器、工作区和会话，匹配 B-PC / b-pc / 192.168.1.170:22 / ED / DESKTOP-1PEVDUF / D:\\Code\\xuanping。会话登记晚于初次启动，已在 row47 如实补录。
- 新会话：session-fe5700c5-a02a-4eab-993c-f3890536364c；attempt-01 因用户重启B而中断，SSH connection reset / exit255，未取得remote切换成功证据。
- 2026-11-17 10:35：相同空间键续接 attempt-02 / turn2。显式 powershell.exe -EncodedCommand 运行最小探针，确认 hostname=DESKTOP-1PEVDUF，whoami=desktop-1pevduf\ed，cwd=D:\\Code\\xuanping，DSH=0.2.2-rc.1，随后成功返回原session_id。
- 远端默认shell表现为CMD；PowerShell脚本必须显式启动。中文任务虽经Base64恢复，Windows PowerShell向原生命令stdin传输仍可能出现问号；后续派发应显式设置UTF-8 OutputEncoding，或使用纯英文任务简报，避免乱码。
- 本轮仅remote URL修改与进度核查，远端连通检查不是切换前提；未授权push/deploy/DB写入。
