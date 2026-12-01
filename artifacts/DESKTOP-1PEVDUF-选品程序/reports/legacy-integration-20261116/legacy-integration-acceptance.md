# Legacy integration pre-commit acceptance

## 1. 身份与结论

- artifact_host: DESKTOP-1PEVDUF
- project: xuanping
- requirement_id: selection-refactor-20261115
- task_id: selection-legacy-integration-review-20261116
- attempt_id: attempt-02
- session_id: session-aa6aeb38-4376-4996-9fc8-081e995137f1
- worktree/source_root: D:\Code\xuanping-worktrees\selection-refactor-20261115
- branch: refactor/selection-refactor-20261115
- base_HEAD / final_HEAD: d1ba56de982677c89e6f663ddb73643f85cfa91b
- 证据目录: reports/legacy-integration-20261116/
- 本轮运行跨午夜：实际测试发生于2026-11-17（UTC+08），task/目录仍保留20261116，不篡改时间。

**技术结论：当前53路径候选源码/文档包的合成、离线提交前验收通过（OFFLINE TECHNICAL PASS）。**
**过程结论：存在sandbox_permissions参数违规，已记录；不是无条件、零偏差的整体PASS。**
无commit/merge/push/deploy、无在线迁移、无真实PG/生产访问、无进程终止。此报告不构成生产或操作工具执行许可。所有旧成果仍保留未跟踪状态；没有git add。

## 2. 实际范围、所有权与差异冻结

- 规划：`plan/B-PC-选品程序-旧成果集成提交前验收.md`。用户消息问号部分无法作Windows文件名，采用此明确名称，不覆盖历史规划。
- `baseline-inventory.json/csv`与`final-inventory.json/csv`逐文件记录tracked/untracked/ignored、相对路径、字节数、SHA256/未读取原因、用途、所有权、include/evidence-only/exclude/pending及执行状态。所有权为任务范围/历史报告归属，不冒称已核原作者或独占writer。
- 初始技术审查54 tracked、487 untracked是历史只读阶段快照；本轮生成证据后untracked必然增多，不沿用旧计数。当前精确快照数量见`inventory-summary.json`；清单产生后的证据由最终`artifact-manifest.json`补充，避免清单自引用。
- 最终候选53路径：tracked `.gitignore` + 48 untracked原候选 + 4个工具源码依赖。`scope-decision.json`为人工/独立审查后的最终闭包决定，覆盖初始`candidate-whitelist.json`的pending源码意见。
- 4工具 `harden_task_tmp.ps1/password_file_preflight.py/run_task_pg_cluster.py/validate_pg_live.py` **include-code / execution_status=pending-not-authorized**。读取/编译/受mock门禁测试不等于授权Set-Acl、initdb、PG启动或live操作。run_task的main在测试中被合成调用并预期BLOCKED，不能表述为从不调用main。
- reports为evidence-only；backup327项参考工程、.taste-skill、.venv、缓存、测试临时目录、运行数据、凭据、数据库和参考ZIP均exclude。禁止整树git add或整目录发布历史reports。
- 敏感/DB/私有runtime不读取内容、不计算hash，SHA256为null且有not-read原因；非敏感文件有实算hash。证据动态文件hash在artifact-manifest层提供，不以null冒充已校验。
- 冻结105项输入（旧源码、候选、4工具、规划和采集器），`source-freeze.json`与`source-after-tests.json`字节一致；`source-stability.json` unchanged=true。这是漂移检测，不是宿主机writer隔离证明。
- `tracked-head-diff.stdout.txt`为基线tracked diff，仅`.gitignore`增加`.test-tmp/`；`untracked-candidate.diff`是48新增候选相对/dev/null的文本diff；`approved-source.diff`完整覆盖最终53路径（含四工具），四工具hash见scope-decision/freeze；`acceptance-delta.diff/json`是本次验收前后差异，不能混同Git基线差异。参考ZIP的scope-excluded不是物理删除，原文件未动，仅清除本任务误产生的归档副本。

