# REPORT — README 已重写并完成限定离线核对

- requirement：`readme-c-rewrite-20261118`
- task：`imagegen-readme-c`
- attempt：`attempt-01`
- 真实 session：`session-8ab42506-0bf0-4be7-b591-fb9afd33debe`（本次读取 DSH_SESSION_ID）。
- 模型归属：README 主体由 **C：newapi-claude/公司-claude-opus-5-5** 已写；C 额度不足、429 中断后，用户明确授权换 B，**B：newapi/gpt-6.1-sol** 在原会话接续安全修订、最终核对及报告。**不是纯 C 终稿**；没有新建 writer 或委派队友，没有修改共享模型配置。

## 交付结论

**离线测试通过；真实联调未执行。** 仅指 CHECKS 中实际通过的静态/合成值文档检查与 worker help，不代表完整测试套件或部署成功。当前 Python 缺少 `uvicorn`，其 `--version` 真实退出码为 1；未安装依赖，不隐瞒、不把 API/Web 启动写成通过。

README 已实际改写，而非只产出方案：

- 绝对路径：`D:\Code\imagegen-standalone\README.md`
- 最终 SHA256：`FE43BD7FB5D70B6447BC2A5CEC384D35DA8A7B7EAA35061B0F7DF0295A2B4981`
- 大小：**18381 bytes**；UTF-8 无 BOM，291 行。
- C 接续前版本 SHA256：`CFEE4176C9AF8C86EE20C780659C53CB935176193B2B04248BDE95FA33DD8EC2`，16671 bytes。
- 最早盘点 README 已是工作区修改件，重写前 hash 为 `A7BF6804BD4A2AAC3895FBE76241EA703BBDDA7C587CE9E77EDB879EC67F4C71`，14313 bytes；不能用 HEAD diff 冒充任务独占差异。

## README 内容

采用 readme-crafter-skill 的 Quick Mode，已实际加载 skill 及 repo-integrity / style-guide / quality-checklist 三份参考。面向用户与部署者，首屏描述输入/输出/适用场景，保留七项真实能力；说明选品 HTTP 注册与回传、autoexcel 无直接接入代码的边界；给出锁定依赖安装、31 个正常模式配置项的完整占位模板、专属 PG 与自动迁移、正式 API/worker/Web 入口、首次使用、验证/停止和已知限制，深度资料链接既有文档。

B 最后修订的重点：PG 密码 URI 编码；SecureString BSTR 的 try/finally + ZeroFreeBSTR/Dispose；JSON 用 ConvertTo-Json 转义；补齐选填配置；journal 包含图片须保全；不承诺视觉一致性；线程数非费用上限；worker 配置检查无网络不等于启动后无副作用；幂等键/租户要求和动画输入限制。

## 检查范围与实际结果

- 完整模板的 31 个环境赋值对照源码，含示例 JSON 全部 28 个配置键；四个动态模型名从源码后缀解析。
- 默认值、两协议、图床/选品 origin、PG 生命周期、正式入口与依赖锁文件硬对照。
- PowerShell 配置块非交互合成值 dry-run exit 0：先断言替换成功且无 Read-Host，再执行子进程；检查 JSON 转义/密码编码/模式/并发。BSTR helper 的独立合成 round-trip exit 0。
- 7 个 PS 代码块 AST 解析通过；10 个相对链接与 10 个锚点通过；围栏、表格、UTF-8、空白及内部信息扫描通过。
- `py -3.12 -B -X utf8 -m imagegen_service.worker --help` native exit 0，无工作循环。
- `py -3.12 -B -X utf8 -m uvicorn --version` native exit 1，缺模块，未修环境。
- `git diff --check -- README.md` native exit 0，只有 LF/CRLF 警告；完成作者 3 秒/扫读/首次使用桌面推演，未冒称真实用户/浏览器验证。
- 细节和失败修复见 CHECKS.md；命令、退出码及历史失败见 commands.log。

## 遗留测试进程/文件

C 的 dry-run 因 `-replace` 优先级错误保留交互输入而卡住；旧粗子串停止命令疑误杀探针自身，exit `4294967295`，这些证据保留。B 先按完整临时脚本路径和 `-File` 参数结构检查，排除自身/所有祖先进程，不依据名称子串杀进程；无匹配残留，历史 PID 14760 已不存在，因此没有停止任何进程。

确认旧文件 `C:\Users\ED\AppData\Local\Temp\readme-tpl-dryrun.ps1` 的绝对路径、UTC 创建/修改时间 `2026-11-18 02:39:06`、任务模板内容和 SHA256 `E4F268E6AFB8CF770BFA69FB7E56FC3671DF742D3D5CD3CB7C2C3AB5232AE1AF` 后，按用户授权仅删除该任务临时文件；确认不存在。未接触业务服务。旧任务自建 `check_readme.ps1` 读后清除，其 hash 与原因保存在 commands.log；最终目录不附带脚本或 README 副本。

## HEAD 与脏文件归属

- reviewed_commit / HEAD：`503c8a83291e17f969bbea8b83df89f5440cbf23`。
- **以下均在本会话前已脏**，不是本任务业务实现：README.md、SERVICE.md、docs/TESTING.md、examples/service-config.example.json；imagegen_service 的 api/business/contracts/delivery/worker.py 与 web/app.js、web/index.html（11 tracked 文件）。README 是本任务明确授权覆盖的例外，其余不改。
- 19 个既有 untracked：contracts/input.normal.schema.json；docs/NORMAL-RUNTIME.md；imagegen_service 下 limits/model_adapter/png_validation/runtime_config/service_host.py；web/design-plan.md、frontend-checks.md、preview-server.cjs；tests/probe_host_one_product.py、run_one_product_real.py、test_model_adapter.py、test_normal_api_delivery.py、test_normal_business.py、test_normal_web.py、test_runtime_config.py、test_service_host.py；B-PC-独立生图-PG服务与24并发.md。均非本任务新增或修改。
- B 接续时与完成核对时，29 个非 README 的 dirty/untracked 文件字节哈希集合一致：`BF7533C1F43D4DA27154BB6A2E4CD1A7FB5E6D45560C58D536795071BFAB57C7`。这是可验证的接续期保全，不补造 C 阶段缺失的全量基线快照。
- 本任务写入只有 README 与本报告目录；额外操作仅为用户明确要求的旧临时脚本清理。未改业务源码/测试/配置/依赖，未触碰旧运行数据库、缓存或其他 artifacts。

## 未验证与禁止项

未跑全量单元/回归套件，未实际安装依赖，未启动 API/Web/worker 服务，未接真实 PG、迁移或回滚，未调用模型/图床/选品，未真实生图、浏览器验证、容量/费用/视觉质量或生产部署验证。README 中历史单品实测来自旧记录，绝非本次重跑。未读取真实 env/key/DPAPI，未 commit/push/merge/deploy，未修改 Git 或系统执行策略。没有后台作业待收集。

## 同步边界

A 只 scp `PLAN.md`、`REPORT.md`、`CHECKS.md`、`commands.log` 四个脱敏报告（可用 SYNC-MANIFEST.json 校验）。`manifest.files` 仅列这四项，带 source_path/sha256/bytes/reviewed_commit。**不打包 README 源码、环境文件、数据库、图片 journal 或密钥**。README 留在本机上面的绝对路径，本任务没有提交或同步到远端。
