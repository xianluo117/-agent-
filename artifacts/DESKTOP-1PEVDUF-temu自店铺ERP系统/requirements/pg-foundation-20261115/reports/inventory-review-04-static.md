# inventory-review-04-static — attempt08 未封存快照静态审查

## 结论

**STATIC CHANGES REVIEWED / NOT ACCEPTED / RUNTIME VALIDATION NOT PASSED。** 仅静态审查R3-A01、R3-R01，不认定运行验收完成。R3-A01部分修复，仍有提交后释放结果分类和持久对账缺陷；R3-R01的同size所有权漏洞在静态实现中已修补，但未获运行验证，不能正式关闭。G1、生产源和业务接入持续OPEN，整体未验收。等待A派发后续，不自行实施修复或重试受限操作。

实施session `session-a9582a73-9242-46a8-8bba-4121b36221c4`；attempt08 / inventory-repair03 **NOT SEALED**。空间实测：host DESKTOP-1PEVDUF；cwd `D:\Code\temuproductanlay-pg-foundation-20261115`；branch `req/pg-foundation-20261115`；HEAD `dd1ca17d55643718161143865fdda061a3645a30`，仅基线；requirement pg-foundation-20261115、task pgexec-20261115-next。

## 1. 边界、约定与指纹

读取progress-01、review-03相关正式finding、当前修改实现与新测试、runner/fingerprint/seal（只读内容，未执行）。未发现AGENTS.md；已检查会话browser/ACL及本地modal技能适用范围，本任务不匹配。不启Agent；不运行任何项目代码/测试/数据库/生成器，不安装、不修改源码、不commit、不Bypass/改策略，不请求权限，也不重试initdb87/3、fork EPERM、symlink1314。使用工具仅读取、独立内联Node文件hash/Git只读stdout重建。用户声明无任务进程/background作为串行前提，不重复扫描进程或启动任务。

首轮独立枚举tracked修改与apps/packages全部untracked源码，37文件（含Python/JSON/SQL/TS）；Git status为2 tracked修改及pg-foundation/artifacts未跟踪。重建`git diff --binary HEAD`原始stdout，加排序的各untracked `/dev/null → path` binary diff原始stdout，完整SHA256：

`c45cef67909bec40f8e67eeb05ef4a7a8456ac582f099f942a4c08c7ca8734d0`

完整37文件manifest见JSON，规范JSON数组hash（首轮）`9af56d8d22ff619f5315671f950082500935cc930616e45b3c15a90fb7e77da1`。这是review当前快照指纹，**不是实施最终封存或最终测试绑定**。

支持范围另记：本需求scripts目录全部文件，及evidence下名称含fixture或python-tests的全部一级目录递归文件，包括旧版本、固定输入和坏fixture输出。共271项，符号链接仅记录链接目标字符串、绝不跟随到资源根外；不读取PGDATA、vault/raw/audit目录，不把它们误称测试支持输入。完整路径/hash/链接类型及20个根目录见JSON。首轮支持清单hash `b9906f5b8b7321d4e66e1318f455693bf8ac1d945212ba04af69004bc4d18f72`。范围比现runner更广，标明输出fixture不是测试前已存在输入。正文不复制fixture内容/秘密。

末尾独立重算同一源码/支持范围与full diff，比较首轮hash；结果写JSON。本次首尾静态快照一致不能代替缺失的最终测试前后指纹。

## 2. R3-A01静态修复情况

以下P=`apps/server/src/pg-foundation/`。

### 已有效改善（仅源码证明）

- `inventory-audit.ts:30–48`将operation catch与成功后的terminal audit catch分开。started写失败先于operation；终态写失败返回`completion.outcome=committed, health=degraded, repairCodes`，不再进入publication failed分支。
- :36–40主operation Error对象仍被throw，secondary审计错误由`cleanupError`挂载；不以audit IO异常替换P0002主错。
- `repository.ts:20–30`记录before-commit/committing/committed；COMMIT响应丢失即使随后ROLLBACK成功也为unknown，不误称已回滚。这一保守规则正确。
- `inventory-offline.ts:31,42–64`保留publication和primary；cleanup失败对已返回publication降级，对已有主错附加cleanupErrors，不覆盖原NDJSON/DB错误。
- 新测试源码`inventory-repair03.test.ts:21–24`为started失败、P0002+审计失败、COMMIT后审计降级、lost COMMIT response设计了指定断言；:25–37包含已提交后清理错误和重复发布no-op。`inventory-repair03-outcome.test.ts:6–9`有5个纯单元case。**均不能称已通过。**

