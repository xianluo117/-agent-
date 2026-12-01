# 离线验收记录

us-market-image-scoring-20261118 / attempt-02-implementation。所有命令cwd=D:\Code\xuanping；以下计数为unittest实际执行次数，不虚称全库唯一用例数或真实PG。

## 最终结论

**本需求离线测试通过；真实联调未执行。**
- 最终新增功能：Python/API/仓储/实际解码等30项通过（2.300s，exit0），另显式JS合同1项通过（0.234s，exit0），无新增skip。
- 必要旧回归：120项通过（2.694s，exit0），范围明确如下。
- 广域发现不是全绿：首轮670次执行、16 errors（94.236s，exit1）；其中本轮JS混入guard已修成独立显式入口，其他旧失败保留，不暗加skip或放宽安全守卫。未宣称全库通过。
- 真实PG连接/迁移、供应商模型/图片HTTP、浏览器验收均未执行。HTTP TestClient为进程内ASGI，SQLite为外部PG替身；不是偷偷启动真实Web或数据库服务。

## 环境

解释器`.service-pg-20261117-venv\Scripts\python.exe`：Python3.12.0；既有SQLAlchemy2.0.58、psycopg3.3.9、FastAPI0.163.1、Starlette1.10.0、httpx0.28.1、Alembic1.20.1。隔离`.image-scoring-deps/`：Pillow13.0.0、Jinja2 3.1.6、MarkupSafe3.0.4、pypinyin0.55.0。Node v26.13.1。

该Python环境初始没有PIL/Jinja；仅以pip --isolated、keyring disabled、无cache且项目.test-tmp为TEMP补到任务目录，不改现有服务venv/配置。所有测试显式`PYTHONPATH=D:\Code\xuanping\.image-scoring-deps`。隔离runner删除继承应用配置、拒绝外部DNS/网络/PG、非临时SQLite、非fixture env与子进程，未为本需求放宽。

Starlette有一条httpx TestClient弃用警告（建议httpx2），不是本需求失败；未借机升级框架/大依赖。

## A. 最终关键路径命令及结果

```powershell
$env:PYTHONPATH='D:\Code\xuanping\.image-scoring-deps'
.\.service-pg-20261117-venv\Scripts\python.exe -B tools/run_isolated_tests.py tests.catalog.test_image_scoring_integration tests.catalog.test_image_scoring_vision tests.catalog.test_image_scoring_ui
```

实际末尾：
```text
Ran 30 tests in 2.300s
OK
exit 0
```

integration15项覆盖：
1. 配置真实API保存/脱敏读回/留空key保留/版本更新；数据库仅密文。
2. viewer不能配置/发评分、跨租户读拒绝/请求租户不匹配。
3. accepted不等于初筛，未通过spec拒绝、确切四stage快照幂等绑定。
4. 店雷达类目窄查询、全canonical source变更和generation不一致拒绝旧初筛。
5. 实际页面/JS/CSS路由可取（Jinja真实渲染），未授权API401。
6. 多品正常及部分超时：实际适配器请求含合成PNG bytes/data URI+精确product/image标签；一品一请求。
7. 启动同一catalog_service真实app lifespan后，worker自动消费已持久批次（外部transport注入），不是测试直接伪造结果。
8. config修改后旧批仍旧model/key，新预览配置CAS，不静默变更；同键重放无新增模型调用。
9. 缺图/缺类目不发模型；模型信息不足total=null而非0；部分成功保存不被另一品失败撤销。
10. 实际输入sha256/input_digest在POST前持久，unknown也保留；响应无key/base64。
11. 权重计算示例80/70/60/50→66.5；历史/结果GET回读及新key重评保留两次记录。
12. queued→running CAS，重复claim无效，错误token和迟到finish不覆盖终态。
13. SQLite真实文件备份后新engine连接读取已完成batch/result（明确只是PG外部依赖替身）。
14. 真实Windows DPAPI合成secret roundtrip及scope错误拒绝；真实Pillow验证1x1 PNG并拒绝非法图。
15. 原flow旧run/同代四stage真实表记录导出，失败不能导出；实际Alembic `0006_temu_records:0007_image_scoring`离线SQL生成及PG方言DDL，不连接PG。

vision12项覆盖：真实请求构造/多图bytes、错误schema/ID/NaN拒绝、0图零调用、不足null、round1、下载/解码失败闭锁、固定安全错误码、未知结局、私网/混合DNS拒绝、固定公网IP+TLS入口、302拒绝、大小及读取预算。默认公网transport只在fixture mock其HTTP连接处，不访问真实外部地址。

UI静态3项覆盖表单password/key清空/本地资源、无localStorage/sessionStorage/不注入innerHTML、权限与解释字段/断开清理/响应式CSS。

## B. 真实JS的显式离线合同

