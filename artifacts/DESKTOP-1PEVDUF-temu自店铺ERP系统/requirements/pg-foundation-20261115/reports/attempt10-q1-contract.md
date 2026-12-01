# Q1 只读库存DTO契约与验收矩阵 — NOT_RUNTIME_ACCEPTED

## 范围和边界
attempt10-q1仅新增独立inventory-query-dto.ts、直接Node assert runner与证据脚本。不接DB/SQLite入口/路由，无生产查询，无技术选型变更。使用现有Zod与node:crypto。函数只解析内存快照/请求、纯映射与HMAC游标，不访问文件/网络/DB。旧38文件与0001–0006冻结。

## 类型契约
- 数量与version：仅canonical十进制字符串0..9223372036854775807，非负int64；拒绝Number/bigint输入、符号、空白、小数、科学计数、前导零、Unicode数字。ID为1..MAX，0/前导零拒绝，不做宽松Number转换。现有业务非数字身份ID不能直接套用此契约；Q1的entityId专指未来人工层级/内部行ID，任何适配另需显式设计。
- product{id,sort,name} → color{id,productId,sort,name} → cell{id,colorId,sort,label,quantity,version,association,identityId,frozen}。sort是输入显式非负int32数值，不强转。每层按sort升序，再以ID的BigInt数值升序；同sort可重复，同层ID不得重复。
- 名称/label保留NULL与空串，禁止缺失。quantity/version须同时NULL或同时有值；NULL表示未具备可信库存值，不替换成0。
- association为unknown/unbound/direct。direct须显式identityId，unknown/unbound须NULL；frozen独立保留，不能由NULL推断解绑或解除冻结。不能凭DTO让unknown可履约。
- publication为missing/unpublished/rejected/published，commit单独为committed/rolled-back/unknown/not-started。committed可对应拒绝或未发布，不能自动改published；published要求confirmed committed。missing无层级行；非published不输出库存数量/version，含量输入拒绝而非静默清零。此处missing允许保留提交观测字段，不把其解释成发布事实。
- scope/snapshotId是1..128 ASCII标识token，字符范围字母数字点下划线冒号横杠。快照输入的额外字段按白名单丢弃；产品/颜色/cell均独立strip，不能转出secret/raw/URL等未定义字段。请求及受信context结构严格拒绝额外字段。

## 授权来源契约
trustedInventoryContext(serverDecision)仅供未来服务端授权adapter在真实策略决策后调用，创建冻结且WeakSet登记的上下文。map拒绝伪造普通对象，快照scope/snapshotId必须匹配。工厂不是鉴权器，不能从request.body构造，不验证主体真实性、不自定真实共享scope。客户端request仅允许limit/sort/cursor，不接受自报scope或角色。模块调用者若违约将不可信body送工厂仍能建立context，Q1不能解决此集成错误；未来接线须明确主体、组织店铺授权及负测。测试scope均synthetic显式事实。

## 分页游标
仅按product分页，每页包含该产品完整颜色/cell树；limit为1..100整数，sort固定product-order-id-v1。空结果nextCursor=NULL，末页NULL。游标payload严格v=1、sort、scope、snapshotId、limit、after[sort,id]，以服务端>=32字节密钥HMAC-SHA256认证；base64url规范校验、长度<=4096、MAC恒时比较后才解析不可信JSON/结构。错误版本/额外字段/排序/范围/页大小/不存在anchor均拒绝，不重置首页掩盖错误。HMAC不加密，cursor只含非秘密标识；真实token是否可对客户端暴露需未来安全审查。

snapshotId必须由上游保证代表不变版本；Q1不能证明DB快照一致性。若调用者同snapshotId更改数据，跨页一致性无法保证，必须换snapshotId。密钥由服务器提供，不进入DTO/文档/日志，不是客户端凭据；密钥轮换使旧游标失效。游标不是授权令牌，每次仍需服务端context。

## 有界性与层级
product<=10000/color<=20000/cell<=50000、text<=4096；全输入先检查重复键/父链，即便错误行不在当前页也拒绝。cell通过color再到product，不允许孤儿链。按整产品分页可能包含较多子行，但受上述总行限额约束；未来网络响应字节上限/性能基准不是Q1运行接受。

## 验收矩阵与证据口径
|项目|直接纯逻辑断言|
|---|---|
|数量/ID边界|0/MAX/溢出、Number/bigint/NULL、符号/前导零/空白/Unicode/指数/小数|
|原值与状态|NULL/空串、unknown/unbound/direct、冻结、quantity/version配对、missing/rejected/unpublished、committed非published|
|层级|错color父、错cell父、各层重复ID、数值ID tie排序、输入不变|
|分页|空页/首末页、稳定输入重排、limit边界/类型、固定sort|
|游标|版本/排序/scope/snapshot/limit篡改、MAC错误、格式/长度、缺anchor、非canonical ID、额外字段|
|保密与授权|层级白名单剔除秘密、拒绝客户端scope、伪context、scope不匹配、工厂冻结、key大小/复制|

直接Node v26.13.1的features.typescript=strip已确认，使用.mjs直接import erasable .ts（不调用tsx/Vitest、无fork worker）。root typecheck使用既有npm.cmd文件stdio。具体计数/exit见阶段报告。纯逻辑测试不替代PG、并发/故障、权限集成、真实源闭包与完整运行回归。G1与原R4运行门禁未解除。后续独立review裁决，不自称产品/生产验收。
