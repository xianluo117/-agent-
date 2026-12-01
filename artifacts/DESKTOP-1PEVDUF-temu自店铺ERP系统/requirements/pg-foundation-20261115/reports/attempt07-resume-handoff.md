# attempt07 中断恢复交接（无秘密）

## 当前状态：未恢复，不得当作远程停止
- 本调度上下文已历经多轮压缩，建议替代调度者接手；本次未启动新B进程。
- A job pwsh-57607042c5a84e81已收集：exit1，B Harness QUOTA/model_cooldown退出；不代表其后台测试子进程退出。
- B唯一实现session：session-5631eec3-ed83-4177-92aa-034535b2e437。
- B独立review session：session-66d07838-09f0-49de-9953-de944777511d。
- 主机B-PC / DESKTOP-1PEVDUF / b-pc / ED@192.168.1.170:22。
- worktree D:\Code\temuproductanlay-pg-foundation-20261115；branch req/pg-foundation-20261115。
- requirement pg-foundation-20261115；task pgexec-20261115-next；attempt-07 inventory-repair02。
- baseline HEAD dd1ca17d55643718161143865fdda061a3645a30，不是实现提交。禁止Git commit/push/merge/deploy。

## 必须先做
1. 加载最新本地AGENTS和匹配lark-sheets/shared/dsh-doc技能；刷新飞书UyLEsEYdlhRzh0tYEnacX5i7nLf workbook-info→机器简表→工作区简表→会话记录，定位row10本任务并避免修改其他任务。
2. 原生ssh最小身份探针；正确cwd（Set-Location和[Environment]::CurrentDirectory均设）续接原唯一session，第一条仅恢复盘点：让B查持久job/本任务进程和writer归属、读取最后日志，禁止重复启动测试或写者。
3. 不把A job退出当B子进程停止。若后台测试仍运行先收集/等待；确认旧实现已不写才续接。
4. 首次回报SSH/远程进程/Agent/业务四态，之后继续四finding修复闭环，不需普通步骤再次批准。

## 最近事实
- attempt06封存31文件，full diff a492a341f021a66cf512b02fb1859a02adf16fd24133eac3bb0a6e62caf725d4；delta460b247104d1da68fec8bc7cbf9aa3156252a09d790ed853c65a3177a3d37e80。
- inventory-review-02 NOT_ACCEPTED：B01-B06/S01/S02/S05关闭，S03/S04/S06未完整；四HIGH如下。
- review报告 B artifacts/requirements/pg-foundation-20261115/reports/inventory-review-02.md hash dc5132c28292f9b108754c4edfc944ec2ecc409b107034ba947edca1c85c5f65；JSON evidence/inventory-review-02.json hash d166ace1b7331e89ae8a4f408a875fbd5b2ae18def86b76946f84c6ae374ed39。
- attempt07保全31文件到evidence/inventory-repair02-inherited，并写inventory-repair02-writer.json。未提交修复正在进行。
- 中断前B最后声明：第二轮106测试全通过；第三轮NULL类型负例fixture定位误改SKC，先触发白名单错误，保留失败并修正定位（未放宽断言）；第四轮全矩阵运行中、root typecheck已通过。最终第四轮exit、指纹、PG停机未收集。不得宣称当前106/全部通过。
- 日志与runner前缀inventory-repair02；应由B自行定位当前job id/日志，不由A读业务文件。
- 原始中断输出本机spill C:\Users\EDLING~1\AppData\Local\Temp\dsh-spill-8rOvwq\session-b1b88e5a6659\22539602e98b-job_output.txt（可用read/grep读取既有Harness输出，不是B源码）。

## 四项必须闭环
- R2-A01：outer schema/approval/digest/extractor/数据库失败均有独立持久安全审计；业务事务回滚仍留审计，审计失败不得让发布成功或掩盖原错。普通日志不含任意输入/秘密。
- R2-L01：SKU→SKC→SPU→shop完整互相一致，原始ID和值及账户店铺作用域匹配；真实多SPU共享cell正例不能误杀。
- R2-R01：提取非零/timeout/解析/累计字节行数超限/vault/数据库失败不留任务明文；不得删用户源/已存在文件；路径实际parent验证。attempt07选择有界stdout内存NDJSON+独占空标记避免部分磁盘明文。
- R2-U01：分别从非空0003和非空0004升级0005；必须含真实manual/raw/typed/evidence数据，不仅旧foundation余额；每步保留所有旧列/ID/访问/不可变触发器，指定失败原子回滚，重试幂等。历史0001-0005不可修改。

## 当前新增代码概况（以B实读为准）
- inventory-audit.ts：可信固定任务/attempt audit目录、随机ID、安全错误码、digest、每条wx+fsync文件，audited包装。
- inventory-offline.ts：有界stdout，失败分类和临时标记所有权；inventory-repair02.test.ts负测与故障注入。
- 已要求runner测试前后全源码和fixture指纹一致，包含Python/JSON/TS/SQL/apps/packages新文件；失配不能作为验收。

## 验收/同步规则
- 真实全量PG目录+Python+root typecheck；区分纯JS/本地文件/真实PG数量。保持失败历史；完成后仅停本任务loopback实例。
- 唯一实现者停写封存full+delta/per-file manifest，独立只读review（原review session可续接，范围一致）逐项关闭四finding，失败自动修复。
- G1旧SQLite15失败仍OPEN，不安装VS/全局Node/重复失败安装；不能以新测试代替。
- 不改系统或进程ExecutionPolicy，不执行Bypass或ps1绕过。旧偏差保留，当前Undefined没有历史证明力。
- 无生产源/业务接入/部署授权，整体ERP迁移未验收。切片完成后剩余可确定任务另规划，不臆测生产业务语义。
- A仅已知产物SCP镜像，精确白名单，两端hash+source/target/time/task/attempt/reviewed_commit/diff登记；不镜像源码/patch/raw/数据库/凭据。
- A镜像根 artifacts/DESKTOP-1PEVDUF-temu自店铺ERP系统/requirements/pg-foundation-20261115；本轮inventory系列尚未最终镜像，早期foundation交付与next-slice-plan已镜像。回写飞书后回读ok:true。
