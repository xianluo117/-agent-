# attempt29-review01 独立审查

## 结论：REQUEST_CHANGES

attempt29 已将主要路径结果降为 `status=UNKNOWN`、`paths=[]`、`dataDir/activeRuntimeReference=UNKNOWN`，并加入固定入口及有界读取方向；但仍有实际阻断问题：合法TypeScript空initializer会崩溃，type-only测试/报告与实现契约不一致，IO打开对象类型安全和close错误覆盖不足，且任意fileName仍可回显。以下不是要求通用TS解释器。

本轮catalog中browser、frontend design、ACL诊断均不匹配离线parser审查，无skill/MCP调用。AGENTS未发现。只读sealed attempt29；没有作者/旧件/source修改、C/env/DB/网络/认证/依赖/git/model操作，无长历史回归；没有上游timeout/overload重试。attempt29-review01此前不存在，才创建本review目录。

## R29-1 — HIGH：空initializer导致未处理TypeError

**位置：** `scripts/literal-observation.mjs:25-28`。

实际短测试使用真实TypeScript compiler API复现：
`export declare const config: any;`
直接在`ts.isObjectLiteralExpression(declaration.initializer)`中对undefined读取kind，抛 `TypeError: Cannot read properties of undefined (reading 'kind')`。这是合法TS声明且没有值初始化；纯观察API应返回结构化UNKNOWN/空观察，不能崩溃。作者报告称“空/undefined initializer安全覆盖”不成立。

**修复验收：** 在访问initializer前显式检查存在；declare、无initializer、非object initializer均返回固定UNKNOWN或正常空literalObservations，不抛异常。添加真实断言并使测试通过。不得import/eval目标模块。

## R29-2 — MEDIUM：type-only/side-effect import契约和覆盖不一致

**位置：** `tests/literal-observation.test.mjs:13`；实现`literal-observation.mjs:24-39`；REPORT17-18。

当前纯AST literal observation不需要value binding，因此`import type path`和side-effect import下，export object中的字符串仍可以被观察；实现本身是可解释的纯语法行为。但封存测试在第13行要求type-only import的`literalObservations[0].literal`，而实际结果数组为空，run02 exit1，stderr为真实TypeError（`reading 'literal'`），不是编码问题。实现规则“固定export object字段的字面量观察、不做绑定证明”与测试对type-only的期待没有统一。

**修复验收：** 明确契约二选一且文档/测试一致：A) 纯语法观察允许type-only/side-effect import并断言观察；或B) 无可靠import语法证据就UNKNOWN/空观察。不能只改失败断言来伪造通过。保留run01/run02/run03原日志，不覆盖。

## R29-3 — HIGH：无O_NOFOLLOW平台路径未验证打开对象类型

**位置：** `literal-observation.mjs:45-64`。

readFixedConfig在lstat确认regular/non-symlink后，若平台没有O_NOFOLLOW，flags仍允许普通open。随后sameIdentity只比较dev/ino/size/mtimeMs，不检查fstat对象的regular/non-symlink类型、mode、uid/gid；也没有最终lstat/fstat类型断言。Linux通常有O_NOFOLLOW，作者文档承认平台差异，但“opened regular/symlink type”并未被实现/测试保证。目标文件在检查后被替换为可跟随链接或特殊对象时，fallback路径没有强制拒绝此类fstat类型。

本review mock明确返回opened非regular/symlink且相同dev/ino/size/mtime；当前实现仍返回exit0、PARSED结果。该mock为静态安全回归，不是C文件系统竞态证明。

**修复验收：** fstat后强制`isFile() && !isSymbolicLink()`并比较所需身份/类型；最终检查也必须拒绝类型/身份变化。若平台缺O_NOFOLLOW无法提供等价安全语义，则固定返回PLATFORM_UNSUPPORTED/UNKNOWN而不是无保护open。增加无flag、opened非regular/symlink、open前/后替换和final identity增长测试，断言close执行。

## R29-4 — MEDIUM：close失败被静默吞掉，IO失败契约未覆盖

**位置：** `literal-observation.mjs:63-64`；tests:28-29。

