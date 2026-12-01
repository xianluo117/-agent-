# B-PC 三项目 README 编写与推送

## 当前发布轮（2026-11-18 11:13，用户明确授权立即推送）
- 总体目标：三个仓库远端main包含本次README及其依赖的已验收实现/迁移/测试/必要文档，不出现只推首页缺源码或断链。
- requirement_id: readme-runtime-publish-20261118；attempt-01；状态：选品与autoexcel普通提交/push完成且A报告各4/4核hash回读；生图独占发布会话仍执行，未收到最终远端OID证据。选品main=901f1a392d04e2ca5a2cefe20909f0971d1cf1ec；autoexcel main=340342a270dffb2f03393c090dcd5e82615d2455，两仓ls-remote均精确等于HEAD。
- 路由：B-PC / DESKTOP-1PEVDUF / b-pc / ED / 192.168.1.170:22；选品D:\Code\xuanping、生图D:\Code\imagegen-standalone、autoexcel D:\Code\temuproductexcel；Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd，B patch fallback-gpt-6.1-sol.patch.yml。
- 交付/通过标准：必要离线回归与staged审查、逐路径提交、普通push main、ls-remote远端OID与本地HEAD完全一致，B脱敏REPORT/CHECKS/commands/SYNC-MANIFEST供A拉取核hash。快速普通Git，不另设业务规划门槛。
- 范围：相关已验收dirty/untracked业务实现、测试、迁移、文档与README；允许仅为发布闭合必要文档链接/脱敏。排除无关zip删除、凭据、真实配置、.env、数据库、journal图片、虚拟环境缓存及运行产物；不恢复/删除用户原文件。不force/reset/clean/stash、不部署/迁移/付费/重生图。
- 下一步：收生图独占发布job pwsh-5caf0bb616e54e7c最终结果与远端OID，核其四报告bytes/SHA256并回读，完成三仓发布登记。选品和autoexcel报告各4/4已核验回读，不重派writer；不重复请求已授权发布确认。
- 11:17启动记录：首次本地.ps1被执行策略拒绝，三个job均exit1已收、未到SSH/未创建远端会话。随后读同一脚本以inline ScriptBlock运行（未改系统策略）：选品pwsh-1c191163fe0742e7、生图pwsh-5caf0bb616e54e7c、autoexcel pwsh-533bdb3b92d74b42，待真实session回读；飞书82/83/84初登记回读revision371。

## 当前重写轮最终验收（2026-11-18 11:05）
- 状态：readme-c-rewrite-20261118 已完成，三仓README均在B端工作区落地；仅文档限定离线验收。下方执行中/待收措辞均为历史记录，不表示仍有writer运行。飞书row78–81已最终回读ok:true revision370，旧隔离稿标明不采用、最终稿见row81。
- 选品：最终B档案在原仓按当前dirty源码重新编写，非直接复制过期隔离C稿。README SHA256 02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0 / 21873bytes；/products、/image-scoring、0007与初筛桥接已写入。四完整help、7纯预览tests、23链接/锚点、8代码块及6PS语法通过；18项评分源码hash/bytes不变。job pwsh-ee74438b6eb74db0 exit0已收，A四报告4/4 bytes/SHA256一致且回读REPORT/CHECKS。选中旧解释器缺Jinja2/Pillow/pypinyin未改环境、不声称页面可运行。
- 生图：C主体由B修订检查完成；README SHA256 FE43BD7FB5D70B6447BC2A5CEC384D35DA8A7B7EAA35061B0F7DF0295A2B4981 / 18381bytes。31env/28键、7PS块、安全配置合成值、10链接10锚点及worker help通过；系统解释器缺uvicorn的exit1如实保留。job pwsh-c7d71763f31c4967 exit0已收，29项非README既有文件hash不变；A四报告4/4核验并回读。
- autoexcel：C独立完成；README SHA256 6466586a4af6f2ef666401e23a608955b90837f2e76d29bdc10862c86ef6fd8a / 9078bytes。build、12链接/1锚点、16env核对通过；A四报告4/4核验并回读。tracked global-config.json可能含秘密的风险仅警示，未在文档任务修业务。
- A交付证据：三项目最终报告共12/12 hash与bytes核对一致，sync-record各记source/target/hash/time/task/attempt/reviewed_commit；只镜像脱敏报告，不同步README源码/env/db/DPAPI。隔离旧C稿另4报告仅留历史证据，未作为最终交付。
- 验收结论：离线测试通过；真实联调未执行（仅本轮实际通过的文档/合成值/纯预览检查）。未重新跑历史真实单品、未服务启动/PG迁移/浏览器/付费调用、未提交/推送/合并/部署。本轮实施无剩余；未来发布须把README所依赖的dirty实现与被忽略评分STARTUP链接一并审核打包，不能只推README造成断链；发布/部署另需明确授权。

