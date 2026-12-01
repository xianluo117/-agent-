# attempt27-review01 — 独立审查封存

## 结论：REQUEST_CHANGES

审查对象：`attempt27-source-capacity-repair`，任务 pg-channel-20261116。沿用本会话上一轮已经完成的实际读取、真实 TypeScript compiler API 测试及复现；本续轮不重跑测试。写者5a6 turn20 exit0且停止、上轮review step9上游overloaded中断均来自用户交接；不伪称模型事件或完整上游日志已独立验证。没有模型切换、fallback、--patch或配置修改操作；工具未提供足以证明每步实际provider/model的事件，未进行全盘日志探测。

当前catalog的browser、frontend design、Windows ACL诊断均不匹配此静态审查封存工作，无技能/MCP需调用。此前workspace AGENTS发现为空。输出目录在本续轮确认不存在后新建，未覆盖成品。只写本review目录，不修改作者包、旧包、source50。无C/网络/DB/认证/agent/key/ACL/env读取、目标config执行、提交或部署，无新writer/委派，无后台job。

## R27-1 — Medium：fixture污染及覆盖声明失真

**位置：** `fixtures/config-traps.ts:18-21`；`tests/ts-parser.test.mjs:11-20`；`REPORT.md:18,36-41`。

最终封存fixture实际包含裸`EOF`及`cat > /dev/null <<'EOF'`尾巴。此前真实读取和字节尾检查均确认存在。注意：实际测试仍exit0，compiler API把这些字符接受为某种TS表达式语法；因此不应错误声称已复现PARSE_ERROR。语法诊断为空不能证明fixture无shell污染，更不是类型/绑定有效性证明。

报告声称覆盖as、逻辑默认、多声明等，但fixture没有相应明确独立场景：使用的是条件表达式、普通单个const声明以及satisfies/非空断言等。测试只断言汇总组件存在、计数下限及固定状态，不逐项验证这些语法和关系。含eval的文本被parse而非执行是正面事实，不能替代缺失的覆盖。

**修复验收：** 在新封存revision中删除shell/EOF污染；为as表达式、逻辑默认（明确||/??）、多变量声明分别提供真实TS fixture及独立断言，或删除未实现的覆盖承诺。直接检查fixture实际内容，并用真实compiler API验证。明确仅语法解析还是类型检查，不以status OK等价配置有效。保留原sealed污染fixture及历史结果，不覆盖原日志。

## R27-2 — High：纯语法拼写扫描被包装为配置路径/符号关系

**位置：** `scripts/parse-config.mjs:12-15,29-46`；报告14-18。

safeOperator仅认标识符文本`path`和成员join/resolve，不确认node:path导入绑定、shadowing、声明来源、调用上下文或可达性。上一轮真实执行已复现：
- `function f(path){ return path.join('database'); }` 输出paths=[join/database]；
- `if (false) { path.resolve('images'); }` 输出paths=[resolve/images]；
- 自定义`const path={join:(x)=>x}; (()=>path.join('backups'))();` 输出paths=[join/backups]。

遍历闭包/死代码本身可用于语法观察，但不能把它们当配置事实。33-39把非白名单实参丢弃、把动态实参计为rejectedDynamic后仍输出allowed片段为paths。43仅因任意动态实参与data/allowed字面量共存，就设置`SYMBOLIC_CONFIGURED_DATA_DIR_OR_LOCAL_DEFAULT`，没有证明涉及DATA_DIR声明或基址。46同样从任何包含data字面量的调用推断local-default关系。activeRuntimeReference恒UNKNOWN避免了一种运行时夸大，但不足以校正paths/dataDir字段的错误静态语义。

**修复验收（无需通用TS解释器）：** 优先把结果明确降为纯AST白名单字面量观察（例如literalObservations），标记只是文本/语法位置、未经绑定/可达性验证；dataDir恒UNKNOWN，不能输出部分实参拼成的路径或符号DATA_DIR关系。保留任意调用中的字面量观察时也不得以安全path operator、真实路径或配置定义命名。另一可选方案是实现且测试有限的导入/作用域/声明绑定与明确定义的配置语法，未支持项UNKNOWN。添加上述shadow/dead/custompath/closure和动态混合场景的精确输出断言，证明无伪路径、无活跃库/实际DATA_DIR推断。禁止扩大为eval/import目标配置。

## R27-3 — Medium：Windows CLI成功退出但无输出；文件入口范围声明不准确