### R4-A01 — MEDIUM：COMMIT已确认后的connection release失败仍被归类unknown

定位 `repository.ts:27,33`、`client-lifecycle.ts:16–20`。

COMMIT已成功返回且phase='committed'时，disposableClient的finally若c.release(true)抛出，会丢掉已知result并throw；外层:33把这个已知已提交的情况标为transactionOutcome='unknown'。COMMIT响应未知和COMMIT明确成功但资源释放失败是不同事实。现audited会在`inventory-audit.ts:37–40`记录unknown并抛错，而非返回已提交degraded结果；与本次明确要求的提交后connection release语义不一致。这不直接造成双库存（幂等检查仍有保护），但丢失已知提交结果并强迫调用者走错误的待确认分支。

**最小修复/acceptance：**保留COMMIT已确认的result与提交事实；release错误应作为secondary cleanup/health问题返回或提供显式已提交错误信封，不标unknown；真正COMMIT response lost继续unknown。不得削弱已有操作主错/rollback secondary保留。加“COMMIT正常返回后release抛错”单元和隔离PG seam测试，断言已提交结果、cleanup诊断、重试no-op、无第二opening；当前两个lost=false/true单元测试的release都是空函数，没有覆盖此分支。repository是共用基础事务，应同时验证非inventory调用者兼容性。

### R4-A02 — HIGH：降级/unknown没有可持久关联的修复闭环，离线重试被既有vault挡住

定位 `inventory-audit.ts:23,27–29,37–47`，`inventory-offline.ts:24,28,33,38,42,56–62,68`，`inventory-vault.ts:12`，`inventory-import.ts:114–115`，新PG测试:23–24,34–37。

1. `Completion.health/repairCodes`只在内存返回，没有记录到auditEvent的持久record。cleanup audit两次均失败时，outer audited仍持久写`succeeded/OK`（audit.ts:46）；record既没有degraded也没有repairCodes。调用者退出后，清理降级事实/残留标记位置与原attempt关系无法从该终态恢复。publication terminal audit失败则旧attempt仅有started。
2. offline有外层audit ID、内层publication随机ID、cleanup随机owner三种ID，却没有parent/child关联；:42未传入关联上下文，outer :43覆盖nested completion.attemptId；error路径audit.ts:39同样覆盖内层auditAttemptId。内层审计失败或unknown后，对外丢失其修复标识。
3. 所谓retry持久对账测试只是新attempt调用importInventory、检查DB no-op及新记录成功，没有修复/关联原started/unknown/degraded记录。旧attempt可以永久悬空。特别是offline默认先seal到`vaultFile`（:38）再调用importInventory；首次COMMIT响应丢失或终态降级时vault已存在，第二次同options会被vault `flag:'wx'`拒绝并转`vault-failed`，根本到不了DB幂等对账。现cleanup测试:37改走底层importInventory，未验证公开离线调用路径的重试。

**最小修复/acceptance：**用受信attempt上下文持久关联offline/publication/cleanup/原attempt与source/review digest；持久记录已提交但待审计/清理修复的状态，或用事务内事实/outbox加独立恢复流程。存储完全不可用时不能承诺即时持久化，但恢复/重试必须可补齐且不会把未知标成成功。提供显式reconcile(oldAttemptId, trustedSource)或受控重试入口，安全验证已有密文所属/摘要后复用或使用新路径并保留关联，不能覆盖/删除既有vault。加原attempt terminal失败+进程式重开/重试、unknown→已提交/未提交、cleanup审计失败+新进程恢复以及同offline options重试测试；断言原记录可被持久解释、结果恰一次、无历史凭据或资源覆盖。不是要求生产业务接入，只是本次已要求的“重试持久对账”。

### R4-A03 — MEDIUM：新实现审计仍写旧attempt-07身份

定位 `inventory-audit.ts:7,23`。当前attempt08所有事件record固定`attempt:'attempt-07'`，目录仍为repair02-audit。目录共存本身可接受，但错误的implementation attempt会将attempt08活动归到旧实现，尤其此次又没有最终运行封存。不能用新随机attemptId替代归属字段准确性。

**最小修复：**在受信会话/实现上下文中提供正确attempt标识（不从不可信approval读），保留旧记录不重写；测试固定task/implementation attempt与当前标识对应。review不自行改常量。

## 3. R3-R01所有权保护静态结论

**原漏洞静态路径已修补；运行验收PENDING，正式不关闭。**

