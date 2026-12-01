# B-PC 选品与 autoexcel — Temu产品记录对接

## 已确认目标（2026-11-17 19:07）
- requirement_id: temu-product-integration-20261117；attempt-01。
- 用户要求今天22:00前完成：选品增加Temu产品表，记录autoexcel生成后的Temu产品数据；允许同时修改autoexcel，两个项目并行实现。
- 用户指定autoexcel D:\Code\temuproductexcel；飞书现场确认项目名Temu模板分析和产品表格生成程序（Productxlex），选品D:\Code\xuanping；B-PC / DESKTOP-1PEVDUF / b-pc / 192.168.1.170:22 / ED；Harness C:\Users\ED\AppData\Roaming\npm\dsh.cmd。
- 总体闭环：autoexcel完成模板解析/产品属性与Excel生成→持久记录生成数据和待同步状态→HTTP发给选品→选品Temu表保存并可查询→确认回执。
- 独立性是本轮明确功能：任一对方程序未配置、停止或网络不可达，不得阻塞自身启动或本地核心业务。数据不丢，恢复后显式补传；生成成功与同步成功分开显示。选品/生图/autoexcel不得共享运行数据库、源码import或subprocess依赖；必要业务依赖只使相应集成动作待处理，不拖垮整个程序。

## 当前基线与事实来源
- 选品上一轮session-91ed58f2-902b-4149-b35b-d6188af87d74已结束，HTTP+隔离PG正常接收生成结果通过，未提交成果留在main；本目标不覆盖或搬漏这些成果。
- autoexcel本轮技术、数据模型、入口、正在写入会话、Git状态均待B现场核实，A不预判。飞书登记main只是历史，B须核实。
- 生图服务/前端另session执行中，不新增该目录writer；本目标与其并行，保持既有合同。

## 本轮可验收小目标 / 交付物
1. B各自先现场核实规划，尽快提供一个共用版本化HTTP JSON合同；选品先给接收合同，autoexcel核对真实产物字段后确认，不用虚构字段。
2. 选品：复用现有FastAPI/SQLAlchemy/PG/Alembic，Temu产品业务表（如需明细/版本/接收记录由B核实）、迁移、认证接收/幂等/查询，关联原产品的ID规则从现场核实。无Temu平台ID的生成草稿不得伪造已上架ID或发布状态。
3. autoexcel：保留现有模板解析、产品属性与Excel生成流程；在真实生成完成路径挂接本地持久待同步记录及HTTP发送/补传；可配置服务地址/认证，不硬编码密钥或服务器目录。
4. 验证真实两程序HTTP与选品隔离PG正常对接、重放不重复、选品不可用时autoexcel仍正常生成且记录待同步、恢复补传后可查；autoexcel不运行时选品仍启动且原功能可用。不是容量测试/额外故障矩阵。
5. B各交PLAN.md CONTRACT.md REPORT.md TESTS.md STARTUP.md SOURCE-HASHES.json SYNC-MANIFEST.json及实际命令日志；A只scp报告白名单并核SHA256，不拉源码/环境/数据库/凭据。

## 范围 / 排除
- 复用既有栈优先；新重大框架/数据库/业务含义选择须两方案推荐报A，其他已确认范围直接实现，不为常规字段细节重复审批。
- 离线测试即可；可启动任务专属loopback HTTP和隔离PG、安装项目级测试依赖；真实Temu、真实模型/桶/图床、生产写、部署、付费、Git提交推送均未授权。报告注明离线测试通过的真实范围；真实联调未执行指外部供应商，不掩盖两程序HTTP/PG是否实测。
- 不并发压测，不扩展边界专项；保留基本认证/校验/幂等。不得降低认证换取通过。
- 两项目各唯一writer；主会话结束后才开同目录新任务。发现autoexcel已有writer时只读协调/报告，不抢写。普通独立项目不强制新worktree；若有其他需求并行写入再隔离并登记空间键。

## 状态 / 下一步
- 最终状态（2026-11-17 20:08）：已完成正常离线功能链限定验收。两B主任务均exit0；选品41/41、autoexcel7/7报告SHA256一致，A已回读报告与接收查询/重放证据。飞书两条会话最终状态已回写并回读ok:true revision332。
- 已交付：真实Excel生成数据→独立SQLite持久pending→HTTP补传→选品独立PG保存→GET完整内容比对及200幂等重放。两真实事件、每事件5行，PG2记录/2快照；source_product=null、draft、不伪造Temu平台ID。两真实事件来自旧工作台；异步入口真实生成/保存/下载/pending本地通过，未另发第三条跨端事件。
- 验证：选品31unit/33PG；autoexcel Node3/3、Python4/4、SQLite11/11、UI108模块构建；真实双程序2/2。3项旧external_exports失败在未修改HEAD归档复现；缺模板旧套件0tests/exit5，非全量回归全绿。临时HTTP/PG等任务资源已清理。
- 交付镜像：artifacts/DESKTOP-1PEVDUF-选品程序/requirements/temu-product-integration-20261117/attempt-01/ 与 artifacts/DESKTOP-1PEVDUF-Temu模板分析和产品表格生成程序/requirements/temu-product-integration-20261117/attempt-01/；各sync-record保存源/目标路径、双hash、时间、task/attempt和未提交基线标识。
- 范围声明：离线测试通过；真实联调未执行（指真实Temu及外部供应商；本地两正式程序真实HTTP/PG已实测）。浏览器实际点击未验，非生产部署；无Git提交/推送/合并。下一阶段如需真实供应商或上线须另行授权，当前不再延伸压测/容量专项。

