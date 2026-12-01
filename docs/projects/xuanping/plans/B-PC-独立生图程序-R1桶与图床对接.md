# B-PC 独立生图程序：参考图消费与生成图图床交付

## 2026-11-18 01:44 用户授权：今晚单产品真实全流程落地

- 用户确认事实：用户提供四组临时1688查询/图床/LLM/生图配置，明确要求今晚完成一个产品真实全流程，B模型档案不可用时切换A档案。凭据不记入本文件、飞书、报告、源码或Git；经SSH stdin传输后仅B用户绑定DPAPI加密保存在非项目私有目录，运行时解密注入内存。
- 总体业务目标：真实1688查询→选品现有处理与DeepSeek LLM→商品/来源落入独立测试PG→生图API正常模式→真实gpt-image-2.6三槽→真实图床上传/可访问图片→HTTP回传选品→GET/PG核对商品来源任务与图片hash。仅一个产品、一色三槽；不做压测、不生产部署、不自动Git。此明确真实联调授权覆盖此前本目标“仅离线/不调用外部接口”的排除项，不扩展为无关生产数据或批量调用。
- 当前阶段（最终功能验收）：真实单商品803185127170（tenant one-product-20261118/source_generation1）已完成正式来源HTTP→prepare200→submit202→activate200/注册201→独立PG worker→指定gpt-image-2.6三次200→图床三原PNG/三处理JPEG下载200→结果ACK201/delivered→选品GET200/PG关联。A已核验生图最终8/8、选品恢复13/13报告SHA256并回读双方REPORT与result-verification；六表各1、六资产逐项hash匹配，payload_sha256=d9fee3d6a228a93bcbfbad5ef0f208d0edd63ea26c15268482fde8e470b9450c重建一致。A独立下载/查看三张1086×1448原图且hash一致。生图定向56项全过0skip；恢复定向23项及独立复验23项通过。真实详情15SKU及deepseek-flash一次成功；图搜令牌过期仍未解决，业务exclude/eligible=false/promoted=false保持，不能称选品业务放行。
- 本轮可验收小目标：完成真实单产品链并保存可复核任务ID/来源/三槽实际图尺寸MIME/hash/图床URL访问/回传状态及PG对应记录，不用mock冒充本轮真实调用。先短规划后立即实施必要修复，不因常规接线重复等睡眠中的用户确认。
- 约束与处理：普通可逆接线默认采用已有协议；normal不支持seed就不显示/传递seed，保留离线旧合同；格式采用本次OpenAI PNG正常链优先；原图/processed角色必须按实际图床能力核实，不伪造。若旧1MiB/2MiB阻碍真实高清结果，由两B显式协调受限可配置限额与双端回归，不暗缩/截断。密钥和图床登录token仅内存，拒绝TLS免验证或关闭鉴权；unknown付费生成不得盲重POST。
- 交付：两B同需求imagegen-real-runtime-20261118独立attempt及REPORT/TESTS/REVIEW/commands/hash清单；A仅scp脱敏报告核hash并回读关键证据，再登记真实通过/失败/未验，不以Agent退出代替业务验收。功能配置和启动说明更新为用户可复用入口，不只做一次性验收脚本。
- 状态（2026-11-18 03:00收口）：本轮单产品技术功能及启动说明已完成A验收交付。启动文档同会话turn5/job pwsh-39a89d13e16e4cc0 exit0，A新增同步1/1 SHA256一致（c55166ff9dc04a71171400f5ba45d4d0be00c7855d3da3ad4e568df3ef5ab060）并全文回读，记录正式API/worker命令、配置注入、原PG/journal复用与防重复付费；未再次启动服务或外部调用。飞书最终revision359写入2/2成功并回读。以下为历史执行与边界记录：task_id=8fa86cc8-fc5f-49dd-a76d-ec653209c5ce，result_id=5bb05eb0c720f3c938d3278a0ea5d18b781ce05c3ff902cb1d1bba5afe586aa5。catalog中途跨SSH生命周期退出，原会话turn3/job pwsh-71e6e8a6d57143db恢复同库catalog_one_product_20261118_a01/PG63211/API63236，以独立Windows计划任务托管（Interactive需ED已登录，非无人值守生产保证）；同一outbox结果重投成功，不重采集/LLM/模型。生图turn4/job pwsh-284d278c65a74e81 exit0及恢复job exit0均已收；模型总POST3次，delivery_attempts16仅相同payload重投。测试生图API/worker已停止、PG25439和journal保留；选品任务服务/PG最终报告仍运行。未commit/push/生产部署；不宣称浏览器人工点击、SKU级颜色映射、商业视觉质量、长期SLA或容量验证。启动说明由同生图session仅文档续接job pwsh-39a89d13e16e4cc0补充，不再付费或重启。容量选品128MiB/90MiB、生图96MiB/64MiB；此前revision357为历史执行态，最终登记单独回读。

