# 实施交付报告：美国市场图片批量潜力评分

- requirement_id：`us-market-image-scoring-20261118`
- task_id：`catalog-us-market-scoring-plan`
- attempt：`attempt-02-implementation`
- 用户实施授权：2026-11-18 09:45；session-614c6d94-cdfe-47d3-af3e-5a91e973367c连续（用户声明）。
- 现场：B-PC / DESKTOP-1PEVDUF / 选品程序 / `D:\Code\xuanping` / main。
- reviewed_commit：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，**仅HEAD基线**。本轮没有Git写操作/提交；实现含untracked文件，实际交付版本以18项SOURCE-HASHES为准。

## 1. 目标和整体阶段

本轮已按新授权从规划转为实际实现，没有停在模型选型或规则待确认。**已完成现有产品服务内的业务接线、离线验收与绑定实际源码hash的独立只读审查；未部署、未声称生产上线。**

**本需求离线测试通过；真实联调未执行。** 真实PG/外部模型/浏览器不作本轮默认门槛，未探生产、未索取/借用前序凭据。

最终本需求Python/API/真实仓储与解码等30项通过＋单独真实JS离线合同1项通过；必要限定旧回归120项通过。旧广域未全绿，首次670次执行/16 errors及取消重复广域/遗留跨工程fixture副作用在第5节和TESTS完整披露，不以局部通过冒充全库通过。

## 2. 已完成的真实接线及证据

| 用户终点 | 实际实现（源码路径，hash见SOURCE-HASHES/REVIEW） | 离线证据 |
|---|---|---|
| 前端配置OpenAI兼容LLM | 同catalog_service `/image-scoring`页面实际表单；GET/PUT `/api/v1/image-scoring/config`；image_scoring_store/secrets | API真保存/脱敏读回、key留空保持、真实Windows DPAPI合成密钥往返；JS提交后清空，不localStorage/URL/响应回显 |
| 配置修改新批生效，同批不漂移 | configs不可变版本＋settings指针；批次冻结version；预览expected_config_version CAS纳入幂等 | 改配置后旧批仍使用原model/key；旧预览409；UUID版本前后端合同复测 |
| 真实初筛/店雷达类目/图桥接 | source raw_rows→product_bindings/activations窄查询；image_scoring_bridge读取旧flow同run实际四stage证据；授权PUT prescreen按全canonical source摘要+代次绑定 | accepted不等于pass；exclude/未完成拒绝；类目仅原店雷达来源，不用默认long_pants；不同source/generation旧筛拒绝 |
| 用户一次选择多品、主动提交 | 页面分页/当前页多选/预览图数/确认费用；POST image-score-batches，每批1–50品 | Node真实JS+DOM/fetch fixture，只有确认才提交；viewer不可写；跨页清空选择明确显示 |
| 后台逐品实际图片请求 | 原catalog_service工厂挂载API、原app lifespan worker自动消费持久queued；一品多图OpenAI image_url data URI | TestClient实际app生命周期→真实仓储/worker→adapter/外层HTTPmock，实际PNG bytes+精确product/image标签，不是纯文本或demo脚本 |
| 持久结果/部分失败/历史 | image_score_batches/items独立结果，org/shop FK/activation归属、CAS领取与终态；GET batch/history | 一个成功一个超时unknown仍partial；真SQLite文件备份新engine回读，成功/未知输入hash保留；同键重放无新调用，新key重评历史两份 |
| 四维/总分/理由/图证据/风险/不足/版本 | vision严格四维0–100，程序round加权1位，不足总分null，market=US/live_market_data=false；保存模型/规则/prompt/schema与UTC完成时间 | 80/70/60/50→66.5，错误ID/证据/非法数值拒绝，缺图无标题降级，部分不足不调用模型 |
| 可跳过、不改原结论 | 同服务真实`/products`只读来源/初筛目录、评分页跳过返回；模块只写评分自有表 | 未选零任务/模型，原source证据未改；旧pass/exclude/候选/尺码等120项回归通过；未改eligible逻辑 |

前端不是孤立演示：直接挂到原`selection_pipeline.catalog_service.create_app`，复用现Web base/read.css与真实SQLAlchemy repository；原service runtime无需增加LLM环境变量。旧`web_read`独立应用不会被假装已经同端口拥有新写权限；实际页面随产品库API入口运行。`/`指向真实`/products`，导航打开`/image-scoring`。

新增迁移0007只管理5张评分表（settings/configs/prescreens/batches/items），不占用生成图片assets合同，不改原source/旧筛选表。真实PG尚未迁移；离线实际跑了0006→0007 SQL生成和SQLite外部PG替身。步骤见STARTUP。

## 3. 安全和业务边界

