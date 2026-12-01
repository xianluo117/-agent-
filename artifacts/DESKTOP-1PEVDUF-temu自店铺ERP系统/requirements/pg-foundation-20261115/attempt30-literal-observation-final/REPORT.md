# attempt30-literal-observation-final — 离线四项修复，待c41独审

任务pg-channel-20261116，requirement pg-foundation-20261115，session-5a6fa776-c573-43c6-8dae-463872d35d4f，分支req/pg-foundation-20261115。主模型设置未动，未加patch/切fallback；不声称工具未暴露的实际provider/model运行事件。单writer为用户交接及本session事实，不以进程扫描影响其他项目。当前catalog浏览器/frontend/ACL均不匹配静态任务，无适用技能需加载。

已读取实际 `attempt29-review01/findings.json` 和 `targeted-results.json`（typeOnly/sideEffect观察段）。旧findings R29-2文字与最终targeted结果有不一致：最终typeOnly及sideEffect均有literalObservations，旧最终38断言PASS。历史run02的TypeError只代表当时未visit initializer根节点，不能描述为final仍失败。纯语法观察不需要value import绑定。本修订不改旧报告或测试日志。

## 四修复
1. declaration.initializer显式undefined guard，declare config/paths、无initializer和非object安全空观察；不引入解释器。
2. 固定包到项目根入口无root参数。lstat regular且非symlink、size<=256KiB；没有有效O_NOFOLLOW时在open前固定UNKNOWN/PLATFORM_UNSUPPORTED/exit2。opened及final fstat必须regular非symlink，dev/ino/size/mtime/mode/type一致；不把Windows缺少flag当作等价保护。没有目标readFileSync。
3. bounded Buffer为MAX+1，readSync至EOF或上限。IO验证失败使用固定内部错误类型；打开文件后无提前return，显式result/exit变量，finally close后才return。close失败固定CLOSE_FAILED/UNKNOWN/exit2，包括之前已有其他IO失败时；不吞异常、不用finally return。
4. 输出file恒CONFIG_SOURCE。调用者hint既不回显也不传入compiler；绝不泄露任意文件名、错误message或源码。

所有成功语法解析仍statusUNKNOWN、paths[]、dataDir/activeRuntimeReferenceUNKNOWN。literalObservations仅固定export/field白名单中的白名单语法literal及行号；无绑定、运行时或完整路径意义。type-only、side-effect、动态、重赋值、成员覆盖、spread/函数类shadow并不改变此契约。源码256KiB/节点20000/观察32边界；不可解析或栈深度异常按固定错误处理，不输出异常正文。非支持语法保守空观察。

## 实际验证与失败保留
run01：测试错误地要求合法20000字符identifier为PARSE_ERROR，失败保留。
run02：11000 literal节点未超过20000，NODE_LIMIT断言失败，保留。
run03：normal IO mock暴露production stat谓词函数被当成boolean的问题，已修为调用谓词；失败保留。
run04：mock在第一次fstat就提供final变更，实际FILE_RACE并非期望FILE_CHANGED；重写为分阶段且有明确调用计数的mock，不降低正确断言。
run05：**42个命名case全部PASS**，不把assert数量叫测试组；20个语法case+parse/source/node/observation/depth5个边界+17个IO case。覆盖正常EOF read2/fstat2/close1，O_NOFOLLOW缺失与oversize stat不open、不read；opened/final类型与symlink变化、identity变化、open/fstat/read/final-fstat异常、close异常覆盖前失败、MAX+1增长及close执行。测试只用纯IO mock，不操作真实config或生产。

真实普通Node CLI通过PowerShell直接执行，stdout非空且ConvertFrom-Json读回并断言：fileCONFIG_SOURCE、statusUNKNOWN、reasonPLATFORM_UNSUPPORTED，**exit2为本Windows正确契约**，不是exit0成功读取真实配置。没有为旧测试通过而降级保护。Node --check exit0；测试exit0。目标B配置本轮CLI仅lstat有限metadata，在不支持平台拒绝open，不执行模块/读.env。日志run05为UTF8；早期原始PS5重定向UTF16文件保持原字节，另有UTF8衍生副本，不覆盖失败。早期attempt28首次空日志不能恢复，绝不标为成功。

本轮读取review不是重跑旧candidate。fixture含真实TS import/export/type/as/non-null/template/||/??/同statement多声明，named tests直接断言对应样例；恶意eval字符串不执行。旧attempt29 run01根因是fixture无直接观察导致assertfalse，不是mockloop；run02根literal访问历史修复已保留，不撤销type-only/side-effect合理预期。

## 不变边界与局限
无C、认证/agent/key/ACL、DB/env/export/服务/生产读取、git提交推送、依赖安装或模型配置改动。已有TypeScript compiler只解析传入文本，绝不执行目标配置。用户2448166912bytes仍只证明候选main元数据，非活跃DB；images inode-size770048非递归容量。runtimeDataDir/activeDBUNKNOWN，容量collector未实现。后续PID/fd/WAL/资源预算仍需根精确授权；无广泛/proc/env扫描。32MiB synthetic门不动、无真实导入。

包开始时确认attempt30不存在；preservation-before记录旧bundle字节，最后逐项对比，并用历史attempt14-manifest复核source50。新观察review文件hash另列review-read-evidence，不冒称为新读前baseline。旧29及以前均不写。所有日志、scope diff、report、测试及manifest公开白名单不含目标源码副本/DB/env/密钥。无子任务/后台job；停止等待同c41独审，不自批。
