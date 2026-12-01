# attempt13 Q2 冻结核对契约

状态：实现待 A 独立 review；不声明整体 PASS / runtime accepted。

## 路由与边界
- GET `/api/admin/pg-inventory-review/batches?limit=20&cursor=...`
- GET `/api/admin/pg-inventory-review/products?org=...&batch=...&limit=20&cursor=...`
- 两端点各自挂真实 `requireAuthentication → requireAdministrator → reviewHandler → 配置 → 参数校验 → lazy Pool → 查询`。
- 页面 `/admin/pg-inventory-review`；仅 admin 菜单和页面入口，服务端 guard 不依赖菜单。
- 未登录 401，非管理员 403，均不执行配置/PG。禁用 503 FEATURE_DISABLED；启用但缺参数 503 CONFIG_MISSING；非法配置 503 CONFIG_INVALID。未知 PG 异常固定 503 DATABASE_UNAVAILABLE，不输出原错误/连接串。响应 no-store。
- 仅服务端专属项目数据库配置；候选参数不接受连接、schema、role、scope、SQL、warehouse。管理员全部可见仅指这个项目配置的库。部署操作者须确认专库及只读角色，应用不能自动证明连接串属于哪个项目。

## 配置
- `PG_INVENTORY_REVIEW_ENABLED`：严格 `true` 才开启，缺省关闭。
- `PG_INVENTORY_REVIEW_DATABASE_URL`：独立 PostgreSQL URL，显式 host/user/password/database；拒绝维护库 postgres/template0/template1、URL query/hash；不读取 PGHOST/DATABASE_URL 等回退。
- `PG_INVENTORY_REVIEW_CURSOR_KEY`：至少 32 UTF8 字节，部署时使用高熵 secret。
- `PG_INVENTORY_REVIEW_DEFAULT_WAREHOUSE`：缺省 `default`；只是新无分仓导入约定与游标语义，不创建仓、不 UPDATE/COALESCE 历史 opening 仓键。
- 模块加载不构造 Pool，不连库、不自动迁移。首次已授权且配置完整、参数有效的请求才构造 Pool；连接/语句/锁超时分别 3s/5s/1s，Pool max 3。

## DTO / SQL
独立 shared `pg-inventory-review.ts`，旧 Q1 不强转复用。ID 非空 UTF8 text <=512 bytes，拒绝 NUL/孤立 surrogate，不 trim、parseInt 或归一化。数量 0..int64 max canonical 字符串；sort 为 signed int64 或 NULL，保留 type。字段缺失不是 NULL，报 EVIDENCE_INCOMPLETE。货号、SPU、颜色、尺码逐字段保留空串/NULL；来自既有脱敏 manual_fields view，URL-bearing 文本仍遵守旧 view 脱敏，不能声称返回受限原文。原产品无名称字段，不伪造 name。

每请求一个 client：RR READ ONLY → LOCAL 超时 → 白名单 SELECT → COMMIT；失败 ROLLBACK，finally release；清理故障固定诊断，不替换主错误。SQL 使用固定 foundation 名称与参数，产品按 scope 内 ID COLLATE C keyset limit+1，批次按 org/id tuple keyset。limit 1..50 默认20。子级独立 SELECT，不 JOIN 关系重复数量；完整 products→colors→cells、SPU links、颜色/格多关系。opening 按 org/item/snapshot 与 migration_run 三元链验证，单格必须唯一 opening；历史仓原样返回。没有 current balance/current binding/currentVersion。

每子查询 10001 sentinel，单类>10000或合计>20000报413 PAGE_BUDGET_EXCEEDED；组装JSON>2MiB同样失败，不返回残缺树。可缩小产品页；单产品过大仍拒绝。HMAC SHA256 游标先验签后解析，绑定版本/冻结模式/排序/org/batch/snapshot/fingerprint/reviewHash/limit/默认仓及all-source-warehouses。C 字节序与 Buffer UTF8 比较一致，颜色 sort ASC NULL LAST，再 ID；产品/格按 ID。

rejected 批次列表只状态摘要，无伪造时间/库存；详情409。legacy 无现代证据详情422；未知批次404。published不表示所有审计健康。关系保留 direct/unbound/unknown、identity text、frozenColor 的 boolean/null；不读取 catalog 的当前绑定。SQL只从 relation.review提取两个白名单标量，不 SELECT/返回整个 review，也不访问 restricted packet/review 表。

## 保持不变
0001–0006、旧Q1及继承39文件不改；没有0007。旧 Y2、SQLite 默认写链不切；新增功能没有编辑、导入、导出、扣减按钮或写端点。生产未访问；PG18.7 Running 不是本项目就绪证据。
