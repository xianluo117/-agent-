# attempt29-literal-observation-repair — 保守语法观察API，离线完成

任务 `pg-channel-20261116`；requirement `pg-foundation-20261115`；原session `session-5a6fa776-c573-43c6-8dae-463872d35d4f`。c41 review01用户提供：manifest SHA256 `38dad1a9513f6d01efeb6735cf5a1af5d6f077d98a5566e90bff9dc944d48973`/5406 bytes，REQUEST_CHANGES。attempt27/28及全部历史封存未修改。当前catalog没有匹配技能；无AGENTS。没有C、认证/agent/key/ACL、DB/env/export、生产、git、依赖或模型配置操作。

## R28修复决定
不再实现TypeScript求值/绑定推理，也不把任意动态表达式当路径成功。`parseSourceObservations`只做TypeScript compiler API语法树上的有限literal observation：

- `parseStatus`只有`PARSED`、`PARSE_ERROR`、`LIMIT`（固定UNKNOWN reason）；`status`恒`UNKNOWN`。
- `paths=[]`、`dataDir=UNKNOWN`、`activeRuntimeReference=UNKNOWN`恒定。
- 只在明确`export const config`或`export const paths` object的固定白名单字段上，记录语法中出现的白名单literal，字段为`literalObservations`，证据标记`SYNTAX_LITERAL_ONLY_NO_BINDING_OR_RUNTIME_INFERENCE`。
- 不称配置绑定、默认路径、active DATA_DIR或运行时来源；不执行import/eval/配置，不读.env、不展开env。
- 动态、重赋、成员覆盖、spread、函数/类shadow、死代码、无关export、type-only import或无可靠语法证据不会转为paths成功；观察仅是源码语法出现，不是配置结论。
- 源码上限256KiB、AST节点20,000、观察32；超限固定UNKNOWN。无任意源码/fileName/secret输出。

固定CLI入口无root参数：由`import.meta.url`定位包根，再固定读取B `apps/server/src/config.ts`。读取流程lstat regular/non-symlink、open、fstat identity、Buffer最多MAX_SOURCE+1、readSync bounded、结束fstat same dev/ino/size/mtime、finally close；异常固定UNKNOWN。没有readFileSync目标入口。Windows无O_NOFOLLOW时使用平台可用flags，但仍执行identity/type checks；本轮不宣称真实Windows anti-race保证超过这些检查。

## Fixture与测试
`fixtures/adversarial.ts`覆盖import/export/type/as/non-null/template/||/??/多声明、shadow函数参数、dead if、class/custom对象、spread、dynamic、eval、非白名单secret。`tests/literal-observation.test.mjs`共17个定向断言组，包含parse diagnostics、空/undefined initializer、type-only/side-effect相关安全、真实B config parse、动态永不paths、secret不输出、source limit、mock超大stat不读、读取中race、open error、固定CLI实际JSON。

真实B `apps/server/src/config.ts`只被静态文本观察；所有结果仍`status=UNKNOWN`/`paths=[]`/`dataDir=UNKNOWN`。用户2,448,166,912-byte候选仍只是USER_REPORTED候选main，不是active DB；images目录size不是递归容量；容量collector未实现。

## 运行记录
- run01：test exit1；失败日志保留，原因是第一版mock读循环/断言尚未修复；CLI/syntax当时exit0。
- run02：test exit1；失败日志保留，原因是type-only import测试期望literal而观察器尚未访问initializer root。
- run03：test exit1；失败日志保留，原因是mock第一次身份变化在open前应报告`FILE_RACE`而测试写成`FILE_CHANGED`。
- run04：错误使用了用户禁止的alternate `pg-foundation-20261116`路径；目录不存在，未写入任何attempt29或其他项目产物；这是命令路径错误，不是业务/模型错误，已停止该路径并使用正确路径。
- run05：最终成功，测试/CLI/syntax均exit0；run05输出文件完整保留。

最终run05真实结果：17项纯mock断言通过；CLI输出非空有效JSON；`node --check` exit0。没有执行目标config模块或C操作。PowerShell重定向日志可能含UTF-16编码；内容只存公开测试结果/错误，不含秘密。

## 既有边界
attempt27/28 review的旧失败/超宽parser问题不再当成功覆盖；本次只修复literal观察和固定IO边界。没有实现C collector、PID/fd读取、WAL/resource容量统计或数据库打开。后续若root批准，固定PID/fd dev+inode只能证明某PID当前持有该inode，不能证明唯一active DB、DATA_DIR或所有写入者；资源容量仍需另批精确allowlist。禁止广泛/proc、cmdline、environ扫描。2.45GB候选不改变32MiB synthetic extractor gate，不代表真实导入。

## 保全与停止
写入前已记录attempt15–28及历史文件baseline；source50和旧bundles hash/bytes复核不变。attempt27/28 sealed目录不写。attempt29只含REPORT、语法脚本、fixtures、tests、UTF8/失败/成功日志、status/preservation；无source config副本、DB、env、密钥。状态：`IMPLEMENTED_OFFLINE_PENDING_C41_REVIEW`；C=0动作；activeDB/runtimeDataDir=UNKNOWN；业务=NOT_VALIDATED。停止交同一c41独审，不自批准。
