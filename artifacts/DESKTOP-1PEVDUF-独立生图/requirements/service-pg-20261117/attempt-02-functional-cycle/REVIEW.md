# task-5 独立证据复核

## 结论：PASS（仅本地双服务 HTTP / 双 PostgreSQL 正常主链证据复核）

**旧 F1 在本轮新授权的本地双服务 HTTP/PG 范围内闭合。** 现有 run-03 证据证明：独立合成 catalog PG 中通过正式导入链产生 accepted row，正式 catalog runtime 实际提供 HTTP，真实 imagegen API/PG/worker 经注册、三槽执行、结果 push 后，catalog GET 可查询同一关联结果，数据库核验为一条，imagegen outbox 为 delivered。它不再只是 mock register 成功测试。

此判定不是“生产真实商品/远端选品/外部供应商/浏览器全流程均通过”。商品 `123` 是本轮获授权的 **synthetic fixture**，不是从真实 1688 网页采集的商品；normalized product_url 也不构成访问或采集该网页的证据。外部模型仍为 offline PNG8×8，处理/图床仍为 identity 和不可达示意 URL；浏览器上传/点击没有执行。本地合成商品的正式导入/注册/回库链，不应被表述为真实商业商品验收。

审查人 core-reviewer：独立读取脚本和留存证据、计算 hash，**没有亲自执行这次功能联调**。没有运行任何测试、HTTP 请求、服务、数据库命令、压力测试或额外故障矩阵；没有读取 private-config/private-runtime 或 token；没有修改源码或提交。此次仅写本报告。选品项目仅对 SOURCE-HASHES 明列的三个允许入口文件做字节 hash 核对，未读其他选品文件。

## 1. 冻结绑定

- `SOURCE-HASHES.json:3-134` 的原应用 32 文件全部实算 SHA256 匹配；对 files 列表按 ASCII canonical JSON 重算集合摘要：
  `0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed`。
- `SOURCE-HASHES.json:135-162` 的 3 个验收脚本、3 个允许的 catalog 入口文件也全部实算匹配。未仅采信 `application_files_unchanged=true` 标记。
- 所列验收脚本均位于本次 artifacts 目录；应用业务源码仍是 task-4 审查集合，没有以修业务源码掩盖失败。
- hash 只能绑定本次读取的文件，不能单独证明整个选品目录历史上从未修改。本报告的“未改选品源码”依据为可见编排写入范围和允许文件 hash 一致，不扩称完整跨项目审计。

## 2. F1 闭合证据链

以下路径除特别说明外均相对于本报告目录。

