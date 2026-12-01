# B-PC 选品流程改造：独立实施交接简报

## 1. 身份与本次授权边界

- task：selection-plan-20261115；planning attempt：attempt-03；requirement：selection-refactor-20261115。
- 本轮核实仓库：`D:\Code\xuanping`，分支main，base_commit：`d1ba56de982677c89e6f663ddb73643f85cfa91b`。这是交接基线，不可替代实施时实时核验。
- 完整规划：`D:\Code\xuanping\plan\B-PC-选品程序-选品流程改造.md`。本简报与完整规划共同交付，哈希在交付回复提供；如冲突，以用户attempt-03最新确认及完整规划当前版为准。
- 用户已要求开始执行，但本会话因空间键变化**仅更新规划及生成本简报**；没有编码/安装/数据库/服务变更/提交推送/生产外呼。本轮不创建worktree，不切分支。
- **业务实施必须独立worktree、新session，禁止在main直接开发。** 新session需明确可写空间/允许测试和安装范围，禁止从旧规划里的历史授权推导生产权限。
- 当前技能目录：browser-skill用于实际浏览器操作，ACL技能用于意外权限拒绝；本轮仅静态规划，两项均不适用，主Agent与两名子Agent均未加载。新session按当时目录先加载适用技能；实际网页验收时需浏览器技能，不在当前规划会话访问生产网页。

## 2. 已确认方向（不要再次询问）

1. PostgreSQL保存完整业务事实与历史数据，替代持久业务SQLite；完整保存不等于向普通用户暴露全部字段。
2. 网页供其他用户查询。首版只有**只读商品列表、详情、筛选、批次进度、受控导出**；普通用户通过应用认证/授权访问，不能直接连接数据库或拿到DSN。
3. 飞书长期为**可选摘要通知/精简协作，不再全量镜像**；通知关闭/失败不阻塞选品和网页。
4. **旧查看入口和保鲜能力保留至新网页实际验收通过**。PG切换不是入口退役许可；代码合并、离线测试、演示截图不是实际验收。
5. 分层：通用能力/领域/类目规则/应用编排；牛仔裤首类目、属性提取/分类/标签/筛选可组合；模板硬匹配/语义选择/属性适配分离；本地导入和飞书规则读取解耦。
6. 增加滑档、贯通1688→autoexcel、最终S/M/L/XL/2XL方向已确认；**滑档算法细则未确认**。网页/PG可以先保留旧策略，不能自动启用推荐滑档。

首版排除：商品编辑、规则编辑、审批、导入、重评/重试/同步、图片任务、上架和autoexcel业务写入；受控导出所需审计/临时产物不是开放商品写能力。

## 3. 当前源码与现场证据

- attempt-03开始HEAD仍为上述提交，tracked staged/unstaged diff均空；唯一未跟踪文件是本目标旧规划，核对原SHA256为`A3E9C514FFDC22A29CEA69C0D7C9B1EDCF62013B2BB0FCC1107B7D5329CA0BA4`，与attempt-02交付一致。本次预期最终仅两份目标文档未跟踪。
- 仅一个worktree，未见.git锁，无开始时后台job；上一轮子Agent inactive。本轮两名只读子分析（网页选型`47796b6a-c9ed-4779-96ea-b35be62acc4d`、旧入口交接`0b8e458a-e84d-43aa-aae7-ea8f2f789d3f`）已全部返回并结束。
- 进程可见检查未返回目标条目，但不能证明整机没有并行任务；实施前需负责人确认占用，不读命令行或秘密来推断。
- 项目内未发现AGENTS.md或package.json，未发现现有FastAPI/Flask/Django实现；不代表所有外部系统没有网页，实际旧入口本轮未访问。
- `rules.py:8-9,349-395`已经原档S～2XL裁剪，README仍有旧描述；`size_mapping.py:37-83`独立滑档纯函数未接入生产链。颜色重复别名/排序和规范化存在分叉。
- 全持久化范围是26种显式业务表，完整清单见主报告，包括编号、付费回执、unknown和意图缓存，不仅Storage；具体DB实例数量/存量数据本轮未读。
- `cli.py:287-315`自动load_env并构造Storage；`storage.py:49-87`构造会建库/DDL迁移。**不能把CLI包成只读网页API。**
- `storage.py:625-647`进度含历史任务及当前pending混合口径，需要新的批次/代次查询契约。
- `autoexcel/delivery.py:466-484`现有create_export有远端预检/POST，**不能拿它做只读网页数据导出**。
- `storage.py:117-123`旧outbox没有sink/订阅版本；`feishu.py:642-655`总库/候选共享产品ack；`candidate.py:161-167`候选软失效不能丢。

