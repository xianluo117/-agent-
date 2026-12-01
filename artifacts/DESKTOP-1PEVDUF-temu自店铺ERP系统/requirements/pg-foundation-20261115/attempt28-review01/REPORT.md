# attempt28-review01 独立审查

## REQUEST_CHANGES

候选 attempt28-ts-parser-repair 的改进不足以满足根契约。尤其动态表达式必须UNKNOWN、不得作为paths成功：将动态后缀改名sourceLiteralEvidence、添加DYNAMIC_BASE_SUFFIX_ONLY标签，不能豁免仍输出status OK和非空paths的违约。下面四项为实际确认问题，不要求通用TypeScript解释器。

本次先核catalog：browser、frontend design、ACL诊断无匹配，不加载无关技能/MCP。workspace无AGENTS，D:\AGENTS.md及D:\Code\AGENTS.md不存在。确认review目录不存在后创建。无git/依赖/模型操作；无C/认证/DB/env/生产读取、导出、部署。只读取已允许的本地B源码进行静态解析，未import/eval目标config。没有新writer、子代理或后台job。没有上游overload再次发生；如有不应自动重试。模型实际provider事件未暴露，不宣称已独立证明路由；未改模型配置/fallback/patch。

## R28-1 / R27-2未闭合：动态路径成功违反契约（HIGH）

**位置：scripts/parse-config.mjs:36-41,53-61；tests/ts-parser.test.mjs:13,16-17,34-37；REPORT.md:17,27,33。**

实际真实TS复现：`import path from 'node:path'; export const paths={images:path.join(base,'images')};`返回status OK，paths含images，evidenceKind DYNAMIC_BASE_SUFFIX_ONLY。dataDir及activeRuntimeReference UNKNOWN不等于paths未声称成功。候选测试反而要求这种成功；作者报告承认该输出，不能用文档解除根要求。

**修复验收：** 动态路径不得进入成功paths，应该UNKNOWN/空paths并给有限原因；或明确改成独立纯`literalObservations` API，字段、状态（仅解析状态）、文档/测试均只表达语法字面量观察，dataDir/真实路径恒UNKNOWN，不命名为确认路径或配置绑定。不准把筛掉动态实参后的剩余字面量当完整/部分成功路径。增加动态基址、动态后缀、动态spread、非白名单段混合测试，对精确输出断言；不得推断活跃DB。

## R28-2：合法语法输入导致未处理TypeError（MEDIUM）

**位置：parser:19-20,32,50-51。**

已复现：
1. `export declare const config: {dataDirectory:string}; import path from 'node:path';`在ts.isObjectLiteralExpression(d.initializer)传undefined，抛`Cannot read properties of undefined (reading 'kind')`。
2. `import 'node:path'; export const paths={images:path.join('images')};`通过optional isTypeOnly过滤后直接访问s.importClause.name，抛`Cannot read properties of undefined (reading 'name')`。

这些是TypeScript语法有效但无所需value证据的情况，不应让parseSource崩溃；类型检查/绑定有效与语法有效需分开。当前CLI大catch可能把异常误报为CONFIG_READ_FAILED，不能代替parser结构化UNKNOWN。

**验收：** 对缺importClause、缺initializer、type-only/non-default import分别安全判定；无值/不支持返回固定UNKNOWN而非抛。添加上述实际输入及`import type path`回归；type-only本次已正确UNKNOWN，需保留。不要执行目标模块来解决绑定。

## R28-3：配置绑定/不可变性保证仍不成立（HIGH，和R28-1可合并改为纯观察API）

**位置：parser:16-26,28-33,53-61；REPORT.md:14-16。**

findPathImport仅检查同名顶层VariableStatement，遗漏函数/类声明和赋值；exportedObjects不要求const，只要export变量object就收，且不处理后续覆盖。

实际复现均status OK、STATIC_LITERAL paths：
- `path.join=()=> 'custom'; export const paths={images:path.join('images')}`（前置node:path默认import）；
- 同名`function path(){}`或`class path {}`加同样export；这类语法可parse但绑定冲突，工具未做semantic检查，不能称已证明绑定；
- `export let paths={images:path.join('images')}; paths={images:'other'};`；
- const对象后`paths.images='other'`；
- `{images:path.join('images'), ...other}`可能覆盖该字段。

旧的函数parameter shadow、dead if(false)、同名const custom变量在本版均被拒绝，是有效改善；不能据此声称所有custom/绑定/可达性问题已闭合。报告“只检查export const”和“顶层同名声明均拒绝”与实际不符。

**验收：** 可选最小纯观察方案同R28-1：不要将语法匹配当确定配置/真实path，状态/字段/文档一致即可，无需解释全TS。若坚持确定路径解析，需有限支持导入value绑定、const、所有相关同名声明/赋值/方法替换/后续成员覆盖及spread冲突，未证明的返回UNKNOWN。以上复现必须进入回归，不能只修改断言接受伪成功。

