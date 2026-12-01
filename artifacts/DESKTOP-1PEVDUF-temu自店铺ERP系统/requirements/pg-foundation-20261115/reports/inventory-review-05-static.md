# inventory-review-05-static — attempt09恢复终态独立静态复审

## 结论

**本轮R4-A01/A02/A03/T01最小修复达到静态审查标准；运行未验。最终状态：NOT_RUNTIME_ACCEPTED；整项目NOT_ACCEPTED。** 未发现需要在本轮新增阻断的确定实现缺陷。这里的静态认可不等于真实PG故障验证通过，也不是批准生产、提交、部署或业务接入。G1及生产源/业务接入持续OPEN。

本轮重新核指定恢复manifest，不依据实施者自评关闭。此前同会话曾分析“reconciled/root可能歧义”，未形成产物；本次结合当前completion.attemptId、root的单次调用语义及实际DB路径复核后，将其准确列为语义边界和待运行断言，而非把“当前重试已提交”直接推断成“伪造旧attempt成功”的已证实bug。不无限扩展原最小修复范围。

## 1. 身份、边界及独立快照

实测host DESKTOP-1PEVDUF；cwd `D:\Code\temuproductanlay-pg-foundation-20261115`；branch `req/pg-foundation-20261115`；HEAD `dd1ca17d55643718161143865fdda061a3645a30`，仅基线。requirement pg-foundation-20261115；task pgexec-20261115-next；implementation attempt09；review inventory-review-05-static。实施session为session-a9582a73-9242-46a8-8bba-4121b36221c4，停写和无任务进程/job以用户串行交接为前提，不再操作进程。

恢复manifest路径 `evidence/attempt09-recovery-final-manifest.json`；独立原字节SHA256：`0c37eaf044d73f76359a52778222f9d23395294f41e7604508a4ccf60d3d35ae`，符合指定值。

独立枚举tracked修改与apps/packages全部未跟踪源码，共38文件，集合/hash/bytes全部与恢复manifest一致。从`git diff --binary HEAD`原始stdout加排序各untracked `git diff --no-index --binary /dev/null <path>`原始stdout重建完整diff，而非只hash现成patch：

- SHA256 `dfbff83cb1df559ee76fb9a712b6f22c2ae4a7167484ba8408ffc72ea4885c06`
- 长度416421字节。

支持项另独立递归枚举本需求scripts全部文件，以及evidence一级名称含fixture/python-tests目录内文件；272项集合和逐项hash/链接目标与manifest一致。链接仅记录目标，不跟随。范围包含历史和运行输出，不冒称272项都是固定测试输入。没有读取源码以外的数据库内容、vault或秘密raw/audit内容；支持清单只记路径/hash/bytes或链接元数据。

与前已封存attempt07比较，0001–0006全部原字节未变。首尾重算38源码、272支持项和full diff，结果记JSON。当前review静态首尾一致与实施typecheck前后证据是两个独立事实。

禁止事项均遵守：未运行项目代码/typecheck/测试/PG/fork/symlink，未改源码、权限preset、执行策略或Bypass，未安装、提交、启动Agent。仅Node内联只读Git/文件hash/JSON解析；未执行实施fingerprint/runner/seal脚本。技能适用范围沿用已核本会话约定，browser/ACL/modal均不匹配此次只读审查。唯一写入为本报告、JSON及无秘密精确mirror allowlist。

## 2. 最终typecheck：新增有效证据，旧失败不抹除

读取`reports/attempt09-static-report.md`、`attempt09-typecheck-final.md`及`evidence/attempt09-typecheck-final.json`。静态报告:10,20–25是恢复时exit2且未重跑的历史状态；后续final是另一次授权直接编译检查的追加证据，不要求重写旧报告。

独立验证final JSON的before/after各38源码完全一致，逐项等于当前源码；引用的manifest与日志hash均匹配。`logs/attempt09-typecheck-final.txt:2–15`包含shared build/server noEmit/web；最终exit文件为0。旧`logs/attempt09-typecheck.txt.exit:1`仍为2。

可认定：**最终根typecheck成功、38源码编译前后不变。** 不可认定：PG/Vitest故障测试通过、真实release/COMMIT断连语义已实测、symlink/nonce替换实际可运行。272项是当前快照核对，不额外宣称最终typecheck测量了这些支持项前后hash。此前受限initdb87/3、fork EPERM、symlink1314仍为环境依赖，未重试/绕过。

