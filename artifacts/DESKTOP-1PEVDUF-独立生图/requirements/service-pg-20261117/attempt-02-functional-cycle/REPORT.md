# attempt-02：F1 真实本地双服务正常闭环通过
2026-11-17 19:33 +08；imagegen-service-pg-20261117 / service-pg-20261117。

## 结论
**生图程序与选品正式服务之间的真实 HTTP + 两套独立 PostgreSQL 本地对接已执行并通过。** 最终run-03进程exit0；生图任务状态succeeded、delivery_status=delivered；catalog商品GET返回匹配结果，catalog PG中匹配关联记录1条。
这是本地合成数据的真实服务对接，不是假catalog server、不是真实外部供应商联调。模型为离线8×8 PNG，图床identity替身，asset URL是example.invalid不保证可达。真实模型、桶、图床供应商、付费请求均未执行。

## 实际业务链
| 步骤 | 实际结果 |
|---|---|
| 正式CatalogStore导入合成商品 | accepted raw row=1；商品数字ID123 |
| PUT catalog /api/v1/products/123/source | 201；来源版本1 |
| 初始GET catalog商品 | 200；results空 |
| GET生图Web页面 | 200 |
| POST生图 /v1/prepare | 200；真实reference PNG、完整三槽manifest、seed42 |
| POST生图 /v1/tasks | 202；初态held |
| POST生图 /v1/tasks/{id}/activate | 200；内部真实catalog任务注册201 |
| 独立worker执行 | 同色三槽真实业务、同色父图hash校验；并发配置1，仅功能测试 |
| POST catalog /api/v1/generation-results | 201；精确catalog.generation-result/1 |
| GET生图任务及result | 200；succeeded/delivered，3 jobs |
| GET catalog商品 | 200；对应6资产role/URL/hash逐项一致 |
| 两侧数据库核验 | 生图task成功/outbox已投递；catalog匹配结果行1条 |

## 绑定身份
- tenant_id：cycle-tenant（服务端显式映射org=cycle-org、shop=cycle-shop，不推测相等）
- product_id：123；source_generation：1
- request_id：functional-ff7403c9df4e4e76af246c284ab99bc6
- task_id：6835b0f3-d1d3-440f-a4ba-e1d811fdc379
- result_id：51f435fd3db9dcb479f2daeb35fe10d0873728e6aecdfeec73274f74567e4779
- input_digest：924239ecfccfd0e95306212423c952ceafaff07b176a43b95a026d14d8f25405
- payload_sha256：54042adccd793088e2d83a1015841494014ba7eb345456b5a975311f2f0f2a49
原始非秘密证据汇编：core-evidence.log。包含真实HTTP状态、worker日志、PG验证、产品查询与清理记录；各原文件hash一并列出。

## 隔离与正式入口
起始原PG25437/API8787/worker已不存活，先核实后恢复己方PG。两套PG18.7系统标识不同：
- 生图PG127.0.0.1:25437，system_identifier=7709081893201798068；使用新独立imagegen_cycle数据库，保留attempt-01数据。
- catalog PG127.0.0.1:64148，system_identifier=7709101387787531812；数据目录仅本次run-03/catalog-pg。
- catalog正式入口selection_pipeline.catalog_service_runtime，使用其既有任务venv，只读加载，HTTP端口64153。
- 生图正式create_app与run_worker，HTTP8787；API/worker分进程。
没有访问5432、生产数据或真实凭据。合成token随机生成仅任务私有文件/进程环境，不进入报告日志/同步清单。
验收准备器对catalog自身合成库初始化正式表/迁移并通过正式导入建accepted行；这是已授权测试编排，不加入生图运行依赖。业务执行阶段只有HTTP注册/回传，不互import/subprocess或共享表。

## 失败与最小修复（全部保留）
1. 初轮准备器用了NullPool，正式CatalogStore拒绝；只改本目录catalog_prepare.py为正式create_number_engine。未改选品源码。
2. run-02业务链已通过，但Windows venv父进程结束时子HTTP尚未关闭，编排exit1。保留cleanup_failed；未当全成功。只修本目录编排器，按仍存活的本轮Popen进程树清理，避免历史PID复用误杀。
3. run-03重验同一正常路径，业务/清理均通过exit0。无压测、并发容量或额外故障矩阵。
详见failure-history.log，未覆盖旧失败记录或attempt-01。

## 源码及审查
本轮没有修改生图业务源码或选品任何业务代码/配置/迁移/环境。32个原冻结文件全部hash不变，集合：
`0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed`。
SOURCE-HASHES.json另记录己方验收脚本与获准只读catalog入口hash。独立core-reviewer已完成F1证据复核，结论PASS（仅本地正式双服务/双PG正常链）；32原源码、3验收脚本、3允许catalog入口hash全部匹配，注册/push/GET/DB/清理证据一致。详见REVIEW.md。审查为独立证据复核，不冒称reviewer亲自执行；合成商品不代表真实商业商品采集验收。

## 清理与未验
最终catalog API、imagegen API/worker进程树和两个PG均停止，相关端口8787/25437/64148/64153关闭；数据库/日志保留，不删除。此刻不是持续运行/部署服务。
本轮没有浏览器点击上传/提交/下载自动化；未安装浏览器工具以免拖延API闭环。仅实际GET页面200，上一轮页面视觉证据不冒充点击验收。
真实外部供应商联调与图像效果/URL可达/吞吐未验。用户取消的5/24并发与压力测试未执行。
无commit/push/生产部署/付费。SYNC-MANIFEST仅允许报告/日志/hash，不含源码、私有配置、token、DB或环境。
