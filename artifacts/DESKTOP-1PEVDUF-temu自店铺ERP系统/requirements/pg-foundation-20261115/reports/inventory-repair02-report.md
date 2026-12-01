# inventory-repair02 / attempt-07 修复实施与自审

范围仅正式R2-A01/L01/R01/U01，不扩生产、通用schema或订单采购。31文件继承diff a492a341f021a66cf512b02fb1859a02adf16fd24133eac3bb0a6e62caf725d4已逐字节复算，review-02报告/JSON及源码保全到inventory-repair02-inherited。HEAD仍dd1ca17d55643718161143865fdda061a3645a30，无Git提交。无Agent/长期goal，无安装/G1重试，无生产访问。

执行只用现有Node/Python/PG CLI；不使用ExecutionPolicy Bypass/Set-ExecutionPolicy，不运行或读取ps1执行。本轮只读策略全Undefined，无历史基线，不推断历史从未变。

## 修复
- A01：受信常量task/attempt的文件级独立审计，开始/终态各独占文件并fsync；输入仅SHA256，错误仅固定枚举或SQLSTATE，不写任意JSON/错误message。publication包装覆盖parse/approval/digest/改源和数据库事务故障，offline包装覆盖提取/传输/vault失败，审计不依赖库存事务或approval授权org。
- L01：lifecycle pk/id、NULL/type及必要身份非空；manual SKU/color父链、spec SKU/SKC交叉、SKC祖先SPU/shop与审核身份、原id/code一致性。不同SPU可合法共享同一manual cell，不将全部spec硬绑首个SPU。七份实际commit且ro复核SQLite fixture。
- R01：提取器stdout有界内存传输，磁盘transport独占创建仅含随机所有权标记，不含NDJSON。spawn生命周期位于try/finally；非零/timeout部分stdout加密留B，解析/vault失败清理标记。清理核inode/dev/size且独立记录成功/失败，不删预先存在文件。真实父目录边界仍验证。此方案不依赖Windows明文目录ACL：临时NDJSON不落盘。
- U01：新增独立真实非空0003 published/rejected/raw/人工三层/关系/map及关联账本升级测试；0004前指定22012失败、成功后填非空attempt/typed，再0005指定22012失败与成功。检查全旧列、权限、view/function/schema回滚、raw/attempt/provenance UPDATE/DELETE不可变、幂等。新增0006只显式标识legacy-0003-restricted-raw，不回填虚构投影。历史0001–0005原字节不变。

## 四项正式finding接受矩阵
|Finding|指定证据|自审状态|
|---|---|---|
|R2-A01|invalid packet/approval要求ZodError且独立INPUT_SCHEMA；digest要求INPUT_DIGEST；P0002要求DATABASE_P0002且21派生表零；改审核独立CHANGED_INPUT；语义拒绝独立SEMANTIC_REJECTION；日志不含秘密|修复提交复审|
|R2-L01|实际commit同SPU错SKC/跨SPU/跨shop/raw身份错值分别指定拒绝；原100/900重抓与双SPU同cell合法direct正例；pk/id及NULL类型负例|修复提交复审|
|R2-R01|真实子进程部分stdout后exit7/timeout；错误NDJSON、vault失败、既有路径、link/overlap、ownership变化；无明文NDJSON文件，partial仅密文；错误actor/key保留既有测试；清理失败独立CLEANUP_FAILED|修复提交复审|
|R2-U01|非空0003人工published/rejected/raw/map/关联ledger；0004前22012、0004非空后0005前22012；全旧列/view/function/权限/trigger恢复，成功重跑幂等；0006显式legacy状态|修复提交复审|

## 防倒退矩阵
B01固定真实DDL注册、B02重复PK ordinal、B03双身份唯一键、B04原列规范化、B05完整受限PNG、B06先stat有界读取、S01颜色冻结/明确解绑、S02typed目标/字段投影、S05分层BigInt：保留原接受测试全目录重跑。C01历史偏差不抹除，当前纠正继续有效。S03/S04/S06关联的四项修复提交独立复审，不自封review PASS。G1仍OPEN。

## 证据口径与限制
独立attempt日志只存摘要，不复制任意输入原文或SQL错误详情；业务raw继续在受限数据库事务内保全，数据库发布故障后仍有独立开始/失败摘要。审计目录本身无秘密，不把来自approval的org作为可信审计授权。输出清理失败可留下已变更的非秘密所有权标记，明确CLEANUP_FAILED且不得删除身份不符文件；NDJSON从未写入该路径，部分stdout只存内存/密文。原显式授权legacy_reader在升级后仍可审计旧raw，PUBLIC和普通新role不获受限schema权限，不能宣称撤销了所有历史显式grant。

U01捕获旧表原值时JSONB依据数据库语义逐列比较，不声称恢复原JSONB源字节序列化；raw内部文本/类型值和主键/映射/账本保持。0006仅状态视图，旧0003 raw未伪称已回填typed/provenance。

## 测试证据规则
runner每轮测试前后记录全部tracked修改、apps/packages untracked源码及固定源fixture和生成器hash；任一变化则fingerprint exit1，该轮不得作为验收。测试期间不改源码/fixture。每轮新inventory-repair02-pgdata-N，127.0.0.1:55469事前空闲，finally仅停精确任务PGDATA；完成轮次job均收集，round4中断例外见恢复报告。round1：Python0、PG0、stop0、指纹0，typecheck2（结构Row/Node Buffer类型已修复）；round2全部0、106测试通过。round3：Python/typecheck/stop/指纹均0，PG1；新增NULL负例错误修改了数组第一条SKC行，因额外sku_id列先触发whitelist，不是目标NULL类型拒绝。修正为按table定位SKU行，保留原失败日志并全矩阵重跑，未放宽指定错误断言。round4额度中断：仅Python17及typecheck exit0；PG只有26项已打印通过，无PG exit/after/stop文件，不作为最终验收；残留PID文件原样保全，恢复盘点见inventory-repair02-recovery-01.md。A批准继续后使用全新pgdata-5重跑，不补造round4证据。最终round5完整109/109、Python17/17、root typecheck0、stop0、fingerprint0；前后70条逐字节一致，详inventory-repair02-tests.md。当前四项实现自审完成，状态sealed-awaiting-independent-review，不自称review PASS。

仅脱敏报告/日志/manifest精确白名单可传A；源码/patch/raw/SQLite/PGDATA/受限审计原证据全部留B。不递归镜像evidence。