### 本轮修改/新增路径

业务/测试/文档最小变化5项：
1. selection_pipeline/pg_read.py：两个入口精确int的毫秒超时校验。
2. selection_pipeline/pg_product_number.py：两个入口同类校验。
3. test_pg_read.py：两项无IO类型回归；0001=5张、head=8张应用表离线断言。
4. test_pg_product_number.py：两项无IO类型回归。
5. migrations/README.md：将五表审查固定0001，并解释head含三个写切片。

另新增本规划及本目录采集、核验、范围脚本、原始日志、diff、inventory、审查和最终报告。既有`.gitignore`改动是前序成果，不冒称本轮修复。未改旧SQLite writer、尺码/滑档/飞书保鲜业务。

## 3. 全新测试证据（非历史510/518）

工作目录固定上述worktree，解释器`.venv/Scripts/python.exe`（Python3.12.0）。命令完整argv、cwd、时间、wall耗时与退出码见每个`*.command.json`，原始stdout/stderr分开二进制保存，未被PowerShell stderr包装；编码派生视图见`log-encodings.json`和`*.utf8.txt`，原始文件权威、不覆盖。

|阶段|本轮结果|子进程exit code|证据前缀|
|---|---|---|---|
|修复前缺陷证明|4 tests / 0.025s / FAILED (8 failures, 8 errors)|1（预期失败）|proof-timeout-validation|
|修复后相关回归|96 tests / 7.954s / OK，无skip|0|tests-relevant|
|修复后全量隔离回归|522 tests / 79.565s / OK，无skip|0|tests-full|
|现有依赖一致性|No broken requirements found|0|dependency-check|
|tracked whitespace|通过（只涵盖tracked diff，不冒称新增源码全量lint）|0|tracked-whitespace|

缺陷证明：bool/float被接受、str/None触发TypeError而非配置ValueError，mock验证发生在任何engine/连接前；仅修4处条件，保留合法整数行为。通过相关+全量后没有再改105项冻结输入。522计数包含原测试模块导入产生的重复，不宣称522个独立业务场景。

全量开始 `2026-11-17T00:06:13.503405+08:00`，结束 `2026-11-17T00:07:37.411772+08:00`；wall 83.922s 与unittest 79.565s不是同一计时范围。相关开始 `2026-11-17T00:05:41.335419+08:00`。

### 复现命令（现有venv、合成/离线，不安装、不在线PG）

```powershell
.\.venv\Scripts\python.exe -I -B tools/run_isolated_tests.py test_pg_read test_pg_product_number test_pg_delivery_receipt test_pg_backup_receipt test_migration_audit test_number_snapshot test_web_read test_read_form test_read_http test_read_bridge test_frontend_redesign
.\.venv\Scripts\python.exe -I -B tools/run_isolated_tests.py
# 如需另存本次目录的新运行证据：采集器会递增日志名，不覆盖旧失败/通过日志
.\.venv\Scripts\python.exe -I -B reports/legacy-integration-20261116/capture_acceptance.py relevant
.\.venv\Scripts\python.exe -I -B reports/legacy-integration-20261116/capture_acceptance.py full
# 仅核验已交付manifest（不写文件）
.\.venv\Scripts\python.exe -I -B reports/legacy-integration-20261116/verify_artifacts.py manifest
```

`proof`模式保留修复前预期exit1的历史证明；不是对修复后版本要求再次失败，不将其列为复现通过命令。重新运行测试会新增本地证据/测试临时产物并使原artifact-manifest不再是新增文件的全集，需另建证据版本，不覆盖已交付包。

runner清继承应用配置、拒普通psycopg连接、非loopback网络/DNS、子进程、非fixture.env/SQLite。允许loopback和临时SQLite/文件合成夹具；这是best-effort Python守卫，不是OS防火墙或恶意代码沙箱。没有真实PG。没有安装依赖；`dependencies.stdout.txt`与`installed-versions.txt`是实际版本，末次pip list与开始一致。requirements为范围非wheel-hash锁，未做漏洞库审计或跨平台矩阵。

