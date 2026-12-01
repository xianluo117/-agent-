# README 发布报告

## 结果
已按授权连续完成中文 README 重写、已验收未提交服务实现整理、逐路径提交及普通推送。远端README不再缺对应API/PG/worker/前端/迁移代码。没有改选品、autoexcel或读取A治理路径。

**离线测试通过；真实联调未执行**（真实外部模型/图床供应商）。前轮本地正式双服务HTTP、双独立PG、三槽6资产delivered已验，本轮复用而非重跑。8×8模型与identity图床为替身，真实供应商与浏览器点击未验。

## 身份与执行方式
- task=imagegen-readme-release；requirement=readme-release-20261117；attempt-01。
- session=session-040ba06e-b3d5-4051-8036-86db36e8c3a2。
- 主机：DESKTOP-1PEVDUF（B-PC）；仓库：D:\Code\imagegen-standalone。
- skill工具实际加载readme-crafter-skill；三refs经read完整读取，明细在CHECKS.md。Quick Mode中文source-first README，唯一writer；无队友写入。
- 已核实tracked/staged/untracked/ignored、所有branch/worktree、origin及fetch分叉；没有force/reset/clean/stash/prune、删分支、部署、生产迁移、付费、Redis或压测。

## Git 发布证据
| 字段 | 值 |
|---|---|
| 原HEAD | `3d4ebfd7965b80736031e7781c3752b7a7b805e7` |
| 新HEAD | `d1bb65ea19f98e989b6ea630876cc6ce731bc40d` |
| branch | `main` |
| remote fetch/push | `git@github.com:xianluo117/getimage.git` |
| commit主题 | `feat: publish standalone PG image service with verified Chinese README` |
| 审阅index tree / commit tree | `c75a155bb9a8861240ea34b6eecf00dedae392e7`（一致） |
| push命令 | `git push origin HEAD:refs/heads/main` |
| push退出 | `0` |
| ls-remote退出 | `0` |
| ls-remote refs/heads/main | `d1bb65ea19f98e989b6ea630876cc6ce731bc40d`（等于本地commit） |

fetch两次均无分叉、无需同步合并。首次commit因未配置Git身份exit128；核查最近历史提交使用Agent身份，以本次命令局部 `-c user.name=Agent -c user.email=agent@users.noreply.github.com` 最小修复，重试commit成功。未改全局或仓库Git身份配置，没有冒用用户身份。

## 发布范围：20路径
- README.md：独立服务定位、依赖/启动/迁移/认证/地址、可配置中文工作台、真实HTTP链、三项目边界、测试与未验项。
- SERVICE.md：可移植服务合同/迁移/排错；移除旧临时验收路径依赖与B机器命令。
- examples/service-config.example.json、requirements-service.lock。
- imagegen_service/{api,business,delivery,pg_store,worker}.py。
- imagegen_service/web/{.gitignore,app.js,index.html,styles.css}。
- migrations/001_task_queue.up.sql、001_task_queue.down.sql。
- tests/{run_core_regression,run_service_core,test_pg_api,test_pg_business,test_pg_concurrency}.py。

共1773插入、83删除。所有历史32源码raw SHA256保持不变，集合仍为 `0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed`。本轮只重写README和配套SERVICE，未改业务功能；将原未跟踪的已验收实现一并发布。

## 检查与证据
- 本轮离线回归13/13（业务1、旧服务12），各exit0。
- worker/CLI/Uvicorn帮助、fixture valid=true、pip check、JS语法、diff空白检查通过。
- 实际git index hard-compare通过：README环境变量与sample精确一致；命令入口/迁移/前端资源均在树中；全部本地链接存在；无ignored artifacts/B绝对路径引用。
- 全index秘密签名/路径扫描及凭据行人工审阅通过；只提交模板占位与测试替身凭据，不提交私有验收配置。
- 前轮REPORT/SOURCE-HASHES证据复用说明在CHECKS.md；本次没有启动PG或完整HTTP环境、没有全量/压力测试、没有新装依赖。历史runner带专用路径，只保留历史测试源码，不推荐其作为通用入口。
- PowerShell对原生stderr显示NativeCommandError包装；测试和push均以真实退出码/OK/远端OID判定，未掩盖首次commit失败。

## 剩余dirty与保留排除
推送后tracked工作区和index干净；main与origin/main一致。仍有4个未跟踪文件，**保留未提交且不删除**：
1. B-PC-独立生图-PG服务与24并发.md（本地任务/治理过程文档，非运行依赖）。
2. imagegen_service/web/design-plan.md（设计过程）。
3. imagegen_service/web/frontend-checks.md（前端过程检查）。
4. imagegen_service/web/preview-server.cjs（设计静态预览工具，正式运行由FastAPI提供静态资源）。

ignored保留：.venv、__pycache__、.imagegen-state测试临时根、artifacts及其中历史PG/私有配置、reports、浏览器.taste-skill/shots、历史一次性验收和报告脚本。没有提交.env、token、私钥、运行DB/WAL/SHM、venv/cache、验收临时产物或无关成果；没有删除这些资料。

## 交付与同步
本目录交付PLAN.md、REPORT.md、CHECKS.md、commands.log和SYNC-MANIFEST.json。manifest为数组，**仅四个md/log报告文件**，每项含绝对source_path及SHA256；不含源码、env、db或manifest自身。commands.log只包含脱敏命令/结果、测试与Git核验，不采集私有环境值。额外verify_release.py留在ignored目录供本地核查，不进入同步manifest。PowerShell追加生成的原commands.log混合编码被read工具识别为binary，已保全为commands.raw-mixed-encoding.log并排除同步；交付commands.log依据实际工具输出重建为UTF-8命令/结果转录，明确不是原始终端流。

建议后续：经授权补浏览器点击闭环和脱敏截图；独立进行真实模型/图床验收；由权利人确认LICENSE。均不在此次发布中虚构完成。

执行参数偏差如PLAN记录：部分工具调用冗余携带当前danger-full-access权限参数；没有发生额外审批或沙箱拒绝重试，但与用户不携带参数要求不符，已如实保留。