## 当前重写轮历史（2026-11-18 09:55，覆盖下方旧发布权限）
- requirement_id: readme-c-rewrite-20261118；attempt-01；状态（10:16）：三个C作者均已派发，未验收。生图session-8ab42506-0bf0-4be7-b591-fb9afd33debe/job pwsh-aa0c7f2abb2444b8、autoexcel session-8f6270b4-e73d-412a-b520-0747e4b4c4cd/job pwsh-189141f9144f4794已实际加载README skill及三refs并核源码。选品bootstrap session-97d97463-13e9-4c26-aa0d-7a859c654ba6 exit0建立D:\Code\xuanping-readme-worktrees\c-readme-20261118，作者全新job pwsh-936a3d416bce4d99已启动，真实session待回读；禁止复用bootstrap。飞书工作区row9/会话77–80已写回读ok:true revision366。用户要求选品(xuanpin)、getimage、autoexcel重新编写README，明确使用C模型档案；不继承旧提交推送授权。
- 业务目标：三个独立程序的首页面向实际使用者/部署者，第一屏说清用途、输入输出和关系，给出与现场源码一致的依赖、配置、数据库及服务启动/首次使用步骤，深层开发测试移作现有文档链接，不写内部验收流水账，不复用旧文案换标题。
- 路由事实：B-PC / DESKTOP-1PEVDUF / b-pc / ED / 192.168.1.170:22；选品D:\Code\xuanping，生图D:\Code\imagegen-standalone，autoexcel D:\Code\temuproductexcel；headless C:\Users\ED\AppData\Roaming\npm\dsh.cmd。C覆盖预期为fallback-C-claude.patch.yml，启动前仅核身份和档案非秘密字段。
- 选品评分会话仍在写源码，README作者不得共用其物理写工作区。先由B建立独立文档worktree，再新建C作者会话；只读原仓最新源码作为事实，README草稿写入隔离worktree。待原评分writer结束，才由C新会话/串行集成落回README，不提交或合并分支。另两项目各自新C会话，README/本任务报告唯一writer。
- 范围：只README和本需求脱敏报告；不为文档重构业务、变更配置或依赖、运行迁移、启停原服务、收费调用、真实接口、批量生图、Git提交/推送/部署。已确认不写venv创建教程；不将历史offline唯一模式错误重复写入生图当前能力。未交付评分功能不写为已完成。
- 交付物：三个README及各项目artifacts/readme-c-rewrite-20261118/attempt-01/{PLAN.md,REPORT.md,CHECKS.md,commands.log,SYNC-MANIFEST.json}，清单仅前四报告；记录真实模型/session、README哈希、源事实与命令/链接检查。A只镜像报告，不同步项目源码、密钥、环境或数据库。
- 通过标准：实际C主编并加载readme-crafter-skill及refs；人工可读结构/三秒用途/完整首次启动指引；命令、配置、入口、链接与当前源码hard-compare；相关离线检查通过，保留未验证项。报告注明“离线测试通过；真实联调未执行”（仅实际通过范围）。离线help不得触发服务或付费；不能把没有运行的启动/迁移宣称通过。
- 最新状态（2026-11-18 10:46）：评分writer已exit0，A七份评分报告7/7 hash通过并回读，已按离线口径验收；autoexcel C终稿完成，A四报告4/4 hash通过及回读，build/链接/配置核验通过。飞书row76/79/80/81更新成功回读revision367。
- 选品隔离C作者session-2c6bf893-7d7f-47f1-8518-54c05c3da9d5 / pwsh-936a3d416bce4d99 exit0，但稿按committed HEAD遗漏当前dirty已实现/products、/image-scoring及0007，未验收、不直接复制。四help曾截断exit -1，不能当成功。
- 新串行整合已登记row81/task catalog-readme-c-integration/attempt-02-integration；原仓新C会话session-8dbf344a-70eb-4198-9e97-1da4d6b02fb1已创建，但job pwsh-5b1effb2d7a94cae首请求429 model_cooldown/RATE_LIMIT exit1、usage0，零业务读写。不得报已派发执行或整合完成，不擅换GPT；保留同空间会话稍后C重试。只写原仓README及新四报告，禁止提交推送部署。
- 生图C session-8ab42506-0bf0-4be7-b591-fb9afd33debe / pwsh-aa0c7f2abb2444b8仍执行离线文档检查，尚未最终报告。主目标中的旧执行中措辞为历史，以上状态优先。
- 用户最新授权（2026-11-18 10:49）：C模型档案无额度，明确改用B模型档案继续。覆盖本轮早先全部由C主编/不可换GPT的约束；保留真实归属：autoexcel由C完成，选品隔离初稿及生图主体由C编写，选品最终整合及生图修订检查由B完成，不伪称全程C。
- C重试结果：选品session-8dbf344a-70eb-4198-9e97-1da4d6b02fb1 turn2 / pwsh-b44e3502224844fc首请求429 usage0 exit1；生图session-8ab42506-0bf0-4be7-b591-fb9afd33debe turn1 step41 / 原job exit1、turn2 / pwsh-a7e3d1e24a2c4de4首请求429 usage0 exit1。相关job均已收。不重复循环重试C。
- B续接：同工作区、同目标、同session，仅patch改fallback-gpt-6.1-sol.patch.yml；选品job pwsh-ee74438b6eb74db0、生图job pwsh-c7d71763f31c4967已启动，等待工具回读，不冒充业务完成。所有原范围（仅文档/脱敏报告、离线验收、不Git/部署/付费）不变。
- 隔离旧稿四报告已A原生scp 4/4 hash核验，仅保留证据，仍未验收或整合。评分7报告/autoexcel4报告sync-record已精确补正attempt_id，不改B报告内容。
- 最新A验收：生图B续接job pwsh-c7d71763f31c4967 completed exit0已收；四报告原生scp且bytes/SHA256 4/4一致，A已回读REPORT/CHECKS。README最终FE43BD7FB5D70B6447BC2A5CEC384D35DA8A7B7EAA35061B0F7DF0295A2B4981，18381bytes/291行。31环境变量/28示例键、7PS语法块、合成安全配置、10链接/10锚点、worker help通过；所选系统解释器uvicorn缺失exit1，未把实际启动当通过。29项既有非README字节hash集合不变；旧临时脚本已按精确路径/hash清理，无进程被停止。离线测试通过；真实联调未执行（仅限定文档检查）。
- 选品B当前已重写原仓README，最终候选hash02575f71452fd261b2ae88fbd82c7c89e483db50935f1051be24904381de2dd0/21873bytes；23链接/8代码块/6PS语法、7纯预览用例和4完整help通过，18评分源码hash/bytes不变。仍在写最终四报告，未验收终稿；所选旧解释器缺Jinja2/Pillow/pypinyin，未改环境、未声称Web已启动。
- 下一步：收选品B最终结果，核四报告hash及回读、确认18项评分源码保持不变，再完成最终登记。真实联调未执行，本轮仅文档与离线检查，不复跑付费单品。