finally中`closeSync`异常被空catch吞掉；review mock令close失败时仍返回exit0/PARSED。对只读观察而言通常不应把close失败当路径事实或静默成功，至少应返回固定CONFIG_READ_FAILED/IO失败并保留UNKNOWN。封存测试只记录closed布尔，没有验证close异常语义；REPORT18不能声称完整close测试。若设计决定忽略close错误，需明确写入契约并说明原因，而不是把IO完整性称为已覆盖。

**修复验收：** 选择并记录固定策略：close异常返回结构化UNKNOWN/CONFIG_READ_FAILED、exit2，或经明确安全理由定义可忽略；增加mock close throw断言、正常EOF/MAX+1、open/fstat/read/final-fstat各异常及finally close断言。不要执行真实配置。

## R29-5 — MEDIUM：fileName仍可回显任意调用者字符串

**位置：** `literal-observation.mjs:12-13,17-22,41`。

safeFile只限制长度，小于256的任意字符串原样进入输出。定向复现以`SYNTHETIC_SECRET_DO_NOT_ECHO`作为fileName，结果file字段原样回显。固定readFixedConfig使用常量相对入口因此不受此具体路径影响，但导出的parseSourceObservations API仍违反REPORT13/“无任意fileName输出”的声明，可能泄露调用者传入的秘密/路径标签。

**修复验收：** 输出固定允许标签（如`CONFIG_SOURCE`或受限basename），或严格校验为批准的相对fixture名；禁止任意路径/secret-like filename回显。加精确回归断言。源码literal、环境值和目标config内容仍不得输出。

## 已修复/非阻断范围

- R28的动态paths契约已实质改善：动态、重赋、成员覆盖、spread、函数/类collision、let样例均返回`paths=[]`；允许的字符串仅进入明确`literalObservations`，status恒UNKNOWN。这符合纯语法观察方向，但不证明绑定、路径或active配置。
- parse error、SOURCE_LIMIT、NODE_LIMIT、观察上限短复现均返回UNKNOWN；3000层括号样例返回结构化PARSE_EXCEPTION而非进程崩溃。递归深度未有独立限额，若要承诺深度界限仍需增加，但本次未将未复现的stack overflow当新增阻断。
- 覆盖包含dynamic、重赋、成员覆盖、spread、函数/类collision、let、dead、`||/??`、多声明、as/non-null/template和parse diagnostics；测试实际以38次assert计，不应称17个独立案例已覆盖全部语义。特别是as object在当前实现不产生观察，需文档说明“语法接受≠观察”。
- CLI短复跑exit0、非空可解析JSON，statusUNKNOWN、paths为空；这一项符合契约，但不抵消R29-1/3/4/5。
- 未执行目标config；未读取.env；activeDB、DATA_DIR、容量和C运行时均UNKNOWN/NOT_VALIDATED。attempt29没有实现容量collector。

## 日志、完整性与历史边界

原attempt29 run01/run02/run03失败日志保留，未覆盖。已按UTF16LE/UTF8原编码在本review目录生成派生UTF8副本；run02确为type-only测试读取空literalObservations导致TypeError，run03确为mock期望FILE_CHANGED但实现先报告FILE_RACE。run05 stdout保存“tests38 parser PASS ioMocks PASS status UNKNOWN paths[]”，但不把作者mock PASS等价Linux/C验证。alternate attempt29错误路径在报告中声称未写入；本review未把它当运行时证明，只记录未发现该路径。

实际封存完整性：candidate **20/20**、prior **219/219**、source50 **50/50**逐项hash/bytes匹配；manifest **10136 bytes**，SHA256 `140821cfc6c8fbb2d581d73c1ecbb20559e6ea4a744ffae89af3d99850c79714`。这证明给定before inventory与当前文件匹配，不单独证明before生成时序。原attempt28/更早source/DB/env/private未被修改或镜像。

独立本轮定向测试文件只读目标parser，mock IO；未访问C/网络/DB/env/认证，也未执行配置模块。没有长历史回归，不自动重试上游。修复应保留sealed attempt29并提交新revision；无需通用TS解释器。

## STOP

请修复R29-1、R29-3、R29-4、R29-5，并统一R29-2的纯语法type-only契约/测试，重新封存后再审。无C授权、无真实运行时/容量/activeDB结论。只镜像本review公开文件，destination未指定，无提交/部署。无active jobs。STOP。
