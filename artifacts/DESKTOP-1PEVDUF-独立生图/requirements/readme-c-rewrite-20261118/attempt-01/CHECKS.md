# CHECKS — README 限定离线核对

**离线测试通过；真实联调未执行。** 此结论只指下面标为通过的文档/合成值检查，不代表全量单元测试、可启动部署或业务链路通过。`uvicorn --version` 有明确失败，见下文。

## 实际通过项

- **源码/配置硬对照**（B08、B16，exit 0）：README 模板共 31 个正常模式环境变量赋值，全部在源码中存在，包含示例 JSON 的全部 28 个配置键。动态拼接的四个 `IMAGEGEN_MODEL_*` 必填项按 `runtime_config.py` 的 required 后缀解析；没有将错误码当配置名。`IMAGEGEN_MODEL_URL` 是旧离线路径，不作为正常模式必填项。
- **默认值与使用顺序**：对照 `requirements-service.lock`、`api.py`、`worker.py`、`runtime_config.py`、`service_host.py`、`delivery.py`、`limits.py`、`business.py`、`pg_store.py` 和迁移 SQL。依赖安装文件真实；API factory 与同源 Web 入口真实；API 先迁移、worker 后启动；选品只 HTTP 注册/回传，不跨库写；模型/图床变量及正常模式已实现。worker 默认 24，示例显式 1；不是费用或总次数上限。模型超时示例 300（默认 60）、选品超时示例 30（默认 10）是明确覆盖，非默认值漂移。
- **安全配置合成值 dry-run**（B07，exit 0）：从 README 提取配置块，严格断言只替换一次 `Read-Secret` 函数且无 `Read-Host`/BSTR 调用残留，再以 `powershell.exe -NoProfile -NonInteractive -EncodedCommand` 执行。只使用合成字符串；验证访问令牌/选品 JSON 转义、PG 密码 URI 编码、显式 normal 和 concurrency=1。未创建新临时脚本、未发网络、未连接 PG、未导入业务入口。
- **BSTR helper 合成验证**（B10，exit 0）：将输入点替换为合成 SecureString，断言无 `Read-Host` 再在非交互子进程运行；验证返回值，正常路径执行 `finally` 中 `ZeroFreeBSTR` 和 `Dispose`。异常路径的释放保障为源码/语法核对，未做内存取证。
- **PowerShell 语法**（B09、B17）：7 个代码块全部通过 Windows PowerShell 5.1 AST 解析。启动、SQL、HTTP 示例只解析/核对，未执行。
- **Markdown 与链接**（B16，exit 0）：291 行 UTF-8、18 个围栏标记配对；表格列数一致；无行尾空格；10 个相对链接均存在；10 个目录锚点均对应标题。锚点按 GitHub 标题 slug 规则静态检查，未联网渲染 GitHub。
- **敏感/内部信息检查**：README 未命中内部日期、机器名、会话/attempt、临时 PG 端口、真实链路 ID/hash 或疑似 Key 模式；人工复核配置为占位符/运行时输入。模式扫描不是通用秘密检测器；未读取 `.env`、真实 key、DPAPI 或运行库。
- **worker 帮助**（B11，native exit 0）：`py -3.12 -B -X utf8 -m imagegen_service.worker --help`。源码确认 argparse 帮助退出先于 DSN 读取和 `run_worker()`；仅子进程设置合成 concurrency=1，避免继承并发值影响参数解析；未启动领取循环。
- **差异检查**（B14、B18，Git native exit 0）：`git diff --check -- README.md` 无空白错误，仅 Git 既有 LF→CRLF 警告。人工阅读最终 diff；相对 HEAD 统计不等于本任务独占变更，因为 README 本来已脏。
- **其他脏文件保全**（B05/B15）：29 个非 README 的 tracked-dirty/untracked 文件，排序 `path|bytes|SHA256` 后 LF 连接并 UTF-8 哈希，前后一致：`BF7533C1F43D4DA27154BB6A2E4CD1A7FB5E6D45560C58D536795071BFAB57C7`。

## 保留的失败与限制

1. C 初次 ripgrep look-around 不支持；初次 PS 检查器空管道语法错误；脚本执行被 ExecutionPolicy 阻止；`pwsh` 不在 PATH。均未伪装成功。后改用现有 Windows PowerShell 的进程级参数运行，未改系统策略/安装新环境。
2. C 配置 dry-run 的 `-replace` 数组优先级错误，未替换输入函数，子进程卡在交互输入；取消了 job。后续粗子串 `Stop-Process` 探针疑匹配自身，exit `4294967295`，不能据此宣称子进程已清理。B 没有重复该危险匹配。
3. B 精确核查：排除自身与全部祖先进程，只按 PowerShell 的 `-File` 参数结构筛选；无旧脚本匹配项；历史 PID 14760 已不存在。核对绝对路径、创建/修改时间、内容与 hash 后删除本任务旧临时脚本；**没有停止任何进程**。不能反推历史 PID 的真实身份。
4. **`py -3.12 -B -X utf8 -m uvicorn --version` native exit 1：`No module named uvicorn`。** 原 Stop 错误偏好使 native stderr 提前终止，后以 Continue 捕获真实退出码。未安装依赖、未换解释器掩盖问题。API/Web 启动未执行，不能声称当前环境已可启动。
5. B 首次 Git 检查因 Stop 错误偏好将 LF/CRLF 警告视为终止，outer exit 1；重试后 Git native exit 0。没有修改 Git 配置。
6. 旧检查器默认编码导致行数统计错误，已用 UTF-8 `splitlines()` 重算；旧任务自建检查脚本已删除，最终目录仅四报告与 manifest。

## 作者桌面阅读检查

- **3 秒测试**：首屏明确商品参考图与三槽要求进、模型原图/处理图/URL 出，以及适用的分离部署场景。
- **扫读测试**：按能力、分工、安装、配置、PG、启动、首次使用、验证/停止、限制、更多文档排列；配置和双进程入口可以定位。
- **首次使用推演**：已有选品商品/来源版本 → 安装 → 向两个终端注入同配置 → 专用 PG → API 迁移 → worker → Web 上传/三槽 → delivered → 选品核对。属于作者桌面推演，不是实际新用户或浏览器实验。
- **公开入口/分发**：源码优先，不冒称 PyPI 包或 Docker/生产就绪；未使用验收 runner 启动。autoexcel 在业务源码检索无匹配，只说明边界，不宣称集成验收。

## 未执行

没有重跑完整测试套件、真实 PG/迁移、API/Web/worker 服务启动、模型或图床请求、选品联调、浏览器操作、并发/容量/费用/视觉质量、生产部署与备份恢复。README 中单品真实链路的历史表述来自旧记录，不是本任务重跑。

## 后续建议（不在本次写入范围）

- 另获授权后，用独立环境安装锁定依赖并验证 API 启动；本次不得为文档改环境。
- 后续补一张脱敏的工作台与结果截图，放在首屏下方，建议宽 1200 px；不暴露 token/商品私有信息。
- 由维护者确认 LICENSE 与生产运行/备份方案后，再补相应可验证的入口，不预先写成已交付。