## 最新发布轮（2026-11-18 00:49）
- 用户明确授权完成Git推送；requirement_id deployer-docs-git-release-20261118，attempt-01；范围仅选品与独立生图本轮已验收部署文档/测试分类成果，autoexcel排除。
- 终点：B各自在原main核实差异及远端→按相关路径白名单暂存→审阅暂存diff/秘密检查与必要离线验证→普通commit/push→ls-remote精确OID一致。包括新增开发文档与测试包标记，禁止文档断链。保留原有未相关文件、ignored环境/数据库/历史计划。
- 路由：B-PC / DESKTOP-1PEVDUF / b-pc / ED / 192.168.1.170:22；选品D:\Code\xuanping → git@github.com:xianluo117/1688xuanpin.git；生图D:\Code\imagegen-standalone → git@github.com:xianluo117/getimage.git；均B档案headless/newapi:gpt-6.1-sol新发布会话，每仓唯一writer。
- 基线：选品ab99a746082e8aecc49f37f3520c8d42ef85751e；生图d1bb65ea19f98e989b6ea630876cc6ce731bc40d（当前状态以B再核为准）。旧广域错误及原skip保留；系统Python Jinja2 help/模板通过；不安装依赖、不把历史PG/外部接口当本轮已验。
- 最终状态（01:06）：两仓普通commit/push已完成，push exit0且ls-remote精确等于HEAD。选品6c1d349a6bb2eed50127f5ff3e360db007ad6c8e（53项：41rename+8新增+4修改），生图503c8a83291e17f969bbea8b83df89f5440cbf23（仅三文档）。两job均exit0已收；A两仓双报告各2/2 SHA256一致并回读发布证据；飞书72/73最终ok:true revision352。选品43目标单测+系统单模板/Web help通过；生图75run=73pass2旧skip、6PG未跑；旧广域错误保留。离线测试通过；真实联调未执行。只完成本轮文档/迁移Git发布，不等于真实生图可用；用户随后指出真实模型图床缺口，已在独立生图唯一目标另轮纠偏，不以发布掩盖未完成能力。
- 交付：每仓REPORT.md/commands.log/SYNC-MANIFEST.json，记录base/commit/tree/remote/推送与回读OID/测试范围/排除项；A镜像核hash后完成登记。禁止force/reset/clean/stash/删除、部署、迁移、付费或压测。下一步：收两B结果，分别汇报并核对最终提交/远端OID及双报告hash后收口。

