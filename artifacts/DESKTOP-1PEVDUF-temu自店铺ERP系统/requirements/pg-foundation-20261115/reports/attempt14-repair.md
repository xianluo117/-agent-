# attempt14 单写者 Q2-R01/R02 修复交付

状态：REPAIR_IMPLEMENTED_PENDING_INDEPENDENT_REVIEW_NOT_RUNTIME_ACCEPTED。完成自审后停止源码写入，待独立review，不自封整体PASS。

## 基线与范围
cwd D:\Code\temuproductanlay-pg-foundation-20261115；branch req/pg-foundation-20261115；HEAD dd1ca17d55643718161143865fdda061a3645a30仅基线。session见本轮process-check和manifest（从DSH_SESSION_ID取得）。用户确认reviewer已停止，一次进程候选检查0；未借用旧writer lock，无子agent。
已检查AGENTS（无）和技能目录/catalog，读取本地modal技能适用说明，本轮不涉及弹窗/浏览器/ACL操作。沿用已读README工程约定。完整读取attempt13-q2-review01报告与JSON。
独立核attempt13 manifest hash fc6fbd54f6eb0115c511249da196727519faf33dae2c1afbcea091383e3f69af、49实现文件、support及测试日志；重建原始fullDiff c111bdf6a9ba28d0769a3468a8c41d3eb3a11bf1705926508e014217c72519ae一致。保全于evidence/attempt14-inherited，包含源码/patch，仅B本地，不镜像。

仅修改2个UI文件，新增1个纯状态模块：
- apps/web/src/pages/PgInventoryReviewPage.tsx
- apps/web/src/api/pg-inventory-review.ts
- apps/web/src/pages/pg-inventory-review-state.ts
认证/SQL/config/import/shared/迁移/SQLite和旧Y2完全不改；API路径和guard链沿用attempt13。

## R01 对应修复
列表、详情各自Resource保存loading/error/data/key及独立AbortController身份。整体busy严格OR。success/catch/finally每次提交都检查active、ticket同一性、signal非aborted、resource key相等。产品key绑定org/batch/cursor/limit，select/setCursor/setLimit动作同步abort旧ticket并清空产品数据，不等React effect清理才失效。卸载stop使所有ticket失效；start支持effect replay重新加载。页面useSyncExternalStore订阅实际被测试的纯状态模块，两个Card独立loading、分区Alert；产品操作不清列表失败。

## R02 对应修复
始终可见的产品页大小Select（1..50），默认20；改变limit同步清cursor并读取首页，API传所选limit。PAGE_BUDGET_EXCEEDED且limit>1提供显式“缩小为每页1个产品并回到首页”，不自动重试。limit1仍失败明确“单个完整产品已超过预算，当前无法核对；不是空库存”。产品data为null时不显示空页成功。服务端完整子树/预算拒绝不变，UI不截断关系或数量。

## 测试与证据
- `node --experimental-strip-types .../scripts/attempt14-direct.mjs`：exit0，15组受控Promise测试。
- `npm.cmd run typecheck`：exit0，既有root shared build + server noEmit + web tsc。
- 前后绑定：evidence/attempt14-{direct,typecheck}-{before,after}.json；实现50文件与本轮全部3个脚本（fixture内嵌direct源码）hash前后一致。原始输出/exit见logs/attempt14-{direct,typecheck}.{txt,exit}。没有失败重试或覆盖历史日志。

受控测试涵盖两种完成顺序×四种失败组合；当前任一pending保持busy、独立loading/error；列表失败跨selection/cursor保存；快速切批次/游标、晚到success/failure/finally、卸载、effect重启；合成limit20预算错误后显式limit1清旧cursor并完整返回/翻页；单产品超预算保留错误无自动重试；API实际URL参数limit/cursor。
预算错误使用受控reject模拟，完整树含大整数数量与2关系，两页deepEqual验证不加工/截断；本轮不重新证明真实服务端20产品预算触发、PG或浏览器联调。真实PG预算/权限/SQL/隔离及HTTP/session/UI浏览器依旧未验。当前验收是直接状态逻辑与静态类型证据，不提升运行验收。

自审核对Page实际接线、独立Card/Alert、busy OR、同步失效和limit清cursor。保持冻结只读标识、无写/导出按钮。历史build因EPERM未验，本轮没有build/fork/initdb/symlink重试；无policy/global变更、生产、commit/push/deploy。

## 封存与规划
- evidence/attempt14-manifest.json：50实现per-file、3 delta、3 support及测试exit/hash；fullDiff和deltaDiff。
- evidence/attempt14-{full,delta}-local-only.patch：full沿用原始tracked +排序untracked no-index方法；delta对attempt14-inherited快照；仅本地。
- evidence/attempt14-mirror-allowlist.json：精确脱敏报告/日志/哈希证据allowlist，不含源码patch/raw/数据库/env/凭据；未传输。
- reports/attempt14-linux-readonly-plan.md：B→Linux PLAN ONLY。列明B独立认证、host-key可信核验、网络/窗口、只读allowlist需用户确认；不复制/转发A私钥，不访问C或改变账号/authorized_keys，不安装dsh。没有SSH连接，不阻塞UI修复。
