# 独立只读审查：m02850恢复

审查员read-only-review，本session durable teammate；lead仍为本仓唯一writer。reviewer未写文件、未外联、未读DPAPI/私有state/数据库、未操作服务/任务/worker、未访问imagegen目录。

## 最终结论

最终冻结恢复代码及获准本仓证据审查通过，无新阻断问题；源码hash精确一致。记录支持真实同task/result/input_digest、tenant scope六表各1，六资产HTTP200/1086×1448/三原PNG三后JPEG、绑定/HTTP-PG/hash重建全部true、complete=true。selection仍exclude。

以上为获准记录审阅，不是reviewer亲自外部实跑。对端delivered/overall_complete仅为lead从允许HANDOFF读取后的报告，reviewer未跨目录验证。

## 已收敛问题

1. PG启动曾默认继承服务配置环境：修复OS环境白名单，并由lead精确重载同资源。
2. 带Bearer GET曾默认重定向：改NoRedirect，normalized五字段与原来源逐项核对。
3. 下载失败前未持久化已回传事实：改下载前received_pending_public_asset_verification/complete=false证据。
4. 三槽仅jID/slot集合初检不足：最终严格expected/actual6URL唯一、每slot恰original+processed且同jID；不替换URL/字节来通过验收。

verify只有GET+只读事务与证据写入，无POST/模型/bootstrap路径。PG/source/data_directory/port/owner/tenant约束failclosed；systemID只记录，不伪称有历史基准比对。

## 生命周期

允许记录显示Running/PT0S/IgnoreNew/RestartCount3/PT1M，catalog4576→venv836→PS16264→Scheduler svchost2008，PG20244。`no_cross_agent_exit_observation_yet=true`保留，不能扩大为注销/开机未登录常驻保证。reviewer未实际调用Scheduler或观察未来agent退出。

## 测试

reviewer最终独立执行：
`python -B -m unittest tests.catalog.test_one_product_recovery tests.catalog.test_catalog_real_bridge tests.harness.test_service_pg_live_harness -v`

**23/23 passed，0.355s**。仅httpx弃用warning。恢复4项是环境白名单/原port库/图片头/无bootstrap静态guard，不取代真实verify或TaskScheduler状态。

## 最终hash绑定

reviewed_commit=`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`；未提交工作区由实际hash绑定，不冒充commit已包含变更。

| 文件 | reviewer实测SHA256 |
|---|---|
| tools/one_product_recovery.py | 27db36bfb96ebc0df57830c0d83a037b21b5f400a0b08d5982fa0a50e51ffe46 |
| tools/one_product_recovery_host.ps1 | ad89c9d2b78e30e8d0e1f19c99fc9c79a625c1901f5030d6d11d60f5f0599ba8 |
| tools/one_product_recovery_task.ps1 | e8f78b57d3143c63251d7dab7c19820bde9bd49a584738a0f1244e53e509013b |
| tests/catalog/test_one_product_recovery.py | 193bdce2d820b49b75a70c712d3a00f37a043dd605ad8a953ab450605065b447 |
| selection_pipeline/catalog_service.py | 1c506e4dd9994a804e37c8ccc2ac06ca07cda7025e0b7c147805a39e2cc531d0 |
| selection_pipeline/catalog_service_runtime.py | bcded6284bb749e6d520fb29cc48165fe63a85babe533f246bbee523c2124be5 |

审阅时result-verification SHA256=`11ce98e83b9688ce4811d1df81e9ac0d5a3ba7d3d91ba013f06d303d2b067cf1`；runtime-resource=`b25df033f194759492a6c75249f0b617e7ba355a9abbca8122ad284cbde37aa3`。后续如果仅刷新观察时间，最终派生报告以SYNC-MANIFEST实际hash为准；代码不得无声变更。