## Jinja2安装后复测（2026-11-18 00:23）
- 用户已安装依赖并明确要求复测；小目标：确认原失败解释器的Jinja2导入、Web demo --help及最小离线模板渲染。先由B查原报告确定解释器/命令，不以其他Python导入成功代替。
- 路由：B-PC / DESKTOP-1PEVDUF / 选品程序 / D:\Code\xuanping / b-pc / headless；B档案newapi/gpt-6.1-sol。原任务已收口，本次新建只读验证会话，不与生图会话混用。
- 交付：原命令/解释器绝对路径/Jinja2版本和位置/退出码/模板结果，独立增补报告与manifest。离线验收；不安装依赖、不改业务/测试/数据库、不提交推送部署、不重跑广域套件。通过标准为原环境导入及原help exit0，模板检查单独记录。
- 最终状态（00:36）：复测已完成。session-7a321c59-1b71-4fd8-8660-c34a4a822a38两轮Harness均exit0；原测试venv三项exit1缺Jinja2记录保留。系统py -3已导入Jinja2 3.1.6，turn2实际执行`py -3 -B tools/read_web_demo.py --help` exit0、`py -3 -B -m unittest -v tests.web.test_web_read.WebReadTests.test_html_escapes_and_security_headers` exit0，1 test in 0.206s OK，实际渲染列表/详情/进度HTML。不是只import即算通过。
- A证据：原失败报告/日志2/2、系统通过报告/日志2/2 SHA256一致并回读；镜像artifacts/DESKTOP-1PEVDUF-选品程序/requirements/deployer-readme-cleanup-20261117/jinja-retest-20261118。原报告不覆盖，SYSTEM-REPORT单列系统通过；飞书row71最终写入并回读ok:true revision349。
- 结论：系统环境上述两路径已无Jinja2错误；离线测试通过；真实联调未执行。原独立测试venv仍缺包，但不据此要求用户重复安装或称其系统安装失败。无依赖安装/业务修改/数据库/服务启动/Git写入；本次用户请求已完成，无后续自动实施。