- 密钥仅后端DPAPI密文入PG，按org/shop/config_version加熵，旧批保留旧配置版本可解密；普通业务快照没有key。GET只有configured/版本/base_url/model，权限configure才可PUT，普通viewer不可发起付费操作。
- 图片默认公网HTTPS/443，DNS所有地址公网校验＋固定已核IP/TLS，禁重定向/内网/本机，最多8图/每图10MiB/累计30MiB/25MP，超时/解码失败闭锁。模型请求真实附图bytes，不是URL文本冒充视觉。
- 模型POST前持久化actual image sha256和input_digest，unknown失败也保留。`capture_basis=scoring_time_download_not_import_time_verification`：证明评分时实际发送的字节，**不证明原始导入时仅URL所指图片未变**。
- 初筛桥接为authorized_producer_attested：最小可追溯合同+真实flow exporter，服务不是重新执行全部原流程；不能把手填示意pass当真实业务事实。完整source摘要及真实flow generation必须匹配PG源代，不一致就拒绝。
- 原始XLS/XLSX没有真实样本/映射，未扩重写导入器；STARTUP给可执行canonical JSON/CSV导入、活动source绑定与旧flow快照桥接。这是明确上游原表映射缺口，不是用mock替掉业务adapter。
- 美国客群/季节未指定就保留未指定假设，live_market_data=false；不猜材质/舒适度/销量/排名/爆款概率；跨类目/版本不当同一销量基准。无网络研究服务、无生图/图床/AutoExcel调用。
- 网络结局unknown不自动重发；10分钟遗留running标unknown而非重新pending，显式新评才新key。成功不可因其他成员失败回滚。

## 4. 独立审查与修复

`scoring-review`只读审查并两次独立计算最终18项SHA256；不参与实现/测试，不把lead测试冒充审查者实跑。R1图像输入证据、R2初筛来源/代次、R3分页、R4配置预览CAS、R5会话归属与R6真实UUID版本兼容均修复后复核关闭，最终未发现未解决P1/P2具体阻断。REVIEW按实际hash绑定，SOURCE-HASHES含bytes/untracked分类；任一源码变更都需复核，不靠HEAD替代。

## 5. 测试与执行范围偏差（准确披露）

- 最终新功能：`tools/run_isolated_tests.py tests.catalog.test_image_scoring_integration tests.catalog.test_image_scoring_vision tests.catalog.test_image_scoring_ui`，30 tests / 2.300s / OK / exit0。
- 显式JS：`-m unittest tests.catalog.test_image_scoring_ui.ImageScoringUIContracts.js_contract_with_offline_dom_and_fetch_fixtures -v`，1 test / 0.234s / OK / exit0。因现有runner禁subprocess，此方法是显式合同入口，不混入默认发现；未新增skip。fixture已用真实32hex配置版本，修复数字版本假绿。
- 限定旧回归10模块：120 tests / 2.694s / OK / exit0；确切完整命令见TESTS，不与更早43项重叠回归累加。
- 首次4项页面缺Jinja失败、首次30项文件替身句柄清理失败，均最小修复且最终复跑通过；不吞error。
- 旧广域首次670 tests / 94.236s / FAILED(errors=16)：14个旧sidecar subprocess守卫错误，1个旧0005 offline head在线inspect错误，1个本轮JS混入guard错误（后者已改显式合同并实跑）。没有改旧测试/迁移或放宽守卫“刷绿”。
- 追查广域失败时发现本仓旧catalog_assets等测试setUp会复制其他工程的**合成fixture**。首次广域已触发此遗留测试副作用，不能声称绝无跨工程读取；发现后立即取消重复广域，后续只跑已核实本项目内120项旧回归，不再跟读其他工程。未读取其他工程env/真实凭据/私有checkpoint，旧sidecar执行被runner守卫阻止。本偏差单列，不以合成fixture等同获准访问。
- 初始Pillow/Jinja缺失；仅小型已采用栈依赖安装到`.image-scoring-deps/`，原venv/服务配置不改。pip最初卡全局cache临时文件，经本任务Python栈定位后终止仅本任务安装进程，改无缓存/项目.test-tmp成功；未删用户缓存。包下载不等于业务模型/API联调。
- 前端技能design-taste-frontend已加载；本轮只沿现Web做业务表单增量，未引营销框架/素材或浏览器大套件。HTML/JS/API有离线证据，**浏览器未验**，不伪报技能视觉gate或截图通过。

## 6. 保全、交付与下一步

main/HEAD未改，无branch/worktree/commit/push/merge/deploy。既有zip删除仍在，历史dirty/未跟踪成果未恢复/清理/覆盖；仅对原catalog_service和base/requirements做本需求增量修改，前序runtime/高清合同保持。未启停任何原服务，未连接5432/真实PG，未调用付费模型、真实供应商或生图。A治理路径只引用，不在B读取。

交付本目录：PLAN、REPORT、TESTS、REVIEW、STARTUP、commands.log、SOURCE-HASHES.json、SYNC-MANIFEST.json。manifest.files**只列前七份**，每项source_path/sha256/bytes/reviewed_commit；A仅scp这些脱敏文件，不源码/完整API响应/env/db/依赖目录。SOURCE-HASHES包括18项实际源码（含untracked新实现），只有hash/长度/状态，不包含源码内容。

当前终点：本轮代码实现、离线验收和独立审查完成，**不是生产运行完成**。下一步由运行负责人在单独获准的数据库/端口应用0007并按STARTUP配置真实vision服务、提交确切真实初筛与原表类目；真实联调以后执行才记通过。不再需要模型格式/四维规则的重复决策；原表自动映射/生产基础设施/视觉供应商可用性仍据事实验收。
