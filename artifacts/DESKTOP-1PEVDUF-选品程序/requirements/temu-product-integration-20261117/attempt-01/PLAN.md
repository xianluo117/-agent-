# 执行计划
requirement_id=temu-product-integration-20261117 task_id=catalog-temu-20261117 attempt-01
截止目标2026-11-17 22:00 +08:00；现场19:13开始。

1. 已核Git HEAD=4da9df4317fa77438fc0c8fe956da5fffc699830。git status均为上轮未跟踪服务/报告/隔离PG成果，不删除、不覆盖。list_agents只有lead；未发现Python运行服务。其他node进程不停止。
2. 已读取catalog_service/schema/runtime及迁移，原产品来自raw_rows+product_bindings/product_activations；不另造原商品库。
3. 已优先发布CONTRACT提案；另一工程仅允许读取指定CONTRACT/PLAN，目前不存在，后续重读协商。A治理目标文档不作为B源码更改。
4. lead写selection_pipeline/temu_service.py、temu_schema.py和migrations/versions/0006_temu_records.py；只在catalog_service添加安装路由和可选JSON浮点读取，保留旧协议行为。新增附属生成记录/明细表，快照即版本，明确draft和无平台ID。
5. 正常验证使用任务专属venv与全新隔离PG、loopback HTTP。不碰5432/既有cluster，不压测/故障矩阵；回归现有生图正常流程。若双端未就绪标未验，不把合成sender冒充真实autoexcel。
6. 完成报告、启动说明、命令记录、源码hash及仅报告日志SYNC-MANIFEST。无提交推送。

技术选择比较详见CONTRACT：复用现有服务附属表优于平行服务商品库；不可变生成快照优于覆盖当前商品。

## 19:28进度
- 已实现附属表temu_generation_records/temu_product_snapshots及0006迁移，接收端三路由、认证/幂等/原activation可选关联、draft固定。模块导入通过，尚未实际PG验收。
- 只增量修改catalog_service三处：body参数allow_floats默认false、Temu选择允许JSON小数、安装新路由；旧协议不变。
- 已读取对端19:16合同，选择products批量事件并明确本地身份hash作用域；等待对方确认并提供真实最终生成字段。
- 已分派唯一子writer temu-tests/task-1，写范围仅tools/temu_pg_live.py、test_temu_service.py；主writer不写这两个文件直至任务完成。测试脚本完成后由lead串行运行隔离PG。
- 补查出现瞬时node PID9820命中旧session标识，下一次进程查询已不存在；没有停止任何旧进程，不能据此宣称所有外部writer均可排除。当前DSH session-ae58e46d-4bed-4b0d-b992-bbe3ec1159f5。
- 历史窗口READY：loopback http://127.0.0.1:18765 +全新独立PG，后台job pwsh-b0d9844842b84b6c，--serve-cross --run-id cross-01 --seconds 3600。现已在双端验证完成后写STOP触发finally关闭，job exit0，不再监听。双方只各自启动自己的程序/数据库。
- acceptance-01全部33项业务通过但退出端口关闭短暂竞态标清理失败；复查4项PID/端口均关闭。harness补既有同款有界关闭等待，acceptance-02全新目录重跑exit0，33/33+HTTP/PG关闭验证均通过，旧生图协议正常回归通过。

## 完成状态
实现、共同合同协商、31项单元、33项真实PG/HTTP正常检查和真实两程序隔离闭环均完成。仅由各项目运行自己的程序/数据库。autoexcel报告真实Excel离线仍成功/pending、SQLite重开保留、恢复补传两条synced；lead独立HTTP GET/重放实际记录均200/同record_id，PG最终2 records/2 snapshots。双方报告详情、证据边界和准确ID见CONTRACT/TESTS。
所有本任务PG/HTTP已关闭，目录保留；发送方报告它的临时HTTP/SQLite句柄亦已关闭。无生产/付费/真实Temu调用。未提交推送。交付清单最后串行刷新，下一步如需异步事件跨端或真实生图程序联调必须新建受控窗口，不复用已关闭资源。

