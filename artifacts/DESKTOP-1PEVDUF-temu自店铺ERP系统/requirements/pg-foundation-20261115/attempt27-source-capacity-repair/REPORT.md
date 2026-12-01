# attempt27-source-capacity-repair — TypeScript parser repair, offline only

任务 `pg-channel-20261116`; requirement `pg-foundation-20261115`; attempt `attempt27-main-resume`; B工作树 `D:\Code\temuproductanlay-pg-foundation-20261115`; branch `req/pg-foundation-20261115`; session `session-5a6fa776-c573-43c6-8dae-463872d35d4f`。

本轮只创建新attempt27目录。attempt26及此前封存字节未改写。turn18之后曾出现route400并在封存步骤中止；不将其声称为业务成功，也未循环重试。当前工具未暴露实际provider/model事件（环境中的provider/model字段为空），因此不作“已证明实际provider/model”的声明。未改变模型、effort、profile或依赖设置。

当前catalog只有browser、design frontend、Windows ACL诊断；本任务不匹配任何技能，未调用不适用skill。workspace及D:\、D:\Code祖先未发现AGENTS。无C连接、认证/SSH/agent/key/ACL尝试、生产文件/进程/DB/export/service/权限修改。

## 修复缺陷
attempt26的`offline_evidence.py`使用Python `ast`解析TypeScript源码，原有Python形状mock不能证明真实TypeScript语法。attempt27改为使用B工作树已有`node_modules/typescript`（package中既有typescript devDependency，未安装/修改依赖）和TypeScript compiler API `ts.createSourceFile`：

- 只读取传入source string；不import/eval/执行目标`config.ts`，不调用Node `loadEnvFile`，不读取.env，不展开任何环境变量。
- parser有256KiB源码及20,000 AST节点上限；parse diagnostics返回`PARSE_ERROR`。
- 只保留`path.join`/`path.resolve`的固定调用形式及白名单组件`database/images/imports/backups`；其它字面量、注释、secret-like字符串不输出。
- 动态参数返回`rejectedDynamic`计数与符号DATA_DIR状态，不猜路径。`activeRuntimeReference`恒为`UNKNOWN`；源码默认候选不冒称C实际DATA_DIR。
- 输出不是collector、没有文件/进程/数据库访问、没有任意路径参数入口、没有通道wrapper接入。

`tests/ts-parser.test.mjs`覆盖真实TypeScript fixture：import/export、类型注解、`as`/非空断言、模板字面量、逻辑默认、path.resolve/join、多声明、注释、动态表达式、eval恶意表达式和secret-looking非白名单字符串。测试确认只输出批准组件，动态仍UNKNOWN/被拒，目标模块从未执行。并对真实B `apps/server/src/config.ts`做静态compiler-API parse，仅证明本地源码可解析及列出四类路径字面量；不证明C runtime。

## 当前用户证据（复述，不重新请求/连接）
Lead提供的USER_REPORTED inventory-discovery exit0：protocol1，project `/www/wwwroot/temuproductanlay`，candidateBasis `B_SOURCE_LOCAL_DEFAULT_NOT_C_RUNTIME`，runtimeDataDir `UNRESOLVED_NO_ENV_OR_CONTENT_READ`；候选库`data/database/temu-analytics.sqlite` 2,448,166,912 bytes、regular、1000:1000/0755；images目录inode-size770048不是递归资产总量；其他固定候选目录报告1000:1000/0755。非Harness直接验证，不证明active DB/实际DATA_DIR。当前强制wrapper只接受identity/probe/inventory-discovery，agent/key访问拒绝保持不重试。

## 最小下一步runtime证据（提案，不可由当前channel执行）
只有root另行批准脚本、固定路径、固定PID/fd和输出位置后，才允许一次性受限读取：
1. 通过已批准的B源代码/非秘密引用先确定候选路径；不读.env/token、不dump配置环境。
2. root提供一个已知PID和一个已知fd号；只读取对应`/proc/<PID>/fd/<FD>` metadata/链接目标及`/proc/<PID>/fdinfo/<FD>`中所需dev/pos信息（若系统权限允许）。禁止扫描PID、service、cmdline、environ、全局fd。uid49371无权限时只报告精确缺失read/search权限，不sudo/grant/chmod。
3. 将固定PID/fd的dev+inode与候选DB的lstat dev+inode比较；匹配只能证明该PID当前打开这个inode，不能证明唯一数据库、活跃DATA_DIR、历史来源、全部写入者或服务归属。任何ownership/active-path结论保持UNKNOWN。

## 固定DB侧文件和资源容量提案
候选DB只允许固定三个metadata路径：`.../temu-analytics.sqlite-wal`、`...-shm`、`...-journal`，仅lstat，不打开/读取/删除。不能只复制main，也不能把main/-wal/-shm顺序复制称为一致快照。

未来root批准的资源collector仅针对明确批准的根（images/imports/backups/temp或明确引用的labels/tasks），要求FD锚定、O_NOFOLLOW、前后dev+inode race检查、不跟随symlink、不访问.env/security/browser，entry/time/output/逻辑bytes上限；达到上限返回PARTIAL_CAP并保留部分计数，不伪造COMPLETE。logical bytes用regular file st_size；allocated bytes若安全可得用st_blocks*512；目录inode size不是递归容量。statvfs/quota只作容量风险提示，不能创造“可用空间”结论。2.45GB库还需WAL/目标/临时/工作副本/演练余量。

不要放宽现有`inventory-extract.py` 32MiB synthetic closed-family约束，也不要把真实库重标为synthetic、删`product_management_records`关系或用7天日志重建T0。真正PG导入需另行全量关系闭包、streaming/resource预算及unknown/unbound/direct分别审查；现有历史mock/static测试不等于真实PG/data/HTTP/browser/build验收。

## 验证结果
执行的命令（均B离线）：
- `node tests/ts-parser.test.mjs`：exit0，输出`{"fixture":"PASS","actualConfig":"PASS","runtime":"UNKNOWN","secretOutput":"ABSENT"}`。
- `node --check scripts/parse-config.mjs`：exit0。

没有把attempt26的9个Python-shaped tests当作TypeScript parser证明；attempt26只作为历史规划/保留证据。新测试使用真实TypeScript compiler API和真实B config.ts文本读取，仍不是C/runtime验收。

## 四状态与保全
1. attempt27：IMPLEMENTED_OFFLINE_PENDING_INDEPENDENT_REVIEW；parser修复及测试完成。
2. 用户inventory：USER_REPORTED_NOT_HARNESS_VERIFIED；runtimeDataDir/active DB UNKNOWN。
3. C：NO_CONNECTION/NO_APPLY/NO_RUNTIME_COLLECTION。
4. 业务：NOT_VALIDATED；PG/HTTP/browser/build/data export均未执行。

original50和attempt26及此前bundle按hash/bytes复核；attempt26封存不改。曾误写的`artifacts/requirements/pg-foundation-20261116/attempt26-source-capacity-plan`路径已核验不存在，未作为产物。新manifest只含REPORT、parser、fixture、test、UTF8证据/status/preservation等public-safe文件，无source副本、DB、env、credentials/private。停止等待独立review与root对精确runtime证据授权；不commit/push/merge/deploy。
