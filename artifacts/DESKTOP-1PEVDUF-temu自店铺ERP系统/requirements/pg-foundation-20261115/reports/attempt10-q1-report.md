# Q1 PURE LOGIC VALIDATED / NOT_RUNTIME_ACCEPTED — attempt10-q1交付

Session session-a9582a73-9242-46a8-8bba-4121b36221c4；cwd D:\Code\temuproductanlay-pg-foundation-20261115；requirement pg-foundation-20261115；task pgexec-20261115-next；attempt10-q1。
Branch req/pg-foundation-20261115；HEAD dd1ca17d55643718161143865fdda061a3645a30仅基线，未提交实现。

## 串行保全
lead授权后继承38文件逐hash及完整diff dfbff83cb1df559ee76fb9a712b6f22c2ae4a7167484ba8408ffc72ea4885c06独立重建一致。B本地evidence/attempt10-q1-inherited保留38源码、原manifest、恢复报告及full.patch；writer记录evidence/attempt10-q1-writer.json。没有另启Agent。技能目录已检查，现有browser/ACL不匹配，无AGENTS.md；项目package/tsconfig约定已读。没有调用dsh help或扩大权限。

## 最小实现与自审
新增唯一实现源码apps/server/src/pg-foundation/inventory-query-dto.ts。旧38文件和0001–0006原字节不变。新增3个支持脚本attempt10-q1-direct.mjs/run.mjs/evidence.mjs及契约/报告/证据，不改依赖或技术选型。
- 严格canonical int64字符串与positive ID；显式保留NULL/空串/三态/冻结与独立publication/commit。
- 先全量父链/重复键校验，再稳定product排序分页，按sort+数值ID稳定构造子树；不修改输入。
- 解析不可信请求/游标，白名单剔除输入多余字段；游标版本/sort/scope/snapshot/limit/anchor严格验证，HMAC防篡改，不把游标当鉴权。
- context受信来源工厂只用于服务端adapter，WeakSet与冻结拒绝伪普通对象；明确工厂不是认证器，不允许把client body传入。真实共享scope/主体/单位决策仍未定，测试只用合成事实。
- 没有数据库、文件、网络、自动SQLite入口或路由连接；仅Zod/node:crypto。server key闭包复制，不输出。

自审检查：错误子行即便不在本页仍拒绝；同sort通过数值ID打破平局；页末/空页无游标；版本、页大小和snapshot也绑定；未知关联不偷偷启用；committed不变成published；旧38未变。无发现需要改旧实现的路径。
明确限制：WeakSet不能替代服务端身份验证；snapshotId不可变语义由上游保证；产品整树分页仍可能较大但有总行限额，未作SQL性能/网络字节基准；HMAC认证不加密标识，真实可见性需安全接线审查；数值entityId不适用于任意业务字符串ID，未来adapter不得强转。测试不是这些集成保证。

## 实测（非Vitest）
Node v26.13.1，公开features.typescript=strip；先直接stripTypeScriptTypes确认擦除语义（experimental warning如实观察，不安装/改环境）。mjs在同一Node直接import独立erasable ts，node:assert执行61个具名纯逻辑case，无Vitest/fork worker。
命令：node artifacts/requirements/pg-foundation-20261115/scripts/attempt10-q1-run.mjs 1。
后台job pwsh-df369e5795e84436已完成收集exit0。
- logs/attempt10-q1-direct-1.txt：61 passed / 0 failed，exit文件0。
- logs/attempt10-q1-typecheck-1.txt：root shared build→server noEmit→web，exit文件0。
- evidence/attempt10-q1-before-1.json、after-1.json：39源码+275支持项完全一致。支持清单包括所有scripts与历史fixture/python-tests输出，不冒称全部是当前测试使用输入。当前直接test fixture为脚本内合成对象，其脚本纳入指纹。
所有输出日志是原stdout/stderr文件stdio；没有出现直接路径EPERM，没有改方式规避被拒操作。未运行PG/Python/symlink/旧目录Vitest/G1，未运行被拒fork。

## 接受口径和交付
Q1阶段可提交独立审查，未自称review PASS；仅纯逻辑测试与typecheck通过。原R4/PG/权限/并发/故障门禁与G1历史15继续OPEN。生产源适配、业务接入、真实scope/unit/权限与整体运行验收未完成。
full/delta/per-file与前后指纹/log摘要在evidence/attempt10-q1-manifest.json；delta仅新增源码，旧38保持。完整本地patch不镜像。精确镜像白名单evidence/attempt10-q1-mirror-allowlist.json带绝对源路径/SHA256/字节，仅脱敏报告/manifest，不包含源码内容/patch/raw/库/秘密。未实际外传。
无commit/push/merge/deploy/生产、Bypass、权限/preset/全局环境变更。封存后停止写入，后续独立只读review。