## 4. 新session启动步骤（负责人执行，本轮未执行）

1. 明确新session空间键、仓库绝对路径、独立worktree目标、获准写目录及允许I/O/测试边界；不在当前main写代码。建议分支`refactor/selection-refactor-20261115`，worktree路径由负责人确定，示例`D:\Code\xuanping-worktrees\selection-refactor-20261115`只是建议。
2. 实时检查HEAD、branch、tracked/untracked变更、worktrees、并行任务和锁，记录与交接基线差异。发生基线变化先评估/rebase计划，不能reset/覆盖他人文件。
3. 当前两份文档未跟踪，**新worktree不会自动继承它们**。负责人显式复制经核验的文档或用经批准的文档提交传递，复制后核SHA256；不要复制.env、运行数据库、生产回执或整个运行目录。此会话不代为提交或搬移。
4. 新session首先读完整规划和本简报，按新目录的AGENTS/技能约定执行。确认每个共享文件的唯一负责人和集成人，不把“开始执行”扩展成任意生产外呼授权。
5. 优先派发下列A/B/C包；在T1/T2未决前不安装框架、不建立多套脚手架。在D1-D9未决前不改变尺码行为。

只读基线核验命令（新session使用，不会创建worktree）：

```powershell
git rev-parse --show-toplevel
git rev-parse HEAD
git -c core.quotepath=false status --short --branch --untracked-files=all
git worktree list --porcelain
git diff --stat
git diff --cached --stat
```

本简报不提供一键建库/上线/切换脚本，防止在错误空间键或main执行。

## 5. 优先可实施任务包（不等待栈/滑档定案）

### A：数据与查询契约（最高优先）

- 范围：common/domain/ports的接口草案及合成测试、26表/实例角色/直接读写者静态清单、身份/代次/快照版本、商品列表/详情/筛选/批次进度DTO。
- 交付：版本化DTO、字段敏感性分级、对象/字段权限矩阵、查询分页/排序白名单、产品数与阶段任务数/当前代与批次代的样例。
- 验收：纯合成输入，不读DB/环境、不改变原数据；错误/unknown/blocked不当成功；第二类目可表达；无业务算法变化。
- 所有权：公共DTO先由集成人合入，其他包仅依赖接口，不争抢rules.py/storage.py/cli.py。

### B：兼容入口与迁移义务（可与A并行）

- 范围：旧入口覆盖矩阵、候选软失效/人工字段、PG单事实源切换手册、sink义务台账、pending/unknown处置矩阵、恢复与验收剧本。
- 交付：每入口使用者/所需字段/保鲜水位/过期展示/验收责任；逐ID迁移分类不变量，合成“已远端成功但ack失败/旧快照晚到/候选失效”案例。
- 验收：PG切换后旧入口继续供最新PG事实或醒目标过期；SQLite不恢复writer；旧pending不伪造synced、unknown不重发；新摘要通知不回放旧全历史。
- 实际用户/入口盘点需要后续授权访谈或访问，本轮静态清单不能冒充线上确认。

### C：来源/规则端口及只读Web验收（可与A/B并行）

- 范围：SourceProvider/RuleProvider独立接口、本地导入绑定规则版本、ReadRepository/ExportPolicy契约、只读UI验收规格和合成数据。
- 交付：不实例化飞书的本地规则路径、缺规则fail-closed；列表/详情/进度/导出一致授权；XSS/IDOR/CSRF/SQL注入/CSV公式注入/限流/撤权下载测试规格。
- 验收：无生产外呼、无默认环境文件读取、无任意SQL/路径；导出与autoexcel写接口完全隔离。框架选择前不建设重复Web脚手架。