## 2026-11-18 01:30 用户指定autoimage参考，补查已有模型合同

- 用户指出autoimage已有参考实现，并给出D:\Code\temuautoimage-main\temuautoimage-main；飞书工作区row8已登记只读参考路径并回读ok:true revision354，实际存在和协议由B核实。不再先要求用户重供可从参考源码核实的资料。
- 总体目标不变：正常生图适配器真实接入独立PG worker、图床及HTTP回传；当前小目标为从参考工程找到已用模型协议、参考图字节/URL传法、认证方式（不读取值）、参数、返回图片/异步与下载语义，逐项映射到独立服务。
- 续接相同空间session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f（B-PC/DESKTOP-1PEVDUF/独立生图/D:\Code\imagegen-standalone/main/imagegen-real-runtime-20261118）；参考工程只读且不切换主工作区、不新开同目录writer。B先核查并修订计划，明确实现与仍需决定的语义；不以完整复制参考工程或运行依赖该目录代替独立适配。
- 交付：artifacts/imagegen-real-runtime-20261118/attempt-02-autoimage-reference/{PLAN.md,REPORT.md,commands.log,SYNC-MANIFEST.json}；只同步报告日志，不源码/秘密/环境/DB。通过标准为确切文件/函数/协议证据及可执行接入规划；供应商实测/生产/自动Git/压测排除。默认离线测试即可，真实凭据不阻塞可实施部分。
- 状态（01:43更新）：B turn2/job pwsh-e93a5a42872d424a已exit0。A已scp三份报告日志，3/3 SHA256一致并实际回读PLAN/REPORT。参考源码17/17定向hash前后一致，主仓tracked/cached diff0。D1撤销：已有legacy JSON images/edits + Gemini generateContent确切协议，含真实参考图bytes/认证/返回；不再向用户索接口资料。
- B证据：legacy n=1/output_format=png/1536x2048/medium及dataURL；Gemini inlineData、3:4/1K、responseFormat.image；两wire均不传seed。正常业务链尚未实现。仅静态/AST验证通过，无suite或真实联调，不能写离线业务测试已通过。
- 当前可继续的独立小目标：在同一B工作区实现两协议的独立适配器及normal runtime配置骨架，用外层transport mock测试实际图片字节、字段、响应和unknown；不修改当前参数schema/PG/双role回传语义，不受seed/原图URL/回传限额待决定项阻塞。最终worker/Web完整接线仍待这些项落实，不把新增模块称交付完成。
- 待决定：正常模式seed不支持时明确不提供（推荐版本化合同，非静默忽略）；Gemini非PNG是否Pillow显式转换并保存原始MIME/hash；图床原图公开URL须核实而不能杜撰；1MiB decoded/2MiB HTTP对高清结果不足，须协调选品合同而不是暗中压画质。A建议不让这些遗留离线限制锁住可先实现的wire。
- 镜像：artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-real-runtime-20261118/attempt-02-autoimage-reference，sync-record已记录源目标/hash/time/task/attempt/reviewed_commit=503c8a83291e17f969bbea8b83df89f5440cbf23。无提交推送部署。

## 2026-11-18 01:03 纠偏：真实生图运行能力未完成，重新进入B核查与规划

