# 验收与测试

## 运行环境

B-PC DESKTOP-1PEVDUF；Python `.service-pg-20261117-venv/Scripts/python.exe -B`；base HEAD `6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，未提交改动由SOURCE-HASHES绑定。不是生产部署，无Redis/压测。

## 定向离线

1. `python -B -m unittest tests.catalog.test_catalog_real_bridge tests.catalog.test_catalog_runtime tests.catalog.test_catalog_import tests.catalog.test_catalog_assets tests.catalog.test_temu_service tests.harness.test_service_pg_live_harness -v`
   - **75 tests passed**（此时桥接6项）。耗时25.277s。
   - 其中asset负面用例预期输出checksum/digest/binding错误，测试通过不表示原输入成功；保留这些拒绝语义。
2. 最后增加正式HTTP路由范围测试后：`python -B -m unittest tests.catalog.test_catalog_real_bridge -v`
   - **7/7 passed**，0.341s。
   - 默认2MiB/1MiB、显式高清预算、硬上界/bool拒绝、真实hash不变、HTTP仅结果扩容、其他source/task仍2MiB、无Bearer401、未知POST不重发、失败upload不触发search、实际URL派生与seed非reference。
3. `git diff --check`: passed；仅Git CRLF提示，未自动格式化/提交。
4. 正式 `python -B -m selection_pipeline.catalog_supplier --help` 已执行；`one_product_secure.ps1 formal` 在同一真实冻结checkpoint成功完成正式CLI，没有额外付费请求。

这是受影响定向回归，不是广域测试全绿声明。未执行旧压测/故障矩阵，未擦除旧错误。

## 本轮真实接口与数据

| 接口/资源 | 实际结果 | 证据与边界 |
|---|---|---|
| 1688公开OpenAPI | HTTP200，实际确认X-API-Key和v2 SKU/v1两阶段图搜schema | 不是猜接口 |
| 图搜upload | 一次真实POST，保存ID；终态failed，INTERNAL_ERROR/上游令牌过期 | 只读GET定位，不盲重发；无product-search POST，无伪造返回商品 |
| SKU详情 | 一次真实POST；task3e2196fa-6004-424a-8fa0-07213fdf0726 succeeded，nested partial_success，15SKU | 商品803185127170，URL/ID校验，标题/主图真实返回；不假设完整库存 |
| DeepSeek | 模型deepseek-flash，一次真实标题审计成功 | 规格exclude后独立title审计，不篡改exclude；后续复用缓存无二次付费 |
| 供应商原始参考图 | HTTPS原始807250bytes，sha256=0587266eef2e80d5fa062035db593befd334c44c1d0e388ac573826ee113346c | NoRedirect/TLS验证，无缩图/伪造；这是supplier reference不是generated original |
| 专属PG | 独立cluster，port63211，逻辑库catalog_one_product_20261118_a01；owner baseline+Alembic0001..0006 | accepted1，生产5432未连接 |
| 正式catalog HTTP | PUT source201，重放200/reused，GET200，tenant/product/source_generation一致 | batch/row/hash见HANDOFF；source_type沿用canonical映射，非另一个供应商真实调用声明 |
| 生图回传 | 当前task0/result0，尚未收到 | GET/只读PG一致；不能称三槽或图床真实结果已验收 |

## 故障修复记录

- 私有测试目录Python/子PowerShell写入拒绝：ACL诊断无可修复问题且未改权限；日志/state/PG写本仓gitignored任务目录，DPAPI ciphertext由顶层PowerShell复制到指定私有HTTP凭据路径，未落明文。
- DPAPI文件尾换行引起FormatException，改Trim后内存解密成功，未输出加密内容冒充使用。
- 现有StageHandlers拒绝空规则：显式使用历史文档九条规则配置快照，不伪称本轮读取飞书。
- CatalogStore拒绝无界普通engine：修复为既有create_number_engine；首次拒绝未激活商品。
- 独立审查发现failed upload恢复可能触发search：已修复在continue前检查终态，并增加定向回归。

## 真实结果回传验收就绪

`one_product_secure.ps1 verify`为只读PG+HTTP核对，收到后检查task/input_digest/source绑定、HTTP与PG资产元数据、逐URL下载真实字节hash。当前无结果，相关下载核对分支未实跑，不冒充完成。
