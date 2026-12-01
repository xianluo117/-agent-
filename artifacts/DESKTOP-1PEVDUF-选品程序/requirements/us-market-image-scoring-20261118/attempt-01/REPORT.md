# 现场核实与规划交付报告

- requirement_id：`us-market-image-scoring-20261118`
- task_id：`catalog-us-market-scoring-plan`
- attempt_id：`attempt-01`
- 日期：2026-11-18（现场 +08:00）
- 唯一核实工程：`D:\Code\xuanping`；新目标新会话，不续接前序单品业务。
- HEAD基线：`6c1d349a6bb2eed50127f5ff3e360db007ad6c8e`，分支main；dirty源码不是该提交的已提交内容。

## 交付与结论

**本次完成的是现场核实和可实施规划，不是功能实现。暂停在业务模型与评分规则等决策，等待A/业务负责人确认；不自动进入实施。**

正式B规划复用本项目已有 `plan/` 目录约定：
`plan/B-PC-选品程序-美国市场图片批量潜力评分.md`。
用户建议的 `docs/plans/` 未另建同名副本，避免两个正式版本；同字节同步副本为本目录 `PLAN.md`。A治理文件仅按用户说明登记，本轮没有猜路径、读取或修改A工程。

推荐：独立可选批次评分，UI一次选多个产品，首版每次LLM请求一个产品（可多图），有限并发；使用支持视觉的OpenAI-compatible Chat Completions业务profile复用客户端，明确原生视觉协议作替代方案；模型具体供应商/model未选。维度与权重待确认，建议0–100类目内固定维度、程序计算总分，独立风险和信息不足；不将模型直接总分默认为已批准规则。

推荐产品级持久批次与独立结果，带租户/org/shop、product_id、source_generation、初筛引用、图片实际字节hash、类目来源、模型/评分/提示/schema版本、UTC时间和可回读结构；成功逐品保存，部分失败不回滚，重评分显式触发。跳过/失败不改变旧pass/exclude、eligible及原流程。缺图或图不可读不退纯标题冒充看图。没有实时市场数据不编造销量/排名/爆款概率，不新增网络研究服务。

## 核实要点（完整证据见PLAN第2节）

1. 项目内未发现AGENTS.md。git只读确认main及既有dirty；未建分支/worktree、未作任何Git写操作。
2. `catalog_import.py:80-170`实际为canonical JSON/CSV来源解析；raw dianleida映射明确UNVERIFIED。accepted是来源有效，不是初筛通过。真实原始表格/初筛UI闭环未核实，不伪称已有。
3. `stages.py:56-74,80-148,171-232`现有筛选基于SKU/标题文字、长短裤分类；不是通用美国市场类目评分。Web `read_list.html:10-22`无多选评分入口；DTO无图，事实库与只读投影不能假设已接通。
4. `catalog_service_schema.py:10-64`和`catalog_service.py:136-220`有tenant/org/shop、来源激活代次、任务/结果绑定；原生成资产合同严格且要求assets，不能塞评分字段。GET仅当前代图片结果，新增评分需独立持久与回读。
5. `llm.py:96-133`能构造image_url多模态请求，但`stages.py:72-74,184`现有主链不传图片；颜色识别另有视觉承载先例，不是潜力评分实现。`deepseek-flash`/VISION命名或开发Agent模型不能证明业务vision。未读真实key、运行配置或开发Agent档案。
6. 旧`catalog_runtime.py`绑定旧任务/cluster，不能当新需求运行环境；本轮未启动factory/服务，未连接PG。

## 最少待确认

1. 确切vision供应商/model/profile和协议、图像外发及数据留存、费用上限；推荐兼容视觉入口，必要时明确原生适配。实际能力联调前标未验证。
2. 评分业务规则：固定维度权重还是直接总分、类目rubric/锚点、美国目标客群及时间假设；推荐不足总分null、不设自动筛选阈值。
3. 采用哪个真实初筛快照、类目来源及查询桥接；批准UI多选/一产品每LLM请求、图数/批量/预算上限与授权角色。

## 执行与排除

本轮只读glob/read/grep、Git状态/HEAD/分支/diff摘要与时间；新增本需求正式规划和本目录四份脱敏交付文件。两名同事仅做只读源码审计：`llm-audit`及`catalog-audit`，均已返回完成；未委派写文件、测试或API。

既有修改的`.gitignore`、`docs/catalog-service.md`、`selection_pipeline/catalog_service.py`、`selection_pipeline/catalog_service_runtime.py`与既有`temuautoimage-main.zip`删除保留；旧未跟踪成果未覆盖/移动/删除/入包。没有读取其他工程、私有凭据、完整API响应或DB；没有网络研究/外部API/付费调用、安装依赖、服务操作、Git提交/分支/worktree操作。只读diff的LF/CRLF提示没有触发格式化或修复。

首次组合shell末项Get-Item查询缺失AGENTS产生exit1，随后Test-Path=false且Git基线命令exit0确认原因；首次本需求artifact根glob不存在返回os error2，是尚未创建，不是权限拒绝，未绕过访问控制。详见commands.log。未出现sandbox访问拒绝，未修改访问控制策略。

## 验收状态

**规划阶段，未运行测试；真实联调未执行。**

PLAN第10节给出后续离线单元/mock/fixture验收：多品、同品多图、部分失败、缺图/不可读/类目不足、结果归属、跳过不影响旧流程、持久保存/回读、幂等/显式重评、评分schema、权限及UI薄接线。未运行任何测试命令，不把历史报告测试数字转为本需求通过证据。真实PG/外部模型不是默认离线验收门槛；真实能力验证若以后获授权另记结果。

## 同步与回退

`SYNC-MANIFEST.json`只列PLAN.md、REPORT.md、commands.log三项的source_path/sha256/bytes/reviewed_commit，HEAD仅审核基线，不等于dirty源码对应已提交实现；manifest不含源码/环境/DB/秘密，不自列哈希。A可按三项scp后核验字节与SHA256。报告交付不改变“待模型/规则决策、未实现”状态。

本轮无业务回滚需求，保留所有原成果；仅本需求新增文档可由负责人核定绝对路径后撤回。以后实施默认关闭、先停新评分入口/领取而非停原服务，保留成功结果与unknown意图；数据库降级需独立授权/备份。分支/worktree实施时按实际并行与dirty归属重新决定，本轮未创建。
告知A：本需求规划终点已达成，业务实施仍暂停待上述决策。
下游应以manifest校验后的PLAN为本次版本，未来实现报告必须另行记录真实提交、测试和联调状态。
校验范围仅文档一致性、交付文件存在性及哈希，不冒充业务单元/集成测试。
保留约束：不读取或打包前序单品私有checkpoint、env、数据库或API完整响应。
本报告不要求A同步任何业务源码或现有报告。
如初筛或类目真实查询合同仍缺失，实施owner须先确认依赖，不能自行补造。
