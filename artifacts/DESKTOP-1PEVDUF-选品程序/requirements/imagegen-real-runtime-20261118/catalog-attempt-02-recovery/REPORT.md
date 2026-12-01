# m02850：同一真实单品恢复与投递闭环

## 结论

**原正式Catalog及同一PG/库/tenant/product/source已恢复，同task/result真实投递已确认，正式HTTP、自身PG、六资产公开字节与完整payload hash核验通过。服务仍运行，由Windows计划任务独立托管，不再由本轮SSH命令的普通Popen保活。**

- actual session：`session-dfadcb4f-824a-45eb-bec4-634ca0de6efa`（未换session/空间）
- B-PC DESKTOP-1PEVDUF，`D:\Code\xuanping` main
- HEAD/reviewed_commit：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，无自动Git提交/推送
- requirement `imagegen-real-runtime-20261118`；任务 `catalog-one-product-real`；恢复 `catalog-attempt-02-recovery`
- 前轮事实/失败保留：`../catalog-attempt-01/REPORT.md`、TESTS/commands/SYNC-MANIFEST原文不覆盖；仅获准更新原HANDOFF以协调恢复。旧manifest校验仅HANDOFF变化，其余旧12项allowlist内容保全。

## 同一资源与实际PID

| 资源 | 已验证值 |
|---|---|
| Catalog正式入口 | http://127.0.0.1:63236 |
| 正式模块 | selection_pipeline.catalog_service_runtime（API源码hash未变） |
| Catalog实际监听PID | 4576 |
| venv launcher / PowerShell host | 836 / 16264 |
| 独立托管 | DSH-Xuanping-OneProduct-20261118-Recovery，Windows Task Scheduler |
| PG | 127.0.0.1:63211，PID20244 |
| DB逻辑名 | catalog_one_product_20261118_a01 |
| 原data_directory | D:\Code\xuanping\.one-product-runtime-20261118\catalog-pg-attempt-01 |
| tenant / product / generation | one-product-20261118 / 803185127170 / 1 |
| 原accepted batch | e9e6c4dd58639ab32bc2b3b0d7b1cbd75e2dfb61521fe0be9f66bfa9dac4506b，row1 |

DPAPI继续原位/原值，仅PowerShell内存解密、进程环境注入；未写明文.env/连接串/Bearer，未轮换token。未连生产5432。恢复读取system_identifier=7709202337123627192；此前attempt01未存可信该值，因此不冒称已与历史systemID比对，实际同资源验证依据原绝对目录、库/owner/port、tenant和原batch/source绑定及持久数据。

## 生命周期根因与修复

上轮普通subprocess.Popen未迁移到独立服务管理器或设置经验证的跨SSH/job生命周期。final前仅检查监听，误把当前存活描述成keep_alive；外层SSH exit1后服务与测试PG整树退出，未保住承诺。本轮开头两端口无监听、旧PID全部退出，原PG日志没有正常关停记录，服务stderr为空。这与外层SSH/job清理导致进程树消失一致；**未获取具体OS终止事件/Job ID，不虚构某个kill事件已取证**。确定的工程缺陷是缺少独立生命周期托管与跨命令验证，而非数据库丢失或需要重建。

本轮使用同ED用户ScheduledTask前台运行正式runtime，配置PT0S、IgnoreNew、3次失败重启/PT1M、AtLogOn、Limited。实际父链：4576→836→16264→TaskScheduler svchost2008→services784。启动命令已返回后，多条独立命令GET200及PG核对继续成功。首次恢复监听18000/PG20020后，为落实审查的PG环境白名单，精确重载同资源一次，最终PID如上。

**保活边界**：该机制已脱离本轮SSH命令进程树；final前无法提前观察完整agent退出之后的状态，故lifecycle记录no_cross_agent_exit_observation_yet=true。Interactive仍依赖用户保持登录，不承诺注销、关机或开机未登录时可用，不虚报生产常驻/SLA。服务保留运行，不提前停止。