## 4. 独立审查与秘密边界

reviewer: `0cb4b3cd-d34c-45d1-94ca-ce5417bdb4a6`，只读审查whitelist、diff、关键hash、当前测试原始结果、秘密、依赖、base HEAD及复现路径；四操作工具完整源码复审。初审采集器4项问题已修复闭环，最终源码未见新阻断。有限范围PASS需四工具源码闭包实际落实；`scope-decision.json`已落实。完整回报见`independent-review.md`，最终产物delta核验见`final-review.md`（不是另跑测试）。

扫描10个credential-bearing-url命中均为四个测试的合成fixture及两份diff中的6个重复副本；主审逐项回读，见`secret-review.md`。未发现真实明文秘密，无链接命中；不把模式扫描冒称零风险或秘密不存在证明。排除数据仅metadata，不为满足hash读取真实秘密。

### 过程偏差

用户要求不设置sandbox_permissions。主Agent本轮部分工具调用仍误带workspace-write参数；独立审查者另披露两次只读Get-FileHash调用同类误填。实际没有danger-full-access操作、审批提示、绕过拒绝、工作区外写或生产访问，但参数本身违反指令。**保留偏差，不声称全流程零偏差；离线测试技术通过不消除该问题。** 后续运行只需普通工作区权限，不需要该参数或插件。

## 5. 未验证与不允许外推

- 五张查询投影+货号/交付回执/备份回执三个PG写切片不是26表业务事实迁移；其余23种writer、实际历史导入/对账/增量projector/切换/回退尚缺。
- PG方言编译、事务mock、SQLite合同不证明真实PG SQL执行、冲突锁、隔离、并发、SQLSTATE、SELECT-only角色拒写或容量性能。
- 未启动PG/服务、未执行ACL变更/在线迁移；已有服务和进程未终止。宿主机旧writer可见性未完全证实，105输入无漂移不等于隔离证明。
- 未进行本轮浏览器、生产身份/真实租户数据、远程网络、TLS/部署/目标用户验收。保留旧入口，不触发退役。
- 依赖版本可在现有venv复现，不承诺离线重建新venv的wheel/hashes可用。工具运行期前置文件/权限与生产操作另待授权。

## 6. 候选源码路径、大小与SHA256

相对source_root；53路径构成明确候选闭包，不包括证据目录自动提交。