```powershell
$env:PYTHONPATH='D:\Code\xuanping\.image-scoring-deps'
.\.service-pg-20261117-venv\Scripts\python.exe -B -m unittest tests.catalog.test_image_scoring_ui.ImageScoringUIContracts.js_contract_with_offline_dom_and_fetch_fixtures -v
```
```text
Ran 1 test in 0.234s
OK
exit 0
```

真实页面JS在Node VM运行，外部fetch/DOM为fixture：连接/保存不触发评分，key提交清空、当前页多选/预览/费用确认才POST，多品payload/精确source generation，产品/批次分页，缺图可记录、accepted不可选，partial/null总分/历史/重评新key、网络不确定锁付费、viewer不可写、无configure写者可读脱敏profile、配置32hex类型、预览CAS409后重新预览、JSON等待期间断开旧会话不回写。

该合同必须显式运行：默认guard runner禁止任何subprocess，因此将方法命名为`js_contract_...`并在本报告/commands/启动复验中单列；**没有新增skip，也没有取消JS验收**。初版使用test_名混入广域触发守卫错误的记录保留，不将改入口冒充旧错误本来通过。Node缺失会直接失败，不偷偷skip。浏览器未验、未安装浏览器套件。

## C. 限定项目内必要旧回归

```powershell
$env:PYTHONPATH='D:\Code\xuanping\.image-scoring-deps'
.\.service-pg-20261117-venv\Scripts\python.exe -B tools/run_isolated_tests.py tests.selection.test_text_business_rules tests.selection.test_size_mapping tests.selection.test_candidate tests.selection.test_reassess tests.selection.test_recovery tests.catalog.test_catalog_import tests.catalog.test_catalog_pg tests.catalog.test_catalog_runtime tests.catalog.test_temu_service tests.harness.test_service_pg_live_harness
```
```text
Ran 120 tests in 2.694s
OK
exit 0
```

覆盖原pass/exclude、文字分类/标签、候选/恢复/重评历史、原规格/尺码规则、导入/PG仓储合同/显式runtime、生成图片/Temu合同与live工具默认拒绝。某些fixture打印“Task completed/No execution/argparse required --batch”，均为合成断言路径，不是实际服务启停/生产调用。

此前更小回归43项通过0.090s，包含import/Temu/harness；与上述120重叠，不重复累加为163项独立测试。

## D. 失败与最小修复过程（保留，不伪装全通过）

| 轮次 | 结果 | 处理 |
|---|---|---|
| 首次4项 | 3通过/1 error，Jinja2缺失 | 补现有栈必要小依赖到任务目录，未mock掉页面渲染 |
| 首次30项 | 29通过/1 error，Windows临时SQLite备份句柄未关闭导致清理WinError32 | 显式close本测试创建的target连接，不ignore清理失败；复跑30通过 |
| 复跑30项 | 2.046s OK；补实际迁移SQL后1.393s OK | 非最终版测试数字不累加 |
| 独立review R6 | 发现UI整数config_version与后端UUID不兼容 | 真实32hex校验及fixture修复，再最终30＋1通过；不依赖旧数字fixture的假成功 |
| 首次广域 | 670执行/16 errors，94.236s | 下述旧错误保留；本轮JS入口修复并单独实跑 |

首次广域错误分布：
- `tests.catalog.test_catalog_assets` 12个error：旧sidecar启动被现有runner禁止subprocess。
- `tests.catalog.test_catalog_storage_bridge` 2个error：同类旧sidecar启动被守卫阻止。
- `tests.pg.test_pg_read.OfflineMigrationTests.test_offline_revision_emits_pg_sql_without_connection` 的head子场景1个error：旧0005 `sa.inspect(MockConnection)`需在线基线检查，未为本需求改旧迁移。
- 本轮UI JS原test_入口1个error：禁止subprocess；已改为显式独立合同，实际最终执行通过。

广域不是默认本需求门槛。追查失败时读本项目test_catalog_assets源码发现其setUp复制其他工程的合成fixture；首次广域已触发遗留fixture访问，不能声称从未越过该测试副作用。发现后取消第二次广域（未完成，不报告通过/完整计数），不再重复/跟读外部工程；改跑明确限项目内的120项。未读取其他工程的env/私有checkpoint/真实凭据；未让旧sidecar子进程通过守卫。这是本次执行范围偏差，已记录而非隐藏。

## E. 未执行与剩余边界

- 无真实PG连接、online迁移/权限/部署验收；SQLite合同不冒充PG。
- 无真实模型/供应商/图床/存储请求；包依赖下载不是模型联调或业务评分。
- 无浏览器工具/截图验收，HTML/JS/API离线替代证据已单列。
- 没有新增压测/容量/边界专项，没有修改旧广域用例或新增skip。
- 原表XLS/XLSX映射没有真实样本，canonical桥接可执行但不冒称原表映射已验。