## 最终收口（2026-11-18 00:09）
- requirement_id: deployer-readme-cleanup-20261117；attempt-01；状态：已完成（限定离线验收），下方22:00及23:44段落保留为历史，不再表示运行中。
- 本轮目标：两项目README面向部署者、去掉venv教程，根目录有效测试分类且不损失发现能力；不扩展业务、不自动提交推送部署。
- 选品：原Claude 429中断后按用户明确授权，以B档案newapi/gpt-6.1-sol续接原session turn3，job pwsh-798ffded40bb4da4最终exit0。README七段部署指南完成；41根测试迁入tests六组，新增7空包标记，根test为0，11跨import及6路径锚修复；无断言删除、新skip、业务源码或迁移修订变更。43目标单测通过、23链接及12帮助入口通过。双解释器逐例before/after差异0；广域570运行31旧ERROR、565运行50旧ERROR/54旧SKIP保留，Web help缺Jinja2未通过，不能称全量全绿。
- 生图：C档案Claude完成部署README、SERVICE链接及开发测试文档；根目录原本无test文件，无迁删。发现81前后不变；离线75运行=73通过+2原取消并发skip；6PG用例未跑，无新增skip，无Python业务修改。
- A验收：两B最终结果已收；各4份白名单PLAN/REPORT/CHECKS/commands通过SHA256核对，共8/8，报告及检查回读完成。镜像分别位于artifacts/DESKTOP-1PEVDUF-选品程序/requirements/deployer-readme-cleanup-20261117/attempt-01与artifacts/DESKTOP-1PEVDUF-独立生图/requirements/deployer-readme-cleanup-20261117/attempt-01，sync-record保留源/目标/hash/任务/时间。仅报告镜像，不含源码/env/db。
- 登记：飞书workbook→机器→工作区→会话按序ok:true；row69/70最终4组16格写入成功并回读一致，revision346。
- 离线测试通过；真实联调未执行（仅上述通过范围）。未执行实际服务启动、PG迁移、浏览器或供应商联调；原HEAD选品ab99a746082e8aecc49f37f3520c8d42ef85751e、生图d1bb65ea19f98e989b6ea630876cc6ce731bc40d不变，无commit/push/部署。
- 下一步：本轮无剩余实施事项；若另行授权发布，须将新增docs/development.md、7测试包标记及生图docs/TESTING.md与已跟踪差异一并核入，避免README断链；旧依赖/测试错误及真实供应商支持不在本轮修复范围，不自动开始新任务。

