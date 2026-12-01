# selection-repair-20261115 attempt-01 修复与复验报告

requirement_id：selection-refactor-20261115

## 结论

本轮两项运行时问题已复现实测、定位并最小修复；独立只读审查收齐。**正常同域浏览器筛选→分页→创建CSV→浏览器下载→本地文件核验已通过**，未用HTTP/mock替代该链路。完整隔离回归442 tests OK。无生产PG连接/真实用户上线验收；26表迁移及生产切换仍未完成。

工作区 `D:\Code\xuanping-worktrees\selection-refactor-20261115`；分支 `refactor/selection-refactor-20261115`；HEAD `d1ba56de982677c89e6f663ddb73643f85cfa91b` 未变。没有提交推送合并、权限扩大、新框架安装或生产外呼。原尺码规则/滑档/旧入口未改。旧失败报告与证据原hash复核一致，未覆盖。

## 1. 根因证据与修复

### 浏览器 origin denied

修复前实际启动 `reports/repair_acceptance.py before`，PID10780，127.0.0.1:18766。普通浏览器点击导出再次返回403。仅记录非秘密白名单诊断字段：真实POST `Origin: null`，`Sec-Fetch-Site: same-origin`，响应 `Referrer-Policy: no-referrer`（repair-before-requests.json）。

最小改变为web_read.py响应 `Referrer-Policy: same-origin`：同域可保持非opaque Origin；跨域仍不发送referrer。**严格trusted_origin等值检查、CSRF有效期/主体绑定、认证/授权及CSP均保留**，没有接受null Origin，没有伪造浏览器头。

相同浏览器普通表单点击复验，真实POST Origin变为 `http://127.0.0.1:18766`，返回201，随后下载GET200。前后对照确证本环境no-referrer策略与浏览器表单Origin行为导致原严格Origin拒绝；不是仅凭静态假设判断。

### HTTP阻塞

独立实现Agent在修改原桥之前用真实loopback TCP复现：接受一条空闲TCP连接后健康GET等待0.407秒超时；关闭空闲连接后马上HTTP200。原桥是同步HTTPServer，serve_forever线程在已接受连接的request-line读取无限等待；`server.timeout=5`不约束该socket读取/serve_forever。详见repair-bridge-evidence.txt。

修复tools/read_web_demo.py：
- 标准库有界并发，默认8连接，上限64；无应用工作队列，饱和新连接立即关闭。
- 每次recv重算idle和绝对输入截止时间，防空闲、部分header/body及持续慢滴。
- 输出前重新检查剩余预算并设置socket timeout；短body不调用应用。
- 跟踪活动socket/worker，停止准入、关闭socket、总join预算最多min(request_timeout,2秒)。正常socket worker全部退出；不可协作应用的daemon余留由lingering_workers显式计数，不谎称强杀Python代码。
- 修复测试过程中发现的Windows关闭listener与select竞争：仅closing状态抑制对应OSError。

不是生产ASGI服务器：不能硬取消任意应用代码，header/body两个发送共享剩余timeout而非严格端到端总时限；生产服务器选型仍未授权/未引入。

## 2. 修改范围

- selection_pipeline/web_read.py：Referrer-Policy最小修复，安全校验不变。
- tools/read_web_demo.py：有界标准库HTTP桥及清理。
- test_web_read.py：响应策略回归断言。
- 新test_read_form.py：正常同域表单、evil/null/缺Origin拒绝；缺失/伪造/重复/超大CSRF拒绝；CSV15行6列/公式；匿名/viewer/其他owner下载拒绝。
- 新test_read_bridge.py：10项真实socket测试，含预连接、部分header/body、慢滴、容量、回收、停机、卡住应用的有界清理。
- reports/repair_*：本次专用合成启动/诊断/浏览器证据/文件/指纹。旧runtime_*不改。

实现Agent bdd17ec8-a8a1-44e9-b9cc-82e569582f06仅拥有桥及桥测试/证据；主Agent拥有web/表单测试/验收；只读审查1b403f44-5b2b-4be3-bf13-b3c908f4d490无写入。均先检查技能及AGENTS；主Agent加载browser-skill并读合作/调试指引，子Agent不操作浏览器，匹配技能不适用。未发现适用AGENTS。

## 3. 命令与实际结果

均使用项目.venv，无安装：