|source_path|bytes|SHA256|
|---|---:|---|
| `.gitignore` | 203 | `829e6fa7e86da30573954d5cf2f926a7bd6ad99b0864c71710950ff01173850e` |
| `alembic.ini` | 208 | `19e1ceaab0454ab685fb3bd2108fd84271d005ab42995b8881eddcda2d2ce4b9` |
| `migrations/README.md` | 3787 | `000614e1130746cfef4713b05af4c9f729a7350257c0d3be607eaf3db7b5dcad` |
| `migrations/env.py` | 1117 | `745fb2beef0903978bc995d6eda9a2862a5a16cf7a5926688178f954f55c4d3f` |
| `migrations/versions/0001_read_projection.py` | 3200 | `f15aeb1d3feae38cb0e0ca57abe78685c14bf04bca1122999fc386ecd6d7ef74` |
| `migrations/versions/0002_product_numbers.py` | 1280 | `e5f06bf220befc763325255a0ca02c0dfc18719ec5b960b3042e9680ec88d7ed` |
| `migrations/versions/0003_delivery_receipts.py` | 1106 | `75a1e1ca473212bff2632d1de720ac9ce81e49f313bcb9f023e20395e889d3af` |
| `migrations/versions/0004_backup_receipts.py` | 860 | `1cb459a580bef415ae67a4034dded55249acb9dcbc7afba3784170cb4ce20ad4` |
| `plan/B-PC-选品程序-前端视觉交互重构.md` | 4337 | `57d5f6fd060af342f316d502d921aaef2c05fa7d12aea85e6f392b88ed2b5f89` |
| `plan/B-PC-选品程序-旧成果集成提交前验收.md` | 3638 | `4dc67e96c3e54e4e0203ffd9937ef4cb9f816b3279541c3c60486dc719752196` |
| `plan/B-PC-选品程序-选品流程改造-实施简报-attempt-03.md` | 16384 | `6436c3f1f9ddcd073657908d0f89041ea30cb8a6a0452f74e2b4e373bb9491e7` |
| `plan/B-PC-选品程序-选品流程改造.md` | 46576 | `221ebbe161db04eff02b90925645ae960a931bb948083869df9c1fd573b8e3ce` |
| `requirements-read-web.txt` | 172 | `81b7366ad04d8f6f4a4bb797d594af836d693dac820d11b7ba5ddc890f67ee95` |
| `selection_pipeline/migration_audit.py` | 7098 | `9c47dd1be28346f8444353f42616a9cc3e516a0f994efe18b4434102f488ca5e` |
| `selection_pipeline/pg_backup_receipt.py` | 4886 | `c018cd70b9f03c6017dcc1ff4c98bdaaea5bff78bd8ba4c0d629264519ffe551` |
| `selection_pipeline/pg_delivery_receipt.py` | 8322 | `e27483ac7bfe30de643c928ee7ab0ba1c2ea0530f7a7c277313b0c9dea72d705` |
| `selection_pipeline/pg_product_number.py` | 9764 | `06d4218d712d96ad6e5c85822aa2491ca25b3bac06175e449eba2efb691ec600` |
| `selection_pipeline/pg_read.py` | 7391 | `8536f1b0512e4e38325de7ecffd1ce02438eaddbeeb03121f8b9fe07f59e1166` |
| `selection_pipeline/pg_schema.py` | 2767 | `de5289ee6751de8648683a9d5f67585bfd1c94796f364fa8f0a66d3fc8440a56` |
| `selection_pipeline/query_contracts.py` | 2328 | `3710e7bb6d59ded59f453053836e0e6876e31ed45973f8fa63557185b838d662` |
| `selection_pipeline/read_demo.py` | 2168 | `018e479fd2a46b93519f80414db764e6e53fec5283e0601c0661c90ce87a4e0e` |
| `selection_pipeline/templates/base.html` | 1839 | `e75152bae5f6eac269a9306072fa556126c6f2bf498389108b8ef05f97491959` |
| `selection_pipeline/templates/read.css` | 9036 | `fa326642b518f162f4381d7f06c373f0ba96b12f2576e8cbd4a2146e8ccd1f11` |
| `selection_pipeline/templates/read_detail.html` | 1245 | `f4bc340370a316232334d38c5d3801eaa7ae262ea0aea1836f0db32f9e57d0b0` |
| `selection_pipeline/templates/read_error.html` | 406 | `520c8f1c2d97b48549b07ce1444add6aef1f8e38ded5d68a021b66851541359c` |
| `selection_pipeline/templates/read_export.html` | 514 | `9aa99690c103fdce648dae41adb92c4e11170bd8b9edfb2457c4f21bc82f6718` |
| `selection_pipeline/templates/read_list.html` | 4117 | `66f499c604cd17416399c7817fb3fd0e5fb0db528d015c0e2287105ac8c5af5b` |
| `selection_pipeline/templates/read_progress.html` | 1735 | `30a09a3e3664e638a9f8bb77c653e6434526885f31c456dd203217d2f2a52d99` |
| `selection_pipeline/web_read.py` | 19072 | `f2c0d870f7b63ea3dc93dc31344f0af50823768b46658a2bd7e9d2634d31dd6e` |
| `test_frontend_redesign.py` | 7402 | `f141ffd7cbd2902b066e1cfc1666068d62c0cb5bffdae1a4c8d9e681fe2acf5d` |
| `test_migration_audit.py` | 5008 | `1b162b1d9b174e4ef6d6cbeb60968d1e88613beb24cd8338a39b6bb213d7bc8b` |
| `test_number_snapshot.py` | 1636 | `2f89b3691b5dc301242c11d90be8b36ba34070f40cfea0fe17895e18b4fd5b20` |
| `test_password_file_preflight.py` | 1894 | `b187a11c2af5983cbf4fe54d83091a548de93a18819d42b903eee72f3bf8020c` |
| `test_pg_backup_receipt.py` | 9610 | `4abdb57df32cada891a12d87a93b005911bf1d0a1254df6df5ea4f3439e23620` |
| `test_pg_delivery_receipt.py` | 8960 | `31acf70d704423814f4393deec8914f78901afedef5122ffb60417c4e0599f75` |
| `test_pg_live_gate.py` | 14148 | `13ccd50b1fb448657503370799fdbe13debbcc287b6e5ef6dda28981b29ca49d` |
| `test_pg_product_number.py` | 12936 | `4d6b59d649fc15c14cf6fd6c45783cf765657180adf492fea255ba344ef6a6d9` |
| `test_pg_read.py` | 10442 | `fab38ad22aedd6a46acee5d2da98721349e224860aee46cff2643a4431d44db9` |
| `test_read_bridge.py` | 8764 | `5adb3dff2c71d6f0e8abd41cdd438fd172f8bb0d2880e589f3938be30c9838ee` |
| `test_read_form.py` | 2680 | `fb359158490ef2a0cd22723482720490f25f51b97c061dc11db9c9d74df83bfc` |
| `test_read_http.py` | 4589 | `d3750c861f432d83726615e7afd48aa71f142d9c518f1a21b0a7dda8a25cfd00` |
| `test_task_pg_cluster.py` | 864 | `4368e86e177187c19095c106051fd5e8c66cf6b96c90aa17762a215890d8b1c6` |
| `test_task_tmp_acl_plan.py` | 869 | `30181b1ad534485bd69eb4494f5484d176a6e7e2f19cc15ee5486489155c0f9b` |
| `test_web_read.py` | 12236 | `47dd30121bb5aaa1ec48957364e0321bb3285b5333cbd8adaea710c69c0a2722` |
| `tools/check_number_snapshot.py` | 2382 | `01c4968e08764b883d9ce96939bf29a8da7a6672f618327cda439361e7aa7b31` |
| `tools/frontend_preview_20261116.py` | 1847 | `ac4a879fe4507919b5fbfd3d199ee67b7c92783cbb1f70871cad2b8dedbadf37` |
| `tools/harden_task_tmp.ps1` | 2637 | `d9edb0b93561c68d8375f75baa11a1499008f6412b6862ff81f058341495246b` |
| `tools/password_file_preflight.py` | 2153 | `fb8fad59eb8d5cdc8b38a20ede83c72f65ce125a14b86d7625e4f34b6c1fc861` |
| `tools/read_web_demo.py` | 9543 | `4591c371f1918f3cc234e16814e16dfcee6f459e12fd4b0cf3e8d22fdcec6fed` |
| `tools/run_isolated_tests.py` | 3471 | `102edf2879015c6017e69f55a16ba69f03dae37932663a402fde20ea5eadbae8` |
| `tools/run_task_pg_cluster.py` | 1011 | `3f6d69a7651749991919e64bc3ee249303f5a4413635b50e1df3f8b8ef524def` |
| `tools/validate_pg_live.py` | 17982 | `43cc376c22bc22fe6ea5f1710caf4afdd257d37e31899353f0b509b9d4039c0a` |
| `tools/verify_migration_snapshot.py` | 1825 | `234559829102cb386a0b828c1fd4f8f0e639595464f32a22a0064903e4eb9edf` |