**位置：** `scripts/parse-config.mjs:50-56`；`REPORT.md:16`。

当前Windows实际运行 `node .../scripts/parse-config.mjs` exit0，零输出字符。原因是用URL.pathname而非fileURLToPath处理Windows file URL，直接运行判定失配。测试调用export函数而未覆盖CLI，不能发现此问题。

parseActualConfig(root)接收任意调用者root并读取其apps/server/src/config.ts；CLI使用process.cwd()。因此“没有任意路径参数入口”不能笼统用于该export API，它最多是固定后缀、本地读取功能，不是受约束固定root collector。实际readFileSync发生在source-size检查之前：256KiB限制保护parseSource字符串输入，不限制先前文件完整读取。

**修复验收：** 若保留CLI，用fileURLToPath正确判定入口，增加在Windows（并兼顾空格/URL编码路径）直接启动后exit0且恰有可解析JSON的测试，错误应有明确非0结果。明确把parseActualConfig(root)限定为测试用可信调用者API，或移除参数、使用经过审批固定入口；CLI不要因任意cwd悄然变更读取目标。若对文件读取声明256KiB界限，应在读取时实行有界读取/大小验证并处理竞态。不得把目标config import/eval。

## 限制与非阻断观察

- 真实测试`node tests/ts-parser.test.mjs`通过；不是“测试失败”记录。其通过反而证明当前断言不能识别污染及语义问题。
- 256KiB输入限制已实际复现SOURCE_LIMIT；最初用于node-limit的长字符串先触发SOURCE_LIMIT，后改为12000个短let声明实际复现NODE_LIMIT。没有把前者误记节点上限成功。
- 20,000节点限制发生在createSourceFile之后；walk递归，无显式深度上限，结果无显式输出字节上限，去重为二次扫描。没有独立复现stack overflow或输出溢出，不能声称这些故障已发生。应限定报告为现有source/node限制，不声称硬时间/深度/输出上限；如要作为受约束collector另行实现并测试。
- parseSource使用compiler API，不执行被解析config，不展开process.env；现有测试文本中的eval未执行。node本身执行parser和测试/已安装TypeScript库，与执行目标配置不同。
- attempt27只交付parser、fixture、tests；没有移植attempt26容量聚合/collector代码。REPORT29-34把容量、sidecar、资源预算定位为未来提案，不能把本次修复当作attempt26所有设计缺陷或容量实现验收。本review未完整重新审计attempt26，因此不宣称其余缺陷均已修复。

## 完整性与历史证据边界

此前实际工具核验：manifest4096 bytes，SHA256 `fdaf77621a5a0e09a56fd84a9194722ca22ee9f28678a8f48472059b2bf21178`；8/8候选文件匹配。parser3051 bytes，SHA256 `faa731ddca744a0279946cc4939c5f0bdf43433123d8d0ba44fd19e9a9a62629`。preservation.json的99个条目与实际文件逐项比较全匹配；source50与历史attempt14 manifest逐项比较50/50匹配，而非生成当前hash再自比。

但99条记录本身属于本次作者包，仅其自述并不能证明采集时间是修改前。会话已有attempt21-24独立review seal可锚定部分历史包；本轮未完成对全部99条逐一穿透历史manifest/before的独立链验证，也未独立审读全部attempt26历史。应报告“99/99对给定inventory匹配”，不能扩大成无条件完整before保全证明。status里的priorFilesVerified99只是计数一致，不证明证据生成时序。

failed测试日志曾被覆写、错误namespace清理的完整过程没有在已取得工具输出中验证。本包REPORT49仅说错误路径已不存在，不是删除过程审计；不得杜撰恢复了旧失败日志、证明清理操作安全或断言当前不存在是本review验证结果。要求新revision如实区分保留日志、不可恢复历史、用户交接及当前观察。当前上游overloaded中断是用户交接记录，非本地TS失败，不覆盖既有PASS证据。

## 下一步与STOP

修复R27-1/2/3并提供新sealed revision的真实断言证据；禁止改本sealed包，不要求额外C/网络/DB实验或通用解释器。review命令证据文件保留本会话已取得输出摘要及未验证事项，不伪装原始完整日志。运行时DATA_DIR/活跃库始终UNKNOWN，业务未验收。仅公开review产物可按精确allowlist镜像，destination未指定，无实际传输。无后台jobs。STOP。
支撑上轮实际输出的失败/成功状态不因本次封存改写。
