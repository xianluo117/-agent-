# NOT_RUNTIME_ACCEPTED — attempt09 有界可执行性盘点与后续DAG

Session: session-a9582a73-9242-46a8-8bba-4121b36221c4
cwd: D:\Code\temuproductanlay-pg-foundation-20261115
Task pgexec-20261115-next / attempt09。lead告知review05静态认可R4；本盘点不替代该review，亦不据此推导运行通过。

## 1. 有界DSH事实及停止条件
- 调用dsh-doc返回 `skill "dsh-doc" is unknown or no longer available`。没有可加载的匹配文档技能；没有用其他技能推测其规则。
- 仅查三项公开变量：DSH_PROFILE=headless；DSH_INSTALL_DIR未暴露；DSH_NODE_EXECUTABLE未暴露。没有读取环境全量、profile内容、凭据或持久session私密内容。
- Get-Command dsh无返回；未执行dsh/headless --help。当前未建立安装入口，未猜npm/global路径，未广搜安装目录。
- 因无法定位并验证package.json.name=@deepseek-ai/dsh，安装package版本、docs/user/index.md及headless permission文档路径/行号均未知；没有越过manifest验证门槛搜索docs。
- 有效workspace-write来自本会话运行时公开快照，不是从DSH_PROFILE推导。approval prompts enabled是快照声明；前次请求显示无可用approval channel。headless是否默认workspace-write、哪些配置覆盖它、合法preset名称、当前preset均未知。不能将sandbox API的权限字符串当作preset名称。
- 没有文档支持的配置入口/选项可在此给出。所有文档读取若未来获安装路径仍须先验manifest，限定docs，文件<=1MiB、每文件<=20行。本轮无安装文档读取。

## 2. 早期成功与当前受限：只写记录事实
证据均相对 artifacts/requirements/pg-foundation-20261115：
- reports/inventory-repair02-tests.md:23–28记录早期attempt07最终轮70指纹、专属PGDATA、loopback55469、直接PG CLI与stop exit0。其启动preset、DSH_PROFILE、file mode和token原始信息未在这份证据中记录，故未知。
- reports/attempt09-typecheck-final.md:7–14记录当前直接root typecheck exit0、38源码前后不变，未做运行验收。
- 既有环境待办记录当前initdb restricted token87/3、Vitest fork EPERM、Python symlink1314；本轮没有重试或复查旧测试。
- 当前DSH_PROFILE=headless与workspace-write可确认；不能证明早期不是headless，也不能将headless或workspace-write确定为上述错误根因。成功/失败的时间相关性不足以证明启动差异；缺少两边可比启动证据。

## 3. 剩余目标DAG及可独立继续项
规划依据 plans/next-slice-plan.md:49–56、61–67。该文件是早期提案，不把其未来时态当当前完成证据。当前实现依据 apps/server/src/pg-foundation/repository.ts:42–47已有async单余额查询、身份参数验证、bigint字符串返回；这不等于路由授权或完整列表DTO。技术选型不改变。

DAG（方括号为门禁，可并行设计不等于可发布）：
A 已封存静态基础 → B 查询/DTO契约设计 → C 经授权的静态接口/映射实现 → D 类型检查 → E 隔离PG/边界/权限运行验证 → F 业务只读接入。
A → R 隔离环境恢复 → R4审计/清理/幂等全目录运行验收 → E。
S 真实源闭包与一致性授权 + Q 共享scope/单位/身份/权限裁定 → M 真实适配与逐值对账 → 迁移/切换验收。
F + Q + 运行验收 → 主档编辑/清货/解绑 → 乐观版本盘点 → 订单需求/预留 → 采购入库/真实退货 → 路由权限/UI回归 → 单写切换。

|可拆任务|现环境可行性|必须前置/边界|
|---|---|---|
|只读库存DTO文档：数量与version字符串、缺失/NULL/冻结/未知状态、分页排序、错误契约|可独立文档设计，不依赖PG运行；下一次明确授权即可|不自定真实共享scope，不将旧Number转换默认为安全，不暴露raw/vault/来源秘密|
|组织/店铺授权矩阵与查询越权负例设计|可做决策清单和测试设计|业务/安全负责人批准主体、租户/店铺可见性、跨店共享规则；现参数校验不能当授权|
|查询接口/DTO纯映射、类型级契约静态实现|workspace-write具备文件写能力；直接typecheck已有成功先例，但本轮禁止新增代码，需另行授权|隔离入口，不接默认SQLite启动/生产，不改技术选型，保持冻结快照继承；静态实现不等于运行正确|
|root类型检查|有直接npm.cmd文件stdio成功证据，不依赖被拒Vitest fork；后续需明确批准|源码hash绑定；不能替代SQL、并发、权限、UI回归；本轮不运行|
|R4持久审计恢复/同offline重试与cleanup真实性|仅能静态审查/设计；正式关闭需要运行|可运行隔离PG、合法worker与符号链接测试能力；原attempt对账、恰一次opening、失败证据；完全存储不可用需恢复依赖|
|真实源适配与迁移|不能仅靠现合成fixture接受|授权脱敏且一致性可证明的副本、schema/资源闭包、无未完业务或经裁定转换；不得猜源事实|
|共享库存、单位、数量语义与绑定|可写待决策文档|共享scope/组织店铺归属、件单位与换算、T0/timezone、direct/unbound/unknown证据由业务批准|
|编辑/盘点/预留/采购/切换|先拆契约与依赖，不独立生产发布|乐观版本、幂等、需求上限、退货物理事实、权限/UI、完整运行回归与单写切换方案|

## 4. 最小恢复运行操作清单（只建议，不执行）
1. 操作者先提供实际DSH安装目录或已验证可执行入口。当前没有已验证入口，不能给猜测的preset切换命令。
2. 在该目录只读验证package.json的name确为@deepseek-ai/dsh并记录版本；随后读docs/user/index.md及其指向的headless permission文档，限定文件大小与行数。需要时仅执行已验证入口的--help，确认具体语法。
3. 先查看工具实际列出的已配置选项，再依据该版本文档选择所需权限/审批配置；preset名称及设置位置当前未知。不得猜danger-full-access是preset，不给Bypass或执行策略修改命令。
4. 提供有效、受控隔离测试环境与授权通道，使专属新PGDATA/空闲loopback可运行，Vitest worker与符号链接负测按平台合法能力执行；不得借生产、旧实例、改全局安全策略或弱化测试替代。
5. 新获授权session先验证源码38哈希、branch/HEAD、实际file mode/审批渠道/所选配置；确认环境后独立制定一次运行计划、前后源码支持指纹、退出码及仅本任务实例清理。此步是未来计划，本轮不查进程、不执行测试、不重试拒绝。

## 5. 封存与结论
首检38/38匹配attempt09-manifest；末检及完整逐文件哈希写配套JSON。封存full diff dfbff83cb1df559ee76fb9a712b6f22c2ae4a7167484ba8408ffc72ea4885c06来自现有封存记录，本轮不重新执行Git diff或测试。所有实现源码保持停写。

存在可独立推进任务：优先只读库存查询/DTO契约与授权待决策文档。最小外部条件是lead批准该文档切片并指定业务/安全决策人；不需要先解除PG阻塞。若要静态编码/类型检查须单独授权；正式运行验收需有效隔离测试环境。G1、生产适配和业务接入仍OPEN。报告不含源码内容/秘密；仅新增报告/证据/精确白名单，未外传。
