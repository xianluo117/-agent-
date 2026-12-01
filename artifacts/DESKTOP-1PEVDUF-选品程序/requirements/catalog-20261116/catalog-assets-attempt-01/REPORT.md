# 输入图片资产与生图交接：阶段报告

- requirement_id: catalog-20261116
- task_id: catalog-assets-20261117 / attempt-01
- 时间：2026-11-17 15:53 Asia/Shanghai先落盘阶段证据，15:58更新最终交付证据。
- 工作树：D:\Code\xuanping-worktrees\catalog-20261117
- 分支：catalog/catalog-20261117；HEAD：4d1c6bcf6ffc1dd6b31b8ce30e4e634075c54aa4

## 小目标与实际完成
已先更新 plan/B-PC-选品程序-输入图片资产与生图交接.md，再新增 selection_pipeline/catalog_assets.py。模块通过已交付独立生图侧车CLI freeze/consume复用 imagegen.input/1.0.0、imagegen.result/1.0.0；不导入其内部应用，不修改独立生图源码。
资产登记保留显式source_type/source_record_id/source_snapshot_sha256，以及经真实合同验证的product/assets、各图片sha256。结果经既有CLI实际验证后关联原source/product/input assets。重复冻结校验原始draft与已冻结资产；内容或来源冲突拒绝；外部失败不发布成功登记/回执。
已记录原有未提交源码SHA256和Git状态，未覆盖、清理、提交或推送原成果。writer进程观察未见Python但不能据此宣称writer已隔离；不碰业务数据库。

## 未完成与整体阶段
当前属于“离线显式资产交接最小增量”，不是catalog全链路完成，更非生产上线。自动catalog权威映射未实现：所有tenant/product/color/SKU/上游snapshot必须显式提供，mapping_status=explicit_unverified；来源hash为调用者声明，不验证它对应真实采集源文件。1688在线采集、PG资产持久化、自动派生商品关联、向量及真实模型均不在本轮实现。
R2/COS真实adapter未实现、未安装SDK。两方案与推荐见规划：分别官方SDK薄适配（推荐）或经兼容确认的统一S3客户端；不擅自替用户决定，不以fake宣称真实adapter。独立工程现有合同仍含其原destinations字段，本模块不改wire schema、不向生图塞桶管理；这是兼容边界，不代表R2/COS接线已交付。

## 验证
本轮实跑（不引用历史557项）：
- 新增测试首次11项、1 error：外部进程OSError未转ValueError，已修复；之后14项通过、16项通过。最终冻结源码复跑16项全部通过（31.806秒，无skip，exit 0），见 affected-tests.log。
- 既有受影响回归：`tools/run_isolated_tests.py test_catalog_import test_image_delivery test_image_executor test_image_smoke`，37项中36通过、1模块加载错误，exit 1：当前测试解释器无PIL，见 regression-tests.log。未安装新依赖、未诊断旧环境。
- 明确可运行子集：`tools/run_isolated_tests.py test_catalog_import test_image_delivery test_image_smoke`，36项通过，exit 0，见 regression-supported.log。
- 未跑全量：已知当前解释器缺PIL，加之优先完成最终源码受影响验证及审查；不将未运行模块记为通过。
- python裸命令不可用，直接采用已存在的 `D:\Code\imagegen-standalone\.venv\Scripts\python.exe`，所有测试加-B。
- 真实业务路径运行freeze/consume/PNG/schema/hash/关联校验，模型/存储/图床仅独立程序已有fake；包含真symlink拒绝、登记存储失败不记成功及重放拒绝、缺图/hash/来源冲突、结果关联和幂等。
- 原有11个未提交源码/测试文件hash全部未变，见 PRESERVATION-CHECK.json；不代表系统级writer隔离证明。
- 最终源码清单 SOURCE-HASHES.json 与独立静态审查 REVIEW.md 绑定；审查发现并修复外部异常类型和原始/包内部链接校验，未把静态审查冒充执行测试。
真实PG、1688、桶/图床、付费模型联调均未执行；不索要或读取凭据。

## 独立审查结论与剩余风险
最终业务源码SHA256：`b3b1ef1a70cf7b621cb13d99ef64d05865152672c4cad0058b1c956999f169c0`。只读reviewer接受收窄的离线交付范围，未发现新的范围内阻断项；完整意见见REVIEW.md。
来源快照hash仅上游声明，输出明确 `source_snapshot_verification=caller_claim_unverified`；**真实验证的是图片内容hash和既有任务/结果承诺，不是来源快照真实性或catalog授权**。
本地registry/receipt为create-once但非崩溃原子发布；IO中断可能残留部分文件，包已发布但登记写失败也不支持自动恢复认领，必须人工对账。不以文件存在当成功，不宣称生产ready。

## 下一步
1. 后续独立增量补本地登记原子发布、崩溃恢复和相应故障注入测试。
2. 确认来源快照证据输入及权威catalog字段映射后再自动关联，避免猜测。
3. 确认R2/COS SDK方案再实现真实adapter及mock调用语义测试；真实联调另行授权，不扩大本轮范围。
4. 在已有项目测试依赖齐备的授权环境补跑缺PIL模块及全量回归；本轮不安装或修理旧环境。

## 启动/演示与回滚
CLI为 python -B -X utf8 -m selection_pipeline.catalog_assets --imagegen-root <独立程序目录> --python <Python绝对路径> freeze/consume；详细可复制命令见USAGE.md。
回滚：停止调用新增模块，保留登记、回执、包和日志；不自动删除任何文件。无commit/push/merge/deploy/生产写。
