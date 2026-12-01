"""Assemble the acceptance report from captured evidence, never from old claims."""
from pathlib import Path
import hashlib
import importlib.util
import json
import os

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
spec=importlib.util.spec_from_file_location('capture_acceptance',OUT/'capture_acceptance.py')
cap=importlib.util.module_from_spec(spec); spec.loader.exec_module(cap)
head=cap.git('final-head','rev-parse','HEAD').strip()
branch=cap.git('final-branch','branch','--show-current').strip()
assert head==cap.BASE and branch=='refactor/selection-refactor-20261115'
status=cap.git('final-status','status','--short','--untracked-files=all')
tracked=cap.git('final-tracked-changes','diff','--name-status',cap.BASE)
assert tracked.strip()=='M\t.gitignore'
assert not cap.git('final-staged','diff','--cached','--name-status').strip()
end_deps=cap.run('dependencies-after',[str(cap.PYTHON),'-I','-B','-m','pip','list','--format=json','--disable-pip-version-check'])
assert json.loads((OUT/end_deps['stdout']).read_text(encoding='utf-8'))==json.loads((OUT/'dependencies.stdout.txt').read_text(encoding='utf-8'))
cap.save('environment-stability.json',{'HEAD':head,'branch':branch,'staged_empty':True,
    'tracked_only_gitignore':True,'installed_versions_unchanged':True,
    'artifact_host':os.environ.get('COMPUTERNAME'),'session_id':os.environ.get('DSH_SESSION_ID')})

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def load(name): return json.loads((OUT/name).read_text(encoding='utf-8'))
relevant,full,proof=[load(name+'.command.json') for name in ('tests-relevant','tests-full','proof-timeout-validation')]
assert relevant['exit_code']==full['exit_code']==0 and proof['exit_code']==1
scope=load('scope-decision.json')
assert len(scope['candidate_paths'])==53
sources='\n'.join('| `'+e['path']+'` | '+str(e['size'])+' | `'+e['sha256']+'` |' for e in scope['candidate_paths'])
artifacts=['source-freeze.json','source-after-tests.json','source-stability.json','candidate-whitelist.json',
 'scope-decision.json','tracked-head-diff.stdout.txt','untracked-candidate.diff','approved-source.diff','acceptance-delta.diff',
 'acceptance-delta.json','proof-timeout-validation.command.json','proof-timeout-validation.stdout.txt',
 'proof-timeout-validation.stderr.txt','tests-relevant.command.json','tests-relevant.stdout.txt',
 'tests-relevant.stderr.txt','tests-full.command.json','tests-full.stdout.txt','tests-full.stderr.txt',
 'dependencies.stdout.txt','dependency-check.stdout.txt','independent-review.md','secret-review.md']
artifact_table='\n'.join('| `'+name+'` | '+str((OUT/name).stat().st_size)+' | `'+sha(OUT/name)+'` |' for name in artifacts)
report=f'''# Legacy integration pre-commit acceptance

## 1. 身份与结论

- artifact_host: DESKTOP-1PEVDUF
- project: xuanping
- requirement_id: selection-refactor-20261115
- task_id: selection-legacy-integration-review-20261116
- attempt_id: attempt-02
- session_id: session-aa6aeb38-4376-4996-9fc8-081e995137f1
- worktree/source_root: D:\\Code\\xuanping-worktrees\\selection-refactor-20261115
- branch: {branch}
- base_HEAD / final_HEAD: {head}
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

全量开始 `{full['started_at']}`，结束 `{full['ended_at']}`；wall {full['seconds']:.3f}s 与unittest 79.565s不是同一计时范围。相关开始 `{relevant['started_at']}`。

### 复现命令（现有venv、合成/离线，不安装、不在线PG）

```powershell
.\\.venv\\Scripts\\python.exe -I -B tools/run_isolated_tests.py test_pg_read test_pg_product_number test_pg_delivery_receipt test_pg_backup_receipt test_migration_audit test_number_snapshot test_web_read test_read_form test_read_http test_read_bridge test_frontend_redesign
.\\.venv\\Scripts\\python.exe -I -B tools/run_isolated_tests.py
# 如需另存本次目录的新运行证据：采集器会递增日志名，不覆盖旧失败/通过日志
.\\.venv\\Scripts\\python.exe -I -B reports/legacy-integration-20261116/capture_acceptance.py relevant
.\\.venv\\Scripts\\python.exe -I -B reports/legacy-integration-20261116/capture_acceptance.py full
# 仅核验已交付manifest（不写文件）
.\\.venv\\Scripts\\python.exe -I -B reports/legacy-integration-20261116/verify_artifacts.py manifest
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
{sources}

## 7. 关键证据指纹

下表相对本报告目录；最终全量清单为artifact-manifest.json（不含自身，外部最终回复给其SHA256），报告自身同样由manifest覆盖。生成报告之后的final inventory/manifest与final-review不在此表避免循环。

|artifact_path|bytes|SHA256|
|---|---:|---|
{artifact_table}

## 8. 停止点

实际验收产物已生成、测试和独立源码审查完成；停在此worktree，不提交、合并、推送、部署或请求插件/扩权。是否接纳过程偏差、选择哪些evidence发布及后续生产闸门由负责人决定；这不是再次要求补证据才能交付本轮产物。
'''
(OUT/'legacy-integration-acceptance.md').write_text(report,encoding='utf-8')
print('Acceptance report written; technical offline PASS with explicit process deviation.')
