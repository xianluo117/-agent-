# Software / 选品工作台：美国市场图片批量潜力评分实施计划

requirement_id=`us-market-image-scoring-20261118`；task_id=`catalog-us-market-scoring-plan`；attempt_id=`attempt-02-implementation`；session=`session-614c6d94-cdfe-47d3-af3e-5a91e973367c`（用户声明连续）。

## 已确认与边界

2026-11-18 09:45用户批准实施，覆盖attempt-01仅规划限制；空间仍为B-PC / DESKTOP-1PEVDUF / 选品程序 / D:\Code\xuanping / main。同目标普通单写流程，无worktree或Git写操作；不commit/push/merge/deploy，不调用真实供应商/模型/生产PG，不启停已有服务、不读取env/私有checkpoint或A工程。A治理目标仅引用用户给定路径，B未读取。

用户已确认OpenAI格式、前端可改base_url/model/api_key；四维视觉吸引/设计辨识30%、场景展示25%、美国客群风格假设25%、可见差异化20%，每维0–100，程序round(sum(score*weight),1)。任何信息不足total=null；live_market_data=false，不推测销量、材质或舒适度。真实初筛＋店雷达类目输入，不以导入accepted或默认long_pants替代。

## 基线与保全

main/HEAD=`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，HEAD仅基线，交付依赖SOURCE-HASHES绑定当前dirty/untracked实际内容。项目AGENTS递归glob仍无，09:51重核状态与attempt-01继承dirty一致；可见Python/Node/PG进程，不探端口/命令行、不停旧服务。

保留原有`.gitignore`、docs/catalog-service.md、catalog_service_runtime.py和catalog_service.py先前修改；catalog_service.py只增量改工厂参数及挂载评分，不重写前序高清结果逻辑。zip删除不恢复，不reset/clean/stash/覆盖旧未跟踪成果；attempt-01交付不修改。

## 执行切片、负责人和依赖

| 切片 | Owner/范围 | 依赖 | 实际完成 |
|---|---|---|---|
| I0 现场与短计划 | lead；本目标plan/交付 | 用户实施授权 | 基线/进程名只读核实，保全旧成果 |
| I1 真实桥接/存储/配置 | lead；image_scoring_schema/store/secrets/bridge、0007 | I0 | 全canonical source＋generation初筛绑定、活动来源窄查询、DPAPI版本配置、持久批次CAS、幂等与历史 |
| I2 图像推理 | llm-audit仅新vision模块及测试；lead串行补输入证据回调 | I1输入合同 | 一品多图实际bytes→解码→hash→data URI；安全公网HTTPS；四维严格输出/程序总分/不足 |
| I3 Web新页面 | scoring-ui仅新image_scoring HTML/JS/CSS及UI测试；lead单写service/base/真实目录页 | I1路由合同 | 配置保存脱敏读回、多选预览CAS/确认、分页、批次/历史、只读viewer、跳过目录 |
| I4 接线/worker | lead；catalog_service工厂与image_scoring_api | I1–I3 | 原服务lifespan消费PG队列，逐品保存、unknown不自动重发；无需独立demo/脚本发起 |
| I5 验收/审查 | lead运行；scoring-review只读审查18项hash | I4 | 30项Python＋1项JS新功能通过；120项限定旧回归通过；R1–R6修复复核闭合 |
| I6 文档交付 | lead | I5 | 本目录八份白名单文件，manifest只列前七；源码不scp |

不新建业务框架/Redis，不改旧筛选规则或eligible。两名实现同事写范围互斥，公共入口/迁移只由lead串行整合；审查者未参与实现，按最终hash复核，不拿首审过期hash冒充终态。

## 实际数据/API/UI方案

- 五张新增表：image_score_settings（当前版本指针）、image_score_configs（版本、endpoint/model、DPAPI密文）、image_score_prescreens（每源代不可变初筛引用）、image_score_batches（版本及幂等）、image_score_items（输入/状态/独立结果/历史）。org/shop复合隔离与tenant FK，关联原product_activations，不挤入generation_results，不改原raw_rows。
- 初筛采用显式read-only旧flow exporter，读取同一run/generation的sku/spec/title/category成功且通过证据，冻结完整canonical source digest。PG桥接仅product:write可操作，必须匹配当前活动商品/代次/来源摘要，记录authorized_producer_attested，不声称服务端重跑全部筛选。原始XLS/XLSX映射仍无真实样本，使用可执行canonical合同，不扩写导入器。
- GET /api/v1/image-scoring/products来自真实活动source/raw_rows，类目仅dianleida_category或明确原表source_fields中文列，不用文字默认category。缺初筛不可提交；已有初筛但缺图/类目保留insufficient_input项且不付费。
- /products为同产品服务上的真实窄目录页；/image-scoring为实际配置/多选/结果页面，复用现Web base/read.css。不是启动旧demo。旧web_read独立app不被默默跨进程重定向，评分入口位于真实catalog_service部署。
- 配置GET仅configured/base_url/model/version；PUT需configure权限，key后端DPAPI持久，不回显、不存浏览器。预览版本CAS，修改只影响下一新批，不改变已冻结批次；旧密文版本保留以保证排队同批一致。
- UI一次选当前页多个产品（每页50，明确翻页清空选择），每批1–50品；后台并发基线1、一品/请求可同品最多8图。实际bytes解码/输入hash在模型POST前持久；失败/unknown保留其输入。只含URL的导入不证明导入当时图片字节，capture_basis明确为scoring_time_download_not_import_time_verification。
- 结果按产品保存四维/总分/简短理由/可见证据/风险/信息不足/模型版本/规则版本/时间，所有历史仍可读。重评分新key新批，成功不被其他失败回滚；unknown先对账，不自动重发。

## 验收与准确阶段

离线验收通过：30项Python关键路径＋单独1项Node真实JS fixture；限定项目内旧回归120项通过。SQLite是PG替身，HTTPmock只替外部模型/图下载；SQLAlchemy仓储、API鉴权、桥接、worker、DPAPI、Pillow解码均为真实代码。真实PG/外部模型/浏览器联调未执行，不把安装依赖的包下载当模型调用。

旧广域首次670次执行/16 errors未通过，包含遗留sidecar子进程守卫冲突、旧0005在线inspect的offline head错误，以及本轮已修正为显式独立入口的JS合同混入guard问题。发现旧资产测试依赖其他工程合成fixture后停止重复广域，改用已核实范围的120项旧回归；未篡改旧测试/新增skip/放宽守卫。详见TESTS及REPORT偏差披露。

回滚：本轮未迁真实DB/部署，无生产回滚动作；将来部署前备份，0007降级会删除本模块评分与密文历史，必须先导出备份并另行授权，不删原商品。回退应用时不启本评分lifespan，原流程独立；不要删除unknown意图以绕过重试保护。

当前整体阶段：本轮业务实现＋离线验收＋hash独立审查完成；交付源码仍dirty/untracked，未提交、未上线。下一步由运行负责人按STARTUP部署迁移及配置真实视觉模型；不是等待模型/评分规则重新决策。