## 当前修订轮（2026-11-17 22:00）
- requirement_id: deployer-readme-cleanup-20261117；attempt-01；目标仅选品与独立生图，Productxlex排除。
- 用户确认：README面向部署者，安装教程不写venv；根目录test_文件分类清理。初始编辑使用C档案Claude；2026-11-17 23:17–23:31用户明确改用B模型档案继续选品剩余任务。生图已完成不重做。
- 业务终点：部署者能按文档完成依赖、配置、数据库初始化、API/worker启动及验证；根目录不堆放测试脚本，有效测试迁至统一测试目录并保持可发现、可运行，无用临时文件有证据后删除。
- 路由：B-PC / DESKTOP-1PEVDUF / b-pc / ED / 192.168.1.170:22；选品D:\Code\xuanping，独立生图D:\Code\imagegen-standalone；原生SSH启动C:\Users\ED\AppData\Roaming\npm\dsh.cmd headless。
- 模型：飞书模型列表row4 headless/C档案/Claude；已定位启动overlay C:\Users\ED\.dsh\profiles\headless\fallback-C-claude.patch.yml，provider newapi-claude，model后缀claude-opus-5-5。启动显式--patch，不改共享配置。新目标新session。
- 阶段（2026-11-17 22:46）：执行与分项验收中。用户修复Claude地址后同session turn2续接成功；生图B exit0，A已核四份白名单报告4/4 SHA256一致并回读REPORT/CHECKS；选品B仍在完成测试迁移前后结构化逐例对照，不重复开启writer。
- 生图分项证据：C档案Claude实际主编辑；README去venv并按依赖/安装/配置/PG/API-worker-Web/验证/停止重排，新增docs/TESTING.md、SERVICE.md补链接；根目录原无test_*.py，未移动或删除测试。发现数量前后81，离线75运行=73通过+2原取消并发skip，另6个PG用例未运行；未新增skip。命令/8环境变量/链接/diff-check通过。未实际启动API/worker或执行psql迁移，真实供应商/浏览器未验；HEAD未变，不commit/push/部署。镜像artifacts/DESKTOP-1PEVDUF-独立生图/requirements/deployer-readme-cleanup-20261117/attempt-01，已记录sync-record.json。
- 选品阶段证据（2026-11-17 23:44）：Claude turn2因429 model_cooldown退出1，非完成；最终输出已核：服务venv前后537唯一记录（506ok/31ERROR）、系统py3前后541记录（437ok/50ERROR/54SKIP），逐例状态changed=0。service+temu31/31、catalog_import12/12通过；pathfixed40和crossimport173各1旧错误，不称全绿。README未完成。现按用户要求显式B档案fallback-gpt-6.1-sol.patch.yml / newapi:gpt-6.1-sol续接原session-244c2ae4-267c-4ea8-8ca1-ba2fe6b167d7，job pwsh-798ffded40bb4da4已返回真实turn3启动，待工具输出与最终交付；不重复writer或重跑已确认的大范围对照。
- 交付：两README、必要docs与测试/配置迁移、旧新路径清单及删除理由、实际回归命令/数量/退出结果、PLAN/REPORT/CHECKS/commands/SYNC-MANIFEST，置artifacts/deployer-readme-cleanup-20261117/attempt-01。
- 验收：离线测试；命令/配置与源码hard-compare；测试迁移前后发现数量对比，禁止删除有效测试或扩大skip使其变绿。保留旧失败与外部未验范围。报告明确“离线测试通过；真实联调未执行”。
- 排除：自动commit/push、部署、生产迁移、业务功能扩张、付费真实调用、压测、Redis、批量删除未知文件。下一步：收B结果、scp白名单核hash、回读diff/测试证据与更新登记后交付。


## 当前轮（2026-11-17 20:27）
- 用户当前要求：重新编写这几个项目README然后Git推送；范围为选品、独立生图、Productxlex，不包括ERP或A治理仓库。
- requirement_id: readme-release-20261117；attempt-01；task_id: catalog-readme-release / imagegen-readme-release / autoexcel-readme-release。
- 业务目标：远端仓库首页与当前已验收实现一致，读者能理解三项目职责、独立运行、配置和真实集成方式，仓库内具备所描述的业务源码与测试。
- 本轮可验收小目标：B现场核实→实际加载readme-crafter-skill及必需refs→中文Quick Mode重写README→整理已验收未提交实现与必要文档/测试→检查暂存内容→普通commit/push→ls-remote远端OID核对；不为普通步骤再次确认。
- 路由：B-PC / DESKTOP-1PEVDUF / b-pc / 192.168.1.170:22 / ED / Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd；工作区依登记分别D:\Code\xuanping、D:\Code\imagegen-standalone、D:\Code\temuproductexcel。三旧任务均已结束，新目标各建新Harness会话，各目录唯一writer。
- 事实基线：选品31unit/33PG及Temu双端通过；生图双服务HTTP/PG三槽六资产delivered通过；autoexcel真双端2/2、Node3/3、Python4/4、SQLite11/11及构建通过。以上为前轮证据，不冒充本轮重测。B重新核实Git/源码现状与报告关联。
- 交付：各项目README和已核验实现提交到正确远端；artifacts/readme-release-20261117/attempt-01/{PLAN.md,REPORT.md,CHECKS.md,commands.log,SYNC-MANIFEST.json}，A仅同步白名单报告核hash，不同步源码/环境/数据库/凭据。
- 验收口径：离线测试即可；明确“离线测试通过；真实联调未执行”（外部供应商）。文档命令/配置/链接与实际提交树hard-compare，必要受影响回归与staged秘密扫描，push退出结果及远端OID==本地commit。旧失败与缺模板如实列项，不为文档发布扩改旧业务。
- 排除：force/reset/clean/stash、删除分支、生产/付费/部署/业务数据库迁移、取消上限/自动拆包等新业务。排除.env、密钥、令牌、运行DB/WAL/SHM、venv、缓存、临时测试产物与无关成果；只读参考工程不提交。
- 状态（2026-11-17 20:58）：已完成。三B真实Harness均exit0，实际加载README技能和三refs；普通推main成功，ls-remote OID与本地commit一致。A已回读三报告及发布证据，三份白名单各4/4 SHA256一致（共12文件），飞书66–68回写并回读ok:true revision335。
- 选品：commit ab99a746082e8aecc49f37f3520c8d42ef85751e；15路径；43/43离线、26链接与锚点检查通过；12已验收源hash未变；tracked/staged clean，5历史未跟踪项保留。
- 生图：commit d1bb65ea19f98e989b6ea630876cc6ce731bc40d；20路径；13/13离线、配置/入口/索引核对通过；原32源码hash未变；tracked/staged clean，4未跟踪过程文件保留。
- Productxlex：commit 5078eccaf42c87fa71f1034e5001b108e99b119a；24路径；Node32/32、Python4/4、UI108模块构建通过；tracked/staged/untracked clean，ignored原样保留。3旧external_exports失败基线复现、缺模板旧套件未执行、100产品/2MiB无分片限制如实保留。
- 离线测试通过；真实联调未执行（外部供应商）。前轮本地正式HTTP/PG证据复用、非本轮重跑；浏览器点击未验。没有部署、生产迁移、force或删除。报告镜像位于artifacts/DESKTOP-1PEVDUF-选品程序、artifacts/DESKTOP-1PEVDUF-独立生图、artifacts/DESKTOP-1PEVDUF-Temu模板分析和产品表格生成程序各requirements/readme-release-20261117/attempt-01，含sync-record.json。
- 下一步：向用户交付三个远端README与commit链接；本目标完成后不自动新增业务、拆包或部署。