## 3. R4-A01：已确认COMMIT后release失败结果

路径简称P=`apps/server/src/pg-foundation/`。

**静态修复认可，运行待验。** P/repository.ts:18–22新增CommittedCleanupError，携带明确transactionOutcome=committed、原result和secondary cleanupErrors；:25–39只有COMMIT返回且phase=committed才转此信封，不再把release异常标unknown。primitive通用事务结果也被完整保留。

P/inventory-audit.ts:49–61识别该信封，取原对象结果并附CONNECTION_RELEASE_FAILED，返回committed/degraded；没有将已经提交的库存送入failed分支。一般operation错误仍在:53–56记录unknown/failed，audit二次错误通过cleanupError附着，保留主Error。P/client-lifecycle.ts:16–20原释放语义未被静默削弱。

lost COMMIT response仍由repository:33–36标unknown，即使后续ROLLBACK成功也不能据此证明原COMMIT未提交。这与“COMMIT已确认、release失败”分开处理。

测试规格：P/inventory-repair04-static.test.ts:10–12覆盖primitive/result/secondary和持久degraded；P/inventory-repair03.test.ts:21设计真实PG seam，c.release后抛错，要求degraded、重复no-op和数量不变。仅代码存在，尚未执行。共用repository涉及原基础调用者，后续必须全目录防倒退验证，不能只跑单元case。

## 4. R4-A02：持久关联、同options恢复、vault认证及unknown

**最小静态闭环认可，运行待验；以下边界必须保留。**

### 原attempt与输入关联

P/inventory-audit.ts:31–37从磁盘重新读取旧started，精确要求task、attemptId、stage、inputSha256相符；:44禁止同一ID自重试。与前轮仅依赖进程内completion不同，调用者重开后持有受信原输入和retryOf可查原开始证据，不从approval org取得审计授权。

:43,65–70持久化rootAttemptId/retryOf/completion，终态IO失败尝试RECOVERY_REQUIRED；完全不可写时返回AUDIT_STORAGE_RECOVERY_REQUIRED而不承诺凭空持久化。所有存储失败必须依赖恢复后继续查证，这是正确限制而非要求不可实现的强保证。

P/inventory-offline.ts:24,36,56把本次offline/publication/cleanup统一为同一受信invocation ID，以stage区分；不再丢内层随机ID。这里rootAttemptId是**当前调用的根**，不是整个多轮重试永远不变的祖先根。audit.ts:66对旧attempt追加reconciled时root指向本次修复调用，completion.attemptId也为本次，retryOf指原attempt。A→B→C可以通过各调用started.retryOf回溯；不应把root字段单独解释为稳定原祖先。当前测试:13也明确按该含义断言，故不因命名偏好新增阻断。

### vault与DB事实不混同

P/inventory-offline.ts:42–48在retryOf路径先用actor/GCM认证现有vault，再逐字节比较新提取内容；只在ENOENT时写新vault；认证失败、内容不等不覆盖旧文件。P/inventory-vault.ts:12的wx继续防覆盖；:15–20仍校验actor、magic、GCM。

offline:55进一步验证旧publication started与实际packet/review摘要，随后:56才调用importInventory。P/inventory-import.ts:114–115在组织事务锁下核source/fingerprint/review/batch；匹配则返回DB持久prior的state/noop，不匹配拒绝。因此vault认证通过并不直接授权“库存已提交”。若DB没有prior，正常重试可以首次提交；不能要求无条件noop，亦不能把该路径自动视为双库存。

P/inventory-audit.ts:65–66仅在本次operation正常返回或明确committed信封后写本次终态及原attempt的追加reconciled；COMMIT未知异常在:53–56仍throw，不写reconciled。这是“本次已解决同输入的处理结果”，**不是证明旧网络请求必然成功**。completion.outcome=committed表示事务事实；业务库存是否发布仍须看DB/返回state，rejected批次也可能提交其审计事务。消费方不得仅凭一个committed字段宣称库存published。

建议待运行证据明确覆盖实际已提交/未提交两侧，并在对账报告里同时展示state/noop/批次引用，但当前代码未将unknown异常强改success，不把摘要未复制全部业务结果扩大成新增必修业务模型。

### 保守恢复边界