| 环节 | 位置 | 独立复核结论 |
|---|---|---|
| 合成 accepted row 正式导入 | `catalog_prepare.py:16-40`；`core-evidence.log:253-254,270-271` | 使用正式 `CatalogStore`、`preview_bytes`、迁移到 `0005_catalog_service`；`commit_file` 后断言 accepted_count=1。fixture batch=`b7bef30c3e21f6dc0e257b93e1961f35f52087b688c5a5f02f0c65c0cbee193d`。不是手填 generation_results 伪造结果。 |
| 正式 catalog runtime | `run_cycle.py:99-100,132-137`；`run-03/commands.log:4-8` | 既有选品 venv 的 `python.exe -B -m selection_pipeline.catalog_service_runtime`，catalog API 端口64153；imagegen API 与 worker 分进程。不是替换成自写接收 HTTP mock。 |
| 两个独立 PG | `run_cycle.py:87-93,107-120`；`run-03/cycle-result.json:138-152` | 核验 data_directory 与 `pg_control_system()`；imagegen 端口25437/system_identifier=`7709081893201798068`，catalog 端口64148/system_identifier=`7709101387787531812`，标识不同；catalog 数据目录在 run-03 内。 |
| 商品来源绑定 | `run_cycle.py:147-149`；`run-03/cycle-result.json:5-15` | accepted batch/row1/generation1 经正式 `PUT /api/v1/products/123/source` 返回201；最初 GET200 且断言无旧结果。 |
| prepare / submit / activate | `run_cycle.py:151-161`；`run-03/cycle-result.json:23-40` | prepare200、submit202/held、activate200。用户参数 seed42 和三槽进入请求。 |
| 真实注册 HTTP | `imagegen_runtime.py:16-26`；`run_cycle.py:191-193`；`core-evidence.log:256-257` | 包装器先调用 original_post，成功后只记录返回状态并原样返回，没有 mock 响应或绕过网络。`/api/v1/generation-tasks`201，绑定本轮 task。 |
| 真实 worker 三槽 | `imagegen_runtime.py:30-32`；`run_cycle.py:162-180`；`core-evidence.log:264-267` | 并发1正常主链；worker start→execution_started fence1→execution_succeeded；断言3 jobs、slot2父结果为slot1 hash、slot3 seed42。不是 reviewer 重跑，也不据此声称覆盖所有父依赖边界。 |
| 精确结果 push | `run_cycle.py:177-193`；`core-evidence.log:260-261` | 调用未修改的 delivery；`/api/v1/generation-results`201。任务/结果标识与 catalog GET、数据库相同。 |
| catalog 可查询结果 | `run_cycle.py:173-178`；`run-03/cycle-result.json:164-215` | GET200；同 tenant/product/source_generation、同 task/result，恰一个匹配结果，6个 assets 的 role/url/sha256 与 producer catalog_payload 列表逐项相等的断言通过。 |
| PG 实际落库 | `catalog_prepare.py:42-54`；`run-03/catalog-db-verification.json:1-10` | 查询正式 `selection_catalog.generation_results`，org/shop/product/generation/task/result/payload_sha256 匹配；matching_database_rows=1。没有把 HTTP ACK 当唯一落库证据。 |
| producer delivered | `run_cycle.py:164-188`；`run-03/cycle-result.json:161-163,216-217` | 状态轮询到 succeeded+delivered，并在 producer PG 联表验证 task.status=succeeded、outbox.delivered_at 非空。 |

**本次唯一关联身份：**

- tenant/org/shop：`cycle-tenant` / `cycle-org` / `cycle-shop`
- product/source_generation：`123` / `1`
- request_id：`functional-ff7403c9df4e4e76af246c284ab99bc6`
- task_id：`6835b0f3-d1d3-440f-a4ba-e1d811fdc379`
- result_id：`51f435fd3db9dcb479f2daeb35fe10d0873728e6aecdfeec73274f74567e4779`
- input_digest：`924239ecfccfd0e95306212423c952ceafaff07b176a43b95a026d14d8f25405`
- payload_sha256：`54042adccd793088e2d83a1015841494014ba7eb345456b5a975311f2f0f2a49`

资产一致性判断是依据已读编排的实际 assert、最终 passed/exit0 留存，以及完整 catalog GET 的六个 role/hash/url；本轮未重新执行 producer GET，也未重新解码生成图片，不能写成 reviewer 亲自重验了图片字节。应用层 payload/PNG/hash 校验逻辑仍由已验证未变的 task-4 源码集合承接。

## 3. 失败历史与最终清理

没有忽略前两轮失败：

1. `failure-history.log:2-21`：首轮 `catalog-prepare_EXIT_1`，原因为验收准备误用 NullPool；两个己方 PG 已清理。当前 `catalog_prepare.py:20-21` 改用正式 `create_number_engine`，是己方验收准备修正，不是业务源码变更。
2. `failure-history.log:23-61`：run-02 业务链成功但 cleanup_failed；API launcher 父进程终止而端口仍开，**不能把这一轮算完整成功**。记录保留该失败；当前 `run_cycle.py:201-220` 对活的己方进程树 `/T /F` 清理并核对端口，再按 data_directory/port 核对后停止己方 PG。
3. run-03：`failure-history.log:63-66` 记录 process_exit_code=0；`run-03/cycle-result.json:2,101-136` 记录 passed 和所有己方 API/worker/PG stopped、适用端口关闭。`core-evidence.log:278-300` 进一步保留 launcher 与实际子进程终止输出及两个 PG server stopped。

worker 实际 PID18812 与 launcher PID17876 不同，清理输出同时列出二者；API PID5816/launcher17652，catalog PID9492/launcher2404 也均在树清理输出中。没有仅凭 launcher 退出推断 worker 已退出。worker 的 `port_closed=true` 是无监听端口的无适用值，不作额外网络验证。