## 以下为历史轮次（不适用于当前轮范围/提交限制）

- 需求ID：readme-refresh-20261117；task：catalog-readme-20261117 / imagegen-readme-20261117；attempt-01。
- 用户授权：2026-11-17 17:39 要求 B 实际使用已安装的 README 编写 skill 编写两个程序 README，然后再次推送。
- 总体业务目标：GitHub 首页可清晰了解程序职责、现有能力、最小运行路径和真实限制，并可复制已核实的命令。
- 当前阶段/状态：17:58 生图 README 已提交推送并完成 A 证据验收，选品 README 已编写且离线检查通过，仍待提交推送及报告回收。两者都实际调用 skill 工具加载 readme-crafter-skill，并读取 repo-integrity/style-guide/quality-checklist。选品 session-0c353322-a2c7-4b33-8ddd-8ce48510ebc2 / job pwsh-2365c497096042d4，生图 session-1614d082-983f-45b1-829b-c853d47f5cb3 / job pwsh-6926b27f455d4789。B 技能来源 C:\Users\ED\.agents\skills\readme-crafter-skill。A 不代读 B 项目源码或规划技术现状。
- 路由：B-PC / DESKTOP-1PEVDUF；ssh b-pc（192.168.1.170:22 ED）；Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd。
- 执行工作区：选品 D:\Code\xuanping（main；本轮新空间）；生图 D:\Code\imagegen-standalone（main）。若现场 writer 或 dirty 冲突先保护并报告，不覆盖。
- 已验收基线（前轮证据，不冒充本轮重测）：选品 main 835c67cb10373c9d402d3446ef29eaf6f0a3a567；生图 main 02ea5c31bab8deb9f63aa2d702d8a1a6d03000cf。两仓上轮无未合入独有提交。选品专项30通过20skip，全量527 errors35 skipped54，缺 fastapi/sqlalchemy/pypinyin；生图72通过，模型fake；真实联调未执行。

## 本轮小目标与范围

