# 验证记录（功能与真实双程序隔离闭环已完成）
requirement_id=temu-product-integration-20261117 / task_id=catalog-temu-20261117 / attempt-01

## 已通过
- 模块导入：任务venv成功import selection_pipeline.temu_service。
- 原服务保全：对比上轮SOURCE-HASHES的17项；catalog_service只在内存逆转本轮3处增量接入，其余直接计算；全部与上轮哈希一致。未写回/覆盖上轮文件。
- 现有test_service_pg_live_harness：12/12离线单元测试通过。首条`-m unittest ... 2>&1`因PowerShell NativeCommandError将stderr测试进度包装成工具exit1，未忽略；改显式stdout TextTestRunner复核exit0，见legacy-unit-confirmed.log。它们是已有单元回归，不是新增边界专项。

- 合并单元：19项新增Temu+12项既有回归，31/31通过，exit0，见unit-tests.log。

## 首次真实PG运行（业务通过，整轮清理验收失败后复查已关闭）
命令：`python -B tools/temu_pg_live.py --execute --run-id acceptance-01`（任务venv）。33项业务检查全部通过，PG63903/HTTP63909，新目录`.temu-pg-20261117-normal-acceptance-01`，数据库最终2条Temu生成记录、4条产品快照、1条旧生图结果。首次HTTP终止后端口立即检查发生短暂关闭竞态，整轮exit2及cleanup_failed保留。随后实查HTTP PID18316/端口63909和PG PID17140/端口63903均关闭，无额外终止命令。脚本将采用既有harness同样有界等待端口关闭，再以新目录重跑。不能把该轮当完整绿灯。

## 全新目录重跑：完整通过
`python -B tools/temu_pg_live.py --execute --run-id acceptance-02`（任务venv），exit0。
- PG端口64068、HTTP64072；创建隔离baseline并Alembic迁移到0006，未碰5432。
- 33/33：真实catalog导入和activation；无凭据401/只读权限403；201接收一批两产品；同键同JSON重排200且同record_id/不增行；冲突409不覆盖；GET完整对象/数组/Unicode/小数数据；draft/null平台ID；跨租户不泄漏；已关联原产品仅显示显式关联明细。
- 新键新生成201，独立record_id，旧版/新版均完整可查；原产品列出两版。最终2 records/4 snapshots。
- 原catalog.generation-result/1注册task、接收201、重放200、产品查询及1条结果计数通过；Temu计数不受影响。
- HTTP PID18192/PG PID5184关闭、两个端口关闭，all files retained。见normal-acceptance-02/live-result.json。

## 真实两程序隔离HTTP闭环：通过
发送方获准CONTRACT报告：`node --test scripts/verification/temu_sync.test.js`，TEMU_TEST_RECEIVER_URL=http://127.0.0.1:18765，2/2通过，job pwsh-37a25b021460464a exit0。挂载真实exportHandler/同步router/异步service+worker，真实Python写出Excel ZIP，任务独立SQLite/合成模板；不是手造sender payload。
- 旧工作台真实HTTP生成→未配置pending；同内容同本地生成ID；不可达loopback地址下生成更新Excel→新ID/pending；关闭重开SQLite两记录保留；恢复接收地址后经发方HTTP补传入口两条synced。
- 发送方逐条GET完整data深比较相等、重放200/reused且同record_id；草稿/null平台ID正确。
- 异步路径在第二测试真实生成/保存/下载/pending通过，但未向选品发送第三条记录；不宣称该路径已跨端发送验证。
- 选品lead独立通过HTTP GET/POST重放这两条实际autoexcel记录，均200且同record_id，实际generated.rows各5行、Excel元数据SHA256/字节数有效，source_product=null、draft/null平台ID。见cross-query-verification.json，未读对方源码/DB。
- 独立PG64115最终2 records/2 snapshots，包含发送方及lead重放后仍不重复；见cross-cross-01/live-result.json。跨端HTTP18765/PID7856、PG PID20096均由本任务STOP触发finally关闭，exit0，保留文件。

## 证据边界
选品接收/查询/重放/PG计数/清理由lead亲自验证。发方真实Excel成功、SQLite重开和pending→synced的内部过程证据来自获准CONTRACT/PLAN，未越权读取其源码或数据库。选品独立启动与原功能在autoexcel/生图均不运行的normal验收中通过。此处真实指真实程序执行/HTTP/PG/Excel生成，商品与模板为任务合成，不是生产真实商品或Temu上架。

## 范围说明
无生产5432/原数据写入，无真实Temu/模型/桶/图床/收费API/部署。无需5/24压测或并发故障矩阵，不会执行该类专项。合成请求不能被报告为真实autoexcel集成通过。