|命令|结果|
|---|---|
|`.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py test_read_form test_web_read`|16 passed / exit0|
|同runner `test_read_form`（追加伪造/重复/超大token）|1 passed / exit0|
|同runner `test_read_bridge`|10 passed / 1.736s / exit0（Agent执行）|
|`.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`|**442 tests / 97.455s / OK / exit0**；repair-tests-full.txt|
|`.\.venv\Scripts\python.exe -B reports/repair_http_check.py`|真实运行实例权限与空闲连接检查通过 / exit0；repair-http-results.json|
|实际浏览器下载CSV校验stdin脚本|15条/6列/偶数ID集合/公式中和全部断言通过，exit0|
|`git diff --check`|exit0|

442计数含旧模块导入重复用例，不声称442个独立场景；PG测试仍仅编译/mock/离线迁移，不是live PG通过。完整回归无错误或线程异常。

## 4. 真实浏览器应用结果

修复后命令 `.\.venv\Scripts\python.exe -B reports/repair_acceptance.py after`，PID16472，127.0.0.1:18766。临时身份凭据仅内存HttpOnly cookie；不打印、不落盘。专用登录wrapper不是生产认证。

- 匿名：authentication required。
- exporter实际填写shirts/page_size2，Filter：15件；Next：第二页14/16。
- 正常点击创建导出：Private export ready；BrowserSkill原生download工具保存 `reports/repair-browser-download.csv`，971字节。
- 文件实际解析：15条shirts（不是当前页2条）、6批准列、2..30偶数ID集合；ID2公式'=SUM(1,2)有单引号前缀。
- 下载hash与服务端导出审计一致：`3274D57A41D18F811FAA0F5C535B01F6030B7CA46AE6F61348E2A015012CF960`。
- 批次：30商品/30任务，unknown1/succeeded29。
- viewer：隐藏category过滤拒绝；无隐藏过滤时仅id列且无导出按钮；详情仅id1。
- 错误输入page_size101：invalid query。
- HTTP补充（明确非浏览器）：evil/null/缺Origin403；匿名下载401、viewer下载/创建403、私有商品404、页大小422；空闲与部分header连接并存，健康GET200无超时。

观察标识及原生下载证据见repair-browser-evidence.md；服务端诊断在repair-before/after-requests.json。没有抓取/输出Cookie/CSRF/Authorization原值。无截图/视频；证据为真实工具观察、服务器白名单记录、真实浏览器下载文件。

## 5. 独立审查与处理

审查确认同域策略修复未弱化Origin/CSRF；建议补form伪造/重复token测试已完成。桥的无界join问题已改总预算并显式lingering计数；复审未发现阻碍本机合成验收的缺陷。审查保留非生产桥、应用不能强制取消及非精确总发送时限的边界，本报告不作扩大承诺。

## 6. 生命周期

修复前浏览器extq、修复后keyb均stop。旧复现实例PID10780通过其专属job取消以加载修复；只影响本次进程树。修复后PID16472经本次/__acceptance/stop停止，服务主job exit0并输出closed。

清理调用客户端出现RemoteDisconnected(exit1)：shutdown立即关闭包括自身的活动socket，HTTP应答尚未flush即关闭；这是任务停止控制endpoint的响应竞争，不是导出/正常请求再次阻塞。服务实际正常退出；未把该客户端命令称为exit0。清理证据独立确认两个PID均不存在，18766无Listen（repair-cleanup.json）。未终止其他进程，无仍运行本次后台服务。

## 7. 指纹/旧证据保护/未覆盖

最终指纹覆盖全部selection_pipeline Python/模板、tools、test、迁移、依赖声明与本次启动/HTTP脚本（含未跟踪源码）：`reports/repair-final-fingerprint.json`。

SHA256：`1F6317D1415E511F72B2460C9963E1A176798BB38EC7D33B3177A79458639A2C`。

修复前后实例指纹另存repair-before/after-fingerprint.json。旧失败报告hash仍为0EFC629B20E5DE952E3BE23AF5F39B15211D3E9880A413CEE1D75D8C568AF9B6；旧浏览器证据hash A5FD801FB4B979A7E6D043091550FFAF999DFA2FC9D7944ACC1C8E15BBC92307，与上轮一致。

未验证：真实PG连接/角色/锁并发/迁移执行、真实用户身份/生产TLS/部署、26种业务表全事实迁移、PG投影增量填充保鲜、生产切换和旧入口退役。仍禁止将本机合成验收替代这些闸门。依赖/旧业务源码未新增选型或更改；滑档未动。

报告与全部证据SHA256见 `selection-repair-20261115-evidence-sha256.txt`。CSV受现有*.csv忽略规则影响，A拉取时须按明确文件路径取得，不能仅依赖git未跟踪列表。