A/B/C是新session允许范围内的先行工作，不要求D1-D9先批准；实际代码/测试写入仍需新session已获准目录和边界。A/B/C完成后按主报告P1b/P2/P3、C1、W1/W2推进，P4/P5另等滑档确认。

## 6. 框架推荐与两个同类比较（均未选定）

| 候选推荐 | 同类一 | 同类二 | 推荐理由/代价 |
|---|---|---|---|
| SQLAlchemy Core | Django ORM | Peewee | 显式短事务/原子SQL适合现有状态机；Django引入整套模型框架，Peewee轻但复杂PG语义/迁移需更多自建；Core也需要人工设计锁/事务。 |
| psycopg3驱动 | psycopg2 | asyncpg | 可先保同步接口渐进迁移；psycopg2存量成熟，asyncpg适合全异步但本项目改动更大；不共享并发session。 |
| Alembic | Yoyo | Flyway | 与SQLAlchemy协同、版本化脚本；Yoyo轻量SQL-first，Flyway跨语言治理成熟但独立工具链成本较高；触发器/回填仍人工审查。 |
| FastAPI后端 | Django | Flask | Python查询DTO/API契约契合；Django内置管理权限强但本期无写管理，Flask轻但校验/契约需自配；FastAPI不自动解决认证授权。 |
| Jinja2页面模板 | Django Templates | Mako | 服务端页面和自动转义足够；Django模板更适合随Django，Mako灵活但本期无需模板嵌入复杂Python。 |
| 可选HTMX交互 | Unpoly | Turbo | 简单局部筛选/分页/进度；Unpoly完整但学习面新增，Turbo偏Hotwire生态；可先普通GET表单，不必引入。 |

推荐模块化Python单体、同域API/页面；不新增SPA/微服务/消息队列调度。部署服务/认证库若新增，再提交相应比较，不把未列依赖默默视为选定。版本/维护安全性/运行兼容需在选型时核实，本轮未安装或联网核验。

## 7. 受控查询与导出最低约束

- WebQuery独立端口，服务端认证、默认拒绝、按组织/店铺/批次对象和字段授权，列表/详情/计数/历史/导出一致；浏览器无DB网络直连或DSN。查询账号仅SELECT批准表/视图，迁移/worker/审计写账号隔离。
- 首版拟议接口GET products、product详情、batch progress；POST导出请求只产生审计/临时产物，不改变选品事实。接口未存在，名称最终随契约确认。
- 分页/排序白名单、绑定参数、页大小/复杂度上限、有界并发/连接池/statement timeout；错误和日志不泄露原source/rules/checkpoint/receipt或凭据。
- 建议批次进度默认固定批次成员代次；最新商品视图单列，不能混算历史任务数；投影通知延迟不是选品状态。
- 导出建议有限CSV，不调用autoexcel/模型/飞书/外部图片。固化授权范围、筛选/列/排序/快照、数量、文件hash；防CSV公式注入和控制字符，授权下载每次校验、私有产物短期有效、到期清理，限制行数/字节/时长/频率/并发。
- TLS、同域/CORS约束、Secure/HttpOnly/SameSite会话、CSRF、模板转义/CSP；身份由服务端验证，不信任浏览器自报角色。

## 8. 三个独立闸门与安全回退

### 闸门一：PG迁移/切换

经单独授权停全部writer、冻结水位、一致性备份（考虑WAL）、按依赖导入全部业务事实。逐表/逐ID校验行数、约束、hash、代次、检查点远端ID、编号、冻结body/幂等键、路由/outbox/unknown/intent、文件引用；不能顺带重算滑档。成功后PG唯一writer，旧SQLite封存只读，旧UI兼容投影仍更新。

### 闸门二：新网页实际验收

目标用户真实账号、实际网络/部署和代表数据完成列表/详情/筛选/进度/授权导出；功能/权限/安全/性能及撤权下载、旧入口覆盖、故障回退实测，记录版本/水位/结果/验收人。未通过继续保留旧入口与保鲜能力，不以截图/测试通过替代。

### 闸门三：旧全量镜像收敛

实际验收通过后负责人签认退役时间/保留期。旧页面标记停止更新日期及网页链接，逐项处置镜像义务：已确认成功保留；仍需投影的pending读回后精确ack；可证明未发且批准终止的记retired/superseded而非synced；可能已发的留持久待对账。unknown跨存储保留，不能清队列假装完成。摘要通知使用新订阅和幂等键，不回放全部历史。

