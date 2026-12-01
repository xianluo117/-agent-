# catalog-20261116 规划审查与交接记录

## 身份与结论

- requirement/task/attempt：catalog-20261116 / catalog-20261116-plan / attempt-01。
- hostname/cwd：DESKTOP-1PEVDUF / D:\Code\xuanping。
- 真实session_id：session-fdec2426-681a-42ce-8436-2d846d2ee7d0（DSH_SESSION_ID）。
- branch/base_commit：main / d1ba56de982677c89e6f663ddb73643f85cfa91b。未fetch，不声称远端最新。
- 主规划：D:\Code\xuanping\plan\B-PC-选品程序-产品库导入与并发改造.md。
- 主规划source_sha256：897CF6F71D25C0958E152A2865354477CEAA632F1959D71C3CAB7EFB5D04269B。
- 结论：证据核查、分阶段规划、首个最小纵向切片与独立复审已完成，**可交A审核规划**；不是业务实现、PG live、模型/图片/MCP联调或A实际验收通过。完成本轮报告与hash后停止，不自行实施。

## 独立审查

独立审查者agent_id=f984dad9-d598-431a-89de-f42eff06a3d3。初审读347行版本，发现并要求修复；复审完整读取357行版本，结论无继续阻塞“交A审规划”的P0/P1。审查者未写文件、未执行测试/外呼、未读env/凭据、未设置sandbox_permissions。技能目录无适用技能，未硬加载。两位事实核查者：c57a3cc5-464b-41c6-84a9-d4fed1bfb34f（来源/autoimage）与e19c0807-9765-4f80-86ce-1887d0a852db（PG/Web）；不将事实核查替代独立复审。

| 发现 | 规划层修订及复审结果 |
|---|---|
| 历史518/50测试证据夸大 | 降为frontend报告自述，未核对应原始log；510/97.540s原始尾可核；本轮未复测 |
| PG三adapter与新并发语义混淆 | legacy finish无CAS/missing no-op、仅部分unknown CAS明确，新增租约/fencing合同另审 |
| SQLite消费者不全 | 补handlers/image_smoke及借用.db者，旧报告不是穷尽清单 |
| 参考生图unknown可自动备用 | 明令不能迁入此风险，保留旧提交前unknown/planned-only POST/恢复只续取 |
| A→B→A旧确认复活风险（P1） | snapshot内容去重与单调activation_epoch分开，确认/job/fence/run绑定epoch；旧授权不复活，CAS/迟到/回退内容用例 |
| 图片SSRF与恶意解码（P1） | 来源/协议/IP逐跳/DNS重绑/凭据/媒体/资源预算/安全解码闸门，安全拒绝不降级绕过 |
| 主动顾问重复计费（P1） | PG intent/key+hash/版本，预算原子预占，unknown对账、禁可能已提交SDK重试，人工新attempt |
| normalizer批次幂等缺项（P2） | 独立normalizer_version纳入批次键与预览依赖 |
| S0未跟踪成果裁定不闭合（P2） | 全部冻结untracked逐路径迁入/证据/排除/待裁定，待裁定=0，不读取排除秘密 |
| 旧重构目标范围映射（P2） | 3.4继承分层/非牛仔裤/来源规则正交/模板三段与S10验收，不扩大S1 |
| 人工派发/撤回竞态 | 明确PG派发截止点、派发后显式取消、intent与预算同事务再验fence，外呼事务外，不承诺HTTP瞬间原子撤回 |

上述均在规划层闭环，不证明未来实现正确。遗留均为已登记实施/确认门：真实店雷达路径与字典、依赖版本、隔离PG/live、权限/身份/性能/质量阈值、真实外部协议及A签认。

## 本轮证据与限制

结尾核查命令包括hostname、Get-Location、git branch --show-current、git rev-parse HEAD、git diff --stat、git diff --cached --stat、git status --short --branch、旧worktree同类diff、git ls-files --others --exclude-standard | Measure-Object -Line、Get-FileHash -Algorithm SHA256。主目录tracked/staged diff仍空；旧目录D:\Code\xuanping-worktrees\selection-refactor-20261115仍只有.gitignore tracked +1、staged空、487 untracked。主目录仅新增本任务plan产物；旧两份规划和无关plan/billion-context-task/未覆盖。主目录30份原Python源对旧worktree逐个hash为Compared=30 Same=30 Different=0，不等于主目录拥有新增PG/Web源码。

实际本轮没有运行项目CLI、测试、PG/Redis、服务器、浏览器、付费模型或外部业务调用；没有读运行DB/env/凭据，没有业务代码/配置/服务修改，没有commit/push/merge/stash/deploy。旧CLI会load_env并构造可DDL的Storage，未当只读命令使用。PG三adapter未接旧主链、live runner仅0001、bootstrap入口恒BLOCKED，均未将离线模拟当live。