- 需求ID：imagegen-real-runtime-20261118；task_id=imagegen-real-runtime；attempt_id=attempt-01。
- 用户指出当前仅允许offline/loopback且没有真实模型与图床运行接线，无法自行测试。此前离线HTTP/PG链通过仅证明编排与持久化，不等于生图程序业务目标完成；总体状态修正为未完成。
- 总体目标：用户可配置自己的真实模型接口、真实图床、跨机器选品HTTP地址，提交参考图和三槽要求，生成实际图片并上传图床、回传选品。测试替身保留为可选模式而非唯一运行路径。
- 本轮阶段：B先只读核查现有适配器、CLI与服务配置/worker/Web入口，写明确规划；A不根据本地镜像推断实现。可复用已有已确认HTTP/PG架构；涉及供应商合同、技术选型或业务决策需列两方案与推荐，不能自行杜撰通用合同。
- 本轮小目标与交付：PLAN、已有能力与缺口证据、实际可支持的模型/图床合同、配置及必要参数/前端接线方案、正常链离线验证步骤、待决策项。B回报后按已有授权推进无需决策的修复。
- 通过标准：正常模式不被offline/loopback测试限制锁死；真实模型与图床适配器实际接入worker而非仅配置占位；Web能提供已支持的必要参数；缺配置明确报错；mock外部HTTP覆盖实际适配器正常链；代码审查与既有核心回归通过。真实供应商调用未执行时明确标注，不冒充已生成真实商品图。
- 排除：擅自使用凭据、付费生成、生产部署/数据写入、压测/边界专项、Redis、自动Git提交推送。本次旧Git授权只用于上一轮文档成果，不自动扩大到新功能。
- 路由：B-PC / DESKTOP-1PEVDUF / 独立生图 / D:\Code\imagegen-standalone / ssh b-pc / headless；新目标必须new会话，不复用已归档发布会话。
- 关联报告：前轮service-pg离线链和deployer-docs发布为历史基线；当前main基线待B核实（上一轮发布503c8a83291e17f969bbea8b83df89f5440cbf23）。状态：B核查规划已完成，真实运行实现未完成。session-33c6fcd8-0469-4ecc-a251-b9fcedd8212f，job pwsh-e29f73c082024f59已收exit0。B核main与远端均503c8a83291e17f969bbea8b83df89f5440cbf23。A已scp报告/规划/日志3份并核SHA256 3/3一致，回读PLAN/REPORT；镜像artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-real-runtime-20261118/attempt-01，sync-record记录源目标/hash/time/task/attempt/reviewed_commit。实证：正常worker硬拒；模型只发送元数据/hash而非参考图内容，且无模型认证；CLI已有self-hosted协议，PG拒绝并未接线。仅只读核查和两组内存探针通过，不是实现或完整测试通过；真实联调未执行。未改源码/环境/DB/服务/Git。推荐正常/离线分离、按确切模型合同发送图片、复用现有图床、接worker与跨机HTTPS回传。下一步先确认用户实际模型名及API文档/脱敏样例（不索key）；图床原图URL和1MiB decoded/2MiB HTTP限额需后续与已有服务合同核实，不默默降画质或冒充原图。飞书最近row74仍revision353运行中，最终状态尚待回写。

## 19:44 历史状态：正常跨服务闭环限定离线验收通过

- B原session turn6、job pwsh-56c139dd8ed24b99已完成exit0；独立core-reviewer证据复核PASS。A已原生scp同步attempt-02-functional-cycle白名单8项报告/日志/hash，8/8 SHA256相等，回读REPORT、REVIEW及core-evidence实际注册201/push201/DB matching_database_rows=1/worker成功和清理日志。不是只依据Agent自述验收。
- A镜像：artifacts/DESKTOP-1PEVDUF-独立生图/requirements/service-pg-20261117/attempt-02-functional-cycle；sync-record.json记录源目标/hash/时间/task/attempt。未提交源码，以source_set_sha256=0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed绑定审查，不伪造reviewed_commit。
- 本轮小目标：选品正式来源→生图prepare/held/activate→真实HTTP注册→独立worker三槽→真实HTTP结果→选品独立PG→商品GET查询关联。task=6835b0f3-d1d3-440f-a4ba-e1d811fdc379；6资产role/URL/hash对应，delivered，匹配落库1条。限定正常主链已完成。
- 离线测试通过；真实联调未执行（指外部模型/桶/图床供应商）。本地两个正式程序的HTTP+独立PG对接已执行，数据为合成商品。前端已实现且页面HTTP已验，但浏览器实际上传/点击/下载全链路未验证；不能称该项已完成。没有常驻部署，无压测/边界专项/自动Git。下一步继续Temu真实生成回传及最终验收；真实供应商与浏览器专项不擅扩范围。

## 19:34 历史状态：B真实双服务闭环通过，最终交付核验中

