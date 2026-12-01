# 独立只读审查

us-market-image-scoring-20261118 / attempt-02-implementation。

审查者：`scoring-review`，独立于lead、视觉实现者及UI实现者。只读源码并两次独立Get-FileHash，未改文件、未运行测试/服务/网络/API/PG/env/Git。lead负责修复与回归；测试结果只在TESTS按实际执行记录，不冒充审查者实跑。

## 最终结论

**绑定下列18项最终源码SHA256，R1–R5及复核新增R6均已静态关闭；未发现仍阻碍本轮功能闭环的具体P1/P2问题。** 首审期间lead正在修复的旧hash没有冒充最终版本，修后重新冻结并复读/复算。

| 发现 | 严重度 | 修复与独立复核证据 |
|---|---|---|
| R1 仅冻结URL，失败无真实图像证据 | P1 | vision:265–277实际图片字节hash/input_digest/capture_basis，先on_input持久再:284模型POST；api:28–29接线；store:294–307持久，unknown不删input。 |
| R2 初筛仅三个展示字段摘要，旧代可套新代 | P1 | bridge:14–17完整canonical source摘要；:27–31代次＋digest校验；:33–49四stage完成/通过；store:157–159传当前目标代次严格比对。 |
| R3 只有前50个产品/批次 | P2 | JS:116–127,193–207,270–274处理next_offset；HTML:33,37,48明确当前页选择/翻页；翻页清空选择及预览。 |
| R4 预览后配置可被静默更换 | P2 | JS:213,253带预览版本；store:201–216验证32hex、纳入幂等摘要并CAS；api:102–105允许读脱敏profile，PUT仍需configure。 |
| R5 切会话旧租户DOM/JSON竞态 | P2 | catalog_products.js:26,30清DOM并限制旧epoch失败提示；scoring JS:47–50解析JSON后再核epoch。fixture包含断开期间旧JSON返回。 |
| R6 UI只接受整数版本，后端实际UUID字符串导致真实用户不能提交 | P1（复核新增） | JS:212改为32hex字符串验证；UI test:90,127,150使用真实字符串fixture。lead随后最终30项Python＋1项JS实际通过，不用初版数字fixture假绿。 |

## 准确保证范围

- `capture_basis=scoring_time_download_not_import_time_verification`证明评分时下载/实际发送图片字节，不证明仅含URL的导入文件在导入时图像未变。
- 真实初筛桥接为`authorized_producer_attested`；服务核scope/来源/代次/四阶段合同，不宣传为评分服务重新执行全部选品。初筛缺失不能accepted兜底。
- 0007只操作本模块表；未发现改原来源/pass/exclude/eligible的迁移语句。真实PG迁移仍未执行，不能由静态审查推导通过。
- CAS领取与unknown处理未发现自动重发同一已领取成员的具体重复付费路径；新评分明确新批新key。
- 未发现配置回读/错误路径直接泄漏key的具体问题。加密为Windows DPAPI，不是跨平台凭据产品。
- 单品/每请求，有限顺序worker，无Redis/新框架；保留成功与历史，不因部分失败推翻原流程。
- 原始XLS/XLSX无样本映射、真实PG/外部模型/浏览器均属于未验边界，不由审查盖章为生产可用。

## 最终绑定清单（审查者独立计算并复算一致）

| source_path | sha256 |
|---|---|
| selection_pipeline/image_scoring_schema.py | e928a7b7f5c40cf40ed46f8f50b9dd047cfc5a134698f711650420ff0eab0e6b |
| selection_pipeline/image_scoring_secrets.py | f0a99fe65d4aed727274b95f3e6f7e40a0a960647badc22e3cbffab3d63faf9f |
| selection_pipeline/image_scoring_bridge.py | d78101f3911915b3698b4e4268a4fcb0ffc4d301e8dfec2197006d90934146c3 |
| selection_pipeline/image_scoring_store.py | 8284f98219711c75771769d6ef3bdb162849f174f97bb35b64007d03a437b626 |
| selection_pipeline/image_scoring_api.py | 102f35ece1d87b40192489031902450c5275c7e33ca028e56f712e1eeec15f69 |
| selection_pipeline/image_scoring_vision.py | 92e5919f27029895e4c3389d714a23ac562f3bd94220f6fac4bfcfd8d6fe7053 |
| migrations/versions/0007_image_scoring.py | 566e83b567afc14db506c4cb4b78693e0fb95815b177e3da3cd933c55c07c2e6 |
| selection_pipeline/templates/image_scoring.html | 689c6273f793fc89a5d930ce6f0c47157274df023664fd26a6fe95b315faaf2b |
| selection_pipeline/templates/image_scoring.js | 62d5799d56692f5dd8c385f07361607175d9840f8c4e842fe0b522ffff938776 |
| selection_pipeline/templates/image_scoring.css | 87696a8ae06705c221930486bd7b1507490e8a908deeb1fa10dbe3d44ecd6cd0 |
| selection_pipeline/templates/catalog_products.html | 774b119c45b240835243bfafcfebf1c6ebd33f26331cfdd0b73cf4eff09da0e6 |
| selection_pipeline/templates/catalog_products.js | 008777b3bf0d3380af1146bb58f40d32246c11f3cb5db9905797a8654119d287 |
| selection_pipeline/templates/base.html | 9fc609fc0c49eeacabf996217eae6c2e57ef9c28653d78e11ada5176a0c237b0 |
| selection_pipeline/catalog_service.py | 243b88b919618f5f7dc273d7eb929df021a9bc1d174af598ace5312447e29a3a |
| tests/catalog/test_image_scoring_vision.py | 112a1200e3b37d592ba009f362373ad1db968e2ee141730d9117f0161806b6d7 |
| tests/catalog/test_image_scoring_integration.py | c9c7f14f29165c2f258fc432da8c5a987fbe5125c8f8ff482815d7c52225b5d7 |
| tests/catalog/test_image_scoring_ui.py | 7061ccc550e19655485416964a84ca76a5b2fbeaab98f010bdc268e4f7a930df |
| requirements-catalog-service.txt | 9dab957fef02d03c141cc77fa5a9ab41221567029d4f9a30af883a53a9d6272b |

同一集合由lead生成SOURCE-HASHES.json（含bytes与HEAD仅基线）。任何上述源码后改必须重核相关审查，不拿HEAD代替dirty/untracked真实hash。此文是审查记录，不携带源码/凭据/DB或完整模型响应。