这些是**当次结束时的清理证据**，不是 reviewer 当前重新探测端口或进程的结果。没有为复核启动/停止任何资源。

## 4. 复核 hash

### 代码/入口绑定（均与 SOURCE-HASHES 实算匹配）

| 路径 | SHA256 |
|---|---|
| run_cycle.py | b82636fcc4c10d32a0c2a67d66d45fd7b95a13a4d83d8545d0fc6e6805513b50 |
| catalog_prepare.py | aeff50af224ea66c6a123d4ca83d24b5a1c99d6672f370e5119cb2920192ff75 |
| imagegen_runtime.py | dff6354b18280ffe9cc8e08af892b5d004316880054ef44e8c7406f0c626d887 |
| D:/Code/xuanping/selection_pipeline/catalog_service.py | 893f5c7d8f5eee7609d1489a57c810f0479b2cb353a69a64aca04937576178a6 |
| D:/Code/xuanping/selection_pipeline/catalog_service_runtime.py | 99362a7556bed14f996ceddadacdbf2ddb9d8d96ade7f44aa9faf53fadd05842 |
| D:/Code/xuanping/tools/service_pg_live.py | 3a1f9e78fcdc5f66fda961bde367af4e3e8a1e0621e593c64495900a80f598f7 |

### 留存证据（独立实算）

| 路径 | SHA256 |
|---|---|
| SOURCE-HASHES.json | 7c9fd5a9e3bf861221e4f63e7672b3e641aaabcb88621515affe38e6aebb78eb |
| core-evidence.log | 66494bee35b2ab78a4cb94780014df354cdb773413a50ee74c3950f447085740 |
| failure-history.log | 1c0a3ae00eaae066852eaf5e2c02cbe1d04ff0cb3b0e0be83edfe21dab7a6c4e |
| run-03/cycle-result.json | 35416ca4a87b337c89fa3b9dffbf60668afe29333089221e827b35655f1896d5 |
| run-03/catalog-db-verification.json | 4adfd1f4763c0d67dab7e8b99e15022c923bd18557aa05647190be0733fb51de |
| run-03/catalog-fixture-receipt.json | 5b31b928c74f52a518f841ab27ff311d78618d9699be1e1f802b756dce417a64 |
| run-03/api-outbound-http.jsonl | 32bfeaf4042544d00ca49a83dcb7c48573a8ebfad062e746568ca4a6c1de8545 |
| run-03/worker-outbound-http.jsonl | f71f44fdde310ce796190baa698168c18e568dfc9200582b19642d86728e3b21 |
| run-03/imagegen-worker.stdout.log | 39fa0de538fa38221fb9982a0a76d6bfba4fb5fafa1550a214d92f75e0944ef5 |
| run-03/catalog-prepare.stdout.log | cad7bedc028c49b9d3f507611f6b6d8ed5153127146ae90bb76779a138d44e02 |
| run-03/catalog-db-verify.stdout.log | 8e97db17882dde8fbc4134929317e6740dde38fa5dd32d0cee19b657fb1d7af8 |
| run-03/imagegen-worker-stop.stdout.log | 48b3ea40a593dd3850f95916a120ebd1f11c0612008dc1a2857f72e5bed1452e |
| run-03/imagegen-api-stop.stdout.log | 911ede516308c0212118b6f0dcf4c39fb0816ca419a9f3eb43e0ae17941de03e |
| run-03/catalog-api-stop.stdout.log | 5f06acc411a92bee530f9504afddbed1e68f48f53fbcf61bc6b0184ccef75fe3 |
| run-03/catalog-pg-stop.stdout.log | 3589d2bd01f8295cc7c9ec3f5e07625fcd347ccb6f33f2d80edafe5f5217c1fb |
| run-03/imagegen-pg-stop.stdout.log | 3589d2bd01f8295cc7c9ec3f5e07625fcd347ccb6f33f2d80edafe5f5217c1fb |

`core-evidence.log` 中列出的各原始证据摘要与以上独立计算一致。未发现阻断本轮限定 F1 关闭的证据矛盾或主链缺口。不新增边界、压测或架构整改项。

**最终：PASS；F1 仅在本地正式双服务 + 独立合成双 PG + offline 外部替身的授权范围闭合。生产商品、外部供应商和浏览器点击不在本次通过声明内。**
