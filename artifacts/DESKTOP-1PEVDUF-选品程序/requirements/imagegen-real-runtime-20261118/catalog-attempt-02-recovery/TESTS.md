# m02850 恢复验收

session `session-dfadcb4f-824a-45eb-bec4-634ca0de6efa`。本轮不重采集、不调用LLM/生图、不新建数据库。

## 真实恢复与投递

- 初始63211/63236均无监听，旧PG8860、服务启动器19744/监听16744均不在，确认上轮保活失败。
- 恢复相同data_directory、DB逻辑名、owner、port63211、tenant/product/source_generation、accepted batch/row均一致。原始数据未重建，未迁移。
- Windows Task Scheduler独立托管，状态Running；LastTaskResult267009为SCHED_S_TASK_RUNNING，不是失败退出码。
- 首次恢复后独立命令GET200；审查修复PG环境继承后精确重载同一资源，最终catalog4576/PG20244，随后多次独立命令HTTP200与PG只读校验通过。
- 同task `8fa86cc8-fc5f-49dd-a76d-ec653209c5ce`、result `5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5` 已回传。对端允许HANDOFF记ACK201、delivery_status=delivered、overall_complete=true；本端没有POST伪造结果或操作其worker。
- 自身PG六表计数各1：import_batches/raw_rows/product_bindings/product_activations/generation_tasks/generation_results。无重复业务记录。
- 正式GET200，tenant/product/generation/task/input_digest匹配；HTTP/PG六资产元数据相同。
- 六个公开URL下载200，三原始PNG+三processed JPEG，每张1086×1448，总5243843bytes。逐URL实际SHA256/尺寸/bytes与PG及对端HANDOFF一致。
- 下载真实字节重建content_base64，重算完整canonical payload SHA256：`d9fee3d6a228a93bcbfbad5ef0f208d0edd63ea26c15268482fde8e470b9450c`，与持久化payload_sha256一致。
- 三个slot各一original/processed，同槽jID一致，六URL唯一。`result-verification.json complete=true`。
- PNG/JPEG尺寸为本端实际字节头解析；本端未安装Pillow，不冒称独立完成完整像素解码。对端此前已真实decode验收，本文不拿头解析替代其完整解码声明。
- selection仍exclude，eligible/selection_promoted=false，未将技术闭环提升成业务放行。

## 离线定向

命令：
`python -B -m unittest tests.catalog.test_one_product_recovery tests.catalog.test_catalog_real_bridge tests.harness.test_service_pg_live_harness -v`

最终lead **23/23通过，0.354s**；独立只读reviewer **23/23通过，0.355s**，仅Starlette/httpx弃用warning。

新增4项覆盖PG环境白名单、原端口/库拒绝漂移、PNG/JPEG头尺寸、恢复不bootstrap/不付费静态保护。其余19项沿用合同/限额/harness，不把离线回归当真实TaskScheduler或外部API成功证据。

## 失败保留与最小修复

- 首跑23项有2个测试实现断言错误：Windows环境变量key自动大写；建库保护错误匹配说明注释。修正测试而非放宽业务逻辑，复跑通过。
- 首次公开资产默认urllib UA得到403，last-local-error保留HTTP403白名单诊断；下载改用既有HTTP_USER_AGENT后同URL200，不改图/不换hash/不重生图。
- 一次临时诊断命令引号错误SyntaxError，网络未执行。不是模型失败或资产失败，未掩盖。
- 审查发现PG子进程会继承CATALOG_RECOVERY_CONFIG、检查GET默认重定向，均修复。已精确重载原托管资源，使PG使用OS环境白名单；不轮换token/不更换数据库。

## 生命周期证据边界

任务PT0S/IgnoreNew/RestartCount3/PT1M，ED Interactive/Limited，foreground正式服务。实际父链4576→venv836→PowerShell16264→Scheduler svchost2008→services784；不是本轮SSH命令子进程。跨多条命令返回的存活已实测。

**尚不能在final之前观察final之后的存活；Interactive不保证注销/开机未登录场景。** 这不是生产Windows服务或无限SLA承诺。资源继续保持运行，不提前关闭。