- B原session turn6、job pwsh-56c139dd8ed24b99仍整理最终报告及独立证据复核。attempt-02-functional-cycle/run-03正常重验exit0：task_id=6835b0f3-d1d3-440f-a4ba-e1d811fdc379，tenant/product/source_generation=cycle-tenant/123/1；任务注册201、结果push201、商品GET200，三槽六资产URL/hash一致，delivery_status=delivered，两数据库关联核验通过。
- 两独立PG18.7、两HTTP服务及worker为本次隔离测试资源；run-03记录所有进程停止/端口关闭均true。32/32业务源码指纹未变，source_set_sha256=0dd63dbac3d7b781b1144b5e88f99bf4f289671f99798e3ad276cb628018cfed。首次fixture池类型错误和第二轮清理竞态失败保留；仅修本项目验收编排，第三轮通过。
- 当前阶段：B实测通过，A尚未取得最终白名单报告、核对镜像哈希并回写最终登记，因此未标记总体交付完成。下一步收B最终报告及独立复核→原生scp白名单镜像→核SHA256/报告范围→回写登记和待办。
- 离线测试通过；真实联调未执行（指外部模型/桶/图床供应商）。本地两个正式程序的HTTP+独立PG对接已执行；外部PNG8×8模型和identity图床仍替身，URL不代表可访问真实图片。浏览器实际点击全链路未验证。不执行压测/额外边界专项/自动提交推送部署。

## 19:19 历史状态：实现阶段结束，继续实际两服务闭环

- 原job pwsh-287045c6104c4826已收exit0，原session-44cb4e06-8d6c-42f7-ad66-a4442b5dff97本轮服务/前端已实现；8项核心回归、真实HTTP页面/prepare/submit202/PG held查询通过，32文件指纹独立核对。尚未实际浏览器点击、未验证真实选品注册→worker→回传→商品GET；不报整体完成。
- 用户19:14确认继续，A已续接原session，job pwsh-56c139dd8ed24b99，专门补真实两FastAPI+独立PG的正常业务HTTP闭环。测试编排可只读选品正式入口并启动任务专属合成环境，不修改选品业务代码或其Temu开发成果；程序自身不得互import/subprocess/共享表。
- 模型与图床仍离线替身；不压测/边界专项、不真实供应商调用、不自动提交推送部署。报告attempt-02-functional-cycle保留旧证据，按实际进程存活和HTTP结果记录；旧报告不保证服务常驻。

## 18:31 执行进展（历史，尚未验收）

- B主session-44cb4e06-8d6c-42f7-ad66-a4442b5dff97 turn4，当前job=pwsh-287045c6104c4826。已实际调用design-taste-frontend成功，来源C:\Users\ED\.dsh\skills\taste-skill；frontend子Agent已启动，独占imagegen_service/web/，与PG/API writer分离。
- 前端按实际合同提供参考图、产品与来源代、三槽提示/指令/视角、profile及seed。现场核实旧合同model_parameters仅支持seed；尺寸当前只读显示离线8×8，不提供虚假尺寸开关。1或2色各固定3槽，真实模型尚未接入，页面须明确标注。
- B已新增Web准备请求到原manifest的桥接，API与静态页面仍在整合，服务依赖安装中；任务专属PG18.7/127.0.0.1:25437恢复可连，不等于页面或回库闭环通过。
- 飞书row60-63已写后回读ok:true revision324：主实现运行、两专项取消；取消exit1不是测试失败或审查完成。不再执行本轮压测或新增边界矩阵。

## 18:26 最新范围：功能实现优先，并行开发生图前端

- 用户18:22明确：并发测试后续自行考虑，本轮取消5/24压测、边界专项和故障矩阵；保留已有基本校验与必要功能回归，不再扩展防御性范围。此前18:05测试要求由本节覆盖。
- 用户18:24新增：同步实现生图前端，各项实际可配置参数可在前端设置；B必须实际调用已安装前端设计skill，记录准确名称和调用证据，不能只口头声称使用。若未找到合适skill立即报告，不擅自安装。
- 功能终点：浏览器选择/上传参考图、设置生成要求和后端支持的模型/尺寸/数量/执行配置，提交异步任务、查询状态、取消、预览/获取结果，结果经HTTP关联选品产品库。未支持参数明确显示限制，不提供无效开关；凭据不硬编码、不持久存浏览器、不进日志。
- B主会话统一安排前后端开发子任务，写范围互不重叠，前端目录由B现场核实，不另起同目录竞争writer；PG、API、worker、前端最后串行整合。前端不是DSH GUI插件，是独立生图程序的界面。
- 为立即送达最新范围，A已确认并停止两个只读专项及两个主Harness旧轮次（取消exit1，非业务失败）；保留源码和隔离资源，通过原session续接，先检查中断文件与子任务状态再继续实现。仍不生产操作/真实付费调用/自动commit push。