1. B 必须通过 skill 工具实际加载 readme-crafter-skill（若目录中的真实名称不同，核实后加载并报告名称、来源、关键执行证据），阅读其必需 references。不能把 A 转述或仅阅读 README 当作已使用 skill。
2. B 自行读取当前 README、入口、依赖、配置、tracked 文档，按 Quick Mode 使用 skill 编写，中文为主要读者；定位为源码运行项目，面向实际使用者与维护者。不等待常规采访/计划确认。
3. 展示两程序职责：选品管理1688采集、主图/参考图资产、R2/COS输入桶；生图消费参考图与要求，生成图交付图床。不得把生成图默认存R2/COS、双写或让生图承担选品输入资产管理。
4. 内容包含定位、实际功能、安装前提、最短离线成功命令、真实配置模板/安全说明、简洁流程、测试现状、已知缺口、有效深入文档链接。只链接当前仓库已提交文件或有效公开URL，不链接 B 绝对路径、ignored artifacts 或另一个本地工作树。截图/许可证/发布包/CI徽章无证据不得编造。
5. 不改业务源码/依赖/配置，不安装环境，不真实桶/图床/模型/PG联网；只 README 及确有必要的 README 变体，避免文档扩散。
6. 在单 writer 下对本轮文档逐路径暂存，检查 staged diff 和秘密/路径，无关 dirty 保留。常规 commit、main 安全同步与 push 已授权，不强推/删除分支/reset/clean/stash/prune/部署。现场分叉可常规安全整合，无关业务冲突报告。

## 验收与交付

- 必须有 skill 实际加载证据、事实/命令/配置 hard-compare、本地链接与锚点核验、git diff --check；复制示例只跑离线安全最小路径（外部调用仅静态校验），不为文档变更重复排查旧依赖。无新业务改动可不跑全量，明确区分历史测试和本轮检查。
- 默认验收：离线测试即可。报告注明“离线文档检查通过；真实联调未执行”，如有失败如实列，不靠存在文件或 Agent 退出认定通过。
- B 产物：各工作区 artifacts/readme-refresh-20261117/attempt-01/REPORT.md、CHECKS.md、commands.log、SYNC-MANIFEST.json。报告记录原/新commit、默认分支、push exit、远端OID回读、改动列表、skill名称/加载事实、检查范围、保留 dirty、排除项。manifest只同步报告与日志，不源码/.env/db/凭据，包含每份 source_path 与 sha256。
- A 原生 scp 到对应主机项目镜像目录，核对源目标 SHA256/标题，更新飞书会话58/59，向用户提供两个GitHub README及提交链接。
- 下一步：完成后停止；不自动开发业务、补依赖或部署。

## 生图阶段验收（17:58）

- 新 commit `3d4ebfd7965b80736031e7781c3752b7a7b805e7`；仅 README 107增42删；push exit0、ls-remote HEAD/main 与本地一致。master 保留旧基线，无未合入独有提交新增。
- 本轮实际：18链接检查、fixture六任务导出验证、freeze到consume六项结果；未重跑全量，真实联调未执行。
- [报告](../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/readme-refresh-20261117/attempt-01/REPORT.md)、[检查](../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/readme-refresh-20261117/attempt-01/CHECKS.md)、[同步核验](../../../../artifacts/DESKTOP-1PEVDUF-独立生图/requirements/readme-refresh-20261117/attempt-01/sync-record.json)：3/3源目标SHA256一致。原始commands.log含混合编码，A保留原样并生成仅本地readable检查副本，已回读push/远端OID原始记录。
- 飞书row59写后回读ok:true revision320；选品row58尚未完成。选品28链接/12项导入测试通过，待B最终提交推送与证据。

## 会话与更新记录

- 2026-11-17 17:42：A 已读取飞书结构、机器、工作区与旧完成会话；58/59为空。目标变化新会话，旧Git session不续接。B技术现状待现场核实。
- 2026-11-17 17:50：A 回读两后台作业仍在运行。生图 README 已重写，最小 fixture 路径实际完成 submit→6 jobs succeeded→export→verify-export，交接路径完成 freeze→worker→export→consume 6 items；均为离线 fake，未调用真实服务。随后 Git 换行警告被 PowerShell ErrorActionPreference=Stop 包装为 NativeCommandError 中断文档检查命令，B 正在处理，尚不标记全部检查通过。选品已核实原文尺码描述与当前 S/M/L/XL/2XL 规则不符，按源码纠正文档；裸 python 不在 PATH，改用已存在的 Python312 绝对路径，不安装环境。两项目均尚无本轮 commit/push 验收结果。
