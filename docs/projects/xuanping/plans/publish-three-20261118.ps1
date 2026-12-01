param([string]$Repo,[string]$Project,[string]$Extra)
$ErrorActionPreference='Stop'
$task=@"
用户最新明确授权：三个项目“推送 推送 赶紧的”。你负责 $Project，唯一工作区 $Repo，B-PC DESKTOP-1PEVDUF。目标本仓当前README及依赖的已验收实现、迁移、测试、必要文档，整理提交并普通push远端main，随后ls-remote核对OID。不是仅规划，不重复问已授权提交推送。其他两个仓由其他会话独占，不读取/修改它们。
先简短PLAN核现场分支/HEAD/fetch-push remote/tracked staged untracked ignored/无其他writer，再连续执行。适用project-fast-git-sync技能若有加载，缺失用原生Git不阻塞。采用普通当前main流程，不额外worktree/集成agent。读当前README及前轮报告，检查实际diff/依赖闭合；不能因未提交就漏掉dirty功能。
逐路径白名单暂存，审阅staged diff/文件hash/秘密扫描。排除.env、真实config、密钥DPAPI、DB/WAL/journal/生成图片、venv/cache/运行数据及无关plan。不要git add .；不force/reset/clean/stash/prune/删除或恢复用户文件。不以发布为由改业务架构。仅允许必要文档链接闭合/脱敏最小修正。未知敏感文件排除保留，报告不打印值。已有用户删除如temuautoimage-main.zip无关，不纳本次提交/不恢复。
验收口径：离线测试即可，mock只替外部；复用已验收证据并运行与本次发布相关必要离线检查/回归，不重跑耗时广域旧失败/外部或付费。报告写“离线测试通过；真实联调未执行”并限实际范围，保留历史错误。禁止部署/PG迁移/服务启停/生产/真实模型图床/付费/生图，不读取旧临时秘密。
fetch/ls-remote确认远端；普通commit/push main。远端有新提交先保护本地成果正常处理，不force。Git身份缺失可仅单条git -c身份，与已有项目代理身份一致，不改全局config。成功必须push exit0和远端refs/heads/main精确等于本地HEAD，复核发布文件在commit中、无遗漏依赖与stage残留。不要把其他原dirty保留当失败或整个目录clean当唯一标准。
产物 $Repo\artifacts\readme-runtime-publish-20261118\attempt-01\PLAN.md REPORT.md CHECKS.md commands.log SYNC-MANIFEST.json。报告简明记录实际session_id/分支/base_commit/commit/remote/远端OID/发布路径/排除保留/测试命令结果。manifest.files只列前四脱敏报告，每项source_path绝对路径/sha256/bytes/reviewed_commit；A只scp报告不源码envdb。完成前核四报告hash且不能再改。若失败定位最小修复继续；真实权限或分叉业务冲突才阻塞。本轮不新增长治理。
$Extra
"@
$remote="hostname; whoami; Set-Location -LiteralPath '$Repo'; 'WORKSPACE='+(Get-Location).Path; & 'C:\Users\ED\AppData\Roaming\npm\dsh.cmd' --version; & 'C:\Users\ED\AppData\Roaming\npm\dsh.cmd' --profile headless --patch 'C:\Users\ED\.dsh\profiles\headless\fallback-gpt-6.1-sol.patch.yml' --json --permission-mode danger-full-access --approval-policy never -; exit `$LASTEXITCODE"
$enc=[Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($remote))
$task | & ssh.exe b-pc "powershell.exe -NoProfile -EncodedCommand $enc"
exit $LASTEXITCODE
