# selection-runtime-20261115 attempt-01 应用运行验收

requirement_id: selection-refactor-20261115

## 结论：部分通过，整体未通过

本轮实际启动并使用 BrowserSkill 浏览器操作，非复述unit test。匿名拒绝、合成身份认证、列表筛选分页、详情、批次进度、字段隔离及错误输入符合预期。**浏览器创建CSV返回 origin denied，导出下载验收未通过。** 后续真实HTTP补充请求连续超时，未获得CSV文件，不能核对下载条数/字段/权限，不能沿用上轮单元测试冒充本轮通过。

已按用户要求发现问题先报告，**未修改业务代码修复**。需要后续授权调查浏览器POST Origin与Referrer-Policy交互及标准库单线程HTTP桥被连接占用问题，再复测。未证实根因，不给出“已修复”结论。

## 环境/启动/指纹

- worktree：D:\Code\xuanping-worktrees\selection-refactor-20261115
- branch：refactor/selection-refactor-20261115
- HEAD：d1ba56de982677c89e6f663ddb73643f85cfa91b
- 技能：先加载 browser-skill 并读取 cooperation 指引；工具可用，创建/关闭专用会话 hpvl。
- 启动命令：`.\.venv\Scripts\python.exe -B reports/runtime_acceptance.py`
- PID：24512；地址：127.0.0.1:18765；启动job：pwsh-e92d2250d7c0472a。
- 包装器仅本任务合成临时认证，不是新认证产品：复用原 `tools/read_web_demo.make_server`、原 create_app、DemoRepository；不改业务源码。新增 `/__acceptance/login/{role}` 仅供本机本次建立临时exporter/viewer会话，Cookie随机生成并HttpOnly，不输出凭据；服务关闭即销毁。
- 没有直接运行会打印Cookie的原demo main；包装器差异完整保留在runtime_acceptance.py并纳入指纹。
- `runtime-fingerprint.json`覆盖全部selection_pipeline/**/*.py、模板、原HTTP桥和包装器，包括未跟踪源码，SHA256见证据清单。清单hash：9D48F588C8B18A64D2092FA8ECD11918FF523B354A01C33F4BCD8009238A38F3。
- 未连接PG，未读生产配置、未安装依赖或改框架，无权限扩大、提交/推送/合并。

## 浏览器实际操作

|步骤|预期|结果|
|---|---|---|
|匿名访问/products|拒绝|通过：authentication required|
|临时exporter认证|可看批准字段|通过：30件商品，6列|
|shirts + demo-batch + page_size2筛选|15件、两行|通过：第一页10/12|
|点击Next|第二页、不重复|通过：14/16|
|点击14详情|对应商品与许可字段|通过：shirts、generation1、succeeded、Synthetic14|
|点击批次进度|冻结批次、unknown不当成功|通过：30商品/30任务，unknown1、succeeded29|
|点击创建CSV|生成可下载链接|**失败：origin denied**；未下载|
|page_size=101|拒绝非法输入|通过：invalid query|
|临时viewer认证|只显示id，不可导出|通过：仅id列，无导出按钮|
|viewer筛选隐藏category|拒绝字段推断|通过：field access denied|

详细工具观察ID见 runtime-browser-evidence.md。初始列表中的<script>文本按文字显示，没有发生脚本弹框；本轮不将其扩大为完整XSS安全认证。未录制视频/截图，证据为真实工具观察摘要及实例文件。

## 真实HTTP补充与失败事实

编写 `reports/runtime_http_check.py`，目标验证本实例匿名→认证→CSV创建下载→15条shirts/6批准字段/公式中和→viewer/匿名拒绝下载。凭据只在内存，不打印。

- 第一次：初始匿名GET /products即10秒超时，exit1。
- 浏览器会话关闭后第二次：同样初始GET超时，exit1。
- 禁用urllib环境代理后第三次：同样超时，exit1；未执行到CSV创建。
- TCP只读检查：127.0.0.1:18765 Listen归属24512，另见Established/CloseWait连接。未检查其他进程秘密/命令行。
- 推测标准库单线程HTTPServer可能等待浏览器预连接/未发送请求，需后续诊断；本轮没有改服务器实现或杀浏览器其他进程。
- **无runtime-download.csv、无HTTP成功结果JSON**，下载字段/行数/导出权限未完成本轮应用级验收。
- 包装器审计/请求日志设计在finally落盘；因阻塞后取消进程，finally未执行，因此无runtime-requests.json/runtime-audit.json，不冒充已有证据。

## 生命周期清理

BrowserSkill session stop成功。由于HTTP实例阻塞，未冒险重复业务操作；使用job_kill仅取消本轮启动job树，返回killed（主动清理不是业务成功）。随后独立只读检查：PID24512不存在，18765无Listen，见runtime-cleanup.json。未终止其他进程。所有本轮后台job已收集。

## 后续修复建议（未执行）

1. 抓取不含Cookie/Token的POST Origin/Referer存在性与值，定位正常同域form被拒绝的原因；保留CSRF与严格同源安全目标，不通过关闭校验掩盖问题。
2. 对验收HTTP桥增加有界连接读取/并发策略或另行批准正式ASGI服务器；本轮没有授权新框架，不安装。
3. 修复后重新完整浏览器创建与下载CSV，核对15行shirts（不是当前页2行）、6批准字段、ID集合、公式中和及跨身份/撤权下载。

## 验收边界

仅合成数据、临时身份、本机HTTP；不是实际用户认证、生产TLS/部署、真实PG或迁移验收。原26种业务表迁移、投影填充保鲜、生产切换及旧入口退役仍未完成。本轮不改变旧入口和尺码/滑档逻辑。

证据文件与各SHA256见 `selection-runtime-20261115-evidence-sha256.txt`。报告hash由外部清单列出避免自引用。