网页故障回退到仍由PG供数的兼容入口；PG已经新写时不得直接切回旧SQLite。存储回退须再停写、导出增量含receipt/outbox/编号/unknown、反向校验，否则向前修复并暂停外部副作用。

## 9. 集中必要决策及阻塞边界

- **T1/T2 技术负责人+用户**：第6节DB栈与Web栈、是否HTMX、运行版本；各组件实现/安装前决定，不阻塞A/B/C。
- **A1/E1 业务/安全/数据负责人**：身份设施/角色作用域、可见字段/历史、进度口径、导出格式列/配额/有效期/审计保留；真实API与导出开放前决定。
- **O1/M1 运维及业务验收负责人**：旧入口清单/水位阈值、验收人/SLO、PG部署/备份/TLS/停写/RPO/RTO、单worker还是多机、原图片/Excel二进制存储布局；PG切换和真实验收前决定。
- **N1 业务/迁移负责人**：摘要受众/事件/频率/人工协作字段，飞书规则编辑是否保留，旧outbox退役/unknown对账责任；关闭通知不阻塞网页。
- **D1-D9 业务负责人**：滑档触发、交集、过滤顺序、断档、整色越界、重复别名、五档完整性、部分越界、状态归属，主报告第5节有推荐与实例；仅阻塞滑档P4/P5，不阻塞PG/Web。
- **H1 实施负责人**：独立worktree、新session空间键/路径、文件所有权、允许安装/合成测试范围；任何编码前核实。不重复征询是否PostgreSQL/是否网页。

滑档推荐仍未批准：显式策略、不取交集、温厚后滑档再S～2XL过滤、不压缩断档、裁空颜色阻断、同色别名冲突阻断、首期不强制齐五档。示例L..4XL→S..2XL；3XL/6XL→S/XL；不是立即实施默认值。

## 10. 测试事实、未来命令与回交要求

- attempt-03没有跑测试/启动服务/浏览器验收。attempt-02历史环境`py -3`为Python3.12.0，python不在PATH；严格守卫的10项同步纯规则通过，另17项异步初始化被loopback网络守卫阻断，不是全量通过。新session需重新核验环境。
- 当前已有真实命令（后续获准隔离临时DB/文件测试后执行，本轮不执行）：

```powershell
py -3 -B -m unittest discover -s . -p "test_*.py" -v
py -3 -B -m unittest -v test_size_mapping test_text_business_rules
py -3 -B -m unittest -v test_recovery test_feishu_incremental test_batch_stop test_guarded_resume
py -3 -B -m unittest -v test_autoexcel test_image_delivery test_delivery_manifest test_delivery_runner test_continuous_delivery
```

- PG/Web新测试入口尚不存在，实施后报告真实命令/环境/结果，不编造现成命令；只读API零业务写入、权限越权/导出防注入/unknown不重发、旧入口连续性均须新增覆盖。
- 回交格式：任务/session/worktree/分支/base commit，改动文件及责任、执行命令与退出码、合成/真实验证范围、状态/迁移版本、未决/阻塞、未触碰范围、文档/产物路径hash、下一阶段闸门。未经授权不提交推送、上线或生产外呼。

## 11. 新session自足启动提示模板

> 继续selection-refactor-20261115，读取已验hash的完整规划attempt-03和本实施简报。PostgreSQL完整事实源+只读查询网页+可选飞书摘要已确认，旧入口保留到网页实际验收。先核实当前空间键/独立worktree/非main分支/base commit/dirty和任务占用，未满足则不编码。按已授权范围先实施A数据查询契约、B兼容/义务台账、C来源规则与Web验收契约，不等待滑档但不修改尺码行为。SQLAlchemy Core/psycopg/Alembic/FastAPI/Jinja2/可选HTMX均待选，不默认安装。普通用户不直连DB，网页不包装CLI或autoexcel导出。列出文件责任与测试I/O范围，加载适用技能；独立任务仅在互不覆盖范围并行。生产数据库/服务/网络/上线须独立授权。回交真实Git状态、测试证据和下一闸门，不把规划说成已上线。
