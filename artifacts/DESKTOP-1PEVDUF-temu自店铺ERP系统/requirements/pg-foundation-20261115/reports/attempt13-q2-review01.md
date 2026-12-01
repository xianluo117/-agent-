# Q2 独立只读审查 attempt13-review01

- task: pgexec-20261116-q2；req: pg-foundation-20261115
- reviewer session: session-547f99ed-59d8-4763-bdc1-ba4feb847564
- cwd: D:\Code\temuproductanlay-pg-foundation-20261115
- branch: req/pg-foundation-20261115；HEAD: dd1ca17d55643718161143865fdda061a3645a30（仅基线）
- 静态结论：**REQUEST_CHANGES**（2项 medium）；整体运行验收：**NOT_ACCEPTED**。

## 范围与完整性
先检查技能目录及catalog，读取本地modal技能说明和README约定；本任务没有浏览器、ACL修复或确认弹窗变更，未调用不匹配技能。没有子agent；未执行测试、typecheck、构建、PG、业务服务、HTTP或浏览器。没有改源码、依赖、preset或策略。
全文读取批准计划、3份交付报告、10个本轮实现文件及6个脚本；相关认证、0001–0006 schema/view、导入JSON生产路径按关联内容核对。历史大manifest仅程序解析，不展开。

程序校验manifest SHA256为 `fc6fbd54f6eb0115c511249da196727519faf33dae2c1afbcea091383e3f69af`；实现集合49、delta集合10、继承39均一致；49实现文件、10 delta记录、6 support脚本、4 test日志的SHA256/bytes全部匹配。继承snapshot只有path/hash，无bytes字段；39 hash全部匹配（含0001–0006）。本轮3个已有入口仅增加6行，旧SQLite/Y2链未替换。
独立内存重建 `git diff --binary HEAD` + apps/packages untracked路径按Ordinal排序逐个 `git diff --no-index --binary -- /dev/null path`，实测fullDiff：`c111bdf6a9ba28d0769a3468a8c41d3eb3a11bf1705926508e014217c72519ae`。no-index exit1为预期差异。审查末再次逐hash/bytes校验零异常，direct/typecheck/build的before/after一致且与当前文件匹配。
校验工具初次尝试遇python未安装、宿主.NET缺少新API；兼容实现初次使用文化排序及误检查不存在的继承bytes字段，产生工具误报。纠正为Ordinal与继承hash校验后完整匹配；这些不是源码漂移、测试失败或sandbox绕过。未写校验脚本/patch/临时业务文件。

## 必须修复的findings

### Q2-R01 — medium — 两个独立请求共用busy/error，刷新提前结束并混淆错误
位置：`apps/web/src/pages/PgInventoryReviewPage.tsx:9–11,16–21`。
已选published批次时点击“重新读取”，revision同时触发批次列表与产品请求。二者分别setBusy(true)，任意一个finally就setBusy(false)，即使另一个仍pending，页面已恢复全部按钮且不表示详情仍在加载。失败也共享一个error；例如列表失败、产品仍pending时，按钮提前开放，用户切换批次将setError('')并重新加载产品，从而隐藏仍未恢复的列表失败。详情Card没有自己的loading。当前AbortController能取消依赖变更后的网络工作，但不是两个请求的聚合状态；then(setPage/setBatches)也没有请求身份校验，结果与selection仅靠effect清理时序关联，不能把这当已验无串页。
requiredFix：列表/详情分别维护loading/error及当前请求身份；整体busy取二者OR；所有成功/失败/finally提交前核对请求身份/abort状态；详情结果绑定org/batch/cursor，切换立即失效，分区显示加载和错误，不允许另一区请求清掉失败信息。
可验证验收：用可控延迟分别让列表先成功/失败、详情后完成以及反向顺序；只要任一当前请求pending仍显示相应加载；列表失败不被产品切换清除；快速批次/游标切换和卸载后晚到结果不能覆盖当前页。实际浏览器登录联调仍另行验收。

