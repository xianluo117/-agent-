# B-PC 部署文档 Git 发布报告 — 20261118 / attempt-01

**提交和普通 push 已完成，远端 main OID 与 HEAD 一致。离线测试通过；真实联调未执行。**

## 1. 发布结果

| 项目 | 实际值 |
| --- | --- |
| 主机 / 仓库 | `DESKTOP-1PEVDUF` / `D:\Code\imagegen-standalone` |
| 执行档案 | 用户指定 B：`newapi/gpt-6.1-sol`；本仓唯一 writer：lead，无其他 teammate |
| branch | `main` |
| base commit | `d1bb65ea19f98e989b6ea630876cc6ce731bc40d` |
| new / reviewed commit | `503c8a83291e17f969bbea8b83df89f5440cbf23` |
| reviewed / committed tree | `eaa621d2fff27c399249e72e4f137c23b5cdaeb8` |
| origin fetch URL | `git@github.com:xianluo117/getimage.git` |
| origin push URL | `git@github.com:xianluo117/getimage.git` |
| commit | `docs: publish deployer README and offline testing guide`，exit **0** |
| push | `git push origin main`，exit **0**，`d1bb65e..503c8a8 main -> main` |
| 远端复核 | `git ls-remote origin refs/heads/main`，exit **0** |
| ls-remote OID | `503c8a83291e17f969bbea8b83df89f5440cbf23` |
| 一致性 | **ls-remote OID = HEAD；提交树 = 审阅暂存树** |

发布前执行 `git fetch origin`（exit 0）；`git rev-list --left-right --count HEAD...origin/main` 为 `0 0`，无分叉，无须合并。初始 staged 为空，tracked 仅 README.md / SERVICE.md 修改。共享任务板 pending / in_progress 均为空，agents 仅 lead；未触碰选品另仓。

本机未配置 user.name / user.email；复用前一提交的 Agent 身份，仅用命令级配置：

```text
git -c user.name=Agent -c user.email=agent@users.noreply.github.com commit -m "docs: publish deployer README and offline testing guide"
```

未修改仓库或全局身份配置。未 force push、reset、clean、stash、删除文件、部署、迁移或调用付费服务。

## 2. 归属审阅与完整文件范围

只逐路径执行以下白名单暂存（各 exit 0），没有 `git add .`：

```text
git add -- README.md
git add -- SERVICE.md
git add -- docs/TESTING.md
```

最终提交仅 **3 文件，+225 / -104**：

| 路径 | 状态 | staged blob OID | 工作区 SHA-256 |
| --- | --- | --- | --- |
| README.md | 修改 | `12184e28e374cfb8dce88ea391117b0199deac82` | `9734d20d1c91cf4d2423426de3d0b8579761fbd9fbb623322da94de81f70af8b` |
| SERVICE.md | 修改 | `8aeca3003a80d038b8b4292187f79d7f324ff427` | `f1da732ef326a749fa1ab5d5b9ea904a6413cd8768d947d9c4c350df6d4948a5` |
| docs/TESTING.md | 新增 | `85f62ac7a2f3c5534d1e72fa2dbcdc7fc270aebb` | `32e1389da82f0818125d45a871891c57c87a18127c15457e91e8528ae9b8a554` |

三份文件的 SHA-256 均与既有 `artifacts/deployer-readme-cleanup-20261117/attempt-01/REPORT.md` 完全一致；本轮未重写 README、未修改任何业务 / 测试代码。已读取该轮 REPORT.md、CHECKS.md 核对历史离线证据，再独立重跑限定回归。旧报告的行数摘要不作最终发布依据，以当前完整 diff、哈希和提交树为准。

最终工作区 diff 与完整 staged diff 均实际审阅，新增 docs/TESTING.md 与其 README/SERVICE 链接一起提交，避免文档断链。已核对 staged 路径精确等于三路径白名单，逐文件 staged 字节与工作区换行归一化后相同。`git write-tree` 在 commit 前记录并再次验证，commit 后核对 tree 相同。

根目录 `Get-ChildItem -LiteralPath . -Filter 'test_*.py' -File -Force` 数量 **0**，无需迁移 / 删除。未为凑迁移工作而调整测试。

## 3. 检查与命令一致性

- `git diff --check`：exit **0**。
- `git diff --cached --check`：exit **0**。
- 提交 / push 后再次执行以上两条：均 exit **0**。
- 三文档 **27 个本地链接**全部存在且已纳入 Git index；不是仅在本机 untracked 中存在。
- README / `imagegen_service/*.py` 的 environ.get / `examples/service-config.example.json`：**8 个环境变量一致**。
- README 依赖版本与 `requirements-service.lock` 比较一致；源码运行定位、入口、API 路由、认证、默认并发范围、offline / loopback 限制及迁移启动顺序与源码核对。
- 秘密检查：完整人工审阅三文档和 staged diff，并对私钥头、GitHub token、AWS key、长 API key、URL 明文凭据、具体长 Bearer token 做模式检查，**0 命中，检查 exit 0**。文档中的密码 / token 均为明确占位符，不含真实凭据。模式检查不宣称能发现所有类型秘密。
- 本机 `core.autocrlf` 产生 LF/CRLF 提示；不影响内容，非检查失败。
- 最终读回发现 Windows PowerShell `Tee-Object -Append` 将 UTF-16LE 段追加到初始 UTF-8 commands.log；已定位首个编码边界，保留全部原始文字转换为统一 UTF-8，再生成哈希。此修复只影响 ignored 报告编码，不改发布文件。
- PowerShell 将原生程序 stderr 的正常 unittest 输出 / Git push 进度包装为 RemoteException 文本；各原生命令 `$LASTEXITCODE` 已分别记录，测试 / push 均为 0，不据此包装文本误判失败。

