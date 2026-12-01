# selection-pg-live-20261115 attempt-01

requirement_id：selection-refactor-20261115

## 结论：官方分发访问被安全边界阻断，live PG未执行

本轮已按最新授权开始实际资源预检及官方来源核验；但官方PostgreSQL/EDB三个入口被工具明确 `SSRF blocked` 拒绝。未改DNS/代理、未换网络工具或镜像绕过，未下载或执行来源未核验的二进制。因此**不能报告真实PG版本、官方包SHA256、签名验证成功、live约束/迁移/权限通过**。

授权已足够，无需再询问常规测试许可；当前缺的是在不绕过安全边界前提下可验证的官方分发。已完成不依赖包的内存凭据提供器、独立审查修复和完整隔离回归。不是重复上一轮泛泛“需要授权”。

## 环境/预检

- worktree D:\Code\xuanping-worktrees\selection-refactor-20261115
- branch refactor/selection-refactor-20261115
- HEAD d1ba56de982677c89e6f663ddb73643f85cfa91b
- 获准根目录 `.test-tmp\pg-validation-20261115` 初始不存在，未创建/覆盖任何原有对象。
- D盘可用390351732736 bytes（约390GB十进制），满足预估1GiB。
- 127.0.0.1:55432无Listen；只检查指定端口，不扫描其他实例。
- 未安装全局依赖、未解压工具、未修改Windows服务/防火墙/系统配置、未连接任何DB/真实数据。
- 可用技能已检查：本轮未浏览器操作，未出现意外文件ACL拒绝，browser/ACL技能不适用；子Agent同样检查，无适用AGENTS。SSRF是预期安全拒绝，不是ACL异常，不能用ACL技能绕过。

## 官方来源/校验事实

|入口|实际结果|
|---|---|
|https://www.postgresql.org/download/windows/|SSRF blocked，解析198.18.0.106|
|https://www.enterprisedb.com/download-postgresql-binaries|SSRF blocked，解析198.18.0.107|
|https://get.enterprisedb.com/postgresql/|SSRF blocked，解析198.18.0.116|

搜索仅给候选摘要，含16.15-3 checksum相关issue；未取得官方页面正文，**不能据此认定当前16系最新补丁或包校验值**。未将本地自算hash冒充官方校验，也未声称完成Authenticode验证。完整证据及继续条件：pg-live-source-access-evidence.md。

## 已完成最小代码改造

仅本轮改动：
- `tools/validate_pg_live.py`：`execute(args, credential_provider=None)`与`password_url(role, credential_provider=None)`支持显式内存Callable(role)->str。CLI仍默认安全getpass，没有password CLI参数、没有凭据文件或环境密码fallback。
- 原task/目标/角色/confirm及ambient PG*门禁保留且先于provider调用；仅两个固定角色允许，非字符串/空密码拒绝；provider异常转换固定GateError，不打印内容。
- 独立审查发现SystemExit携带秘密可逃逸普通Exception处理，已显式捕获SystemExit并增加直接调用/CLI错误输出回归。未更改--help的正常SystemExit处理。
- `test_pg_live_gate.py`新增provider门禁、调用顺序、无持久写入、类型拒绝、异常脱敏等测试。

未改现有Web、尺码/滑档、原入口或生产逻辑。本轮没有生成真实数据库凭据，因为集群未启动；测试仅固定合成哨兵字符串，不是认证秘密。

## 单写者与独立审查

实现Agent271d4cb1-c59e-46f7-8404-9885e07698dc仅写validate_pg_live.py/test_pg_live_gate.py。主Agent负责来源/预检/报告。只读审查579f8d2e-404d-4bc9-9769-b5e50d98c6d5只读检查，无网络/DB/写入。SystemExit问题已回交原文件负责人修复，无并发同文件写。

## 命令/结果

- 路径/分支/HEAD/容量/端口初始预检：git与容量正常；Get-NetTCPConnection无结果使组合命令exit1，不是监听冲突。随后显式记录listenerCount0的预检命令exit0，证据pg-live-preflight.json。
- 三个官方web_fetch：明确安全拒绝，未重试其他网络方式。
- 实现Agent `.\.venv\Scripts\python.exe -B -m unittest test_pg_live_gate -v`：19通过/1.097s；父Agent另用 `tools/run_isolated_tests.py test_pg_live_gate` 在阻断PG连接的守卫下复跑，见pg-live-tests-gate.txt及最终补记。
- `.\.venv\Scripts\python.exe -B tools/run_isolated_tests.py`：完整日志pg-live-tests-full.txt，结果见最终补记。
- `git diff --check`：通过。
- 不存在initdb/pg_ctl/postgres/CREATE ROLE/CREATE DATABASE命令执行记录，因为包未核验；不能伪造live测试命令exit0。

## 清理/未覆盖

无本次cluster PID、无启动服务，因此不执行stop或终止任何postgres。独立清理检查确认任务目录仍不存在及55432无Listener，保留非秘密预检/来源阻断/回归日志。没有删除未知目录、提交/推送/合并/部署。

live PG迁移、约束SQLSTATE、SELECT角色实际拒写、tenant隔离、repeatable-read/snapshot、transaction rollback、upgrade/downgrade/reseed一致性全部**仍未执行**；不以SQLite/mock/离线测试代替。PG后端网页浏览器未验收（没有PG后端）。26种业务表迁移及生产切换范围仍缺失，延续pg-validation-26-table-scope.md；5表查询投影不等于26表业务事实迁移。

## 下一步精确条件（不需要扩大权限）

A/管理员通过其获准通道将官方Windows x64 portable PG16归档及官方来源/版本/revision/校验或可信分发签名证据放入本任务获准根目录；或由环境管理员解决官方URL的安全访问阻断后继续原URL。Agent不会自行修改策略或换后端绕过。

包须附明确官方URL、获取时间、版本、可验证签名/官方checksum来源；只有自算SHA256不能冒充官方校验。收到后继续签名/校验→SCRAM内存凭据初始化→live验证→审查/回归→停止任务cluster。本轮授权仍作为后续常规执行依据，不重复逐步询问。

## 最终补记与指纹

父Agent隔离门禁回归19 tests OK/exit0；完整隔离回归 **470 tests / 93.935s / OK / exit0**，没有live PG执行。计数包含旧模块导入重复用例，不是470个独立业务场景。独立复审确认SystemExit问题已解决，无新增静态阻碍；不等于live proof。

最终未提交源码指纹 `reports/pg-live-final-fingerprint.json` SHA256：`4651856F1F915AA99F4A687138B0D725F417094488FFB6DF368A2CEC25BE5C36`。覆盖源码/模板/tools/tests/migrations/依赖声明，包括未跟踪文件。

`pg-live-cleanup.json`确认targetExists=false、listenerCount=0、taskPid=null、processesTerminated=0。没有任务服务残留。所有本轮后台job已收集。

全部交付SHA256见selection-pg-live-20261115-evidence-sha256.txt；Git状态见pg-live-git-status.txt。本次没有真实工具包，故不存在工具包hash/签名可交付（不是遗漏后声称已验证）。