**工具参数偏差必须保留**：主代理多次只读工具及本任务文档编辑误带sandbox_permissions=workspace-write字段，违反用户“不要设置该字段”要求；事实核查子代理也披露只读调用中误带。可见操作未出现拒绝后换方式重试或danger-full-access；实际写入为本任务plan产物。这不消除已发生偏差，不应声称“全程工具合规”。独立审查者只核文档披露，不独立证明主代理每次执行范围。

## 指纹与参考版本

源码清单D:\Code\xuanping\plan\catalog-20261116-source-inventory.json包含95项白名单文件，仅路径/字节/hash等证据，不是源码搬迁包或487项完整交接；SHA256=5B3D0B5105EA33B45336B245202E4C06F44257DD1BD249ED94DEDEFD6323D58C。

参考根D:\Code\xuanping-worktrees\selection-refactor-20261115\backup\temuautoimage-main\temuautoimage-main真实存在，无独立.git，git ls-files/log该路径无记录；rev-parse落宿主。参考工程Git版本不可取得，不冒充d1ba56d；下列为事实核查子代理Get-FileHash实测文件指纹，非完整参考工程快照。路径均为参考根下相对路径：

| 相对路径 | SHA256 |
|---|---|
| product_studio/main_images/protocol.py | 6238F93260E718553CFA5749752EC1853B138A18F125567C05BA5DB2905B3743 |
| product_studio/main_images/service.py | 48562DFD8776C812D221B3274733F19D450EA65CF5C1D591D18178745A50EBA0 |
| product_studio/main_images/schema.py | 65BD82F61FD725A1D4EBFE25B57222D35C31069A589F021742F4967BBF2A33C9 |
| product_studio/agents/main_image_parser.py | F604FDDC674D4EDDF27B5B81224A8415EACA277DEA027C0C07036F8A2D5B1D68 |
| product_studio/agents/validators.py | 8C787A6F50DFA53D28C7CFA89B2BC1966D04594375D2C7FD0B85AFE3BA275AF9 |
| product_studio/agents/shot_plan_parser.py（历史非当前协议） | E4C598ECB9593846AD44950FD088413A9B0F0C06D83E73B141299F3112E0DDC9 |
| product_studio/shot_planning/protocol.py | 916F45F30F14EF61C09DA028FF429DF4BAC91C5BE837FB8A2D0013DB39220170 |
| product_studio/shot_planning/service.py | 01B6F8388541BD947BBCE95B0CD1B4143FF7255F110D349FA41338B6375B36FD |
| product_studio/shot_planning/storage.py | 091970C5CA243C98C2DBF35D084F45C3B9F9C61F79BCAC819018E53967F78F51 |
| product_studio/shot_planning/schema.py | 35DBAE4A04CD5642DEB7F8F5D8E5F0A83DF8E28ED2C05F831DA7EE20561EFE3C |
| product_studio/shot_planning/inputs.py | BCE5CF7144C1702435EA51761E44B31802748B0BD02B67455CA79559C8EF0582 |
| product_studio/app/generation_worker.py | 24B77EE990633BE200D5131168C836F420406A09EF21497A4019A7C370AE3CC6 |
| product_studio/app/generation_fallback.py | D493786227C7215A8588CCA5C88D6D4204F2A7E6371E2277DDAE3A91800B6521 |
| product_studio/app/scheduler.py | DF3ECCB1AEB7F10B565615B1CA7836CBD7E85EDF6AAA65AD21A83F124043CADB |

旧worktree适配边界文件：selection_pipeline/image_delivery.py=06516079523705A22CE4F41A7CABCB300FE3EEB8BDF4B39F5E22D0F5F407749D；selection_pipeline/image_executor.py=94DB8DA8A58C941D265621C923DDE40EC8F192C741C77214A7ECBE47FA0D2551；selection_pipeline/delivery_manifest.py=13236F2C6718380ACE655DB574830B5C8D47C6319011F1DED7641C2193941A9A。

## 下一步与拉取

下一阶段建议先D:\Code\xuanping-worktrees\catalog-20261116-handoff-a01，branch plan/catalog-20261116-handoff-a01，另开新业务session完成S0；之后S1为D:\Code\xuanping-worktrees\catalog-20261116-s01-a01，branch feat/catalog-20261116-s01-a01。均未创建。不能从HEAD创建就假装继承未跟踪成果，必须显式白名单迁入、双端hash及dirty差集裁定；无隐式Git提交。

A仅用原生scp拉取主规划、本审查记录、95项源码指纹JSON并校验hash；不拉源码/env/db/凭据/backup。本审查记录自身hash在最终回报给出，避免自引用。待确认决策完整表在主规划第11节（T1—T6/B1—B4/O1/D-size）；确认前暂停相关实现。本轮到此结束，等待A审核，不启动S0/S1。