## 18:05 纠偏：20:00异步服务与24并发（历史，测试范围已被18:26覆盖）

- 用户明确高并发，旧程序生图实际并发24；20:00交可落地版本。CLI仅运维辅助，不能代替多人可调用服务；生成结果要进选品产品库。
- requirement_id=service-pg-20261117；task=imagegen-service-pg-20261117 attempt-01。B工作区D:\Code\imagegen-standalone main，新目标新会话；旧README writer已结束。A只定业务终点，B现场规划实施。
- 当前状态（18:11）：已实际派发并回读session-44cb4e06-8d6c-42f7-ad66-a4442b5dff97，job=pwsh-e95afe3eafa44e4f；B已核实main基线3d4ebfd、依赖与旧SQLite实现，处于现场规划，尚无PG服务或5/24验收结论。目标：独立HTTP异步API（提交返回task_id、查询/结果/取消、基础认证/tenant隔离/幂等）、PG持久化任务与尝试、多worker原子领取与租约/过期恢复/fencing、防重复结果成功、可配执行并发至少24、结果投递选品产品库稳定合同。保持CLI可用但非正式调用入口。
- 必须区分5/24任务排队和同时执行：阻塞式离线模型替身+计数屏障记录实际max_active、任务IDs与无重复领取；多进程或独立worker实例+真实隔离PG验证，不以threads空循环/配置24/SQLite/mock PG称通过。供应商吞吐未执行，不声称真实模型并发达标。timeout unknown不盲重发付费任务。
- 两服务独立：生图不import/subprocess选品、不写选品表；通过版本化结果HTTP/拉取协议交接，至少一个最小业务闭环。tenant/product/source generation/task/result身份、asset URL/hash与状态明确，凭据不进日志。无鉴权不准公开监听；默认loopback可本机测试，生产启动方式单列。
- B先快速现场核实并落规划；PG方向已确认。比较复用现栈与新增方案；新框架/ORM/迁移工具须两候选推荐并报A，未确认前不擅定，独立可做业务继续。不擅自加Redis/新消息中间件扩大范围。
- 交付：API合同与示例客户端、API/worker独立启动、PG schema迁移/回滚、依赖清单、无秘密配置、专项/5与24并发/崩溃接管及幂等安全证据、只读审查绑定hash、报告manifest；A仅收报告SHA256。外部模型桶图床可替身，但服务/PG/调度/入库业务必须真实现，未验项如实列。
- 允许任务独立环境依赖和隔离合成PG测试，不改生产/其他项目环境。不付费/部署/生产迁移/真实模型桶图床调用，不自动commit/push。18:20方案风险、19:00核心路径、19:30冻结验收、20:00按证据交付，不保证未证实容量。
- 下一步：飞书登记→原生SSH新Harness→B先规划核实后实施；旧72测试不是服务化并发证据。

## 16:30 紧急冲刺17:00（2026-11-17，历史）