## R28-4 / R27-3部分未闭合：文件读取没有前置大小界限（MEDIUM）

**位置：parser:64；source字符串检查:44-45。**

parseActualConfig已移除root参数、以fileURLToPath锚定包根，且CLI判定修好；但lstat不检查size，直接readFileSync(file,'utf8')完整读入后才parseSource检查256KiB。独立mock lstat报告1GiB regular file，readFileSync仍被调用一次，触发MOCK_FULL_READ_REACHED。没有实际读取大文件或改真实config。

**验收：** 使用前置大小拒绝并处理文件变化，优先受限fd读取至MAX+1；避免检查后全读的竞态，确认同一regular/no-follow文件身份。超限结构化UNKNOWN，CLI失败/退出契约明确。不以字符串guard声称文件读取有界。增加大size及增长/超限mock，保持固定入口。现已无任意root导出参数，保留该改进。

## R27-1 fixture/覆盖状态

已实际通读3份fixture、tests、REPORT。EOF/cat污染已移除，干净的valid/rejections语法可parse；parse-error fixture按设计触发diagnostics[1137]。但REPORT23仍声称logical default/multiple declarations：valid使用条件表达式而非||/??，没有同一statement多个declarator。`as Config`确存在，但exportedObjects不剥as表达式，该config对象被跳过；全体paths断言不能证明as配置解析得到支持。应补精确场景/断言或删除覆盖承诺；若采用纯语法观察，明确as仅语法接受而非路径求值。不能将fixture语法valid等价typecheck或运行时配置valid。

## 真实命令结果与日志编码

Node v26.13.1，本轮仅短测试：
- 候选tests/ts-parser.test.mjs exit0；但它固定要求动态paths成功，故不是契约通过。
- node --check parser exit0。
- Windows普通CLI exit0、非空可解析JSON、status OK、paths4；这一项R27-3已改善，输出语义仍R28-1。
- 独立CLI mock lstat失败：stdout JSON UNKNOWN/CONFIG_READ_FAILED/paths[]，exit2；无配置读取。
- 独立targeted-tests.mjs真实compiler API：复现动态成功、两TypeError、重赋值/函数类冲突/let/member/spread；type-only、dead/function-shadow/custom-variable正确UNKNOWN；PARSE_ERROR、SOURCE_LIMIT、NODE_LIMIT分别正确UNKNOWN。不会执行source strings。

原PS5日志按BOM识别：run02 stderr2270 bytes UTF16LE、run03 stdout262 bytes UTF16LE、cli-run03 JSON1362 bytes UTF16LE；在review生成独立UTF8派生文件并用read实际检查。run02 exits为test1/cli0/syntax0；解码stderr第11-24行是ERR_ASSERTION，原tests:23断言reason必须在两个值内失败。NativeCommandError是PS包装，不是乱码导致失败。run03 exits均0；报告对run02“reason不匹配”的归因得到支持，但不能证明未保留的早期执行细节。两个test-final文件为0字节，不提供首次失败细节，不伪称从它们恢复完整历史。原日志不覆盖。

## 完整性与范围

manifest11020 bytes，SHA256 `95deb7d4c816058b23053f7bbaa7c41d709f2b76163d204aa4e8ed6b3b61a755`，与用户值一致；23/23条hashbytes匹配。preservation-before 192/192实际文件匹配；source50按历史attempt14 manifest50/50匹配。对给定before inventory逐项比较，而不是当前hash重新自比；不凭文件名证明baseline生成时间，未穷尽全部历史日志时序。作者包不改，最后再核候选字节。

输出记录上限32和源码/节点上限存在，但TS构造AST早于节点计数，递归遍历无独立深度界限；输出还含调用者fileName，不能声称所有任意字符串都被消除。没有复现这些资源或filename问题造成实际秘密泄漏/进程故障，不新增未经验证的阻断结论。纯观察结果仍应有清晰输入/输出边界。

容量collector未实现/未测试；activeDB、C DATA_DIR、容量/PG业务均UNKNOWN或NOT_VALIDATED。不扩大旧synthetic gate、不访问C/env/DB。作者容量段仅后续提案，不等同容量实现通过。

## STOP

建议最小新revision：纯字面量观察契约统一、动态不再paths成功、两空AST节点防护、前置有界读取、覆盖声明纠正并保留失败日志。无需通用TS解释器或长历史回归；不改本sealed包。仅review报告、JSON、定向测试与结果和明确派生日志列入公开allowlist，无源码副本/env/DB/private。无真实镜像、提交/部署；无active job。STOP。