### Q2-R02 — medium — 预算超限后页面无缩小产品页的恢复路径
位置：`apps/web/src/api/pg-inventory-review.ts:9`；`apps/web/src/pages/PgInventoryReviewPage.tsx:9–11,15–16,31`；预算依据：`apps/server/src/pg-foundation/inventory-review-query.ts:62,69`。
服务端正确拒绝子树/响应超预算，但前端产品limit固定20，没有page-size选择或明确降页机制。若20个产品合计超过2MiB/子行预算而每个完整产品单独可返回，首页一直413，重读仍发相同limit=20；page为空导致产品导航也消失，管理员无法从该UI核对这些有效批次。批准计划允许缩小产品页而不是截断子树，当前纵向页面没有实现可用恢复路径。
requiredFix：允许1..50内选择更小产品页，或预算错误时提供明确“缩小页大小并回到产品首页”动作；limit变化必须清cursor，并把limit传给API。保持服务器完整子树和预算拒绝，不能偷偷截断或反复自动重试。
可验证验收：构造20产品组合超预算、limit1完整产品可返回的情形，页面能够恢复读取并逐页完整核对，无丢关系/数量重复；旧limit游标不得复用；单产品本身超预算时明确不可核对，不假称空数据。

## 静态可接受部分（不等于整个切片通过）
- 两个GET端点均真实requireAuthentication→requireAdministrator→handler；routes:18–19、middleware:28–59、index:57相互对应。正常未登录401、非admin403在config/pool之前；客户端不能传role、schema、连接或仓过滤。真实HTTP/session未验。
- config:5–19仅专用开关/URL/key；禁用/缺失503，无DATABASE_URL/PGHOST默认回退；lazy Pool在管理员配置及参数通过后构造；连接异常固定503，idle/cleanup仅固定诊断。部署专库归属/最小只读角色不是URL格式校验能证明的，仍须外部验收。
- query:6–10单client RR READ ONLY、LOCAL超时、COMMIT/ROLLBACK/release，cleanup不替换主错误；SQL值参数化且标识符固定；没有balance/current binding/currentVersion。
- SQL静态对照：batch组织/source_instance/fingerprint→source_snapshot，与0001:31–38、0003:2–7及import:126–127一致；opening三元run链与0002:7–18一致。manual_fields的target_id/entity/columns来自0005:28–33及0004 typed_map；product_code/spu/color_name/sort_order/size_name与import:18–23、typed值结构:10对应。relation.review确实由import:143–144存decision，identity.id/frozenColor与:13–14对应。未发现明确不存在列或错误JSON路径；这不证明实际PG SQL可执行、权限可用或view owner语义安全。
- 产品keyset limit+1，批次tuple keyset；按C稳定ID顺序；颜色signed int64 NULL LAST。text ID及前导零保留，NULL/空串保真，数量字符串不经Number。relations独立查询，完整父链验证，多关系不倍增opening；未知/不完整证据拒绝而不是0；不伪造frozen/direct状态。
- HMAC先验签后解析；产品游标绑定org/batch/snapshot/fingerprint/reviewHash/limit/默认仓/all-source-warehouses；子查询10001 sentinel及合计/2MiB预算明确错误，不静默截断。UI预算恢复缺失见R02。
- legacy详情422、rejected详情409；列表显式状态。独立admin菜单/路由与醒目冻结只读说明存在，无写/导出操作，旧Y2入口保留。新入口不调用PG迁移或导入，缺配置不连接。

## 证据与未验边界
已读取并核hash历史direct-2日志30组通过、typecheck-2 exit0；仅纯逻辑/静态证据。direct脚本逐个调用Express route layer，loader把getSession替换为合成session；使用真实middleware函数不等价真实cookie/session存储/HTTP登录。fakePool按调用次序返回手造Row，不验证PG解析、列/权限、RR执行或真实JSON解析。
历史build-1 exit1在esbuild spawn EPERM，bundle未验；本轮未重试。实际PG权限/SQL、并发一致性、故障/网络/超时、完整子树性能、真实登录与浏览器联调均未验。即使修复上述静态findings，也不能将纯逻辑通过升级为runtime acceptance。原G1与PG运行门禁不解除，不切链、不上线、不访问生产或Linux。

## 产物与停写
报告及结构化JSON、精确脱敏mirror-allowlist位于本需求目录；allowlist只允许本轮报告/JSON，不包含源码、patch、raw、数据库、env、凭据或历史宽目录。产物SHA256与bytes由最终metadata输出，allowlist不自引用自身hash。完成产物核验后停止写入；未commit/push/merge/deploy。