offline:55要求原publication started；若原失败发生在进入publication之前，自动retryOf会拒绝。旧partial vault与新完整输出不同也拒绝。该路径安全拒绝而非擅自覆盖/误判成功；应使用新授权attempt/新输出路径或人工核实，不能声称任意提取失败都能“同options自动恢复”。:57对原cleanup仍标ORIGINAL_CLEANUP_REQUIRES_OPERATOR_REVIEW，未冒称旧资源清理完成。

测试规格：P/inventory-repair04-static.test.ts:13重新从磁盘读旧记录、错输入拒绝、追加reconciled并保持旧记录；其operation是JS模拟，不能证明DB行为。P/inventory-repair03.test.ts:22设计terminal/unknown/cleanup同offline options重试、原密文不变、DB counts不变及publication/offline两stage对账。unknown代理是实际COMMIT后抛响应丢失，尚缺运行验证，也不能称已覆盖“实际未提交”的网络失败。整体此项静态认可，真实恢复接受仍待授权环境。

## 5. R4-A03、T01及nonce保留

### R4-A03

**静态修复认可，运行待验。** P/inventory-audit.ts:25新record实现身份是attempt09，固定受信task未从approval导入；旧目录共存不等于旧record重写。P/inventory-repair04-static.test.ts:12要求task/attempt正确。无新运行证据，不称已在真实数据库故障流程验证身份。

### R4-T01

**静态修复认可，运行待验。** P/inventory-repair02.test.ts:16–19每case生成唯一ID，只取精确ID记录；:27,32,35–37调用显式传ID，changed-input第二次换ID；:41传offline case ID。cleanup事件经offline:36映射到同一调用ID，因此:55不会再借其他当前/历史case的CLEANUP_FAILED。新repair04测试也按精确ID读，不以历史同digest满足断言。

### nonce/句柄/path/parent

P/inventory-offline.ts:65–79保持精确nonce读取、held/path inode/dev、size/mtime/ctime、非symlink及parent realpath/identity验证；unlink前再查，失败只保留并降级或附原主错。没有本轮静态回退。既有同size/path/parent replacement测试仍在repair03.test.ts:27–39；Windows真实句柄/rename/unlink行为未验证。单写者假设没有被提升为抵御任意OS并发写者的原子删除承诺。

## 6. 接受矩阵和待运行核验

|项|静态结论|运行结论|
|---|---|---|
|R4-A01|已确认COMMIT后release结果最小修复认可|未验|
|R4-A02|原attempt/输入关联、追加对账、认证vault复用及DB幂等路径静态认可；按上述语义边界使用|未验|
|R4-A03|真实attempt09归属静态认可|未验|
|R4-T01|精确当轮ID断言静态认可|未验|
|nonce保护|保留，未见回退|未验|
|final typecheck|exit0且38源码前后hash独立匹配|仅编译成功|
|G1/生产源/业务接入|OPEN|未完成|

本轮不新增必修finding，不无限扩范围。待环境/授权允许后才执行：COMMIT确认后release异常、主P0002+审计失败、真正COMMIT结果未知的重试DB核实、同offline options的vault错误actor/key/内容不符与合法复用、精确当轮审计、原cleanup待处理保留、同size/路径/父目录替换及既有完整回归。不能用纯JS模拟/typecheck替代这些PG与文件系统故障验证；本轮禁止重试的操作保持禁止。

## 7. 产物与镜像

仅新建本报告、`evidence/inventory-review-05-static.json`及`evidence/inventory-review-05-static-mirror-allowlist.json`。白名单只列本报告、脱敏摘要JSON、原review04报告的精确绝对路径/hash/bytes；不递归镜像，不包含源码/patch/数据库/fixture内容/vault/audit/secret，也不授权传输恢复manifest引用的local-only patch。JSON中的源码支持信息仅路径/hash/类型/bytes，非文件内容。

原review04可同步报告：`D:\Code\temuproductanlay-pg-foundation-20261115\artifacts\requirements\pg-foundation-20261115\reports\inventory-review-04-static.md`；SHA256 `d98b803f3380e437c40bfd40e717c5057cd32667ebbb939ab2a650e574c3c83d`；13431字节。

本报告与JSON/白名单最终hash、字节数在交付回复提供。首尾源码/支持/diff不变写入JSON，不伪造任何测试通过封存。完成退出，等待A后续派发。
