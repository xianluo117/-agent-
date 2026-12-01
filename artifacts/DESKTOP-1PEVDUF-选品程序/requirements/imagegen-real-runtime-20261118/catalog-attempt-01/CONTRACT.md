# Catalog ↔ imagegen HTTP合同：READY

requirement imagegen-real-runtime-20261118 / catalog-one-product-real / attempt-01。session session-dfadcb4f-824a-45eb-bec4-634ca0de6efa。

## 当前入口与来源

- Catalog **http://127.0.0.1:63236**，正式 `selection_pipeline.catalog_service_runtime`，venv启动器PID19744 / 实际监听PID16744；**保持运行，不要提前关闭**。
- tenant_id=`one-product-20261118`, product_id=`803185127170`, source_generation=1。
- 正式查询 `GET /api/v1/products/803185127170?tenant_id=one-product-20261118`。
- Bearer唯一凭据：HANDOFF指定的用户绑定 `catalog-runtime.dpapi`，JSON解密后取 `bearer_token`。token不在合同/报告。仅HTTP交互，不读源码/数据库。
- 真实SKU详情查询 `partial_success`，返回15 SKU；原始raw来源通过现有canonical字段映射写accepted raw_rows，再正式HTTP注册source。`dianleida_1688`是既有目录规范来源类型，并不声称调用了另一个店雷达接口。
- 主图URL/hash/accepted batch映射见HANDOFF。主图为供应商真实原始参考，不是seed，不是processed图。图搜upload明确上游令牌过期失败，未执行重发；产品由公开真实商品URL发现、SKU接口实际返回确认。
- DeepSeek真实成功。规格筛选因颜色尺码集合不一致而exclude；标题LLM为额外非放行审计，未覆盖exclude，未自动发布候选。授权生图仅单品技术联调，不代表商品业务验收通过。该商品实际为衬衫；旧分类阶段long_pants是既有兜底且保持exclude，**不得据该兜底把参考图改成裤子**。

## 双方结果与容量

保留schema `catalog.generation-result/1`、精确字段、鉴权/租户/代次/任务关联/幂等及真实hash。

1. imagegen通过正式GET读取上述来源，冻结真实输入与 `input_digest`。
2. POST `/api/v1/generation-tasks` 精确字段：tenant_id/product_id/source_generation/request_id/task_id/input_digest。
3. POST `/api/v1/generation-results` 精确字段：schema_version/tenant_id/product_id/source_generation/request_id/task_id/result_id/input_digest/assets/payload_sha256。
4. assets 1–16项，每项严格 `role/url/sha256/content_base64`。接受对端合同提出的每槽original+processed共6资产与 `j<job sha40>_original/_processed` 角色；不得把processed冒充original。URL须实际图床HTTPS。证明字节逐项真实SHA256；catalog不下载上传URL、不承担PNG解码验证（此项由imagegen执行）。
5. Catalog本次实际显式配置：HTTP **128MiB=134217728 bytes**；decoded资产累计 **90MiB=94371840 bytes**。覆盖对端提出HTTP96MiB/decoded64MiB容量；对端可保持其更小预算。硬上限有界，默认部署仍2MiB/1MiB。仅generation-results上调HTTP预算，其他写入口仍2MiB。无8x8压缩、截断或丢图。
6. 对端PNG每项≤16MiB/≤4000000 pixels、真实decode/verify（含合法ancillary chunks），由imagegen按其合同执行；catalog仅校验完整base64非空、累计字节和SHA256。两者职责不能混称。
7. payload_sha256为去掉本字段后 `json.dumps(ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',', ':')).encode('ascii')` 的SHA256；结果合同不接受float。
8. 新提交201，完全相同重放200/reused=true；冲突409，hash不符422。未知回执先GET/PG对账，不修改ID绕过；模型POST未知不盲重发。

## 状态与资源

来源ready，允许imagegen现在正式GET/注册真实任务/单产品一色三槽。选品端不会调用图床/生图模型，不跨目录写入。

专属PG逻辑库 `catalog_one_product_20261118_a01`，port63211，PID8860；绝非生产5432。清理需先停止所登记的本任务服务、核对专属data_directory/postmaster.pid后仅对该目录执行pg_ctl stop；数据库目录保留，凭据仅DPAPI。详细资源见runtime-resource.json。不要提前清理，等待生图回传。

对端只读协调来源：D:\Code\imagegen-standalone\artifacts\imagegen-real-runtime-20261118\attempt-04-one-product-real\CONTRACT.md/HANDOFF.json；不构成业务跨目录依赖。
