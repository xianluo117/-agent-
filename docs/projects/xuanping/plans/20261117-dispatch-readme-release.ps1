param([ValidateSet('catalog','imagegen','autoexcel')][string]$Project)
$ErrorActionPreference='Stop'
$projects=@{
 catalog=@{name='选品程序';path='D:\Code\xuanping';task='catalog-readme-release';origin='git@github.com:xianluo117/1688xuanpin.git';baseline='4da9df4317fa77438fc0c8fe956da5fffc699830';context='前轮FastAPI/SQLAlchemy/psycopg/Alembic服务及Temu表实现未提交。31unit/33PG、实际autoexcel两事件GET/幂等重放已通过，artifacts/service-pg-20261117与artifacts/temu-product-integration-20261117/attempt-01有证据。保留来源绑定/生图task注册/result回传合同；不要把generated draft当Temu已上架产品。'};
 imagegen=@{name='独立生图';path='D:\Code\imagegen-standalone';task='imagegen-readme-release';origin='git@github.com:xianluo117/getimage.git';baseline='3d4ebfd7965b80736031e7781c3752b7a7b805e7';context='前轮FastAPI/独立PG/worker/中文可配置静态前端尚未提交。artifacts/service-pg-20261117/attempt-02-functional-cycle有正式双HTTP双PG三槽六资产delivered与清理证据；原32源码集合0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed。模型8x8和identity图床只是外部替身，真实供应商/浏览器点击未验。验收编排跨项目只读不是业务依赖。'};
 autoexcel=@{name='Temu模板分析和产品表格生成程序（Productxlex）';path='D:\Code\temuproductexcel';task='autoexcel-readme-release';origin='git@github.com:xianluo117/temuproductexcel.git';baseline='4d4b98751181a67fc98a2590f42f97387f867aec';context='前轮真实Excel生成结果提取、SQLitev4 outbox、HTTP发送/状态/显式补传UI等尚未提交。artifacts/temu-product-integration-20261117/attempt-01有Node3/3、Python4/4、SQLite11/11、108模块构建、真双端2/2证据。三项旧external_exports失败在原HEAD archive复现，缺商品上传模版-衬衫-Y1.xlsx套件0tests/exit5。不要为本轮发布改旧业务迎合测试。单事件100产品/2MiB无自动分片，超限pending；本轮只如实文档化，不新增拆包。'}
}
$p=$projects[$Project]
$prompt=@"
用户当前明确要求（2026-11-17 20:26）：重新编写这几个项目的README然后git推送。本任务只负责 $($p.name)，目标机B-PC/DESKTOP-1PEVDUF，工作区 $($p.path)，SSH b-pc，Harness headless；task_id=$($p.task)，requirement_id=readme-release-20261117，attempt_id=attempt-01。
A唯一目标文件为D:\agentcode\多agent\docs\projects\xuanping\plans\B-PC-两程序-README编写与推送.md（A治理文件，不要求访问A路径）；其当前验收终点：README反映当前代码，已验收相关功能源码/测试/迁移一并安全整理提交推送，远端OID回读一致，报告交A。非README-only发布，避免远端文档描述本地才有的功能。
先进入短规划阶段自行检查README/实际入口/依赖/配置/现有计划/Git staged、tracked、untracked、ignored/其他writer，写本项目artifacts/readme-release-20261117/attempt-01/PLAN.md，再按已授权范围连续实施，不为普通采访、计划确认、暂存白名单反复等待。不替A猜现状，不操作另两项目。前轮本项目主任务均已完成，此任务当前目录唯一writer；发现其他真实writer先保护并协调。
必须实际调用skill工具加载readme-crafter-skill，报告名称/路径/加载事实，并实际阅读repo-integrity.md、style-guide.md、quality-checklist.md，执行Quick Mode；若可用也加载project-fast-git-sync，无则遵循本简报轻量Git规则。不要把A转述当技能已加载。不要为用skill修改Harness安装/profile。
现场核实现有代码后中文重写README，面向用户及维护者，源码运行项目：定位、3~7真实能力、简明职责/流程、复制可用的安装/独立启动/配置/迁移命令、API/前端与两服务对接、正常离线测试、已知限制，深入内容链接实际提交文件。三项目通过HTTP独立通信，不依赖共享源码目录/subprocess/跨库写表。选品负责1688输入资产及R2/COS；生图消费输入输出图床，无默认双写/生成图先过桶。autoexcel本地生成成功与同步成功分离，持久pending恢复显式补传。仅写本项目能力，另项目用真实GitHub链接；不放B绝对路径/ignored artifacts链接/真实令牌/假CI徽章/假安装包。旧README可用图示保留或纠错。
前轮已知基线仅作为定位，不冒充本轮重测：$($p.context)
离线验收即可，不要求真实供应商/生产/付费调用；报告原文注明“离线测试通过；真实联调未执行”，同时区分前轮实际本地HTTP/PG已验证与真实外部供应商未验证。本轮运行文档链接/锚点、命令入口、配置与提交树hard-compare，git diff --check，必要受影响离线回归；前轮hash证据完整可复用并说明。无需重跑双服务压测/浏览器/环境专项。失败按最小修复复验，不能关闭认证/校验/测试掩盖。
Git当前授权：核对正确branch和fetch/push remote（预期 $($p.origin)，历史base $($p.baseline)）。整理本次已验收相关实现、测试、迁移、必要配置示例及文档，逐路径暂存并检查staged完整diff/秘密/依赖闭合；排除.env/令牌/私钥/运行DB/WAL/SHM/venv/缓存/临时产物/无关任务/参考工程。排除不删除，用户原有成果保留。不得git add .。不force/reset/clean/stash/prune/删分支。不把整个artifacts加入Git；报告只在产物目录给A，README链接用已提交稳定文档。
可按合理粒度先提交已验收业务实现，再提交README；或同一相关提交，须完整记录。正常fetch/安全无冲突同步/commit/push已明确授权，不再请求确认。当前单需求不强制新branch/worktree。远端分叉先保护现场，常规安全整合；实质业务冲突或秘密泄漏风险停止对应操作报告。推送后git ls-remote核对远端目标分支OID==本地commit，并检查git status未遗漏相关untracked，不能只看push exit。不要部署、运行生产迁移、付费、取消限制/扩新业务。
交付本项目artifacts/readme-release-20261117/attempt-01/{PLAN.md,REPORT.md,CHECKS.md,commands.log,SYNC-MANIFEST.json}；报告记录真实session_id/task/attempt、skill与refs调用、原新HEAD/remote/branch/push退出和远端OID、源码/README提交范围、测试与未验证、保留dirty/排除项。commands日志脱敏不打印环境/秘密。SYNC-MANIFEST.json为白名单数组，每项source_path绝对路径和sha256，仅上述报告md/log，不源码/env/db。最终给A完成摘要及manifest路径，A会原生scp核hash。README不写成一次任务流水账。
"@
$remote="Set-Location -LiteralPath '$($p.path)'; & 'C:\Users\ED\AppData\Roaming\npm\dsh.cmd' --profile headless --json --permission-mode danger-full-access --approval-policy never -"
$encoded=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($remote))
$prompt | ssh.exe b-pc "powershell.exe -NoProfile -EncodedCommand $encoded"
exit $LASTEXITCODE