### 以下为19:59阶段快照（已由最终状态覆盖）
- 最新状态（19:59）：选品B主任务已正常结束exit0；A已拉取最终报告白名单41项，逐项SHA256一致并收取同步作业结果。A回读REPORT.md与cross-query-verification.json，确认两条真实autoexcel事件GET200、重放200/reused且record_id不变，每条5行实际生成数据；隔离PG最终2记录/2快照，接收窗口和PG清理完成。选品接收侧限定验收通过。
- 当前剩余：autoexcel主任务仍在冻结最终报告与清单，不重复启动writer。新增本地Node3/3、Python4/4、SQLite11/11及108模块构建已回报通过；真实双程序测试2/2。3项旧导出失败在未修改HEAD归档同样复现，缺模板旧套件0测试/exit5，如实保留不称全量通过。待autoexcel最终报告镜像核验后更新登记、完成最终交付。
- 容量限制：当前整批一个事件，合同100产品/2MiB；超限完整留在pending，不自动分片。本轮不扩容量专项或伪称无限批量。

### 历史阶段记录
- 最新状态（19:46）：autoexcel已回报真实双方串行HTTP测试2/2、job pwsh-37a25b021460464a exit0；正式exportHandler真实生成Excel→独立SQLite pending→对方离线仍可生成更新→关开SQLite记录保留→恢复后HTTP补传→选品GET完整payload深比对→原payload重放200/reused成功。生产者productxlex-fd4530e3-d728-46e4-b830-2aeb728f6e7d；两接收record_id=1e314d64-749c-48ea-b2a1-e4bd6ee075d7、661a11df-0317-42be-9d6a-2acd558739ed。这是B阶段证据，尚未最终镜像验收。
- 尚未完成：接收方复核该窗口数据并安全清理；autoexcel UI最终构建/审阅和受影响回归收口。既有external_exports测试出现失败/等待挂起，B已停止无进展进程，正在任务目录导出原HEAD核实基线归因；未证实前不称全量通过、不改业务校验迎合旧测试。最终报告/哈希清单仍待两B完成。
- A登记已写后回读ok:true revision331。生图独立任务限定本地HTTP/PG正常链已验收，attempt02报告8/8hash一致，不影响本Temu任务继续。下一步收双方最终复核与回归归因证据→只传报告白名单→核hash/回读→最终限定验收。无新增技术决策、生产或Git授权。
- 状态（19:19）：两B已实际启动并回读真实session。选品session-ae58e46d-4bed-4b0d-b992-bbe3ec1159f5 / job pwsh-2c0c93730d474d9a；autoexcel session-92aeb5cb-bea6-452c-bdb2-c7a67e388439 / job pwsh-6b0e1feec2ca4b14。正在核实入口、统一合同和实施，尚未对接验收。
- 最新优先级：用户19:13纠正、19:14确认继续；先接通autoexcel真实生成→选品Temu表保存→查询，之后验证新增对接不影响原功能。独立性是集成约束，不另设先行专项或以其拖延对接。
- 里程碑：尽快统一合同并并行实现，功能完成后串行跨服务验证，22:00按实际证据交付不虚报。
- 下一步（19:33）：autoexcel在本项目真实生成路径完成导出→HTTP回传→选品GET完整字段比对，并验证持久待同步与恢复补传；双方均回报后核哈希/镜像/登记收口。会话、路由及现场规划已完成，不重复新建writer。
- B回报新证据（19:32，尚未拉取最终镜像）：选品31项单元、33项隔离PG/HTTP检查通过，正常验收HTTP及PG已关闭；独立双程序接收窗口http://127.0.0.1:18765已就绪，合同顶部已发布给autoexcel。上述合成接收测试不等于真实autoexcel对接通过。autoexcel最终Excel输出与记录一致性3项测试已通过，真实双端闭环仍在准备。
- A治理登记已回写且回读ok:true，revision=330；前三服务旧报告33份核hash一致，当前三主任务继续运行。
- 待决事项：仅B现场发现的真实业务或技术选择；当前无新增生产/推送授权。

## 更新记录
- 19:10 A按用户两次同一请求建立唯一目标；独立运行与补传为验收项，不恢复已取消的压测。
- 关联既有生图/选品服务主目标，原20点目标不被本22点目标取消。