仅运行不会启动数据库连接的入口校验，全部 exit **0**：

```text
.\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service.worker --help
.\.venv\Scripts\python.exe -B -X utf8 -m uvicorn --version
.\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service --help
.\.venv\Scripts\python.exe -B -X utf8 -m imagegen_service validate-input fixtures\two-colors
```

结果为 worker 帮助参数匹配、uvicorn 0.34.2 / CPython 3.12.0，以及 fixture `{"valid": true}`。未运行 API / worker 服务、SQL 或迁移。psql 手动迁移命令仅静态核对，不宣称实际运行通过。

## 4. 本轮离线回归（实际执行）

复用此前正确解释器 `.\.venv\Scripts\python.exe`，版本 **Python 3.12.0**。未安装依赖、未变更环境配置，未新增 skip。

每个模块实际命令如下，完整逐条命令、输出及 exit 在 commands.log：

```powershell
foreach ($m in 'test_contracts','test_handoff','test_host_transport','test_host_wiring','test_output_assets','test_pg_business','test_pg_concurrency','test_review_regressions','test_self_hosted','test_service') {
  & .\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -p "$m.py"
}
```

| 模块 | 运行数 | 结果 | exit |
| --- | ---: | --- | ---: |
| test_contracts | 9 | 9 pass | 0 |
| test_handoff | 12 | 12 pass | 0 |
| test_host_transport | 8 | 8 pass | 0 |
| test_host_wiring | 7 | 7 pass | 0 |
| test_output_assets | 7 | 7 pass | 0 |
| test_pg_business | 1 | 1 pass | 0 |
| test_pg_concurrency | 2 | 2 原有取消 skip | 0 |
| test_review_regressions | 10 | 10 pass | 0 |
| test_self_hosted | 7 | 7 pass | 0 |
| test_service | 12 | 12 pass | 0 |
| **总计** | **75** | **73 pass + 2 原有 skip，0 failure，失败模块 0** | **0** |

并发测试类原有装饰器为 `Cancelled by user: do not run concurrency/pressure acceptance`；本轮未改变且未执行并发体。symlink 条件 skip 未触发。

明确 **未运行**：`test_pg_api.py` 的 **6 个 PG 用例**、全量 discover 执行、两个历史验收 runner、真实 PG / 双服务联调、供应商模型 / 图床 / 选品联调、浏览器点击、5/24 并发 / 压测、生产部署与迁移。本轮没有重跑此前的真实 PG 验收。

**离线测试通过；真实联调未执行。** 当前模型是 8×8 占位图或 loopback HTTP 替身，图床只有 fake 且 URL 不可访问，离线选品只允许 loopback。保留这些真实限制，不将此次文档发布或离线通过表述为生产生图可用。SERVICE 中既有双服务 / 独立 PG 验证描述属于历史证据，本轮未重验。

## 5. 排除项与最终 Git 状态

最终 tracked 工作区和 index **均干净**；没有遗留 staged / tracked 修改。仍保留以下 **4 个旧 untracked**，未纳入、未删除：

```text
B-PC-独立生图-PG服务与24并发.md
imagegen_service/web/design-plan.md
imagegen_service/web/frontend-checks.md
imagegen_service/web/preview-server.cjs
```

ignored 状态保留且全部排除：

```text
.venv/
__pycache__/
artifacts/
finalize_attempt04.py
imagegen_service/__pycache__/
imagegen_service/web/.taste-skill/
imagegen_service/web/shots/
reports/
run_acceptance.py
run_acceptance04.py
run_handoff06.py
tests/__pycache__/
write_checksums.py
```

环境文件、运行数据库、cache、venv、preview、旧过程文档及 ignored 验收产物均不提交、不删除。本轮报告位于已 ignored 的 artifacts 内，不属于已发布树。

## 6. A 侧取证边界与交付

目标计划 `docs/projects/xuanping/plans/B-PC-两程序-README编写与推送.md` 未在本机 D:\Code / D:\ 的指定文件名搜索中找到，未修改或声称读过 A 侧计划。按用户本轮明确给出的验收终点，已完成文档完整提交 main、普通 push 和远端 OID 一致性核验。未获 A 的具体 SSH 目的地址 / 报告落点，因此本轮未执行 scp、不宣称 A 已收件。

A 侧如需取证，**只 scp 本目录 REPORT.md、commands.log 和作为校验清单的 SYNC-MANIFEST.json，不传源码 / env / db / venv / 整个 artifacts 树**。manifest 的 files 仅列两份报告（REPORT.md、commands.log）的绝对 source_path 和 SHA-256，reviewed_commit 为上述最终 commit；不将源代码加入 manifest，也不包含 manifest 自身哈希。

全部 Git 发布验收结果以本报告和 commands.log 为准；建议后续仍按独立授权分开做供应商真实性、浏览器流程、容量和生产恢复验证，本轮不扩大范围。
