# attempt28-ts-parser-repair — 严格TypeScript静态路径解析，离线完成

任务 `pg-channel-20261116`；requirement `pg-foundation-20261115`；attempt `attempt27-main-resume`；session `session-5a6fa776-c573-43c6-8dae-463872d35d4f`。本目录是独立修订，attempt27及全部旧封存不改。

当前catalog仅有browser、frontend design、Windows ACL诊断；无匹配技能，未调用不适用skill。无AGENTS。运行环境未暴露provider/model事件（model/provider环境字段为空），不声称已独立证明实际路由；未改模型、patch、fallback、profile、effort或依赖。没有C连接、认证/SSH/agent/key/ACL、生产DB/进程/export/service/权限操作。

## R1：真实缺陷与修复
attempt27 parser虽然使用了TypeScript compiler API，但：
1. fixture尾部含`EOF`/`cat` shell污染；attempt27封存保持不动，attempt28使用干净独立fixtures并新增parse diagnostics断言。
2. 旧实现遍历全AST，函数、死代码、custom path对象和非配置表达式都可能伪造候选；动态白名单调用还会制造dataDir符号结论。
3. 旧CLI root从cwd推导，Windows普通CLI调用不可靠；attempt28用`fileURLToPath(import.meta.url)`锚定package root，并lstat固定真实`apps/server/src/config.ts`入口，拒绝symlink/非regular entry。

新实现仍只用项目已有TypeScript compiler API，未安装依赖。严格规则：
- 只接受非type-only的单一默认`node:path` import binding；顶层同名声明使绑定不可信，返回固定UNKNOWN。
- 只检查明确`export const config`和`export const paths`的object literal；不遍历函数、if/else死代码、custom object、普通变量或无关export。
- 只看固定字段：config.dataDirectory；paths.database/images/imports/backups。其它字段/字面量绝不输出。
- path调用必须是绑定后的`path.join`或`path.resolve`。动态基址可保留白名单后缀为`sourceLiteralEvidence`，`evidenceKind=DYNAMIC_BASE_SUFFIX_ONLY`，不拼完整路径；dataDir和activeRuntimeReference恒UNKNOWN。
- 无明确白名单证据、import绑定不可信、解析错误、源超限、AST节点超限均返回固定`status=UNKNOWN`和固定reason；不泄露源码、任意fileName、secret literal或诊断文本。
- 源上限256KiB、AST节点20,000、输出记录32；上限状态不是COMPLETE/active配置结论。
- 不执行目标模块、eval、import、loadEnvFile；不读.env、不展开env。

## Fixture/test覆盖
`fixtures/valid-config.ts`是干净真实TypeScript，覆盖import/export、type annotation、`as`、non-null assertion、template literal、logical default、multiple declarations、comments及动态基址。
`fixtures/rejections.ts`覆盖shadowed function parameter、dead `if(false)`、custom path object、dynamic表达式、eval恶意字符串、非白名单secret-looking值和无关export。
`fixtures/parse-error.ts`覆盖compiler parse diagnostics。恶意eval只作为源码文本解析，从未执行。

实际B `apps/server/src/config.ts`仅以文本交给compiler API；最终CLI输出显示4个固定字段的后缀证据：database/images/imports/backups，`dataDir=UNKNOWN`、`activeRuntimeReference=UNKNOWN`。这只证明B源码形状，不证明C active DB、DATA_DIR、owner、服务或历史来源。

## 失败与最终日志
attempt27/attempt28首次测试运行在PowerShell `$ErrorActionPreference=Stop`下因native stderr被当作`NativeCommandError`而提前终止；随后attempt28一次定向修复后的run02记录了测试exit1，原因是rejections fixture期望reason不匹配，非route400。所有旧失败文件`evidence/test-final*`及run02日志均未覆盖；它们属于attempt28工作证据。
最终run03通过，使用相同既有Node/TypeScript依赖：
- `node tests/ts-parser.test.mjs`：exit0；stdout为valid/rejections/parseDiagnostics/actualConfig PASS，runtime UNKNOWN，secretOutput ABSENT。
- `node scripts/parse-config.mjs`：普通B CLI exit0，stdout为有效JSON；实际config只报告`paths`四个`DYNAMIC_BASE_SUFFIX_ONLY`字段，dataDir/activeRuntimeReference UNKNOWN。
- `node --check scripts/parse-config.mjs`：exit0。
`exits-run03.json`保存test/CLI/syntax均0；run01失败证据保持原样，未把失败改写为成功。

## 容量/runtime边界
用户lead提供的2,448,166,912-byte regular候选仍只是USER_REPORTED候选main，不是active DB；images报告的770048是目录inode-size，不是递归容量；runtimeDataDir仍UNKNOWN。attempt26/27的固定PID/fd dev+inode、WAL三侧metadata、资源FD锚定/无symlink/entry-time-output上限仍是后续精确allowlist提案，不扩权、不执行。没有实现真实collector，不把离线parser或mock说成容量/数据源确定。

现有32MiB synthetic closed-family gate不放宽；真实PG/import仍需另批完整关系闭包、streaming和资源预算，unknown/unbound/direct分开。无C、无DB opening/export、无服务动作、无认证重试。

## 保全和停止
写入前baseline记录attempt15–27及历史封存文件hash/bytes；最终逐项复核，并复核source50。attempt27、attempt26及旧manifest未改。alternate错误路径`artifacts/requirements/pg-foundation-20261116/attempt26-source-capacity-plan`维持不存在。当前bundle只含REPORT、parser、fixtures、tests、测试/CLI/syntax日志、status/preservation；没有config.ts副本、DB、env、密钥或私密数据。停止交c41独立review，不自我批准、不commit/push/merge/deploy。