- 用户要求继续、最晚17:00供后续上线测试；本轮不部署/真实上传/联调/付费/提交推送。中途不跑整套回归，最终代码冻结后统一跑；必要导入/专项检查保留。
- 本轮可验收能力：在既有自部署图床协议上补真实适配器、处理后图片下载与内容校验、receipt映射和worker/CLI→结果包接线；真实请求默认不执行，离线用注入transport/mock完整走通。生成模型仍fake不冒充真实模型完成。
- B须先快速核实原协议及资产变换约定、回执丢失语义，复用上轮SelfHostedProtocol，不换供应商。不猜处理图与原图相同；不确定语义fail-closed并明确缺口。不新增R2/COS桶管理、不默认storage双写，不读凭据。
- 交付：配置模板（无秘密）、可执行入口、mock图床端到端/失败专项证据、最终统一回归、只读hash审查、启动说明及SYNC-MANIFEST；范围排除新Web/HTTP/MCP服务、生产操作。
- 状态（16:53）：task=imagegen-host-wiring-20261117 attempt-01，B工作区D:\Code\imagegen-standalone；session-3b1f37db-367e-4f87-bfd2-06fe23e52b29 turn1 completed，SSH远程job pwsh-e4da3280d4894b26 exit0。真实transport/adapter、处理图下载校验、worker/CLI/export/独立consume已实现；冻结后15专项与72全量均通过、0skip，独立23/23源码hash匹配。A回收6份白名单报告/日志并核SHA256一致，按B原始日志与独立审查完成限定离线验收，A未复制或重跑源码。证据镜像：artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/host-wiring-attempt-01。离线测试通过；真实联调未执行。
- 通过标准：外部替身之外实际执行请求构造、关联/下载/hash/状态/导出/消费；超时unknown不盲重发、错资产/错来源不报成功；缺真实接线如实未完成，不以协议核心或metadata冒充图片交付。
- 下一步：本轮图床限定离线阶段已交付，等待选品存储线最终收口后合并汇报启动说明。后续上线测试仍须另行授权真实调用；模型仍fake、只支持严格PNG子集、本地hash不证明远端来源/视觉正确，host专属sidecar错配/链接负例尚未新增专项覆盖。无提交推送部署，不能称已经上线。


## 15:33 两程序架构与16:00交付目标（最新优先）

- 更新日期：2026-11-17；截止：当日16:00 Asia/Shanghai。本文继续复用原路径；历史R1名称及生图负责桶上传的旧表述均由本节取代。
- requirement_id：imagegen-standalone-20261117；关联选品需求catalog-20261116。
- 用户确认：1688采集属于选品；选品管理商品主图、参考图及商品关联，R2/COS为同类存储后端，向量模型以后接选品侧。生图消费参考图和生成要求，生成图存图床。两程序独立。
- 总体闭环：选品采集/导入 → 管理输入图片资产 → 冻结任务包 → 生图读取参考图并生成 → 图床存生成图 → 结果包由选品消费并关联来源。
- 当前阶段/状态（16:07收束）：task=imagegen-output-assets-20261117 attempt-01；B工作区D:\Code\imagegen-standalone；session-5a57e480-0431-4e26-ab21-7fbe329dfb9e turn1 completed，原生SSH通道pwsh-2bde4938e2324358 exit0。成功落库前receipt校验修复、image_host-only验证与可注入图床协议核心完成；本轮全量57项通过、0失败0跳过（含14新增），独立审查18/18最终hash匹配且范围内无阻断。A已回收9项白名单证据并核SHA256，最小离线增量按证据验收通过。真实图床transport/处理图字节映射/worker及结果包接线未完成，不能称真实图床已接好。B产物15:59，A验收超过16:00，不记按时完成全部交付。详见[本轮A验收摘要](<20261117-1600-A-验收摘要.md>)。
- 历史基线：14:30两程序CLI/版本化包已离线验收；生图交接43项测试42通过1系统跳过、29命令零意外退出；15:24 getimage本地origin已关联。真实适配器、自动catalog映射仍未完成；不是本轮重测结果。

### 本轮小目标、交付物与通过标准

1. 复用版本化合同明确商品/任务ID、参考图ID、来源引用、hash和读取方式，不猜测catalog权威字段；生图不再承担1688采集或输入图片桶管理。
2. 以fixture参考图跑通“选品任务包 → 生图fake模型 → 图床测试替身 → 结果包 → 独立消费校验”。替身只替代外部依赖，包解析、来源关联、状态和校验必须实际执行；显式字段示例不得冒充自动catalog映射。
3. B核实图床协议后，如时限允许，完成真实图床adapter并以mock HTTP验证请求/响应及错误处理；协议未明确或实现未完成时，列缺口，不能以fake称已接好。
4. 新临时目录从构造、校验、提交、执行、导出到独立消费可复跑；覆盖参考图缺失/hash错误、重复幂等、图床失败不报成功、结果来源关联；受影响测试及必要回归通过，审查绑定最终内容。
5. 交付B规划、实现差异与源码hash、测试/审查报告、启动与演示命令、示例、未完成清单；A回收白名单报告日志并核hash、登记和汇报。16:00明确区分已实现、离线通过、真实未测、尚未实现。

### 范围、时间与下一步