`inventory-offline.ts:29–36`保存真实parent路径与identity，wx+创建，nonce落盘后fsync/持有handle。:50–54读取held/path/parent状态，检查常规文件非symlink、ino/dev、size、mtime/ctime、精确owner nonce字节、parent身份及realpath，并在原handle仍开放时再次比路径/parent；:55仅通过后unlink。相比旧版同inode同size改写也删的路径，nonce相等条件现可直接阻断。:58–63关闭handle错误和cleanup审计错误都保留/降级，不再次误删文件。

新测试`inventory-repair03.test.ts:25–37`同size变更断言ino和size保持、path replacement、parent replacement、cleanup-audit故障，要求被替换文件留下、publication committed/degraded和DB no-op。输入错误+cleanup失败的旧repair02测试改为原NDJSON主错（:53），同时保留变更文件/CLEANUP_FAILED断言（:55），符合主错优先而非放宽为任意异常。

限制：最后check/unlink仍不是对抗恶意OS并发写者的原子删除，但代码:20–21明确单写者范围，本任务同样无并行写者，不因此扩大非目标阻断。Windows打开句柄rename/unlink行为尚未运行验证，不推测必然通过或失败。parent路径中合法链接可能保守拒绝清理，属安全失败；若需支持应在指定范围测试，不删除未知文件规避。没有执行这些测试、没有创建链接。

## 4. 唯一当轮审计证据审查

- 新PG测试:15–16,21–24为每case randomUUID并按文件名前缀取records(id)，精确断言本次started/terminal，避免历史同digest假阳性。新单元测试使用内存event数组/主错对象相等，设计有效但未执行。
- 旧repair02.test:16–19在beforeEach读priorAuditIds，:18排除全部历史ID，已修历史记录直接命中问题；但仍是“所有新ID+digest”搜索，不是精确本次调用ID。cleanup的:55只看新集合中任意CLEANUP_FAILED，在目录全suite并发时可能受其他case干扰。**R4-T01 LOW / 测试证据改进：**为旧case也显式传独立ID，并对cleanup建立关联ID后查本次事件，不能以其他新case的失败满足断言。此项不是伪造测试已通过的指控。
- 现在新测试只查items/openings/ledger三项counts，不替代旧21派生表零断言；新的release错误、持久恢复和真实offline重试均缺case。
- cleanup测试的seal seam为空函数，只用于确定性路径替换，不能称真实加密失败全链验证；原真实vault/资源测试保留，但新快照未通过完整回归。

## 5. 现有运行证据与明确未验证项

`reports/inventory-repair03-progress-01.md:18–26`明确NOT SEALED；与只读日志一致：
- `logs/inventory-repair03-initdb-1.txt:1–2,18–24`记录restricted token87/3及bootstrap拒绝；不是PG测试通过，不重试。
- `logs/inventory-repair03-python-independent-2.txt.utf8:15,25–43`资源symlink WinError1314，17方法中16通过1错误，不skip，不称Python17/17通过，不重试。
- typecheck-1.exit.txt为0，仅承认该次typecheck历史结果，不代表当前全套验证或封存；后续独立job typecheck0、Vitest fork EPERM零收集按progress:23与用户指令记录，不伪称单元通过。
- runner在initdb失败:20即抛错，未到:28写after；没有有效最终PG退出/stop/前后hash。seal脚本:8–11门控要求成功退出和指纹，未执行该脚本。不能拿attempt07的109/70指纹转移给这37文件。

本次review首尾静态hash只证明审查期间未漂移，不证明测试运行期间一致，也不是新的实施manifest。支持fixture全清单含历史和输出，只用于可复查快照，不能把坏fixture文件存在当测试通过。

## 6. 最小下一步与接受门禁

|正式项|静态状态|下一步|
|---|---|---|
|R3-A01 HIGH|PARTIAL / OPEN|修R4-A01/A02/A03；主错优先实现保留；增加release、持久关联恢复、同offline重试测试。|
|R3-R01 MEDIUM|静态修补已见，运行未验收|保留nonce/handle/path/parent校验；获有效授权和环境后执行指定同size/替换负测，不绕过当前拒绝。|
|S03/S06关联闭环|OPEN|待上述审计/清理运行接受，不以测试文件存在关闭。|
|既有L01/U01及其他已关闭项|本轮不重开旧finding，亦不宣称新快照回归已通过|历史0001–0006不变需保持；repository共用改动需完整防倒退验证。|
|G1及生产/业务接入|OPEN|本次不扩范围，不安装、不重跑。|

待A派发修复；当前没有有效workspace-write审批通道，不能借此任务重试受限initdb/fork/symlink、扩大权限、改策略或修ACL。只输出静态事实与最小要求，不自动继续实施。完成仅两份review产物并退出。
