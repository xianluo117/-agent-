# attempt10-q1-review01 — 独立只读 Q1 审查

## 裁决
**PASS_Q1_PURE_LOGIC；整项 NOT_RUNTIME_ACCEPTED。** 未发现限定 Q1 1–7 的阻断运行逻辑缺陷；记录一项非阻断类型防误用弱点。G1、原运行门禁、生产适配、真实授权及接线未完成。本结论不接受 PG、权限、并发、故障或生产运行，不以 61 个纯逻辑断言冒充这些测试。

- requirement/task：pg-foundation-20261115 / pgexec-20261115-next。
- 主审真实 session：session-28ba4575-5fb7-4488-bf54-bf75c5f05754。
- host：DESKTOP-1PEVDUF；cwd：D:\Code\temuproductanlay-pg-foundation-20261115。
- branch：req/pg-foundation-20261115；HEAD：dd1ca17d55643718161143865fdda061a3645a30。
- 辅助只读静态复核 agent：f81d659f-ef96-4359-8fe0-48329bb564df；主审独立裁决。
- 当前技能 browser-skill / diagnose-windows-sandbox-acl 均不匹配，未加载。无项目 AGENTS.md，祖先 D:\AGENTS.md、D:\Code\AGENTS.md 不存在。读取 README、bootstrap-inventory、root/server package、base/server tsconfig 与 Q1 契约全文。严格 TS、ES2022、现有 Zod/node:crypto 路线未变。

## 保全核验
manifest 位于 artifacts/requirements/pg-foundation-20261115/evidence，而非仓库根 evidence；首次根路径查询不存在，随后定位正确路径，非 ACL 拒绝。

|证据|独立核验结果|
|---|---|
|manifest SHA256|b9640b927c2aaa9d8d45623a6ceb720dfd612096395cc02fd2e8aaf4120a638a|
|源码集合|39，Git HEAD changed + apps/packages untracked 精确相等|
|支持集合|275，scripts 及既定 fixture/python-tests 目录递归集合精确相等；symlink 比目标而非跟随|
|当前逐文件 hash/bytes|源码、支持、manifest 引用日志及前后指纹全部一致|
|旧38|与 attempt09 SHA256 及 inherited 保留副本原字节全部一致，含 migrations 0001–0006|
|唯一新增源码|apps/server/src/pg-foundation/inventory-query-dto.ts；6688 bytes；74f91fba5bd5a9a1f32d96f4c3111c1425c9fe602a6cfc6f24bf3a737f43e70a|
|完整 binary diff|423431 bytes；8a2ee4faced7e1a4bc50f4eb78cec6746ef2b314a9920d4d45811d0663aac86f|
|delta|6e34c9179504bbf9fbc17eeb0a41fdc3326003ec734c360caaa75936f8835cae|
|继承 full.patch|dfbff83cb1df559ee76fb9a712b6f22c2ae4a7167484ba8408ffc72ea4885c06|
|before/after|原字节 SHA 同为 ead46e6b1fe2686194f41b0677fd105d6cbd33af5633e40212bc733ece0e7721；各133713 bytes；与 manifest 快照一致|

完整 diff 不是只看 stat：独立按 git diff --binary HEAD 加排序后的每个未跟踪源码 git diff --no-index --binary /dev/null 重建，并与封存 full/delta 文件逐字节比较通过。no-index 新文件退出1是预期；LF→CRLF警告未改文件。仅将 Git 输出写临时目录，不执行实现者脚本。首次校验把旧 manifest 未提供的 bytes 当必填，产生38条假阳性；读取旧清单确认无 bytes 后按 hash 并比较 inherited 原字节，全部通过，不是源码漂移。首尾 manifest、39/275 与证据 hash 均保持；最终机器记录见同名 JSON。

## Q1 1–7 静态判定
以下行号均针对 apps/server/src/pg-foundation/inventory-query-dto.ts。