- 排除向量模型、Web/HTTP/MCP新入口、真实模型/桶/图床调用、部署、生产写；不自动提交/推送/合并，不索要真实凭据；不默认双写、迁移和故障切换。
- 参考图签名URL的秘密参数不得进入普通日志；图床供应商和读取方式由B核实，不能擅自选型。
- 时间判断：15:31至16:00约29分钟，最小离线闭环可作为冲刺目标，需B核实后估时；不承诺全部真实适配器或完整产品。恢复执行后15:45检查核心演示、15:50起优先回归审查和回收，16:00按实际结果交付，不豁免失败。
- 下一步：复用已核实自部署图床协议，先由B明确处理后资产/原生成资产映射与丢回执查询约定，再补离线download fixture、真实receipt消费者及worker接线；不得猜供应商语义或以metadata成功替代字节成功。仍不真实联调、不提交部署；需新增业务/技术决策时单列确认。当前离线测试通过；真实联调未执行。

## 历史记录（下文不覆盖以上最新目标）

## 当前看板：Git仓库关联（2026-11-17 15:10）

- requirement_id：imagegen-standalone-20261117；task_id：imagegen-git-origin-20261117；attempt_id：attempt-01。
- 用户确认：独立生图使用 git@github.com:xianluo117/getimage.git；选品仓库不变。
- 2026-11-17 15:27 用户明确最终存储职责（取代15:25的未决描述）：图床必须对接，用于存储生成图；Cloudflare R2桶和腾讯云COS桶功能相同，用于存储参考图。R2/COS属于参考图存储的同类后端，图床是生成结果的存储后端，不能把它们误设为同一用途的三个替代方案，也不能默认生成图必须经过R2/COS再上传图床。用户未规定双写、迁移、故障切换或供应商选择方式，均不自行添加。此前“R1桶”为口误，不再作为待核供应商。本条只确认需求，不表示适配器已实现或真实联调已执行。
- 后续方案边界：由B核实当前参考图读取/引用、生成结果发布及现有adapter接口；规划参考图存储的R2/COS后端与生成图图床适配两个独立职责。沿用离线测试验收，不请求真实凭据、不执行付费调用、真实上传或部署。
- 总体目标：保持两个程序独立，生图成果具备正确的Git仓库关联；既有首版CLI离线验收不重复扩展范围。
- 当前阶段/状态：已完成本轮Git本地关联与A证据验收（2026-11-17 15:24）。原生SSH身份探针确认DESKTOP-1PEVDUF、desktop-1pevduf\ed、D:\Code\imagegen-standalone、DSH 0.2.2-rc.1。任务通道pwsh-b2bf3f2f1bfe4908退出0，真实session-c9249bca-87bb-463b-b9ee-fc80f3940bf4、turn1完成。以下旧勘察段为历史，不代表当前现场。
- 本轮结果：原项目及父目录均无Git；B仅在独立生图根git init，origin fetch/push均为git@github.com:xianluo117/getimage.git；refs/heads/master为unborn，无提交、无暂存。1952条既有文件的路径/长度/SHA256清单前后一致，摘要d27a4ac34d539f2a60f430b6bfc30a312e192039bf72d274fd57774ee470d147。未访问选品工程，未联系GitHub远端。
- A镜像：artifacts/DESKTOP-1PEVDUF-独立生图/requirements/imagegen-standalone-20261117/git-origin-attempt-01/。已scp回收REPORT.md、commands.log、SYNC-MANIFEST.json；2项报告/日志源目标SHA256一致，sync-record.json记录同步时间和验证。REPORT SHA256 5c77a4b87c4704be4dbcf5ae7fba35468f4c949f62f917efe7317e01b36f16b2；日志SHA256 c0bdeac514f69ff31d9b537efce5aa552a6e60d5286bac779da817e644347a10。A解析两份完整1952条JSON清单相等，并审查Git实际命令退出码。
- 登记回写：工作区row6/G6为getimage.git；会话row51已完成，均ok:true且回读正确。离线本地Git校验通过；真实联调未执行，业务测试未重跑。无commit/push/fetch/部署/付费/生产写。
- 通道记录：直接发送PowerShell文本被远端shell拆分，第二次显式-Command仍引号失败；改用powershell.exe -NoProfile -EncodedCommand后最小探针成功。没有执行B项目预检命令，Git核实留给B Harness。
- 路由：B-PC / DESKTOP-1PEVDUF / 独立生图 / D:\Code\imagegen-standalone / ssh.exe b-pc / headless。本次目标为Git关联，独立新会话，不复用已完成的实现会话。
- 本轮小目标：B检查当前Git根、历史、remote及活动writer；无仓库则仅在独立生图根初始化；已有仓库保留历史，仅将origin fetch/push关联到用户地址。
- 交付物：B端Git前后状态、实际命令/退出码、remote回读、无提交/推送及业务文件保全证明；A只拉报告和日志并核验SHA256。
- 通过标准：实际Git根为登记目录；origin fetch/push均为指定地址；未改选品仓库/源码，未丢既有历史/业务文件；未commit/push/部署/付费/生产写。远端连通性未测则单列，不把remote配置当作push成功。
- 范围排除：不提交、不推送、不fetch/clone、不部署、不搬动代码、不执行真实外部联调；若遇父仓库归属、冲突writer或不明确的仓库身份，保留现场并回报。
- 验收口径：离线验证即可；此前离线测试通过，真实联调未执行。本次Git配置无业务代码变化时无需重跑全量业务测试。
- 下一步：本轮关联、登记与证据交付已完成；如后续获明确提交/推送任务，先整理忽略规则与业务成果，读取远端历史再正常同步。本轮不自动启动后续产品开发或推送。
- 关联：飞书工作区row6；原首版交付会话row50，session-1bd84745-5727-4136-9ade-90f2d20235ed；本轮row51，真实新会话session-c9249bca-87bb-463b-b9ee-fc80f3940bf4，session事件cwd=D:\Code\imagegen-standalone、turn1已确认。