## 7. 关键证据指纹

下表相对本报告目录；最终全量清单为artifact-manifest.json（不含自身，外部最终回复给其SHA256），报告自身同样由manifest覆盖。生成报告之后的final inventory/manifest与final-review不在此表避免循环。

|artifact_path|bytes|SHA256|
|---|---:|---|
| `source-freeze.json` | 17869 | `1ab0b1763f4a36ed1df19f253c06263d32cdc8c1a012ecf0588a08ef37e5c748` |
| `source-after-tests.json` | 17869 | `1ab0b1763f4a36ed1df19f253c06263d32cdc8c1a012ecf0588a08ef37e5c748` |
| `source-stability.json` | 61 | `6c360a3c4f2fc4f50a36f967b8c5232195049221c08f0cffdc5e88cb69d7b24b` |
| `candidate-whitelist.json` | 2394 | `8145b1d98112851ba368b27934307407493fab994dddb428c0cf79da17731db3` |
| `scope-decision.json` | 26323 | `c29f1df7257fbb3e4b526be3fb77b0f490ee1eafd1ec8c30c11f291f6ef4377b` |
| `tracked-head-diff.stdout.txt` | 168 | `35f5ff455290425718438595544811517bc94213115a22d31546e6cdbfb71021` |
| `untracked-candidate.diff` | 294527 | `e929fbdcc01f639164417b70b367d67d1bbfe9b421f7eb50a4b6cbe7427a224a` |
| `approved-source.diff` | 319232 | `25eb97cc3d59278b5fec7f938f991e72da33c12f5f4cb56ad05354ecb33d5c38` |
| `acceptance-delta.diff` | 10309 | `590d57ee9638b223a384650b4a20d392f958469f605786b639aae79491da96fe` |
| `acceptance-delta.json` | 5163 | `92f51d8161e5b0d9be19100f715de8b9a50a76c7e5bfe7500dfb4d6758fad0e4` |
| `proof-timeout-validation.command.json` | 1584 | `5fcddcbddd7c61340b203d7df506d1d6247ede13f23d2c51ba5df24436bcaaab` |
| `proof-timeout-validation.stdout.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `proof-timeout-validation.stderr.txt` | 14898 | `5fb9c2a27bd1ee8cfef9fe59344093af937aadbd4f940e1977983f5084bd195f` |
| `tests-relevant.command.json` | 1282 | `347e633f0b3be9c3d60c1a3f2f092d37abf6665d24732c0891e2e6a881ccddcb` |
| `tests-relevant.stdout.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `tests-relevant.stderr.txt` | 13702 | `771d51ed21c43469c42502ef0e130a20edfda296ed7257e974424670954ebad5` |
| `tests-full.command.json` | 776 | `e61cc30f401545496e28122661e353d1f3a333f2c5176f7aa67be839eaccfa0f` |
| `tests-full.stdout.txt` | 2190 | `f9439d6db6e527c740f20459076bf7f41a82e102ce3d043686ff8a8a5fc91cea` |
| `tests-full.stderr.txt` | 90362 | `74a24993a745f3e29f50681eb72964e2d5ec1b2ae00f2e5df1839195c79d8af5` |
| `dependencies.stdout.txt` | 1011 | `9f4ed9eaca51172527db7d38636299f7ac2d85b56bd3c0a86273ba5c647dde68` |
| `dependency-check.stdout.txt` | 31 | `672aec65a45bed50e70229c70934a7eebf0462595c459b83023027645d57cccf` |
| `independent-review.md` | 4053 | `7986c4480b5be43e14a2d903d34d92d0a0292a76269cceba91b25949008b9482` |
| `secret-review.md` | 1769 | `6ea1e314fc52b028273d234b79c4956932fa94117a8329f3b41b32221a224e28` |

## 8. 停止点

实际验收产物已生成、测试和独立源码审查完成；停在此worktree，不提交、合并、推送、部署或请求插件/扩权。是否接纳过程偏差、选择哪些evidence发布及后续生产闸门由负责人决定；这不是再次要求补证据才能交付本轮产物。