1. **canonical 十进制 int64/ID（4–6）**：限定非负十进制字符串，拒绝 Number/bigint、符号、空白、前导零、小数/指数/Unicode 数字；BigInt 比 MAX，ID 排除0。无 m 的 ECMAScript `$` 是这里的末尾约束，不采用其他语言正则的换行语义。无精度丢失转换。
2. **NULL、空串、三态冻结（7、15）**：必需 nullable text 保留空串/NULL；数量与 version 成对；direct iff identityId 非NULL；unknown/unbound 不推断解除冻结，frozen 独立布尔保留。
3. **发布与提交（16–20、65）**：published 必须 committed；committed 不推出 published；missing 无行；未发布数量/version 禁止有值；不静默清零，不把DTO当履约授权。
4. **父链与重复（34、54–56）**：全输入每层独立唯一ID，color→product、cell→color→product 校验在分页前完成，页外错误也不能隐藏。
5. **排序与分页（22、33、57–65）**：sort 后数值 BigInt ID，产品分页且完整子树；唯一canonical ID消除同层排序平局；空末页无游标；不改原输入。
6. **游标（31、36–60）**：key 必填服务端 Buffer>=32字节并复制，没有默认硬编码密钥；4096长度上限、base64url规范、v=1严格schema、MAC长度先验后 timingSafeEqual、先验MAC后JSON；绑定 scope/snapshot/sort/limit，anchor 必须存在。测试固定key仅合成fixture，不是实现默认。无业务TTL：有效性限于每次重新提供服务端context、同不可变snapshot及查询元组、同密钥；轮换key使旧cursor失效。契约18–20明确immutable snapshot与轮换；不能声称具备时间过期、撤销或数据库一致性保障。此策略符合本次允许的边界，不擅加TTL。
7. **白名单（12–16、65）**：各层独立Zod object strip后才展开输出，不复制原raw或嵌套未知字段；已定义text只接受string/null，不接受嵌套对象。请求strict不接受客户端scope。授权factory仅契约，非鉴权，见下。

## Finding Q1-R01 — LOW / 非阻断：Trusted 类型不阻止结构性误用
- 位置：inventory-query-dto.ts:29–30、50–51；原测试 scripts/attempt10-q1-direct.mjs:24。
- `TrustedInventoryContext` 是结构类型 `Readonly<{scope:string;snapshotId:string}>`；普通同形对象或 `{...auth}` 在类型层可以传入，无需 cast。因此不能宣称编译期强制服务端来源；mjs 测试与现有 root typecheck 也没有验证这种类型拒绝。
- 运行时 WeakSet 会拒绝普通对象、clone、序列化重建及另一模块实例对象；冻结且字段为primitive可防已登记对象改scope。当前不是已证实的授权绕过，故不阻断Q1纯逻辑PASS。
- 最小建议修复（后续授权，不在本轮改实现）：增加模块私有 unique-symbol brand，仅factory返回品牌类型；保留WeakSet和冻结。品牌不能替代真实身份/权限校验。
- 接受测试：类型fixture对普通对象与spread对象使用 `@ts-expect-error`（注意spread品牌传播，应设计品牌类型/工厂API确保所声明防护确实成立），factory返回值正例可用；运行负例继续拒绝未登记对象。若仅采用symbol brand无法防spread的类型传播，则明确声明只防普通结构对象，spread仍由WeakSet拒绝，不夸大类型保证。

工厂公开且输入unknown，任何进程内调用方都能登记合法scope；WeakSet仅证明同模块factory对象，不证明主体、权限、时效、撤销，也不绑定mapper/key。契约15已明确禁止request.body直送factory。真实adapter必须从已验证策略决策建立context；未来权限负测/接线审查仍为硬门禁，当前不能说“已鉴权”。

## 原始证据、测试独立性与未穷尽项
完整阅读源模块、3脚本（direct/run/evidence）、契约35行、交付报告及原始 direct/typecheck/exit 日志。
- direct日志62行，61 PASS且汇总61/0；2084 bytes，SHA b31c0d69ff648c627bcbf6e568c7afd9c0552fca4b14a1d7fdb506c89afbe869；exit文本0。
- root typecheck日志显示 shared build→server noEmit→web；377 bytes，SHA 5ec2255cd0dae2dda691c85c44c07973ea3a859a5d6d1ef14ac70457daa4ad08；exit文本0。
- 本轮没有运行测试/typecheck。上述只是实现者封存记录，经hash核实，不是本轮61次执行。
- direct:10–22 的主要预期值为独立字面量/数组，不用mapper构造业务期望。:11用先前结果做重排不变性比较，是补充变形测试，不是全部oracle。:27–28从游标修改payload并用合成server key重签，可穿过MAC验证而测试schema负例；:30–31另有篡改及错误key负例，并非仅MAC失败自证。
- 未穷尽：颜色/单元格同sort数值ID tie、子数组重排、颜色层嵌套raw显式注入、双NULL输出、有效MAC坏JSON/非canonical编码、完全独立已知MAC向量、数组/文本上限。这些是覆盖局限，静态路径已处理，未据此虚构实际失败或无限扩展范围。
- run脚本以文件stdio收集退出；evidence脚本支持清单包含历史fixtures，不等于61测试全部使用了这些输入。其seal依赖退出文件；不将它等同独立运行证明。

## 操作与镜像边界
未改实现、旧38、迁移或支持文件；未测试、PG、权限、Bypass、commit、安装或接线。仅生成本报告、同名JSON、精确mirror allowlist；无外传。allowlist仅包含本次两份脱敏审查产物，排除源码、patch、原日志、fixtures、数据库、凭据和秘密。allowlist自身哈希在最终回执提供，避免自包含哈希悖论。
