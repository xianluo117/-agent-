# attempt13 Q2 测试与未验边界

## 已执行
|执行|exit|结论|
|---|---:|---|
|Node strip + assert direct-1|0|23组，保留原日志|
|Node strip + assert direct-2|0|自审补齐后30组|
|root npm.cmd run typecheck-1|0|首次静态检查（未用统一fingerprint runner）|
|root npm.cmd run typecheck-2|0|shared build + server noEmit + web tsc；统一runner前后哈希一致|
|npm.cmd run build -w @temu-analytics/web / build-1|1|正常首次构建，tsc后Vite加载config时esbuild spawn EPERM；bundle未验，未重试/绕过|

所有文件前缀 attempt13-q2；日志见本需求 logs/，每个执行单独 .exit。direct-2/typecheck-2/build-1 的 evidence/*before/after JSON 绑定继承39文件、实现文件、当时存在的本轮脚本（测试/loader/fixture/runner）。seal脚本在build运行阶段新增，是封存工具，不是测试执行依赖，最终manifest独立收录其hash；它不在较早测试前后清单内。

## 直接测试口径
直接执行源码 TS strip，不启动服务、不创建socket、不连接PG、不用Vitest fork。Node module hook只把本地.js源码映射到.ts，并对auth/middleware的session持久层getSession做依赖注入；requireAuthentication/requireAdministrator和真实Express Route layer均是原始实现。验证两个端点均真实guard，401/403先于config/PG；admin缺配置503；非法参数不建pool；PG错误字符串不进入响应。不能据此声称真实cookie/session存储/HTTP登录联调已验。

30组涵盖：text ID前导零/非数字/UTF8/非法代理拒绝，int64及signed极值、NULL/空串、完整父链、多关系只一份quantity、duplicate/missing opening、snapshot mismatch、投影缺失、重复item、unknown identity、direct color关系拒绝；候选参数白名单、游标签名和scope绑定、跨批次拒绝；缺省配置禁用和维护库/URL参数约束；单client事务命令、COMMIT/ROLLBACK/release、清理故障保主错；参数化keyset/limit+1、完整子树、分离关系、批次分页；未知/拒绝/legacy批次、预算拒绝、产品第二页anchor。

自审补强：拒绝重复item的多个cell、unknown带identity、direct挂color级，新增7组测试；不是抹去失败日志。直接测试和typecheck均未发生失败。构建失败原日志完整保留，没有修改preset/ExecutionPolicy/权限/全局配置。

## 必须另行验收（未验）
- 专属PG库/最小只读runtime role真实CONNECT/USAGE/SELECT和DML/DDL/raw/restricted拒绝；view owner权限语义。
- 真实SQL执行、RR同client快照、并发/故障/网络/timeout、跨组织/批次、实际COLLATE C与NULL/signed顺序，批次冻结及完整子树性能/资源边界。
- 真实登录HTTP401/403、管理员UI联调/禁用/分页/大整数显示；浏览器未打开。
- Vite产物及部署运行。服务Running不等于本项目配置就绪。

mock/DI不替代PG集成。无项目PG配置、apps/server/.env不存在按任务给定事实处理；本轮未读取未知凭据、未探测或连接现有PG服务。未重试历史initdb restricted token87/3、Vitest fork EPERM、symlink1314。没有生产访问、commit/push/merge/deploy。