## 同一真实结果已确认

- task_id：`8fa86cc8-fc5f-49dd-a76d-ec653209c5ce`
- result_id：`5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5`
- input_digest：`e43d282fa0e2f1c68e4f3459be00ec2772bb0f50f6c2e1c90aba829562f1d4c2`
- 本端正式GET200，自身PG只读事务核对六表各1：import_batches/raw_rows/product_bindings/product_activations/generation_tasks/generation_results。
- task/result/request/input_digest/tenant/org/shop/product/source_generation绑定一致。没有另造结果，没有重采集/重跑LLM/生图。
- 对端允许HANDOFF报告同outbox ACK201、delivery_status=delivered、overall_complete=true，已有模型调用保持3次。本端没有操作对端worker/DB，仅只读指定HANDOFF。
- 三槽、六个唯一公开URL，各槽同jID原始PNG+processed JPEG；每项HTTP200、实际1086×1448、hash/bytes/尺寸与PG、正式HTTP及对端HANDOFF一致，总5243843bytes。角色未混淆，未截断/缩图/替换URL。
- 实际字节重新组装base64、canonical摘要得到 `d9fee3d6a228a93bcbfbad5ef0f208d0edd63ea26c15268482fde8e470b9450c`，与PG完整请求摘要一致，`complete=true`。
- 逐资产URL/hash/bytes/MIME/尺寸见result-verification.json；本端尺寸为PNG/JPEG头解析，不冒称独立完整像素解码。对端此前完整解码证据仍归其writer负责。

**selection仍exclude，eligible_for_selection=false/selection_promoted=false。** 原颜色尺码集合不一致没有被恢复或生图成功覆盖。此次完成的是用户授权真实技术流程，不等于业务选品通过或生产发布。

## 已执行与未增加费用

1688真实详情和DeepSeek已在attempt01执行，本轮不抹掉这些真实结果，也未再调用它们。gpt-image-2.6三次真实生成由生图原session完成；本轮只恢复接收服务和核验已有公开资产，**没有新增付费模型请求**。

发生过默认urllib UA公开下载403，使用既有正式HTTP_USER_AGENT对相同URL复测200；错误白名单日志保留。PG秘密继承、GET重定向和验收配对问题按审查最小修复，复测通过。详见commands/TESTS/REVIEW。

## 测试与独立审查

lead最终23/23离线通过0.354s；只读reviewer23/23通过0.355s。reviewer读取最终源码和本仓脱敏结果、确认实际hash绑定；不冒充其本人外部实跑/查PG。正式service/runtime源码hash与attempt01一致。源码/测试hash见SOURCE-HASHES。

同步清单仅本恢复目录脱敏报告/log/hash/HANDOFF/结果与资源派生摘要，不同步源码、环境、数据库、DPAPI、私有日志或完整API响应；本地http-source-verification.json含完整正式API读取结果，仅作本地证据而不进入scp清单。对端原HANDOFF不复制、不作为业务跨目录依赖。

## 保留与清理方法

**当前不要关服务。** 后续获准结束测试后，仅按以下归属核对再清理：
1. `Get-ScheduledTask -TaskName DSH-Xuanping-OneProduct-20261118-Recovery`，核对action为本仓tools/one_product_recovery_host.ps1及监听PID归属。
2. `Stop-ScheduledTask`仅该精确任务；确认63236关闭。如果以后不再需要自动登录恢复，可再注销该精确任务，不能影响其他任务。
3. 核对原data_directory/postmaster.pid/63211归属，仅对该绝对目录执行 `pg_ctl.exe -D <上述原目录> -m fast -w stop`，如已随任务停止则不重复操作其他PG。
4. 原数据/DPAPI/旧证据保留，不删除/重建库。不触碰生产5432或imagegen资源。

本轮无自动Git、批量、压测、Redis、生产部署，原writer边界不变。