## 目标与优先级

2026-11-17 用户将选品项目列为紧急处理，并明确要求将生图模块作为独立程序，与主选品并行推进。

- 主选品通道：继续产品总库导入、预览、入库及查询，不等待生图服务完成。
- 生图通道：独立程序、独立工作区、独立Harness会话及测试；接收冻结任务，返回任务状态和图片资产manifest，通过版本化契约对接主选品。
- 用户原词为“R1桶”，先作为存储供应商待核名称，不自动解释成Cloudflare R2或其他服务。

## 路由

B-PC / DESKTOP-1PEVDUF / ssh.exe b-pc / 192.168.1.170:22 / ED。
已有登记参考项目选品程序位于D:\Code\xuanping，Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd。
新程序物理目录、仓库和分支由B核查后确定并登记，不把参考项目当成新程序现有工作区。

## 本轮小目标

由独立B会话只读检查选品已存在的图片模块和指定参考autoimage边界，查清可复用协议、存储上传和图床逻辑；输出独立程序的最小实现方案、工作区建议与接口契约。不得修改当前catalog工作区或选品源码，不与现有writer竞争。

## 功能边界与交付

1. 主选品仅提交冻结的任务ID、商品/代次引用、原图资产引用和策划输入，不嵌入桶凭据。
2. 独立生图负责模型适配、任务状态、结果下载与校验、桶上传、图床发布、失败恢复和manifest；待B确认现有实现及协议后精化。
3. 对象存储与图床使用独立adapter，保留provider配置槽；供应商未核实时先做fake adapter契约测试，不杜撰真实成功。
4. 明确幂等、可能已提交但结果未知的状态、取消及重试、资产生命周期和跨程序错误码，复用已确认旧合同。
5. 规划至少比较“独立HTTP服务”与“独立CLI/任务worker”，给推荐及可渐进实施方式；不重复询问已确定的独立程序决定。
6. 交付B现场报告及hash、来源依据、独立目录建议、首轮可直接实施的范围和真正待确认项。

## 验收与排除

独立测试启动不依赖选品进程或运行数据库。首片优先离线端到端与fake模型/存储/图床适配，真实桶/图床及付费生图分开验收。不读取.env、凭据内容或其他项目秘密；不push、部署、生产数据写入或付费调用。原生源码和参考工程不整体同步到A。

## 当前状态

飞书机器、工作区和会话登记已现场回读ok:true；row50登记完成。已通过原生SSH启动独立B Harness，session-619c2e2a-b6c6-4964-9bb7-741fe5548c37，启动事件cwd=D:\Code\xuanping正确；job=pwsh-5d50151d6f6941b6，生图独立程序的现场勘察和接口规划运行中。新程序独立代码目录尚待B核实确定，尚未声称代码实现或桶联调完成。主选品session-1c6633eb-4201-4f1e-8da3-cdc0cadab143继续运行，不中断、不重启。
